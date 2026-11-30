from __future__ import annotations

import ctypes
import ctypes.util
import logging
import struct
from typing import Optional, Tuple

from PySide6.QtCore import QTimer
from PySide6.QtGui import QImage, QPixmap, QCursor, Qt

from .events import X11EventForwarder

logger = logging.getLogger(__name__)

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


class Display(ctypes.Structure):
    """Opaque type for Xlib's Display*."""

    pass


class CursorFetcher:
    """
    Fetches the current cursor image using libXfixes via ctypes.

    This class opens its own X display connection and provides a method to
    retrieve the cursor as a ``QCursor``. It is designed to be used from the
    main (Qt) thread. All resources are released in :meth:`close`.

    Attributes:
        available: True if the Xfixes library and display could be loaded.
    """

    def __init__(self, display_name: Optional[bytes] = None) -> None:
        """
        Open a connection to the X server and load libXfixes.

        Args:
            display_name: Optional display name (e.g., b":0"). If None, the
                          default display is used.
        """
        self._display: Optional[ctypes.POINTER(Display)] = None
        self.last_cursor: Optional[QCursor] = None
        self._xfixes: Optional[ctypes.CDLL] = None
        self._x11: Optional[ctypes.CDLL] = None
        self.available = False
        self._load_libraries(display_name)

    def _load_libraries(self, display_name: Optional[bytes]) -> None:
        """Load libXfixes and libX11, and open the display."""
        try:
            xfixes_name = ctypes.util.find_library("Xfixes")
            if not xfixes_name:
                logger.warning("libXfixes not found; custom cursor support disabled")
                return
            self._xfixes = ctypes.cdll.LoadLibrary(xfixes_name)

            x11_name = ctypes.util.find_library("X11")
            if not x11_name:
                logger.warning("libX11 not found; custom cursor support disabled")
                return
            self._x11 = ctypes.cdll.LoadLibrary(x11_name)

            # Configure XOpenDisplay
            self._x11.XOpenDisplay.restype = ctypes.POINTER(Display)
            self._x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
            self._display = self._x11.XOpenDisplay(display_name)
            if not self._display:
                logger.warning("XOpenDisplay failed; custom cursor support disabled")
                return

            # Configure XFixesGetCursorImage
            self._xfixes.XFixesGetCursorImage.restype = ctypes.POINTER(
                XFixesCursorImage
            )
            self._xfixes.XFixesGetCursorImage.argtypes = [ctypes.POINTER(Display)]

            # Configure XFree (used to release the cursor image)
            self._x11.XFree.restype = ctypes.c_int
            self._x11.XFree.argtypes = [ctypes.c_void_p]

            self.available = True
            logger.debug("CursorFetcher initialised successfully")

        except Exception as e:
            logger.error("Failed to initialise CursorFetcher: %s", e)
            self._xfixes = None
            self._x11 = None
            self._display = None
            self.available = False

    def fetch(self) -> Tuple[int, Optional[QCursor]]:
        """
        Retrieve the current cursor image and return a ``QCursor``.

        Returns:
            A tuple ``(serial, cursor)`` where *serial* is the cursor serial
            number (or a hash of the pixel data if the serial is 0), and
            *cursor* is a ``QCursor``. If fetching fails, returns ``(0, None)``.

        Notes:
            The caller must **not** free the returned ``QCursor``; Qt owns it.
            The underlying X11 image is freed internally before returning.
        """
        if not self.available or self._display is None or self._xfixes is None:
            return 0, None

        cursor_ptr = self._xfixes.XFixesGetCursorImage(self._display)
        if not cursor_ptr:
            return 0, None

        try:
            cursor = cursor_ptr.contents
            width = cursor.width
            height = cursor.height
            if width <= 0 or height <= 0:
                return 0, None

            num_pixels = width * height
            longs = (ctypes.c_ulong * num_pixels).from_address(
                ctypes.addressof(cursor.pixels.contents)
            )
            raw_data = struct.pack(f"<{num_pixels}I", *[v & 0xFFFFFFFF for v in longs])

            serial = cursor.cursor_serial
            if serial == 0:
                serial = hash(raw_data)

            image = QImage(
                raw_data, width, height, width * 4, QImage.Format_ARGB32_Premultiplied
            ).copy()

            pixmap = QPixmap.fromImage(image)
            qcursor = QCursor(pixmap, cursor.xhot, cursor.yhot)
            return serial, qcursor
        finally:
            if self._x11 is not None:
                self._x11.XFree(cursor_ptr)

    def close(self) -> None:
        """Close the X display connection and release resources."""
        if self._display is not None and self._x11 is not None:
            self._x11.XCloseDisplay(self._display)
            self._display = None
        self.available = False
        logger.debug("CursorFetcher closed")


class CursorTracker:
    """
    Polls the target window's cursor and applies it to the overlay.

    This tracker is intentionally lightweight: it fetches the cursor image
    only when the serial number changes (or when the fallback hash changes),
    so the overhead is negligible for static cursors. For animated cursors,
    the polling interval can be reduced.

    It coordinates with ``OverlayWindow._config.hide_cursor``:
    - If ``hide_cursor is None`` (default): the custom cursor is always shown.
    - If ``hide_cursor == 0``: the cursor is always hidden (custom cursor ignored).
    - If ``hide_cursor > 0``: the custom cursor is shown, and the existing
      auto-hide timer will replace it with a blank cursor after inactivity.
    """

    POLL_INTERVAL_MS = 50  # 20 Hz; sufficient for most cursors

    def __init__(
        self,
        overlay: "OverlayWindow",
        forwarder: X11EventForwarder,
        config,  # Config
    ) -> None:
        self._overlay = overlay
        self._forwarder = forwarder
        self._config = config
        self._fetcher = CursorFetcher()
        self._last_serial: Optional[int] = None
        self._enabled = self._fetcher.available and config.hide_cursor != 0
        self._timer = QTimer()
        self._timer.setInterval(self.POLL_INTERVAL_MS)
        self._timer.timeout.connect(self._poll)
        if self._enabled:
            self._timer.start()
            logger.debug(
                "CursorTracker started (interval=%d ms)", self.POLL_INTERVAL_MS
            )

    def _poll(self) -> None:
        """Fetch the cursor and update the overlay if it has changed."""
        if not self._enabled or not self._forwarder.enabled:
            return
        serial, cursor = self._fetcher.fetch()
        if cursor is None or serial == self._last_serial:
            return

        self.last_cursor = cursor
        self._last_serial = serial

        if self._config.hide_cursor is None:
            self._overlay.setCursor(cursor)
        elif self._config.hide_cursor > 0:
            self._overlay.setCursor(cursor)

    def reset(self) -> None:
        """Reset the overlay cursor to the default arrow."""
        self._last_serial = None
        self._overlay.setCursor(Qt.ArrowCursor)

    def stop(self) -> None:
        """Stop polling and release X11 resources."""
        self._timer.stop()
        self._fetcher.close()
        logger.debug("CursorTracker stopped")
