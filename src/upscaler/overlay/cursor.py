from __future__ import annotations

import ctypes
import ctypes.util
import logging
import os
import struct
from typing import Optional, Tuple, TYPE_CHECKING

from PIL import Image as _PILImage
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QCursor, QImage, QPixmap

if TYPE_CHECKING:
    from .events import X11EventForwarder
    from .overlay import OverlayWindow
    from ..config import Config

logger = logging.getLogger(__name__)

GRAB_SUCCESS = 0
GRAB_MODE_ASYNC = 1
CURRENT_TIME = 0

MIN_CURSOR_SIZE = 8
MAX_CURSOR_SIZE = 256
DEFAULT_CURSOR_SIZE = 24
DEFAULT_XCURSOR_PHYSICAL = 48
THEME_LOAD_MULT = 2
FALLBACK_CURSOR_NAME = "left_ptr"
RETRY_INTERVAL_MS = 200
MAX_CURSOR_RETRIES = 50


def _bbox_via_pillow(img: QImage) -> Optional[Tuple[int, int, int, int]]:
    """Pillow bbox via Alpha8 (endianness-independent)."""
    try:
        alpha = img.convertToFormat(QImage.Format_Alpha8)
        w, h = alpha.width(), alpha.height()
        if w <= 0 or h <= 0:
            return None
        stride = alpha.bytesPerLine()
        data = bytes(alpha.constBits())
        if stride != w:
            data = b"".join(data[i * stride : i * stride + w] for i in range(h))
        pil_alpha = _PILImage.frombytes("L", (w, h), data)
        bbox = pil_alpha.getbbox()
        if bbox is None:
            return 0, 0, 0, 0
        left, upper, right, lower = bbox
        return left, upper, right - left, lower - upper
    except Exception as e:
        logger.debug("Pillow bbox failed: %s", e)
        return None


def _bbox_via_qimage(img: QImage) -> Tuple[int, int, int, int]:
    """Pure-QImage fallback."""
    if img.format() not in (
        QImage.Format_ARGB32,
        QImage.Format_ARGB32_Premultiplied,
        QImage.Format_RGB32,
    ):
        img = img.convertToFormat(QImage.Format_ARGB32_Premultiplied)
    w, h = img.width(), img.height()
    min_x, min_y = w, h
    max_x, max_y = -1, -1
    for y in range(h):
        for x in range(w):
            if (img.pixel(x, y) >> 24) & 0xFF:
                if x < min_x:
                    min_x = x
                if y < min_y:
                    min_y = y
                if x > max_x:
                    max_x = x
                if y > max_y:
                    max_y = y
    if max_x < min_x or max_y < min_y:
        return 0, 0, 0, 0
    return min_x, min_y, max_x - min_x + 1, max_y - min_y + 1


def _visible_bbox(pixmap: QPixmap) -> Tuple[int, int, int, int]:
    """Non-transparent region of the pixmap, as (x, y, w, h)."""
    if pixmap.isNull():
        return 0, 0, 0, 0
    img = pixmap.toImage()
    if img.isNull():
        return 0, 0, pixmap.width(), pixmap.height()
    bbox = _bbox_via_pillow(img)
    if bbox is not None:
        return bbox
    return _bbox_via_qimage(img)


def _is_empty_cursor(pixmap: QPixmap) -> bool:
    """True if the pixmap has no visible pixels (fully transparent)."""
    if pixmap.isNull():
        return True
    return _visible_bbox(pixmap)[2] <= 0


