from __future__ import annotations

import logging
import time
from typing import Any, List, Optional, Tuple

from PySide6.QtCore import (
    QCoreApplication,
    QEvent,
    Qt,
    QTimer,
    Signal,
    Slot,
    QSettings,
    QRect,
    QPoint,
    QSize,
)
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import QMainWindow, QApplication

from .coordinates import CoordinateMapper
from .cursor import CursorTracker
from .events import X11EventForwarder
from .opacity import OpacityController
from .utils import is_relative_output_geometry, is_valid_overlay_size
from ..config import OverlayMode, Config
from ..utils import OverlayGeometry, compute_overlay_geometry, get_base_geometry
from ..window import WindowInfo

logger = logging.getLogger(__name__)

#: Interval for sending synthetic motion events to maintain hover state.
HOVER_KEEPALIVE_INTERVAL_MS = 100


class OverlayWindow(QMainWindow):
    """
    An overlay window that presents upscaled content and forwards mouse events.

    The overlay adapts to the chosen mode (always-on-top, fullscreen, windowed,
    or transparent click-through). It uses a CoordinateMapper to translate
    overlay-relative mouse coordinates to target window coordinates, and an
    X11EventForwarder to send synthetic events.

    Attributes:
        content_width (int): Logical width of the upscaled content (before scaling).
        content_height (int): Logical height of the upscaled content.
        map_events (bool): Whether mouse events are currently being forwarded.
        scaling_rect (List[int]): The rectangle (x, y, w, h) in overlay coordinates
                                  where the content is drawn.
    """

    closed = Signal()
    request_show = Signal()
    request_hide = Signal()
    resized = Signal(int, int)

    update_config = Signal(Config)
    update_geometry = Signal(WindowInfo)
    update_opacity = Signal()
    update_scaling_rect = Signal(int, int, int, int)
    update_scale_mode = Signal(str)

    def __init__(self, config: Config, win_info: WindowInfo) -> None:
        """
        Create and show the overlay window.

        Args:
            config: Full configuration (monitor, offsets, crop, overlay mode, etc.).
            win_info: Initial information about the target window.
        """
        super().__init__()
        self._config = config
        self._last_emitted_size: Optional[Tuple[int, int]] = None
        self.pointer_inside_content: bool = False

        self.setWindowTitle(
            QCoreApplication.translate(
                "MainWindow", "Real-Time Upscaler", "Name of the application"
            )
        )

        start_time = time.perf_counter()
        logger.debug(
            f"Initializing OverlayWindow: mode={config.overlay_mode}, "
            f"target_handle={win_info.handle:#x}, scale_mode={config.output_geometry}"
        )

        # Connect signals
        self.request_show.connect(self.show)
        self.request_hide.connect(self.hide)
        self.update_config.connect(self._update_config)
        self.update_geometry.connect(self._update_geometry)
        self.update_opacity.connect(self._update_opacity)
        self.update_scaling_rect.connect(self._update_scaling_rect)
        self.update_scale_mode.connect(self._update_scale_mode)

        # Daemon mode handler
        if win_info.width <= 0 or win_info.height <= 0:
            # No real target yet
            _, _, logical_w, logical_h, scale = get_base_geometry(
                config.monitor or "primary", config.scale_factor
            )
            phys_w = int(round(logical_w * scale))
            phys_h = int(round(logical_h * scale))

            self._geometry = OverlayGeometry(
                overlay_width=logical_w,
                overlay_height=logical_h,
                physical_overlay_width=phys_w,
                physical_overlay_height=phys_h,
                content_width=logical_w,
                content_height=logical_h,
                crop_width=phys_w,
                crop_height=phys_h,
                scale_factor=scale,
            )
            self.scale_mode = "fit"
            self._win_info = WindowInfo(0, phys_w, phys_h, "")
        else:
            self._geometry = compute_overlay_geometry(config, win_info)
            self.scale_mode = self._geometry.scale_mode
            self._win_info = win_info

        # Transparency support (if background has alpha or we want click-through)
        if self._config.background_color[3] < 1.0:
            self.setAttribute(Qt.WA_TranslucentBackground, True)
            self.setStyleSheet("background: transparent;")

        # Initialize subcomponents
        self._mapper = CoordinateMapper()
        self._forwarder = X11EventForwarder()
        self._cursor_tracker: Optional[CursorTracker] = None

        # Send MotionNotify every 100 ms
        self._hover_keepalive_timer = QTimer(self)
        self._hover_keepalive_timer.setInterval(HOVER_KEEPALIVE_INTERVAL_MS)
        self._hover_keepalive_timer.timeout.connect(
            self._forwarder.send_keepalive_motion
        )

        # Determine whether we should forward events
        self._should_forward = (
            config.overlay_mode != OverlayMode.ALWAYS_ON_TOP_TRANSPARENT.value
        )
        self._forwarder.enabled = self._should_forward
        self._forwarder.set_target_handle(win_info.handle)

        # Start keepalive only if forwarding is enabled
        self._start_keepalive()

        # Inactivity cursor hiding
        self._cursor_hidden = False
        self._cursor_hide_timer = QTimer(self)
        self._cursor_hide_timer.setSingleShot(True)
        self._cursor_hide_timer.timeout.connect(self._hide_cursor)

        if self._config.hide_cursor is None:
            pass
        elif self._config.hide_cursor == 0:
            self.setCursor(Qt.BlankCursor)
            self._cursor_hidden = True

        # Configure coordinate mapper with initial values
        self._update_mapper()

        # Prevent the window from taking focus on show
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)

        # Set up the Qt window according to mode
        self._setup_window(self._geometry, config.overlay_mode)

        # Window settings (to persist window position)
        self._settings = QSettings("linux-rt-upscaler")
        if config.overlay_mode == OverlayMode.WINDOWED.value:
            saved_pos = self._settings.value("overlay/windowed_position")
            if saved_pos is not None and isinstance(saved_pos, QPoint):
                rect = QRect(saved_pos, self.size())
                valid = False
                for screen in QApplication.screens():
                    if screen.availableGeometry().intersects(rect):
                        valid = True
                        break
                if valid:
                    self.move(saved_pos)
                    logger.debug(
                        "Restored windowed overlay to saved position: (%d,%d)",
                        saved_pos.x(),
                        saved_pos.y(),
                    )

        # Enable mouse tracking if we forward events
        self.setMouseTracking(self._should_forward)

        # Opacity controller (dim overlay when mouse leaves target window)
        self._opacity_controller = OpacityController(self, win_info)

        # Restore saved size for relative specs only
        final_w = self._geometry.overlay_width
        final_h = self._geometry.overlay_height
        if config.overlay_mode == OverlayMode.WINDOWED.value:
            if is_relative_output_geometry(config.output_geometry):
                saved = self._settings.value("overlay/windowed_size")
                if isinstance(saved, QSize) and is_valid_overlay_size(saved):
                    final_w, final_h = saved.width(), saved.height()
                    logger.debug(
                        "Restoring saved windowed size: %dx%d", final_w, final_h
                    )
        self.resize(final_w, final_h)

        # Store XID for debugging
        self.xid: int = int(self.winId())
        logger.debug(f"Overlay XID: {self.xid:#x}")

        # Install event filter for mouse forwarding
        if self._should_forward and self._forwarder.conn is not None:
            if config.custom_cursor:
                self._cursor_tracker = CursorTracker(self, self._forwarder, config)
            self.installEventFilter(self)
        elif self._should_forward and self._forwarder.conn is None:
            logger.warning(
                "Event forwarding disabled due to XCB failure. Window is now click-through"
            )
            flags = self.windowFlags() | Qt.WindowTransparentForInput
            self.setWindowFlags(flags)
            self.show()

        if not config.daemon:
            if self._config.hide_cursor is not None and self._config.hide_cursor > 0:
                self._cursor_hide_timer.start(self._config.hide_cursor)
            elif self._config.hide_cursor == 0:
                self.setCursor(Qt.BlankCursor)
                self._cursor_hidden = True

        logger.debug(
            f"OverlayWindow initialized in {(time.perf_counter() - start_time) * 1000:.2f} ms"
        )

    # ----------------------------------------------------------------------
    # Properties
    # ----------------------------------------------------------------------

    @property
    def physical_width(self) -> int:
        return int(round(self.width() * self._geometry.scale_factor))

    @property
    def physical_height(self) -> int:
        return int(round(self.height() * self._geometry.scale_factor))

    @property
    def content_width(self) -> int:
        """Logical content width (before scaling)."""
        return self._mapper.content_width

    @property
    def content_height(self) -> int:
        """Logical content height (before scaling)."""
        return self._mapper.content_height

    @property
    def map_events(self) -> bool:
        """True if mouse events should be forwarded to the target window."""
        return self._should_forward

    @property
    def scaling_rect(self) -> List[int]:
        """Rectangle (x, y, width, height) in overlay coordinates where content is drawn."""
        return self._mapper.scaling_rect

    @scaling_rect.setter
    def scaling_rect(self, rect: List[int]) -> None:
        self._mapper.set_scaling_rect(rect)

    # ----------------------------------------------------------------------
    # Internal setup
    # ----------------------------------------------------------------------

    def _setup_window(self, geometry: OverlayGeometry, mode: str) -> None:
        """
        Apply the appropriate window flags and geometry for the chosen mode.

        Args:
            geometry: OverlayGeometry object containing all required dimensions.
            mode: One of the OverlayMode values.
        """
        width = geometry.overlay_width
        height = geometry.overlay_height
        x = geometry.overlay_x
        y = geometry.overlay_y

        flags = Qt.Window

        if mode == OverlayMode.FULLSCREEN.value:
            flags |= Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus
            self.setWindowFlags(flags)
            self.setGeometry(x, y, width, height)
            self.show()
            logger.debug(
                f"Overlay set to fullscreen on screen at ({x},{y}) size {width}x{height}"
            )
            return

        if mode == OverlayMode.WINDOWED.value:
            flags |= Qt.WindowDoesNotAcceptFocus
            self.setGeometry(x, y, width, height)
            self.setMinimumSize(320, 240)
            logger.debug(
                f"Overlay set to windowed mode at ({x},{y}) size {width}x{height}"
            )
        elif mode == OverlayMode.ALWAYS_ON_TOP.value:
            flags |= Qt.X11BypassWindowManagerHint
            self.setGeometry(x, y, width, height)
            logger.debug(
                f"Overlay set to always-on-top mode at ({x},{y}) size {width}x{height}"
            )
        elif mode == OverlayMode.ALWAYS_ON_TOP_TRANSPARENT.value:
            flags |= Qt.X11BypassWindowManagerHint | Qt.WindowTransparentForInput
            self.setGeometry(x, y, width, height)
            logger.debug(
                f"Overlay set to transparent always-on-top mode at ({x},{y}) size {width}x{height}"
            )
        else:
            raise ValueError(f"Unknown overlay mode: {mode}")

        self.setWindowFlags(flags)

    def _update_mapper(self) -> None:
        """Update the coordinate mapper with current crop, content, and target sizes."""
        self._mapper.set_target_size(self._win_info.width, self._win_info.height)
        self._mapper.set_crop(
            self._geometry.crop_left,
            self._geometry.crop_top,
            self._geometry.crop_width,
            self._geometry.crop_height,
        )
        self._mapper.set_content_dimensions(
            self._geometry.content_width, self._geometry.content_height
        )

    # ----------------------------------------------------------------------
    # Keepalive timer management
    # ----------------------------------------------------------------------

    def _start_keepalive(self) -> None:
        """Start the hover keepalive timer if forwarding is enabled."""
        if self._should_forward and not self._hover_keepalive_timer.isActive():
            self._hover_keepalive_timer.start()

    def _stop_keepalive(self) -> None:
        """Stop the hover keepalive timer."""
        self._hover_keepalive_timer.stop()

    # ----------------------------------------------------------------------
    # Qt event handlers
    # ----------------------------------------------------------------------

    def changeEvent(self, event: QEvent) -> None:
        """
        Detect window state changes (minimized) to enable/disable event forwarding.

        Args:
            event: The change event.
        """
        if event.type() == QEvent.WindowStateChange:
            minimized = bool(self.windowState() & Qt.WindowMinimized)
            if minimized:
                logger.debug("Window minimized - disabling event forwarding")
                self._forwarder.enabled = False
                self._stop_keepalive()
            else:
                if self._should_forward:
                    logger.debug("Window restored - enabling event forwarding")
                    self._forwarder.enabled = True
                    self._start_keepalive()
        super().changeEvent(event)

    def moveEvent(self, event) -> None:
        super().moveEvent(event)
        if self._config.overlay_mode == OverlayMode.WINDOWED.value:
            self._settings.setValue("overlay/windowed_position", self.pos())

    def hideEvent(self, event) -> None:
        """Stop cursor hiding and keepalive when overlay is hidden."""
        self._cursor_hide_timer.stop()
        self._cursor_hidden = False
        self._stop_keepalive()
        self.pointer_inside_content = False
        if self._cursor_tracker:
            self._cursor_tracker.reset()
        super().hideEvent(event)

    def showEvent(self, event) -> None:
        """Restart cursor hiding and keepalive when overlay becomes visible."""
        if self._should_forward:
            hc = self._config.hide_cursor
            if hc is None:
                # Only touch the cursor if it was hidden
                if self._cursor_hidden:
                    last = (
                        self._cursor_tracker.last_cursor
                        if self._cursor_tracker
                        else None
                    )
                    self.setCursor(last or Qt.ArrowCursor)
                    self._cursor_hidden = False
            elif hc == 0:
                # Always hidden
                if not self._cursor_hidden:
                    self.setCursor(Qt.BlankCursor)
                    self._cursor_hidden = True
            else:
                # Auto-hide
                self._cursor_hide_timer.stop()
                last = (
                    self._cursor_tracker.last_cursor if self._cursor_tracker else None
                )
                self.setCursor(last or Qt.ArrowCursor)
                self._cursor_hidden = False
                self._cursor_hide_timer.start(hc)

            self._start_keepalive()
        super().showEvent(event)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self._config.overlay_mode != OverlayMode.WINDOWED.value:
            return
        w, h = event.size().width(), event.size().height()
        if w <= 0 or h <= 0 or self._last_emitted_size == (w, h):
            return
        self._last_emitted_size = (w, h)
        logger.debug("Overlay resized: %dx%d (logical)", w, h)
        self.resized.emit(w, h)

    def closeEvent(self, event: QCloseEvent) -> None:
        """
        Quit the application when the overlay window is closed.

        Args:
            event: The close event.
        """
        self._cursor_hide_timer.stop()
        self._stop_keepalive()
        if self._cursor_tracker:
            self._cursor_tracker.stop()
            self._cursor_tracker = None
        if self._config.overlay_mode == OverlayMode.WINDOWED.value:
            self._settings.setValue("overlay/windowed_position", self.pos())
            self._settings.setValue("overlay/windowed_size", self.size())
        self.hide()
        self.closed.emit()
        event.ignore()

    @Slot(Config)
    def _update_config(self, config: Config) -> None:
        """Apply a new runtime configuration, restarting cursor hiding if needed."""
        self._config = config
        hc = config.hide_cursor
        if hc is not None and hc > 0:
            self._cursor_hide_timer.stop()
            self.setCursor(Qt.ArrowCursor)
            self._cursor_hidden = False
            self._cursor_hide_timer.start(hc)
        elif hc == 0:
            self._cursor_hide_timer.stop()
            self.setCursor(Qt.BlankCursor)
            self._cursor_hidden = True
        else:  # None
            self._cursor_hide_timer.stop()
            self.setCursor(Qt.ArrowCursor)
            self._cursor_hidden = False

        if not config.custom_cursor and self._cursor_tracker is not None:
            self._cursor_tracker.stop()
            self._cursor_tracker = None
            self.setCursor(Qt.ArrowCursor)
            self._cursor_hidden = False
        elif (
            config.custom_cursor
            and self._cursor_tracker is None
            and self._should_forward
            and self._forwarder.conn is not None
        ):
            self._cursor_tracker = CursorTracker(self, self._forwarder, config)

    @Slot(WindowInfo)
    def _update_geometry(self, win_info: WindowInfo) -> None:
        """Recompute overlay geometry after a window or monitor change."""
        self._win_info = win_info
        self._geometry = compute_overlay_geometry(self._config, win_info)
        self.scale_mode = self._geometry.scale_mode
        self._update_mapper()

        self._forwarder.set_target_handle(win_info.handle)
        if self._cursor_tracker:
            QTimer.singleShot(50, self._cursor_tracker.request_refresh)

        self._opacity_controller.update_target_info(
            win_info.handle,
            self._mapper.client_width,
            self._mapper.client_height,
        )

        # Apply Qt geometry
        self.setGeometry(
            self._geometry.overlay_x,
            self._geometry.overlay_y,
            self._geometry.overlay_width,
            self._geometry.overlay_height,
        )
        if self._config.overlay_mode == OverlayMode.WINDOWED.value:
            self.setMinimumSize(320, 240)
        elif self._config.overlay_mode == OverlayMode.FULLSCREEN.value:
            self.showFullScreen()

        self._last_emitted_size = None
        logger.debug(
            f"Overlay geometry updated: {self._geometry.overlay_width}x{self._geometry.overlay_height}"
        )

    @Slot()
    def _update_opacity(self) -> None:
        """Update the window opacity based on mouse position relative to target."""
        self._opacity_controller.update()

    @Slot(int, int, int, int)
    def _update_scaling_rect(self, x: int, y: int, w: int, h: int) -> None:
        """Set the scaling rect (x, y, w, h) dynamically."""
        self._mapper.set_scaling_rect([x, y, w, h])

    @Slot(str)
    def _update_scale_mode(self, mode: str) -> None:
        """Set the scaling mode (fit, stretch, cover) dynamically."""
        self.scale_mode = mode

    @Slot(int, int)
    def update_content_dims(self, w: int, h: int) -> None:
        """Set the logical content size for the window."""
        self._mapper.set_content_dimensions(w, h)

    # ----------------------------------------------------------------------
    # Mouse event forwarding
    # ----------------------------------------------------------------------

    def eventFilter(self, obj: Any, event: QEvent) -> bool:
        """
        Filter mouse events and forward them when forwarding is enabled.

        Args:
            obj: The object that generated the event.
            event: The event to filter.

        Returns:
            True if the event was handled (and should not be processed further),
            False otherwise.
        """
        if not self._should_forward or not self._forwarder.enabled:
            return super().eventFilter(obj, event)

        # Only handle mouse events we care about
        if event.type() in (
            QEvent.MouseMove,
            QEvent.MouseButtonPress,
            QEvent.MouseButtonRelease,
            QEvent.Wheel,
        ):
            self._on_mouse_activity()
            self._handle_mouse(event)

            # Swallow the event (prevents interaction with underlying window)
            return True

        return super().eventFilter(obj, event)

    def _handle_mouse(self, event: QEvent) -> None:
        """
        Convert a Qt mouse event to X11 events and forward them.

        This method uses the CoordinateMapper to transform overlay coordinates
        to target window coordinates, then calls the appropriate forwarder method.

        Args:
            event: The Qt mouse event (MouseMove, ButtonPress, ButtonRelease, or Wheel).
        """
        if self._forwarder.conn is None or self._forwarder.target_handle is None:
            logger.debug("_handle_mouse called but forwarding not available")
            return

        pos = event.position().toPoint()
        target_x, target_y, inside = self._mapper.map(pos.x(), pos.y())
        self.pointer_inside_content = inside

        if not inside:
            self._forwarder.forward_leave()
            logger.debug(
                f"Ignoring mouse event outside scaling rect: ({pos.x()},{pos.y()})"
            )
            return

        # Dispatch based on event type
        if event.type() == QEvent.MouseMove:
            self._forwarder.forward_motion(target_x, target_y)
        elif event.type() == QEvent.MouseButtonPress:
            self._forwarder.forward_button(event.button(), True, target_x, target_y)
        elif event.type() == QEvent.MouseButtonRelease:
            self._forwarder.forward_button(event.button(), False, target_x, target_y)
        elif event.type() == QEvent.Wheel:
            delta = event.angleDelta()
            # Process vertical and horizontal separately
            if delta.y() != 0:
                self._forwarder.forward_wheel(delta.y(), False, target_x, target_y)
            if delta.x() != 0:
                self._forwarder.forward_wheel(delta.x(), True, target_x, target_y)
        else:
            logger.warning(f"Unexpected event type in _handle_mouse: {event.type()}")

    def _on_mouse_activity(self) -> None:
        """Called whenever the user moves the mouse or presses a button."""
        if self._cursor_tracker:
            self._cursor_tracker.notify_activity()
        hc = self._config.hide_cursor
        if hc is not None and hc > 0:
            if self._cursor_hidden:
                last = (
                    self._cursor_tracker.last_cursor if self._cursor_tracker else None
                )
                self.setCursor(last or Qt.ArrowCursor)
                self._cursor_hidden = False
            self._cursor_hide_timer.start(hc)

    def _apply_current_cursor(self) -> None:
        """Set the overlay cursor according to current hide_cursor + tracker state."""
        hc = self._config.hide_cursor
        if hc == 0:
            self.setCursor(Qt.BlankCursor)
            self._cursor_hidden = True
            return
        last = self._cursor_tracker.last_cursor if self._cursor_tracker else None
        self.setCursor(last or Qt.ArrowCursor)
        self._cursor_hidden = False

    def _hide_cursor(self) -> None:
        """Hide the cursor."""
        self.setCursor(Qt.BlankCursor)
        self._cursor_hidden = True
