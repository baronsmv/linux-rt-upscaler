from __future__ import annotations

import copy
import csv
import logging
import threading
import time
from enum import Enum, auto
from queue import Empty, Queue
from typing import Any, Dict, List, Optional, Tuple

from PySide6.QtCore import QCoreApplication, QObject, Signal
from shiboken6 import isValid

from .controller import PipelineController
from .osd import OSDManager
from .presenter import Presenter
from .swapchain import SwapchainManager
from .upscale import UpscalerLike, create_upscaler_like
from .utils import collect_dirty_tile_coords, extract_expanded_tiles
from ..capture import FrameGrabber
from ..config import (
    Config,
    OverlayMode,
    apply_overrides,
    find_matching_profile,
    parse_config,
    validate_config,
)
from ..overlay import OverlayWindow
from ..utils import (
    ConfigError,
    compute_overlay_geometry,
    get_base_geometry,
    parse_output_geometry,
)
from ..vulkan import SwapchainError, select_device
from ..window import WindowInfo, WindowTracker

logger = logging.getLogger(__name__)


class PauseReason(Enum):
    """Reasons why the pipeline may be paused."""

    NONE = auto()  # Pipeline is running normally
    USER = auto()  # Manually paused via hotkey (overlay hidden)
    MINIMIZED = auto()  # Target window is minimized
    FOCUS_LOST = auto()  # Target window lost focus (when pause_on_focus_loss is set)
    DAEMON_WAITING = auto()  # Daemon waiting for new window match