def _build_cursor(
    pixmap: QPixmap,
    xhot: int,
    yhot: int,
    target_logical: int,
    dpr: float,
) -> QCursor:
    """Crop padding, scale so the visible glyph's max dimension is exact."""
    if pixmap.isNull() or pixmap.width() <= 0 or pixmap.height() <= 0:
        return QCursor(Qt.ArrowCursor)

    bx, by, bw, bh = _visible_bbox(pixmap)
    if bw <= 0 or bh <= 0:
        return QCursor(Qt.ArrowCursor)

    if (bx, by, bw, bh) != (0, 0, pixmap.width(), pixmap.height()):
        pixmap = pixmap.copy(bx, by, bw, bh)
        xhot -= bx
        yhot -= by

    # Scale so max(w, h) of the visible glyph
    target_phys = max(1, round(target_logical * dpr))
    current_max = max(pixmap.width(), pixmap.height())
    scale = target_phys / current_max

    new_w = max(1, round(pixmap.width() * scale))
    new_h = max(1, round(pixmap.height() * scale))
    if (new_w, new_h) != (pixmap.width(), pixmap.height()):
        pixmap = pixmap.scaled(
            new_w, new_h, Qt.IgnoreAspectRatio, Qt.SmoothTransformation
        )
        xhot = round(xhot * scale)
        yhot = round(yhot * scale)

    # Clamp hotspot into the final pixmap
    xhot = max(0, min(xhot, pixmap.width() - 1))
    yhot = max(0, min(yhot, pixmap.height() - 1))

    pixmap.setDevicePixelRatio(dpr)
    return QCursor(pixmap, xhot, yhot)


class XFixesCursorImage(ctypes.Structure):
    _fields_ = [
        ("x", ctypes.c_short),
        ("y", ctypes.c_short),
        ("width", ctypes.c_ushort),
        ("height", ctypes.c_ushort),
        ("xhot", ctypes.c_ushort),
        ("yhot", ctypes.c_ushort),
        ("cursor_serial", ctypes.c_ulong),
        ("pixels", ctypes.POINTER(ctypes.c_ulong)),
        ("atom", ctypes.c_ulong),
        ("name", ctypes.c_char_p),
    ]


class XcursorImage(ctypes.Structure):
    """Mirror of Xcursor's XcursorImage struct (premultiplied ARGB pixels)."""

    _fields_ = [
        ("version", ctypes.c_uint),
        ("size", ctypes.c_uint),
        ("width", ctypes.c_uint),
        ("height", ctypes.c_uint),
        ("xhot", ctypes.c_uint),
        ("yhot", ctypes.c_uint),
        ("delay", ctypes.c_uint),
        ("pixels", ctypes.POINTER(ctypes.c_uint32)),
    ]


class Display(ctypes.Structure):
    """Opaque Xlib Display*."""


