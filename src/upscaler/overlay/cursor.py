from __future__ import annotations

import ctypes
import ctypes.util
import logging
import struct
from typing import Optional, Tuple, TYPE_CHECKING

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QCursor, QImage, QPixmap
from PySide6.QtWidgets import QApplication

from .events import X11EventForwarder

if TYPE_CHECKING:
    from .overlay import OverlayWindow
    from ..config import Config

logger = logging.getLogger(__name__)

GRAB_SUCCESS = 0
GRAB_ALREADY_GRABBED = 1
GRAB_INVALID_TIME = 2
GRAB_NOT_VIEWABLE = 3
GRAB_FROZEN = 4

GRAB_MODE_SYNC = 0
GRAB_MODE_ASYNC = 1
CURRENT_TIME = 0

XFIXES_CURSOR_NOTIFY = 1
XFIXES_DISPLAY_CURSOR_NOTIFY = 0
XFIXES_DISPLAY_CURSOR_NOTIFY_MASK = 1

PIXEL_DATA_PTR = ctypes.POINTER(ctypes.c_ulong)
Atom = ctypes.c_ulong


class XFixesCursorImage(ctypes.Structure):
    """Mirror of the C struct returned by XFixesGetCursorImage."""

    _fields_ = [
        ("x", ctypes.c_short),
        ("y", ctypes.c_short),
        ("width", ctypes.c_ushort),
        ("height", ctypes.c_ushort),
        ("xhot", ctypes.c_ushort),
        ("yhot", ctypes.c_ushort),
        ("cursor_serial", ctypes.c_ulong),
        ("pixels", PIXEL_DATA_PTR),
        ("atom", Atom),
        ("name", ctypes.c_char_p),
    ]


class _XFixesCursorNotifyEvent(ctypes.Structure):
    """Mirror of xcb_xfixes_cursor_notify_event_t."""

    _fields_ = [
        ("response_type", ctypes.c_uint8),
        ("subtype", ctypes.c_uint8),
        ("sequence", ctypes.c_uint16),
        ("window", ctypes.c_uint32),
        ("cursor_serial", ctypes.c_uint32),
        ("timestamp", ctypes.c_uint32),
        ("name", ctypes.c_uint32),
        ("pad0", ctypes.c_uint8 * 12),
    ]


class Display(ctypes.Structure):
    """Opaque type for Xlib's Display*."""

    pass


