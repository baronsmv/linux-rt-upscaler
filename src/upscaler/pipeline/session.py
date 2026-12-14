import logging
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Optional

from PySide6.QtCore import QTimer
from PySide6.QtGui import QWindow
from PySide6.QtWidgets import QApplication

from .daemon import DaemonMonitor
from .pipeline import Pipeline
from ..config import Config
from ..overlay import OverlayWindow
from ..window import FocusMonitor, HotkeyManager, WindowInfo

logger = logging.getLogger(__name__)


@dataclass
class PipelineSession:
    """Holds the live objects of a running upscaling session."""

    config: Config
    window_info: WindowInfo
    overlay: Optional[OverlayWindow] = None
    pipeline: Optional[Pipeline] = None
    monitor: Optional[FocusMonitor] = None
    daemon_monitor: Optional[DaemonMonitor] = None
    hotkey_manager: Optional[HotkeyManager] = None
    _shutting_down: bool = field(default=False, init=False, repr=False)

    def shutdown(self):
        """Stop all resources before interpreter exit."""
        if self._shutting_down:
            return
        self._shutting_down = True
        try:
            if self.monitor:
                self.monitor.stop()
            if self.daemon_monitor:
                self.daemon_monitor.stop()
            if self.hotkey_manager:
                self.hotkey_manager.stop()
            if self.pipeline:
                self.pipeline.stop()
            if self.overlay:
                self.overlay.close()
                QApplication.processEvents()
                self.overlay.deleteLater()
                QApplication.processEvents()
            self.monitor = None
            self.daemon_monitor = None
            self.hotkey_manager = None
            self.pipeline = None
            self.overlay = None
        finally:
            self._shutting_down = False


def create_pipeline_session(
    config: Config,
    win_info: WindowInfo,
    base_config: Optional[Config] = None,
    profiles: Optional[Dict[str, Any]] = None,
    profile_name: Optional[str] = None,
    on_exit: Optional[Callable] = None,
) -> PipelineSession:
    """
    Create the overlay, pipeline, and all supporting systems.

    This function does **not** enter an event loop: it only creates the
    required objects and starts the pipeline’s background thread.

    The caller must ensure that a `QApplication` already exists.

    Parameters
    ----------
    config : Config
        Fully validated configuration object.
    win_info : WindowInfo
        The initially targeted window.
    base_config : Config, optional
        A copy of the base configuration before contextual overrides.
    profiles : Dict[str, Any], optional
        User profiles with match and options.
    profile_name : str or None, optional
        Name of the profile being used.
    on_exit : Callable, optional
        Custom function to be executed when the session exits.

    Returns
    -------
    PipelineSession
        A container holding all live objects. The session must be kept alive
        for the duration of the upscaling run.
    """
    app = QApplication.instance()
    if app is None:
        raise RuntimeError("QApplication not created yet")

    # ---- Overlay ---------------------------------------------------------
    try:
        overlay = OverlayWindow(config, win_info)
    except ValueError as e:
        logger.error(str(e))
        raise

    # Create the native window handle without becoming visible
    time.sleep(0.1)
    overlay.winId()
    app.processEvents()
    if overlay.windowHandle():
        overlay.windowHandle().setSurfaceType(QWindow.VulkanSurface)

    # For non-daemon modes, show the overlay immediately
    if not config.daemon:
        overlay.show()
        overlay.raise_()

    # ---- Pipeline --------------------------------------------------------
    pipeline = Pipeline(
        config,
        win_info if not config.daemon else None,
        overlay,
        base_config=base_config,
        profiles=profiles,
        profile_name=profile_name,
    )
    if config.bench_csv:
        pipeline.enable_benchmarking(config.bench_csv)
    pipeline.start()
    overlay.resized.connect(pipeline.request_overlay_resize)
    pipeline.overlay_content_updated.connect(overlay.update_content_dims)
    pipeline.overlay_crt_state_changed.connect(overlay.update_crt_params)
    pipeline.update_content_dimensions()

    # ---- Focus monitor ---------------------------------------------------
    if config.follow_focus:
        monitor = FocusMonitor(interval=config.focus_poll_interval)
        monitor.focus_changed.connect(lambda w: pipeline.request_switch(w))
        if not config.daemon:  # start only if not waiting for daemon first match
            monitor.start()
    else:
        monitor = None

    # ---- Daemon monitor --------------------------------------------------
    if config.daemon:
        daemon_monitor = DaemonMonitor(
            profiles or {}, interval=config.daemon_poll_interval
        )
        daemon_monitor.match_found.connect(
            lambda w: (daemon_monitor.stop(), pipeline.request_switch(w))
        )
        daemon_monitor.start()  # begin scanning

        # Restart daemon scanning whenever pipeline returns to waiting state
        pipeline.daemon_scan_start.connect(daemon_monitor.start)

        # If follow-focus is also enabled, coordinate monitors
        if config.follow_focus:
            pipeline.daemon_target_acquired.connect(monitor.start)
            pipeline.daemon_scan_start.connect(monitor.stop)
    else:
        daemon_monitor = None

    # ---- Hotkey manager --------------------------------------------------
    hotkey_manager = HotkeyManager(config.hotkeys)
    controller = pipeline.controller

    hotkey_manager.toggle_scaling.connect(controller.toggle_overlay)
    hotkey_manager.exit_app.connect(on_exit or controller.exit_app)
    hotkey_manager.screenshot.connect(controller.take_screenshot)
    hotkey_manager.cycle_model.connect(controller.switch_model)
    hotkey_manager.cycle_geometry.connect(controller.switch_geometry)
    hotkey_manager.restore_view.connect(controller.restore_view)
    hotkey_manager.zoom_in.connect(controller.zoom_in)
    hotkey_manager.zoom_out.connect(controller.zoom_out)
    hotkey_manager.offset_up.connect(controller.offset_up)
    hotkey_manager.offset_down.connect(controller.offset_down)
    hotkey_manager.offset_left.connect(controller.offset_left)
    hotkey_manager.offset_right.connect(controller.offset_right)

    hotkey_manager.start()

    session = PipelineSession(
        config=config,
        window_info=win_info,
        overlay=overlay,
        pipeline=pipeline,
        monitor=monitor if config.follow_focus else None,
        daemon_monitor=daemon_monitor if config.daemon else None,
        hotkey_manager=hotkey_manager,
    )

    # Auto-stop for benchmarking
    if config.bench_duration and config.bench_duration > 0:
        duration_ms = max(100, int(round(config.bench_duration * 1000)))

        def _stop_benchmark():
            logger.info(
                "Benchmark duration reached (%.2fs), shutting down session",
                config.bench_duration,
            )
            try:
                session.shutdown()
            finally:
                app.quit()

        QTimer.singleShot(duration_ms, _stop_benchmark)
        logger.debug("Benchmark auto-stop armed for %.2fs", config.bench_duration)

    return session