class CursorFetcher:
    """XFixes grab-and-decode, plus a libXcursor path for the fallback."""

    def __init__(self, display_name: Optional[bytes] = None) -> None:
        self.display: Optional[Display] = None
        self._xfixes: Optional[ctypes.CDLL] = None
        self.x11: Optional[ctypes.CDLL] = None
        self._xcursor: Optional[ctypes.CDLL] = None
        self.available = False
        self.xcursor_available = False
        self._load_libraries(display_name)

    def _load_libraries(self, display_name: Optional[bytes]) -> None:
        try:
            xfixes_name = ctypes.util.find_library("Xfixes")
            x11_name = ctypes.util.find_library("X11")
            if not xfixes_name or not x11_name:
                logger.warning("libXfixes/libX11 missing: cursor support disabled")
                return

            self._xfixes = ctypes.cdll.LoadLibrary(xfixes_name)
            self.x11 = ctypes.cdll.LoadLibrary(x11_name)

            self.x11.XOpenDisplay.restype = ctypes.POINTER(Display)
            self.x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
            self.display = self.x11.XOpenDisplay(display_name)
            if not self.display:
                logger.warning("XOpenDisplay failed: cursor support disabled")
                return

            self._xfixes.XFixesGetCursorImage.restype = ctypes.POINTER(
                XFixesCursorImage
            )
            self._xfixes.XFixesGetCursorImage.argtypes = [ctypes.POINTER(Display)]

            self.x11.XFree.restype = ctypes.c_int
            self.x11.XFree.argtypes = [ctypes.c_void_p]

            self.x11.XCloseDisplay.restype = ctypes.c_int
            self.x11.XCloseDisplay.argtypes = [ctypes.POINTER(Display)]

            self.x11.XGrabPointer.restype = ctypes.c_int
            self.x11.XGrabPointer.argtypes = [
                ctypes.POINTER(Display),
                ctypes.c_ulong,
                ctypes.c_int,
                ctypes.c_uint,
                ctypes.c_int,
                ctypes.c_int,
                ctypes.c_ulong,
                ctypes.c_ulong,
                ctypes.c_ulong,
            ]
            self.x11.XUngrabPointer.restype = ctypes.c_int
            self.x11.XUngrabPointer.argtypes = [
                ctypes.POINTER(Display),
                ctypes.c_ulong,
            ]

            self.x11.XSync.restype = ctypes.c_int
            self.x11.XSync.argtypes = [ctypes.POINTER(Display), ctypes.c_int]

            self.x11.XGetDefault.restype = ctypes.c_char_p
            self.x11.XGetDefault.argtypes = [
                ctypes.POINTER(Display),
                ctypes.c_char_p,
                ctypes.c_char_p,
            ]

            xcursor_name = ctypes.util.find_library("Xcursor")
            if xcursor_name:
                try:
                    self._xcursor = ctypes.cdll.LoadLibrary(xcursor_name)
                    self._xcursor.XcursorLibraryLoadImage.restype = ctypes.POINTER(
                        XcursorImage
                    )
                    self._xcursor.XcursorLibraryLoadImage.argtypes = [
                        ctypes.c_char_p,
                        ctypes.c_char_p,
                        ctypes.c_int,
                    ]
                    self._xcursor.XcursorImageDestroy.restype = None
                    self._xcursor.XcursorImageDestroy.argtypes = [ctypes.c_void_p]
                    self.xcursor_available = True
                except Exception as e:
                    logger.warning("libXcursor load failed: %s", e)
                    self._xcursor = None

            self.available = True
            logger.debug("CursorFetcher ready (xcursor=%s)", self.xcursor_available)
        except Exception as e:
            logger.error("Failed to initialize CursorFetcher: %s", e)
            self._xfixes = None
            self.x11 = None
            self._xcursor = None
            self.display = None
            self.available = False
            self.xcursor_available = False

    def fetch_from_target(
        self, target_handle: int
    ) -> Tuple[int, Optional[QPixmap], int, int]:
        """Grab ``target_handle`` and decode its cursor."""
        if not self.available or self.display is None or not target_handle:
            return 0, None, 0, 0

        status = self.x11.XGrabPointer(
            self.display,
            target_handle,
            1,
            0,
            GRAB_MODE_ASYNC,
            GRAB_MODE_ASYNC,
            0,
            0,
            CURRENT_TIME,
        )
        if status != GRAB_SUCCESS:
            logger.debug("XGrabPointer failed (status=%d)", status)
            return 0, None, 0, 0

        try:
            return self._fetch_cursor_image()
        finally:
            self.x11.XUngrabPointer(self.display, CURRENT_TIME)
            self.x11.XSync(self.display, 0)

    def _fetch_cursor_image(self) -> Tuple[int, Optional[QPixmap], int, int]:
        ptr = self._xfixes.XFixesGetCursorImage(self.display)
        if not ptr:
            return 0, None, 0, 0
        try:
            c = ptr.contents
            w, h = c.width, c.height
            if w <= 0 or h <= 0:
                return 0, None, 0, 0

            n = w * h
            longs = (ctypes.c_ulong * n).from_address(
                ctypes.addressof(c.pixels.contents)
            )
            raw = struct.pack(f"<{n}I", *[v & 0xFFFFFFFF for v in longs])

            serial = c.cursor_serial or (hash(raw) or 1)
            image = QImage(raw, w, h, w * 4, QImage.Format_ARGB32_Premultiplied).copy()
            return serial, QPixmap.fromImage(image), c.xhot, c.yhot
        finally:
            self.x11.XFree(ptr)

    def load_theme_cursor(
        self, name: str, physical_size: int
    ) -> Optional[Tuple[QPixmap, int, int]]:
        """Load ``name`` from the current Xcursor theme at ``physical_size``."""
        if not self.xcursor_available or self._xcursor is None:
            return None
        if self.display is None:
            return None
        try:
            img_ptr = self._xcursor.XcursorLibraryLoadImage(
                name.encode("ascii", "ignore"), None, max(1, physical_size)
            )
            if not img_ptr:
                return None
            try:
                c = img_ptr.contents
                w, h = c.width, c.height
                if w <= 0 or h <= 0:
                    return None
                n = w * h
                raw = ctypes.string_at(c.pixels, n * 4)
                image = QImage(
                    raw, w, h, w * 4, QImage.Format_ARGB32_Premultiplied
                ).copy()
                return QPixmap.fromImage(image), c.xhot, c.yhot
            finally:
                self._xcursor.XcursorImageDestroy(img_ptr)
        except Exception as e:
            logger.debug("load_theme_cursor('%s') failed: %s", name, e)
            return None

    def close(self) -> None:
        if self.display is not None and self.x11 is not None:
            self.x11.XCloseDisplay(self.display)
            self.display = None
        self.available = False
        self.xcursor_available = False
        logger.debug("CursorFetcher closed")