class CursorFetcher:
    """Fetches a specific target window's cursor image via XFixes + XGrabPointer."""

    def __init__(self, display_name: Optional[bytes] = None) -> None:
        self._display: Optional[ctypes.POINTER(Display)] = None
        self._xfixes: Optional[ctypes.CDLL] = None
        self._x11: Optional[ctypes.CDLL] = None
        self.available = False
        self._load_libraries(display_name)

    def _load_libraries(self, display_name: Optional[bytes]) -> None:
        """Load libXfixes and libX11, and open the display."""
        try:
            xfixes_name = ctypes.util.find_library("Xfixes")
            x11_name = ctypes.util.find_library("X11")
            if not xfixes_name or not x11_name:
                logger.warning("libXfixes/libX11 missing: cursor support disabled")
                return

            self._xfixes = ctypes.cdll.LoadLibrary(xfixes_name)
            self._x11 = ctypes.cdll.LoadLibrary(x11_name)

            # Configure XOpenDisplay
            self._x11.XOpenDisplay.restype = ctypes.POINTER(Display)
            self._x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
            self._display = self._x11.XOpenDisplay(display_name)
            if not self._display:
                logger.warning("XOpenDisplay failed: custom cursor disabled")
                return

            # Configure XFixesGetCursorImage
            self._xfixes.XFixesGetCursorImage.restype = ctypes.POINTER(
                XFixesCursorImage
            )
            self._xfixes.XFixesGetCursorImage.argtypes = [ctypes.POINTER(Display)]

            # Configure XFree (used to release the cursor image)
            self._x11.XFree.restype = ctypes.c_int
            self._x11.XFree.argtypes = [ctypes.c_void_p]

            self._x11.XCloseDisplay.restype = ctypes.c_int
            self._x11.XCloseDisplay.argtypes = [ctypes.POINTER(Display)]

            self._x11.XGrabPointer.restype = ctypes.c_int
            self._x11.XGrabPointer.argtypes = [
                ctypes.POINTER(Display),
                ctypes.c_ulong,  # grab_window
                ctypes.c_int,  # owner_events (Bool)
                ctypes.c_uint,  # event_mask
                ctypes.c_int,  # pointer_mode
                ctypes.c_int,  # keyboard_mode
                ctypes.c_ulong,  # confine_to
                ctypes.c_ulong,  # cursor
                ctypes.c_ulong,  # time
            ]
            self._x11.XUngrabPointer.restype = ctypes.c_int
            self._x11.XUngrabPointer.argtypes = [
                ctypes.POINTER(Display),
                ctypes.c_ulong,  # time
            ]

            self._x11.XSync.restype = ctypes.c_int
            self._x11.XSync.argtypes = [ctypes.POINTER(Display), ctypes.c_int]

            self.available = True
            logger.debug("CursorFetcher initialized successfully")

        except Exception as e:
            logger.error("Failed to initialize CursorFetcher: %s", e)
            self._xfixes = None
            self._x11 = None
            self._display = None
            self.available = False

    def fetch_from_target(
        self, target_handle: int
    ) -> Tuple[int, Optional[QPixmap], int, int]:
        """Retrieve the cursor of ``target_handle`` by briefly grabbing the pointer."""
        if not self.available or self._display is None or not target_handle:
            return 0, None, 0, 0

        status = self._x11.XGrabPointer(
            self._display,
            target_handle,
            1,  # owner_events = True
            0,  # event_mask = 0
            GRAB_MODE_ASYNC,
            GRAB_MODE_ASYNC,
            0,  # confine_to = None
            0,  # cursor = None
            CURRENT_TIME,
        )

        if status != GRAB_SUCCESS:
            logger.debug("XGrabPointer failed (status=%d)", status)
            return 0, None, 0, 0

        try:
            return self._fetch_cursor_image()
        finally:
            self._x11.XUngrabPointer(self._display, CURRENT_TIME)
            self._x11.XSync(self._display, 0)

    def _fetch_cursor_image(
        self,
    ) -> Tuple[int, Optional[QPixmap], int, int]:
        cursor_ptr = self._xfixes.XFixesGetCursorImage(self._display)
        if not cursor_ptr:
            return 0, None, 0, 0
        try:
            c = cursor_ptr.contents
            w, h = c.width, c.height
            if w <= 0 or h <= 0:
                return 0, None, 0, 0

            n = w * h
            longs = (ctypes.c_ulong * n).from_address(
                ctypes.addressof(c.pixels.contents)
            )
            raw_data = struct.pack(f"<{n}I", *[v & 0xFFFFFFFF for v in longs])

            serial = c.cursor_serial or (hash(raw_data) or 1)
            image = QImage(
                raw_data, w, h, w * 4, QImage.Format_ARGB32_Premultiplied
            ).copy()
            return serial, QPixmap.fromImage(image), c.xhot, c.yhot
        finally:
            self._x11.XFree(cursor_ptr)

    def close(self) -> None:
        """Release the X display connection."""
        if self._display is not None and self._x11 is not None:
            self._x11.XCloseDisplay(self._display)
            self._display = None
        self.available = False
        logger.debug("CursorFetcher closed")


