from __future__ import annotations

import ctypes
import ctypes.util
import logging
import struct
import time
from typing import Optional, Tuple

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QImage, QPixmap, QCursor
from PySide6.QtWidgets import QApplication

from .events import X11EventForwarder

logger = logging.getLogger(__name__)

PIXEL_DATA_PTR = ctypes.POINTER(ctypes.c_ulong)
Atom = ctypes.c_ulong

GRAB_SUCCESS = 0
GRAB_ALREADY_GRABBED = 1
GRAB_INVALID_TIME = 2
GRAB_NOT_VIEWABLE = 3
GRAB_FROZEN = 4

GRAB_MODE_SYNC = 0
GRAB_MODE_ASYNC = 1

CURRENT_TIME = 0

XFIXES_CURSOR_NOTIFY = 1  # XFixesCursorNotify
XFIXES_DISPLAY_CURSOR_NOTIFY = 0  # subtype
XFIXES_DISPLAY_CURSOR_NOTIFY_MASK = 1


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
    """
    Fetches the cursor of a specific target window via XFixes + XGrabPointer.

    Parameters
    ----------
    display_name : bytes, optional
        X display name (e.g. ``b":0"``). ``None`` uses the default.
    """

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
                logger.warning("libXfixes/libX11 missing; cursor support disabled")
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

    def fetch_from_target(self, target_handle: int) -> Tuple[int, Optional[QCursor]]:
        """
        Retrieve the cursor of ``target_handle`` by briefly grabbing the pointer.

        Returns (0, None) if the grab fails (e.g., XInput2 holds a passive grab).
        The caller should retry later—not immediately.
        """
        if not self.available or self._display is None or not target_handle:
            return 0, None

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
            return 0, None

        try:
            return self._fetch_cursor_image()
        finally:
            self._x11.XUngrabPointer(self._display, CURRENT_TIME)
            self._x11.XSync(self._display, 0)

    def _fetch_cursor_image(self) -> Tuple[int, Optional[QCursor]]:
        """Fetch the currently displayed cursor via XFixes (grab must be active)."""
        cursor_ptr = self._xfixes.XFixesGetCursorImage(self._display)
        if not cursor_ptr:
            return 0, None

        try:
            c = cursor_ptr.contents
            w, h = c.width, c.height
            if w <= 0 or h <= 0:
                return 0, None

            n = w * h
            longs = (ctypes.c_ulong * n).from_address(
                ctypes.addressof(c.pixels.contents)
            )
            raw_data = struct.pack(f"<{n}I", *[v & 0xFFFFFFFF for v in longs])

            serial = c.cursor_serial
            if serial == 0:
                serial = hash(raw_data) or 1

            image = QImage(
                raw_data, w, h, w * 4, QImage.Format_ARGB32_Premultiplied
            ).copy()
            pixmap = QPixmap.fromImage(image)
            return serial, QCursor(pixmap, c.xhot, c.yhot)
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
    Applies the target window's cursor to the overlay using XFixes events.

    Instead of polling, the tracker subscribes to ``XFixesSelectCursorInput``
    on the target window. When a ``CursorNotify`` event arrives, it performs a
    **single** grab-fetch (via :class:`CursorFetcher`) to decode the new cursor
    image. This reduces pointer grabs to exactly the moments when the cursor
    changes, making the session non-disruptive even under active input.

    The tracker polls for pending X events with ``XPending`` on a short timer
    (default 10 ms). This is cheap—it does not perform a round-trip unless an
    event is actually waiting—and keeps all X11 interaction on the Qt thread.

    Coordination with ``hide_cursor``:
      - ``None`` → custom cursor always shown.
      - ``0``    → tracker disabled (BlankCursor set by the overlay).
      - ``> 0``  → custom cursor shown; overlay's auto-hide blank/restore
                   continues to work via ``last_cursor``.
    """

    EVENT_POLL_MS = 10
    IDLE_FETCH_DELAY_MS = 150  # wait this long after last input
    MIN_FETCH_INTERVAL_MS = 100  # never fetch more often than this
    MAX_CONSECUTIVE_FAILURES = 50  # stop after this many consecutive failures

    def __init__(
        self,
        overlay: "OverlayWindow",
        forwarder: X11EventForwarder,
        config,
    ) -> None:
        self._overlay = overlay
        self._forwarder = forwarder
        self._config = config
        self._fetcher = CursorFetcher()

        self.last_cursor: Optional[QCursor] = None
        self._last_serial: Optional[int] = None
        self._pending_serial: Optional[int] = None  # serial from last event
        self._consecutive_failures = 0
        self._last_fetch_mono = 0.0
        self._enabled = self._fetcher.available and config.hide_cursor != 0

        # X11 event subscription state
        self._display = None
        self._x11 = None
        self._xfixes = None
        self._xfixes_event_base = 0
        self._selected_window: Optional[int] = None
        self._event_pump: Optional[QTimer] = None

        # Idle debounce timer
        self._idle_timer = QTimer()
        self._idle_timer.setSingleShot(True)
        self._idle_timer.setInterval(self.IDLE_FETCH_DELAY_MS)
        self._idle_timer.timeout.connect(self._on_idle)

        if self._enabled:
            if self._init_event_subscription():
                self._event_pump = QTimer()
                self._event_pump.setInterval(self.EVENT_POLL_MS)
                self._event_pump.timeout.connect(self._pump_events)
                self._event_pump.start()
                logger.debug(
                    "CursorTracker started (event-driven, idle=%d ms)",
                    self.IDLE_FETCH_DELAY_MS,
                )
            else:
                logger.warning("XFixes cursor events unavailable; disabling tracker")
                self._enabled = False

    # ------------------------------------------------------------------
    # X11 event subscription
    # ------------------------------------------------------------------
    def _init_event_subscription(self) -> bool:
        """Open a display and verify XFixes is present."""
        try:
            self._x11 = ctypes.cdll.LoadLibrary(ctypes.util.find_library("X11"))
            self._xfixes = ctypes.cdll.LoadLibrary(ctypes.util.find_library("Xfixes"))

            self._x11.XOpenDisplay.restype = ctypes.c_void_p
            self._x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
            self._display = self._x11.XOpenDisplay(None)
            if not self._display:
                logger.error("XOpenDisplay failed for cursor event tracker")
                return False

            # Query the XFixes extension to obtain the event base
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

            # Select cursor input on the target window
            self._xfixes.XFixesSelectCursorInput.restype = None
            self._xfixes.XFixesSelectCursorInput.argtypes = [
                ctypes.c_void_p,  # Display*
                ctypes.c_ulong,  # Window
                ctypes.c_ulong,  # event mask
            ]

            # XPending / XNextEvent for non-blocking event retrieval
            self._x11.XPending.restype = ctypes.c_int
            self._x11.XPending.argtypes = [ctypes.c_void_p]

            self._x11.XNextEvent.restype = ctypes.c_int
            self._x11.XNextEvent.argtypes = [
                ctypes.c_void_p,
                ctypes.c_void_p,  # XEvent*
            ]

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
        self._consecutive_failures = 0
        self._pending_serial = None
        self._idle_timer.stop()

    # ------------------------------------------------------------------
    # Event pump
    # ------------------------------------------------------------------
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
                self._handle_cursor_notify(event_buffer)

    def _on_idle(self) -> None:
        """User has been idle; attempt to fetch the pending cursor."""
        if not self._enabled:
            return

        # Never grab while a mouse button is held (drag in progress).
        if QApplication.mouseButtons() != Qt.NoButton:
            self._idle_timer.start()
            return

        # NEW: don't grab while the pointer is over interactive content.
        # The grab's synthetic EnterNotify would re-trigger hover state.
        if self._overlay.pointer_inside_content:
            # Retry periodically; the user may leave the content area and
            # then we can safely update. The check is cheap.
            QTimer.singleShot(250, self._on_idle)
            return

        # Respect minimum interval between fetches.
        now = time.monotonic()
        if now - self._last_fetch_mono < self.MIN_FETCH_INTERVAL_MS / 1000.0:
            remaining = int(
                (self.MIN_FETCH_INTERVAL_MS / 1000.0 - (now - self._last_fetch_mono))
                * 1000
            )
            QTimer.singleShot(max(1, remaining), self._on_idle)
            return

        handle = self._forwarder.target_handle
        if not handle:
            return

        serial, cursor = self._fetcher.fetch_from_target(handle)
        self._last_fetch_mono = time.monotonic()

        if cursor is None:
            self._consecutive_failures += 1
            if self._consecutive_failures >= self.MAX_CONSECUTIVE_FAILURES:
                logger.warning(
                    "Cursor tracker disabled after %d consecutive failures",
                    self._consecutive_failures,
                )
                self._enabled = False
                if self._event_pump:
                    self._event_pump.stop()
            else:
                QTimer.singleShot(500, self._on_idle)
            return

        self._consecutive_failures = 0
        if serial != self._last_serial:
            self._last_serial = serial
            self.last_cursor = cursor
            self._overlay.setCursor(cursor)

        self._pending_serial = None

    def _handle_cursor_notify(self, event_buffer) -> None:
        """Store the new serial and schedule a debounced fetch."""
        if not self._enabled:
            return

        ev = ctypes.cast(
            event_buffer, ctypes.POINTER(_XFixesCursorNotifyEvent)
        ).contents

        if ev.subtype != XFIXES_DISPLAY_CURSOR_NOTIFY:
            return

        # Remember the serial; we'll fetch when the user is idle.
        if ev.cursor_serial:
            self._pending_serial = ev.cursor_serial

        # (Re)start the idle timer. If the user is clicking, this keeps
        # resetting, and no grab is attempted until they stop.
        self._idle_timer.start()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def notify_activity(self) -> None:
        """Restart the idle timer on any mouse activity."""
        if self._enabled and self._idle_timer.isActive():
            self._idle_timer.start()  # reset countdown

    def request_refresh(self) -> None:
        """Force a one-shot fetch (e.g., after a target change)."""
        if self._enabled and self._forwarder.target_handle:
            QTimer.singleShot(0, self._force_fetch)

    def _force_fetch(self) -> None:
        handle = self._forwarder.target_handle
        if not handle:
            return
        serial, cursor = self._fetcher.fetch_from_target(handle)
        if cursor is not None:
            self._last_serial = serial
            self.last_cursor = cursor
            self._overlay.setCursor(cursor)

    def reset(self) -> None:
        """Restore the default arrow (called on overlay hide)."""
        self._last_serial = None
        self._overlay.setCursor(Qt.ArrowCursor)

    def stop(self) -> None:
        """Stop event pumping and release X11 resources."""
        if self._event_pump:
            self._event_pump.stop()
        if self._selected_window and self._display:
            self._xfixes.XFixesSelectCursorInput(
                self._display, self._selected_window, 0
            )
        if self._display and self._x11:
            self._x11.XCloseDisplay(self._display)
        self._fetcher.close()
        logger.debug("CursorTracker stopped")