class CursorTracker:
    """Install a cursor on the overlay, once, at the right visible size."""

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
        self.last_cursor: Optional[QCursor] = None
        self._retry_count = 0
        self._retry_timer = QTimer()
        self._retry_timer.setSingleShot(True)
        self._retry_timer.setInterval(RETRY_INTERVAL_MS)
        self._retry_timer.timeout.connect(self._grab_fetch)
        self._enabled = (
            self._fetcher.available and config.hide_cursor != 0 and config.custom_cursor
        )
        if not self._enabled:
            logger.debug(
                "CursorTracker disabled (available=%s, hide_cursor=%s, custom=%s)",
                self._fetcher.available,
                config.hide_cursor,
                config.custom_cursor,
            )
            return

        QTimer.singleShot(0, self._grab_fetch)

    def _grab_fetch(self) -> None:
        if self._retry_timer.isActive():
            self._retry_timer.stop()
        handle = self._forwarder.target_handle
        if not handle:
            return

        serial, pixmap, xhot, yhot = self._fetcher.fetch_from_target(handle)
        reason: Optional[str] = None
        if pixmap is None:
            reason = "grab failed"
        elif _is_empty_cursor(pixmap):
            reason = "empty cursor"

        if reason is not None:
            if self._retry_count < MAX_CURSOR_RETRIES:
                self._retry_count += 1
                logger.debug(
                    "Cursor: %s (attempt %d/%d), retrying in %d ms",
                    reason,
                    self._retry_count,
                    MAX_CURSOR_RETRIES,
                    RETRY_INTERVAL_MS,
                )
                self._retry_timer.start()
                return
            logger.debug(
                "Cursor: %s after %d retries, installing fallback",
                reason,
                MAX_CURSOR_RETRIES,
            )
            self._install_fallback()
            return

        self._retry_count = 0
        dpr = max(1.0, self._overlay.display_scale_factor)
        logical = self._resolve_cursor_size()
        self.last_cursor = _build_cursor(pixmap, xhot, yhot, logical, dpr)
        if not self._overlay.cursor_hidden:
            self._overlay.setCursor(self.last_cursor)

        bx, by, bw, bh = _visible_bbox(pixmap)
        logger.debug(
            "Cursor fetch: serial=%s pixmap=%dx%d visible=%dx%d " "logical=%d dpr=%.2f",
            serial,
            pixmap.width(),
            pixmap.height(),
            bw,
            bh,
            logical,
            dpr,
        )

    def _install_fallback(self) -> None:
        """Install the theme's left_ptr at cursor_size (fetch-failure path)."""
        dpr = max(1.0, self._overlay.display_scale_factor)
        logical = self._resolve_cursor_size()
        load_phys = max(1, round(logical * dpr * THEME_LOAD_MULT))
        loaded = self._fetcher.load_theme_cursor(FALLBACK_CURSOR_NAME, load_phys)
        if loaded is None:
            logger.debug("Fallback cursor unavailable (libXcursor missing)")
            return
        pixmap, xhot, yhot = loaded
        self.last_cursor = _build_cursor(pixmap, xhot, yhot, logical, dpr)
        if not self._overlay.cursor_hidden:
            self._overlay.setCursor(self.last_cursor)
        logger.debug(
            "Fallback cursor installed: pixmap=%dx%d logical=%d dpr=%.2f",
            pixmap.width(),
            pixmap.height(),
            logical,
            dpr,
        )

    def _resolve_cursor_size(self) -> int:
        """Logical cursor size (visible glyph, in screen points)."""
        if self._config.cursor_size is not None:
            v = int(self._config.cursor_size)
            clamped = max(MIN_CURSOR_SIZE, min(v, MAX_CURSOR_SIZE))
            logger.debug("Cursor size from config: %d", clamped)
            return clamped

        measured = self._measure_system_visible()
        if measured is not None:
            return measured

        logger.debug("Cursor size default: %d", DEFAULT_CURSOR_SIZE)
        return DEFAULT_CURSOR_SIZE

    def _measure_system_visible(self) -> Optional[int]:
        """Measure the OS theme cursor's visible glyph size in logical px."""
        dpr = max(1.0, self._overlay.display_scale_factor)
        physical_size = self._get_xcursor_physical_size()
        loaded = self._fetcher.load_theme_cursor(FALLBACK_CURSOR_NAME, physical_size)
        if loaded is None:
            return None
        pixmap, _, _ = loaded
        _, _, bw, bh = _visible_bbox(pixmap)
        if bw <= 0 or bh <= 0:
            return None
        logical = max(MIN_CURSOR_SIZE, round(max(bw, bh) / dpr))
        logger.debug(
            "Cursor size from theme: Xcursor.size=%d physical, "
            "pixmap=%dx%d, visible=%dx%d, logical=%d",
            physical_size,
            pixmap.width(),
            pixmap.height(),
            bw,
            bh,
            logical,
        )
        return logical

    def _get_xcursor_physical_size(self) -> int:
        """Requested physical cursor size."""
        dpr = max(1.0, self._overlay.display_scale_factor)

        env = os.environ.get("XCURSOR_SIZE")
        if env:
            try:
                v = int(env)
                if MIN_CURSOR_SIZE <= v <= MAX_CURSOR_SIZE:
                    return max(1, round(v * dpr))
            except ValueError:
                pass

        x11 = self._fetcher.x11
        dpy = self._fetcher.display
        if x11 is not None and dpy is not None:
            try:
                v = x11.XGetDefault(dpy, b"Xcursor", b"size")
                if v:
                    size = int(v)
                    if MIN_CURSOR_SIZE <= size <= MAX_CURSOR_SIZE:
                        return size
            except Exception:
                pass

        return DEFAULT_XCURSOR_PHYSICAL

    def notify_activity(self) -> None:
        """No-op; kept for API compatibility with the overlay."""

    def request_refresh(self) -> None:
        """Re-fetch on target change (a safe, transitional moment)."""
        if self._enabled:
            self._retry_count = 0
            QTimer.singleShot(0, self._grab_fetch)

    def reset(self) -> None:
        """Restore the default arrow (called on overlay hide)."""
        self._overlay.setCursor(Qt.ArrowCursor)

    def stop(self) -> None:
        if self._retry_timer.isActive():
            self._retry_timer.stop()
        self._fetcher.close()
        logger.debug("CursorTracker stopped")