class CursorTracker:
    """
    Applies the target window's cursor to the overlay with the minimum
    number of pointer grabs that X11 permits.

    Configuration
    -------------
    ``cursor_idle_delay`` (seconds, default 5.0):
        - ``> 0``: grab on idle after a cursor change (current behaviour).
        - ``0``:   never grab on idle; only startup and target switches
                   update the cursor. Useful for users who want absolute
                   silence and accept a stale cursor during play.
    """

    EVENT_PUMP_MS = 50
    MAX_CONSECUTIVE_FAILURES = 20

    def __init__(
        self,
        overlay: OverlayWindow,
        forwarder: X11EventForwarder,
        config: Config,
    ) -> None:
        self._overlay = overlay
        self._forwarder = forwarder
        self._config = config
        self._fetcher = CursorFetcher()

        # Public state
        self.last_cursor: Optional[QCursor] = None

        # Internal state
        self._last_serial: Optional[int] = None
        self._pending_serial: Optional[int] = None
        self._displayed_serial: Optional[int] = None
        self._consecutive_failures = 0
        self._enabled = (
            self._fetcher.available and config.hide_cursor != 0 and config.custom_cursor
        )

        # X11 event-subscription state
        self._display = None
        self._x11 = None
        self._xfixes = None
        self._xfixes_event_base = 0
        self._selected_window: Optional[int] = None
        self._event_pump: Optional[QTimer] = None

        # Idle
        self._idle_ms = max(0, int(config.cursor_idle_delay * 1000))
        self._idle_enabled = self._idle_ms > 0
        self._idle_timer = QTimer()
        self._idle_timer.setSingleShot(True)
        self._idle_timer.setInterval(self._idle_ms)
        self._idle_timer.timeout.connect(self._on_idle)

        if not self._enabled:
            logger.debug(
                "CursorTracker disabled (available=%s, hide_cursor=%s, "
                "custom_cursor=%s, idle_ms=%d)",
                self._fetcher.available,
                config.hide_cursor,
                config.custom_cursor,
                self._idle_ms,
            )
            return

        if not self._init_event_subscription():
            logger.warning("XFixes cursor events unavailable; disabling tracker")
            self._enabled = False
            return

        QTimer.singleShot(0, self._grab_fetch)

        self._event_pump = QTimer()
        self._event_pump.setInterval(self.EVENT_PUMP_MS)
        self._event_pump.timeout.connect(self._pump_events)
        self._event_pump.start()

        logger.debug(
            "CursorTracker started (idle=%d ms, event pump=%d ms)",
            self._idle_ms,
            self.EVENT_PUMP_MS,
        )

    def _init_event_subscription(self) -> bool:
        try:
            self._x11 = ctypes.cdll.LoadLibrary(ctypes.util.find_library("X11"))
            self._xfixes = ctypes.cdll.LoadLibrary(ctypes.util.find_library("Xfixes"))

            self._x11.XOpenDisplay.restype = ctypes.c_void_p
            self._x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
            self._display = self._x11.XOpenDisplay(None)
            if not self._display:
                logger.error("XOpenDisplay failed for cursor event tracker")
                return False

            event_base = ctypes.c_int()
            error_base = ctypes.c_int()
            self._xfixes.XFixesQueryExtension.restype = ctypes.c_int
            self._xfixes.XFixesQueryExtension.argtypes = [
                ctypes.c_void_p,
                ctypes.POINTER(ctypes.c_int),
                ctypes.POINTER(ctypes.c_int),
            ]
            if not self._xfixes.XFixesQueryExtension(
                self._display, ctypes.byref(event_base), ctypes.byref(error_base)
            ):
                logger.warning("XFixes extension not available")
                return False
            self._xfixes_event_base = event_base.value

            self._xfixes.XFixesSelectCursorInput.restype = None
            self._xfixes.XFixesSelectCursorInput.argtypes = [
                ctypes.c_void_p,  # Display*
                ctypes.c_ulong,  # Window
                ctypes.c_ulong,  # event mask
            ]

            self._x11.XPending.restype = ctypes.c_int
            self._x11.XPending.argtypes = [ctypes.c_void_p]

            self._x11.XNextEvent.restype = ctypes.c_int
            self._x11.XNextEvent.argtypes = [ctypes.c_void_p, ctypes.c_void_p]

            self._x11.XFlush.restype = ctypes.c_int
            self._x11.XFlush.argtypes = [ctypes.c_void_p]

            return True
        except Exception as e:
            logger.error("Failed to init cursor event subscription: %s", e)
            return False

    def _select_target(self, handle: int) -> None:
        if handle == self._selected_window:
            return

        if self._selected_window:
            self._xfixes.XFixesSelectCursorInput(
                self._display, self._selected_window, 0
            )

        if handle:
            self._xfixes.XFixesSelectCursorInput(
                self._display, handle, XFIXES_DISPLAY_CURSOR_NOTIFY_MASK
            )
            self._x11.XFlush(self._display)
            logger.debug("Subscribed to CursorNotify on window 0x%x", handle)

        self._selected_window = handle or None
        self._last_serial = None
        self._pending_serial = None
        self._consecutive_failures = 0
        self._idle_timer.stop()

    def _pump_events(self) -> None:
        if not self._enabled or self._display is None:
            return

        handle = self._forwarder.target_handle
        if handle != self._selected_window:
            self._select_target(handle)
            if not handle:
                return

        event_buffer = (ctypes.c_uint8 * 192)()
        while self._x11.XPending(self._display):
            self._x11.XNextEvent(self._display, event_buffer)
            if event_buffer[0] == self._xfixes_event_base + XFIXES_CURSOR_NOTIFY:
                ev = ctypes.cast(
                    event_buffer, ctypes.POINTER(_XFixesCursorNotifyEvent)
                ).contents
                if ev.subtype == XFIXES_DISPLAY_CURSOR_NOTIFY and ev.cursor_serial:
                    self._pending_serial = ev.cursor_serial
                    if self._idle_enabled and self._pending_serial != self._last_serial:
                        self._idle_timer.start()

    def _on_idle(self) -> None:
        if not self._idle_enabled or not self._enabled:
            return
        if QApplication.mouseButtons() != Qt.NoButton:
            self._idle_timer.start()
            return
        if self._pending_serial is None or self._pending_serial == self._last_serial:
            return

        self._grab_fetch()

    def _grab_fetch(self) -> None:
        handle = self._forwarder.target_handle
        if not handle:
            return

        serial, pixmap, xhot, yhot = self._fetcher.fetch_from_target(handle)
        if pixmap is None:
            self._consecutive_failures += 1
            if self._consecutive_failures >= self.MAX_CONSECUTIVE_FAILURES:
                logger.warning(
                    "Cursor tracker disabled after %d consecutive failures",
                    self._consecutive_failures,
                )
                self._enabled = False
                self._idle_timer.stop()
                if self._event_pump:
                    self._event_pump.stop()
            return

        self._consecutive_failures = 0
        self._last_serial = serial
        self._pending_serial = serial
        logger.debug(
            "Cursor fetch: serial=%s size=%dx%d auto_scale=%.2f dpr=%.2f",
            serial,
            pixmap.width(),
            pixmap.height(),
            self._overlay.cursor_auto_scale,
            self._overlay.display_scale_factor,
        )

        if serial == self._displayed_serial:
            return

        self._displayed_serial = serial
        self.last_cursor = self._build_cursor(pixmap, xhot, yhot)
        self._overlay.setCursor(self.last_cursor)

    def _resolve_cursor_scale(self) -> float:
        """Return the scale multiplier for the cursor pixmap."""
        scale = self._config.cursor_scale
        if self._config.cursor_scale is None:
            return self._overlay.cursor_auto_scale
        try:
            return max(0.1, float(scale))  # type: ignore
        except (TypeError, ValueError):
            logger.warning("Invalid cursor_scale %r, using 1.0", scale)
            return 1.0

    def _build_cursor(self, pixmap: QPixmap, xhot: int, yhot: int) -> QCursor:
        scale = self._resolve_cursor_scale()
        dpr = self._overlay.display_scale_factor

        if scale != 1.0:
            w = max(1, int(round(pixmap.width() * scale)))
            h = max(1, int(round(pixmap.height() * scale)))
            pixmap = pixmap.scaled(w, h, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            xhot = int(round(xhot * scale))
            yhot = int(round(yhot * scale))

        pixmap.setDevicePixelRatio(dpr)

        return QCursor(pixmap, xhot, yhot)

    def notify_activity(self) -> None:
        """Reset the idle gate on any mouse activity from the overlay."""
        if self._enabled and self._idle_timer.isActive():
            self._idle_timer.start()

    def request_refresh(self) -> None:
        """Force a fetch (used on target changes — a transitional moment)."""
        if self._enabled:
            QTimer.singleShot(0, self._grab_fetch)

    def reset(self) -> None:
        """Restore the default arrow (called on overlay hide)."""
        self._last_serial = None
        self._pending_serial = None
        self._idle_timer.stop()
        self._overlay.setCursor(Qt.ArrowCursor)

    def stop(self) -> None:
        """Stop event pumping and release X11 resources."""
        if self._event_pump:
            self._event_pump.stop()
            self._event_pump = None
        self._idle_timer.stop()
        if self._selected_window and self._display:
            self._xfixes.XFixesSelectCursorInput(
                self._display, self._selected_window, 0
            )
        if self._display and self._x11:
            self._x11.XCloseDisplay(self._display)
            self._display = None
        self._fetcher.close()
        logger.debug("CursorTracker stopped")