class Pipeline(QObject):
    """
    Main real-time upscaling pipeline.

    Captures a target X11 window, upscales the cropped area using a chosen model,
    scales the result to the overlay via Lanczos, and presents it with a Vulkan
    swapchain. All heavy work runs on a dedicated background thread.

    Supports two upscaling modes:
        - **Full-frame**: always upscale the entire crop.
        - **Tile**: only upscale the tiles that overlap X11 damage rectangles
          (configurable fallback to full-frame when too much of the screen changes).

    Attributes:
        config (Config): Global configuration.
        overlay (OverlayWindow): The overlay Qt window.
        controller (PipelineController): Handles hotkeys and user requests.
        osd (OSDManager): On-screen display manager.
        presenter (Presenter): Final scaling and presentation.
        upscaler_mgr (UpscalerLike): SRCNN upscaling orchestration.
    """

    # Signals (emitted from pipeline thread, automatically queued to main thread)
    overlay_content_updated = Signal(int, int)
    overlay_crt_state_changed = Signal(bool, float, float, float)
    daemon_scan_start = Signal()
    daemon_target_acquired = Signal()
    finished = Signal()

    def __init__(
        self,
        config: Config,
        win_info: Optional[WindowInfo],
        overlay: OverlayWindow,
        base_config: Optional[Config] = None,
        profiles: Optional[Dict[str, Any]] = None,
        profile_name: Optional[str] = None,
    ) -> None:
        """Initialize the pipeline. Resources are allocated later, on the pipeline thread."""
        QObject.__init__(self)
        select_device(config.gpu)
        self.config = config
        self.win_info = win_info
        self.overlay = overlay
        self.base_config = base_config or copy.deepcopy(config)
        self.profiles = profiles or {}
        self.profile_name: Optional[str] = profile_name

        # Crop margins (fixed for the session)
        self._crop_left = config.crop_left
        self._crop_top = config.crop_top
        self._crop_right = config.crop_right
        self._crop_bottom = config.crop_bottom

        if win_info is not None:
            self.crop_width = win_info.width - config.crop_left - config.crop_right
            self.crop_height = win_info.height - config.crop_top - config.crop_bottom
        else:
            self.crop_width = 0
            self.crop_height = 0

        self._scale_factor = config.scale_factor
        if self._scale_factor is None:
            _, _, _, _, self._scale_factor = get_base_geometry(
                config.monitor or "primary", None
            )

        # Physical size for swapchain and presenter
        self._screen_width = int(round(overlay.width() * self._scale_factor))
        self._screen_height = int(round(overlay.height() * self._scale_factor))
        if self.crop_width > 0 and self.crop_height > 0:
            phys_content_w, phys_content_h, _, _, _ = parse_output_geometry(
                config.output_geometry,
                self.crop_width,
                self.crop_height,
                self._screen_width,
                self._screen_height,
            )
        else:
            phys_content_w = self._screen_width
            phys_content_h = self._screen_height

        # Controller for external commands (model / geometry / zoom / screenshot)
        self.controller = PipelineController(self)
        self.controller.set_initial_model_index(config.model)
        self.controller.set_initial_geometry_index(config.output_geometry)
        self.controller.set_initial_zoom_index()

        # Swapchain for presentation
        self._swapchain_manager = SwapchainManager(
            overlay.xid,
            self._screen_width,
            self._screen_height,
            present_mode=config.vulkan_present_mode,
            min_recreate_interval=config.swapchain_debounce,
        )

        # On-screen display (pre-render all possible messages)
        osd_texts = tuple(
            [
                QCoreApplication.translate("OSD messages", "Model: {0}").format(m)
                for m in self.controller.available_models
            ]
            + [
                QCoreApplication.translate("OSD messages", "Geometry: {0}").format(g)
                for g in self.controller.available_geometries
            ]
            + [
                QCoreApplication.translate("OSD messages", "Zoom: {0}").format(z)
                for z in self.controller.available_zoom_levels
            ]
            + [
                QCoreApplication.translate("OSD messages", "View restored"),
                QCoreApplication.translate("OSD messages", "Screenshot saved"),
                QCoreApplication.translate("OSD messages", "Screenshot failed"),
            ]
        )
        self.osd = OSDManager(osd_texts, self._screen_width, self._screen_height)

        # Presenter: Lanczos scaling + OSD blending + swapchain present
        self.presenter = Presenter(
            screen_width=self._screen_width,
            screen_height=self._screen_height,
            content_width=phys_content_w,
            content_height=phys_content_h,
            scale_mode=overlay.scale_mode,
            config=self.config,
            osd_manager=self.osd,
            swapchain_manager=self._swapchain_manager,
        )
        self._last_present_state_hash: Optional[int] = None
        self._presenter_params_stale = True
        self._last_crt_state: Optional[Tuple[bool, float, float, float]] = None

        # Upscaler manager: full-frame or tile processing
        self.upscaler_mgr: Optional[UpscalerLike] = None
        if win_info is not None and self.crop_width > 0 and self.crop_height > 0:
            self.upscaler_mgr = create_upscaler_like(
                config=self.config,
                crop_width=self.crop_width,
                crop_height=self.crop_height,
            )

        # Window tracker (size, minimized, focus)
        self._window_tracker: Optional[WindowTracker] = None
        if win_info is not None:
            self._window_tracker = WindowTracker(
                win_info.handle, win_info.width, win_info.height
            )

        # Mouse mapping rectangle: updated every frame
        overlay.scaling_rect = [0, 0, 0, 0]

        # Pause reason
        self._pause_reason = PauseReason.NONE
        if self.config.daemon and self._window_tracker is None:
            self._set_pause_reason(PauseReason.DAEMON_WAITING)

        # Threading control
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._wake_event = threading.Event()
        self._stopped_event = threading.Event()
        self._config_lock = threading.Lock()
        self._pending_overlay_resize: Optional[Tuple[int, int]] = None
        self._overlay_resize_lock = threading.Lock()

        # Cross-thread queues
        self._switch_queue: Queue[Optional[WindowInfo]] = (
            Queue()
        )  # window switch requests
        self.osd_queue: Queue[Tuple[str, float]] = Queue()  # OSD messages

        # Frame grabber (created on pipeline thread)
        self._grabber: Optional[FrameGrabber] = None

        # FPS counter
        self._next_frame_time: float = 0.0

        # Benchmark instrumentation
        self._bench: Optional[List[Tuple]] = None
        self._bench_first_t0_ns: Optional[int] = None
        self._bench_warmup_ns: int = 0
        self._frame_index: int = 0
        self._bench_csv_path: Optional[str] = None

        # Failure counter
        self._consecutive_capture_failures: int = 0

        # Pre-upload OSD textures (requires Vulkan device to be ready)
        self.osd.prepare_textures()

    # ----------------------------------------------------------------------
    # Public API
    # ----------------------------------------------------------------------
    def start(self) -> None:
        """Start the pipeline thread."""
        logger.debug("Starting pipeline thread")
        self._running = True
        self._thread = threading.Thread(target=self._run, name="PipelineThread")
        self._thread.start()

    def stop(self) -> None:
        """Stop the pipeline thread and release resources."""
        logger.debug("Stopping pipeline thread")

        # Signal the thread to stop
        self._running = False
        self._wake_event.set()

        # Wait for the thread to finish
        if self._thread is not None and self._thread.is_alive():
            self._thread.join(timeout=2.0)

        # Flush benchmark records before tearing down resources
        self._flush_bench_csv()

        # Release resources unconditionally
        if self._grabber:
            self._grabber.close()
            self._grabber = None
        if self._window_tracker is not None:
            self._window_tracker.close()
            self._window_tracker = None
        if self.upscaler_mgr is not None:
            self.upscaler_mgr.close()
            self.upscaler_mgr = None
        if self.presenter is not None:
            self.presenter.close()
            self.presenter = None
        if self.osd is not None:
            self.osd.close()
            self.osd = None
        if self._swapchain_manager is not None:
            self._swapchain_manager.close()
            self._swapchain_manager = None

    def update_base_config(self, new_base: Config) -> None:
        """Update the base configuration used for future window matches."""
        with self._config_lock:
            self.base_config = copy.deepcopy(new_base)

    def request_switch(self, new_win_info: WindowInfo) -> None:
        """Request a switch to a new target window (thread-safe)."""
        self._switch_queue.put(new_win_info)

    def request_overlay_resize(self, logical_width: int, logical_height: int) -> None:
        """Queue a request to resize the pipeline output."""
        if logical_width <= 0 or logical_height <= 0:
            return
        with self._overlay_resize_lock:
            self._pending_overlay_resize = (logical_width, logical_height)
        self._wake_event.set()

    def recreate_upscaler(self) -> None:
        """Rebuild the upscaler manager (model change, crop resize)."""
        if self.crop_width <= 0 or self.crop_height <= 0:
            logger.debug("Skipping upscaler recreation, invalid crop size")
            return

        logger.debug("Recreating upscaler manager")
        if self.upscaler_mgr is not None:
            self.upscaler_mgr.close()
        self.upscaler_mgr = create_upscaler_like(
            config=self.config,
            crop_width=self.crop_width,
            crop_height=self.crop_height,
        )

        # Update presenter's source texture to the new output
        self.presenter.set_upscaled_source(self.upscaler_mgr.get_output_texture())

        # Force full render
        self._presenter_params_stale = True

    # ----------------------------------------------------------------------
    # Pause state management
    # ----------------------------------------------------------------------
    @property
    def user_paused(self) -> bool:
        """True when manually paused via hotkey."""
        return self._pause_reason == PauseReason.USER

    @user_paused.setter
    def user_paused(self, value: bool) -> None:
        if value:
            self._set_pause_reason(PauseReason.USER)
        elif self._pause_reason == PauseReason.USER:
            self._set_pause_reason(PauseReason.NONE)

    def _set_pause_reason(self, reason: PauseReason) -> None:
        """Change pause reason; hide/show overlay when transitioning to/from NONE."""
        old = self._pause_reason
        self._pause_reason = reason
        if old == PauseReason.NONE and reason != PauseReason.NONE:
            self.overlay.request_hide.emit()
        elif old != PauseReason.NONE and reason == PauseReason.NONE:
            self.overlay.request_show.emit()
            time.sleep(0.1)
            self._presenter_params_stale = True
            self._next_frame_time = time.perf_counter()

    # ----------------------------------------------------------------------
    # Configuration change
    # ----------------------------------------------------------------------
    def _apply_configuration_for_window(self, win_info: WindowInfo) -> None:
        """
        Rebuild the configuration from the base snapshot, apply any
        matching profile for the new window, and reconfigure all
        pipeline components.
        """
        # Copy of the base config
        with self._config_lock:
            new_config = copy.deepcopy(self.base_config)

        # Try to match a profile
        profile_name, profile_data = find_matching_profile(self.profiles, win_info)
        if profile_data:
            apply_overrides(new_config, profile_data.get("options", {}))
            self.profile_name = profile_name
            logger.info("Auto-applied profile '%s'", profile_name)
        else:
            self.profile_name = None
            logger.debug(
                "No matching profile for '%s', using base config",
                win_info.title,
            )

        try:
            parse_config(new_config)
            validate_config(new_config)
        except ConfigError as e:
            logger.error(
                "Invalid configuration for window '%s': %s. Using previous config.",
                win_info.title,
                e,
            )
            return

        # Update and recreate
        self.config = new_config
        self._crop_left = new_config.crop_left
        self._crop_top = new_config.crop_top
        self._crop_right = new_config.crop_right
        self._crop_bottom = new_config.crop_bottom
        self.overlay.update_scale_mode.emit(new_config.output_geometry)
        self.overlay.update_config.emit(new_config)
        self.presenter.update_config(new_config)

    def _check_crt_state(self) -> None:
        """Emit overlay_crt_state_changed if the shader's CRT state changed."""
        state = (
            self.presenter.last_scaler_is_crt,
            self.config.crt_curvature,
            self.config.crt_corner_size,
            self.config.crt_corner_smooth,
        )
        if state != self._last_crt_state:
            self._last_crt_state = state
            self.overlay_crt_state_changed.emit(*state)

    # ----------------------------------------------------------------------
    # Core frame processing
    # ----------------------------------------------------------------------
    def _process_one_frame(self) -> None:
        """Capture one frame, upscale it, and present."""
        # --- Wait for the previous present to complete (GPU fence) ---------
        t0 = time.perf_counter_ns()
        if not self._swapchain_manager.wait_for_last_present(
            timeout_ns=self.config.frame_timeout
        ):
            logger.warning("Frame fence wait timed out, possible GPU hang?")
        t1 = time.perf_counter_ns()

        # --- 1. Capture ----------------------------------------------------
        try:
            frame, is_dirty, rects = self._grabber.grab()
            capture_dirty = is_dirty
            t2 = time.perf_counter_ns()
        except RuntimeError as e:
            logger.error(f"Frame grab failed: {e}")
            self._consecutive_capture_failures += 1
            self._record_bench(
                (
                    self._frame_index,
                    t0,
                    t1,
                    -1,
                    -1,
                    -1,
                    0,
                    0,
                    0,
                    -1,
                    -1,
                    "capture_failed",
                    0,
                    self._consecutive_capture_failures,
                    -1,
                )
            )
            if self._consecutive_capture_failures >= self.config.max_capture_failures:
                logger.critical("Too many consecutive capture failures, shutting down")
                self._running = False
            self._wake_event.wait(timeout=self.config.capture_failure_delay)
            self._wake_event.clear()
            return

        # If we get here, capture succeeded, so reset the counter
        self._consecutive_capture_failures = 0

        if not self._running:
            return

        # --- 2. OSD / opacity update ---------------------------------------
        osd_tex, needs_redraw = self.osd.update()
        if needs_redraw:
            is_dirty = True

        # Check overlay validity before using it
        if not isValid(self.overlay):
            self._running = False
            return
        self.overlay.update_opacity.emit()

        # --- 3. Idle / OSD-only / full render branch -----------------------
        current_hash = self._compute_present_state_hash()
        state_stable = (
            not self._presenter_params_stale
            and current_hash == self._last_present_state_hash
        )

        # Idle: nothing changed at all
        if not is_dirty and state_stable:
            if self._swapchain_manager.needs_recreation():
                logger.debug("Swapchain needs recreation, skipping idle present")
                return
            self.presenter.present_unchanged()
            rect = self.presenter.get_scaling_rect(self._scale_factor)
            self.overlay.update_scaling_rect.emit(*rect)
            self._record_bench(
                (
                    self._frame_index,
                    t0,
                    t1,
                    t2,
                    -1,
                    -1,
                    0,
                    1,
                    int(needs_redraw),
                    len(rects),
                    0,
                    "idle",
                    0,
                    0,
                    -1,
                )
            )
            self._check_crt_state()
            return

        # OSD changed, while source didn't
        if not capture_dirty and needs_redraw and state_stable:
            src_tex = self.upscaler_mgr.get_output_texture()
            self.presenter.set_upscaled_source(src_tex)
            t3 = time.perf_counter_ns()
            self.presenter.present()
            t4 = time.perf_counter_ns()

            rect = self.presenter.get_scaling_rect(self._scale_factor)
            self.overlay.update_scaling_rect.emit(*rect)

            self._record_bench(
                (
                    self._frame_index,
                    t0,
                    t1,
                    t2,
                    t3,
                    t4,
                    0,
                    0,
                    int(needs_redraw),
                    len(rects),
                    0,
                    "osd_only",
                    0,
                    0,
                    -1,
                )
            )
            self._check_crt_state()
            return

        # Full render (fall-through)
        self._presenter_params_stale = False
        self._last_present_state_hash = current_hash

        # --- 4. Upscale ----------------------------------------------------
        n_tiles = 0
        mode = "forced_full"
        if not self.upscaler_mgr.use_tile:
            # Full-frame mode
            self.upscaler_mgr.upload_full_frame(
                frame=frame,
                rects=rects,
                use_damage_tracking=self.config.use_damage_tracking,
                margin=self.config.tile_context_margin,
            )
            self.upscaler_mgr.process_full_frame()
            src_tex = self.upscaler_mgr.get_output_texture()
        else:
            # Tile mode
            if self.upscaler_mgr.should_use_tile_mode(rects):
                mode = "tile"
                if self.config.double_upscale:
                    # Double upscale (4x): only tile coordinates
                    tile_coords = collect_dirty_tile_coords(
                        rects,
                        self.crop_width,
                        self.crop_height,
                        self.config.tile_size,
                    )
                    n_tiles = len(tile_coords)
                    self.upscaler_mgr.process_tile_frame(tile_coords, rects, frame)
                else:
                    # Single upscale (2x): full CPU extraction required
                    dirty_tiles = extract_expanded_tiles(
                        frame=frame,
                        rects=rects,
                        crop_width=self.crop_width,
                        crop_height=self.crop_height,
                        tile_size=self.config.tile_size,
                        margin=self.config.tile_context_margin,
                        skip_interior=False,
                    )
                    n_tiles = len(dirty_tiles)
                    self.upscaler_mgr.process_tile_frame(dirty_tiles, rects, frame)
                src_tex = self.upscaler_mgr.get_output_texture()
            else:
                # Too many dirty tiles, fall back to full-frame
                mode = "fallback_full"
                logger.debug("Tile threshold exceeded, using full-frame for this frame")
                self.upscaler_mgr.upload_full_frame(
                    frame=frame,
                    rects=rects,
                    use_damage_tracking=self.config.use_damage_tracking,
                    margin=self.config.tile_context_margin,
                )
                self.upscaler_mgr.process_full_frame()
                src_tex = self.upscaler_mgr.get_output_texture()

        # --- 5. Present ----------------------------------------------------
        self.presenter.set_upscaled_source(src_tex)
        t3 = time.perf_counter_ns()
        self.presenter.present()
        t4 = time.perf_counter_ns()

        # --- 6. Update mouse mapping for event forwarding -------------------
        rect = self.presenter.get_scaling_rect(self._scale_factor)
        self.overlay.update_scaling_rect.emit(*rect)

        # --- 7. Handle swapchain recreation (overlay resize) ----------------
        swapchain_recreated = False
        if self._swapchain_manager.needs_recreation():
            if self._swapchain_manager.is_out_of_date():
                logger.debug("Swapchain out-of-date, recreating")
                self._recreate_swapchain()
                swapchain_recreated = True

        # --- 8. Record benchmark entry --------------------------------------
        self._record_bench(
            (
                self._frame_index,
                t0,
                t1,
                t2,
                t3,
                t4,
                int(is_dirty),
                0,
                int(needs_redraw),
                len(rects),
                n_tiles,
                mode,
                int(swapchain_recreated),
                0,
                -1,
            )
        )
        self._check_crt_state()

    # ----------------------------------------------------------------------
    # Window change / resize handling
    # ----------------------------------------------------------------------
    def _handle_window_change(self) -> None:
        """Recreate resources when the target window changes size or handle."""
        logger.debug("Handling window change")
        self.win_info.handle = self._window_tracker.handle
        self.win_info.width = self._window_tracker.width
        self.win_info.height = self._window_tracker.height

        # Compute geometry locally so we have the new physical size now
        new_geom = compute_overlay_geometry(self.config, self.win_info)
        self._screen_width = new_geom.physical_overlay_width
        self._screen_height = new_geom.physical_overlay_height
        self.overlay.update_geometry.emit(self.win_info)

        # Crop dimensions
        self.crop_width = self.win_info.width - self._crop_left - self._crop_right
        self.crop_height = self.win_info.height - self._crop_top - self._crop_bottom

        self.update_content_dimensions()
        self.recreate_upscaler()
        self._create_grabber()
        self._recreate_swapchain()
        self._presenter_params_stale = True

    def update_content_dimensions(self) -> None:
        """Recalculate content dimensions based on overlay size and output geometry."""
        if self.crop_width <= 0 or self.crop_height <= 0:
            return
        new_cw, new_ch, _, _, _ = parse_output_geometry(
            self.config.output_geometry,
            self.crop_width,
            self.crop_height,
            self._screen_width,
            self._screen_height,
        )
        self.presenter.content_width = new_cw
        self.presenter.content_height = new_ch
        self.overlay_content_updated.emit(
            int(round(new_cw / self._scale_factor)),
            int(round(new_ch / self._scale_factor)),
        )

    def _recreate_swapchain(self) -> None:
        """Recreate the swapchain and dependent resources (overlay resize)."""
        new_w = self._screen_width
        new_h = self._screen_height
        try:
            if (
                new_w != self.presenter.screen_width
                or new_h != self.presenter.screen_height
            ):
                self.presenter.resize(new_w, new_h)
            self._swapchain_manager.recreate(new_w, new_h)
            self.osd.set_screen_size(new_w, new_h)
            self.update_content_dimensions()
            self.osd.clear_compute_cache()
            self._presenter_params_stale = True
        except Exception as e:
            logger.error("Failed to recreate swapchain: %s, stopping pipeline", e)
            self._running = False

    def _create_grabber(self) -> None:
        """Create (or recreate) the FrameGrabber for the current target window."""
        if self._grabber:
            self._grabber.close()
        self._grabber = FrameGrabber(
            self.win_info,
            crop_left=self._crop_left,
            crop_top=self._crop_top,
            crop_right=self._crop_right,
            crop_bottom=self._crop_bottom,
            tile_size=self.config.tile_size,
        )

    # ----------------------------------------------------------------------
    # Window switching (focus follow)
    # ----------------------------------------------------------------------
    def _switch_target(self, new_win_info: WindowInfo) -> None:
        """Switch the pipeline to a new target window."""
        logger.info("Switching to window: '%s'", new_win_info.title)

        # Verify alive
        test_tracker = WindowTracker(
            new_win_info.handle, new_win_info.width, new_win_info.height
        )
        test_tracker.update(force=True)
        if not test_tracker.alive:
            logger.warning("New window not alive, ignoring switch")
            test_tracker.close()
            if self.config.daemon:
                self.daemon_scan_start.emit()  # restart daemon monitor
            return
        test_tracker.close()

        # Apply config/profile for this window
        self._apply_configuration_for_window(new_win_info)

        # Set up tracker and geometry
        self._window_tracker = WindowTracker(
            new_win_info.handle, new_win_info.width, new_win_info.height
        )
        self.win_info = new_win_info

        # Show the overlay first so the swapchain is created on a visible surface
        if self._pause_reason == PauseReason.DAEMON_WAITING:
            self._pause_reason = PauseReason.NONE
            self.overlay.request_show.emit()
            self.daemon_target_acquired.emit()

        # Handle the geometry change
        self._handle_window_change()

    def _apply_fps_cap(self) -> bool:
        """
        Pace the pipeline to respect `self.config.max_fps`.

        Sleeps the calling thread (the pipeline thread) when the
        next frame is scheduled too early. The sleep is interruptible
        by `self._wake_event`, which is set when the pipeline is
        stopping.

        Returns:
            True if the sleep was interrupted by a stop signal
                  (caller should exit or restart its loop).
            False if the cap was applied or no cap is active.
        """
        if not self.config.max_fps:
            return False

        interval = 1.0 / self.config.max_fps
        now = time.perf_counter()
        remaining = self._next_frame_time - now

        if remaining > 0:
            if self._wake_event.wait(remaining):
                self._wake_event.clear()
                return True

            # Catch-up after a possible wake-up
            now = time.perf_counter()
            remaining = self._next_frame_time - now
            if remaining > 0:
                time.sleep(remaining)

        # If already behind, reset to avoid debt
        self._next_frame_time += interval
        if self._next_frame_time < time.perf_counter():
            self._next_frame_time = time.perf_counter() + interval

        return False

    # ----------------------------------------------------------------------
    # Main loop (runs in dedicated thread)
    # ----------------------------------------------------------------------
    def _run(self) -> None:
        """Main pipeline loop."""
        logger.debug("Pipeline thread started")

        if self._window_tracker is not None:
            self._create_grabber()

        while self._running:
            try:
                # Process window switch requests
                self._process_switch_requests()
                self._process_overlay_resize()

                # When not following focus or daemon, exit if target dies
                if not self.config.follow_focus and not self.config.daemon:
                    if self._window_tracker:
                        self._window_tracker.check_alive()
                        if not self._window_tracker.alive:
                            logger.info("Target window closed, exiting")
                            break
                elif self.config.daemon and self._window_tracker:
                    # Daemon mode: check alive, if dead, go back to waiting
                    self._window_tracker.check_alive()
                    if not self._window_tracker.alive:
                        logger.info(
                            "Daemon: Target window closed, resuming scanning..."
                        )
                        self._set_pause_reason(PauseReason.DAEMON_WAITING)
                        self._window_tracker = None
                        self.win_info = None
                        self.daemon_scan_start.emit()
                        self._wake_event.wait(
                            timeout=self.config.pipeline_poll_interval
                        )
                        self._wake_event.clear()
                        continue

                # Update window state only if we have a tracker
                if self._window_tracker:
                    changed = self._window_tracker.update()
                    if self._update_pause_state():
                        self._wake_event.wait(
                            timeout=self.config.pipeline_poll_interval
                        )
                        self._wake_event.clear()
                        continue
                    if changed:
                        self._handle_window_change()
                else:
                    # No target window, just wait for a switch request
                    self._wake_event.wait(timeout=self.config.pipeline_poll_interval)
                    self._wake_event.clear()
                    continue

                if self._pause_reason != PauseReason.NONE:
                    self._wake_event.wait(timeout=self.config.pipeline_poll_interval)
                    self._wake_event.clear()
                    continue

                # Process a frame if upscaler exists
                try:
                    if self.upscaler_mgr:
                        if self._apply_fps_cap():
                            continue
                        self._process_one_frame()
                    else:
                        self._wake_event.wait(
                            timeout=self.config.pipeline_poll_interval
                        )
                        self._wake_event.clear()
                except SwapchainError as e:
                    logger.warning("Swapchain error, recreating: %s", e)
                    if not isValid(self.overlay):
                        logger.debug("Overlay destroyed, exiting pipeline loop")
                        self._running = False
                        break
                    self._recreate_swapchain()
                    continue

                # Handle hotkey requests (model / geometry / screenshot)
                self.controller.process_requests()

                # Show pending OSD messages
                self._process_osd_requests()

            except Exception as e:
                logger.exception("Fatal error in pipeline loop: '%s'", e)
                break

        self._stopped_event.set()
        self.finished.emit()
        logger.debug("Pipeline thread stopped")

    # ----------------------------------------------------------------------
    # Internal helpers
    # ----------------------------------------------------------------------
    def _compute_present_state_hash(self) -> int:
        """Return a hash of all config and geometry state that affects screen output."""
        c = self.config
        p = self.presenter
        # Include only parameters that alter pixel values or placement
        return hash(
            (
                c.output_geometry,
                c.offset_x,
                c.offset_y,
                c.background_color,
                round(c.blur, 6),
                round(c.antiring_strength, 6),
                c.tight_antiring,
                c.crt_curvature,
                c.crt_corner_size,
                c.crt_corner_smooth,
                c.crt_scanline_weight,
                c.crt_scanline_period,
                c.crt_scanline_sharpness,
                c.crt_mask_strength,
                c.crt_mask_type,
                c.crt_edge_falloff,
                c.crt_focus_falloff,
                c.crt_brightness_boost,
                c.crt_halation_strength,
                c.crt_halation_threshold,
                c.cas_enabled,
                c.bloom_enabled,
                c.vignette_enabled,
                c.lut_enabled,
                c.lut_preset,
                c.grain_enabled,
                p.content_width,
                p.content_height,
                p.scale_mode,
                p.offset_x,
                p.offset_y,
            )
        )

    def _process_switch_requests(self) -> None:
        """Process pending window switch requests."""
        try:
            while True:
                new_win = self._switch_queue.get_nowait()
                self._switch_target(new_win)
        except Empty:
            pass

    def _process_overlay_resize(self) -> None:
        """Process pending resize overlay requests."""
        with self._overlay_resize_lock:
            pending = self._pending_overlay_resize
            self._pending_overlay_resize = None
        if pending is None:
            return

        logical_w, logical_h = pending
        phys_w = int(round(logical_w * self._scale_factor))
        phys_h = int(round(logical_h * self._scale_factor))
        if (
            phys_w <= 0
            or phys_h <= 0
            or (
                abs(phys_w - self._screen_width) <= 1
                and abs(phys_h - self._screen_height) <= 1
            )
        ):
            return

        logger.debug(
            "Overlay resize: %dx%d logical -> %dx%d physical",
            logical_w,
            logical_h,
            phys_w,
            phys_h,
        )
        self._screen_width = phys_w
        self._screen_height = phys_h
        self._recreate_swapchain()

    def _update_pause_state(self) -> bool:
        """Check window state and update pause reason. Returns True if paused."""
        # Pause when minimized
        if self._window_tracker.minimized:
            self._set_pause_reason(PauseReason.MINIMIZED)
            return True
        elif self._pause_reason == PauseReason.MINIMIZED:
            self._set_pause_reason(PauseReason.NONE)

        # Pause when focus is lost (only for bypass-WM overlay modes)
        bypass_wm = self.config.overlay_mode in (
            OverlayMode.ALWAYS_ON_TOP.value,
            OverlayMode.ALWAYS_ON_TOP_TRANSPARENT.value,
        )
        if (
            bypass_wm
            and self.config.pause_on_focus_loss
            and not self._window_tracker.active
        ):
            self._set_pause_reason(PauseReason.FOCUS_LOST)
            return True
        elif self._pause_reason == PauseReason.FOCUS_LOST:
            self._set_pause_reason(PauseReason.NONE)

        return self._pause_reason != PauseReason.NONE

    def _process_osd_requests(self) -> None:
        """Show pending OSD messages."""
        try:
            text, duration = self.osd_queue.get_nowait()
            if self.config.show_osd:
                self.osd.show(text, duration)
        except Empty:
            pass

    def enable_benchmarking(self, csv_path: str) -> None:
        """Enable per-frame benchmark recording to ``csv_path``."""
        if self._bench is not None:
            raise RuntimeError("Benchmarking already enabled for this session")
        self._bench = []
        self._bench_first_t0_ns = None
        self._bench_warmup_ns = int(round(self.config.bench_warmup * 1_000_000_000))
        self._frame_index = 0
        self._bench_csv_path = csv_path
        logger.info(
            "Benchmark recording enabled: '%s' (warmup=%.2fs)",
            csv_path,
            self.config.bench_warmup,
        )

    def _record_bench(self, row: tuple) -> None:
        """Append a benchmark row if benchmarking is enabled."""
        if self._bench is None:
            return

        # Track the session's first t0 for time-based warmup accounting
        t0 = row[1]
        if t0 is not None and t0 >= 0 and self._bench_first_t0_ns is None:
            self._bench_first_t0_ns = t0

        # Compute the warmup flag (time elapsed since first frame)
        warmup = 0
        if (
            self._bench_warmup_ns > 0
            and self._bench_first_t0_ns is not None
            and t0 is not None
            and t0 >= 0
            and (t0 - self._bench_first_t0_ns) < self._bench_warmup_ns
        ):
            warmup = 1

        self._bench.append(row + (warmup,))
        self._frame_index += 1

    def _flush_bench_csv(self) -> None:
        """Write accumulated per-frame benchmark records to a CSV file."""
        if self._bench is None or not self._bench:
            return
        rows = list(self._bench)
        path = self._bench_csv_path
        if path is None:
            return
        try:
            with open(path, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(
                    [
                        "frame",
                        "t0",
                        "t1",
                        "t2",
                        "t3",
                        "t4",
                        "is_dirty",
                        "idle",
                        "osd_redraw",
                        "n_rects",
                        "n_tiles",
                        "mode",
                        "swapchain_recreated",
                        "capture_fails",
                        "gpu_upscale_ns",
                        "warmup",
                    ]
                )
                writer.writerows(rows)
            logger.info("Wrote %d benchmark records to '%s'", len(rows), path)
        except OSError as e:
            logger.error("Failed to write benchmark CSV to '%s': %s", path, e)
