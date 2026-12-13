from __future__ import annotations

from typing import Optional, TYPE_CHECKING

from PySide6.QtWidgets import QWidget

from ..sidebar import SettingsTab

if TYPE_CHECKING:
    from ...config import GUIConfig
    from ....config import Config


class AdvancedTab(SettingsTab):

    def __init__(
        self,
        gui_config: GUIConfig,
        config: Config,
        baseline_config: Config,
        global_baseline: Config,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(
            gui_config,
            title=self.tr("Advanced", "Name of a settings tab"),
            config=config,
            baseline_config=baseline_config,
            global_baseline=global_baseline,
            parent=parent,
        )

    def _build_content(self) -> None:
        # ---- Tile-Based Processing ----
        self._add_section(self.tr("Tile-based processing", "Settings section"))
        self._add_cb(
            self.tr("Enable tile mode", "Label of setting (must be short)"),
            self._config.use_tile_processing,
            self._on_tile_mode,
            baseline=self.baseline_config.use_tile_processing,
            field="use_tile_processing",
            help=self.tr(
                "Process only the parts of the frame that have changed, using small tiles.\n"
                "Best for mostly static content, such as text editors or visual novels.\n"
                "When disabled, the entire frame is processed at once, better for video or fast-moving content.",
                "Description of a setting (tooltip)",
            ),
        )
        self._add_cb(
            self.tr("Damage tracking", "Label of setting (must be short)"),
            self._config.use_damage_tracking,
            self._on_damage_tracking,
            baseline=self.baseline_config.use_damage_tracking,
            field="use_damage_tracking",
            help=self.tr(
                "Send only the changed parts of the frame to the GPU, instead of the whole image.\n"
                "Disable this if you see glitches that may be caused by missed updates.",
                "Description of a setting (tooltip)",
            ),
        )
        self._tile_size_widget = self._add_slider(
            self.tr("Tile size", "Label of setting (must be short)"),
            16,
            128,
            self._config.tile_size,
            self._on_tile_size,
            baseline=self.baseline_config.tile_size,
            field="tile_size",
            help=self.tr(
                "Size of each tile in pixels.\n"
                "Smaller tiles update more precisely but use more CPU.\n"
                "Values that are multiples of 32 usually perform best.\n"
                "Recommended range: 32 - 128.",
                "Description of a setting (tooltip)",
            ),
        )
        self._tile_context_margin_widget = self._add_slider(
            self.tr("Context margin", "Label of setting (must be short)"),
            4,
            24,
            self._config.tile_context_margin,
            self._on_margin,
            baseline=self.baseline_config.tile_context_margin,
            field="tile_context_margin",
            help=self.tr(
                "Extra pixels added around each tile to give the neural network more context.\n"
                "Larger margins can improve quality at tile edges but increase processing.\n"
                "Recommended range: 4 - 24.",
                "Description of a setting (tooltip)",
            ),
        )
        self._max_tile_layers_widget = self._add_slider(
            self.tr("Max tiles per frame", "Label of setting (must be short)"),
            4,
            32,
            self._config.max_tile_layers,
            self._on_max_layers,
            baseline=self.baseline_config.max_tile_layers,
            field="max_tile_layers",
            help=self.tr(
                "Maximum number of changed tiles to process per frame.\n"
                "If more tiles than this need updating, the whole frame will be processed instead.\n"
                "Recommended range: 4 - 32.",
                "Description of a setting (tooltip)",
            ),
        )
        self._area_threshold_widget = self._add_slider(
            self.tr("Area threshold", "Label of setting (must be short)"),
            0,
            100,
            int(self._config.area_threshold * 100),
            scale_factor=100,
            float_slot=self._on_area_threshold,
            baseline=self.baseline_config.area_threshold,
            field="area_threshold",
            help=self.tr(
                "If more than this percentage of the frame has changed, the whole frame will "
                "be processed instead of individual tiles.\n"
                "Lower values switch to full-frame processing sooner.\n"
                "Recommended range: 15% - 50%.",
                "Description of a setting (tooltip)",
            ),
        )

        # ---- Timing ----
        self._add_section(self.tr("Timing", "Settings section"))
        self._add_slider(
            self.tr("Frame timeout (ms)", "Label of setting (must be short)"),
            1,
            1000,
            max(1, self._config.frame_timeout // 1_000_000),
            self._on_frame_timeout,
            baseline=self.baseline_config.frame_timeout // 1_000_000,
            field="frame_timeout",
            help=self.tr(
                "Maximum time to wait for the GPU to finish the previous frame.\n"
                "Lower values reduce waiting time but may cause dropped frames.\n"
                "Recommended range: 17 (1/60 s) - 1000 (1 s).",
                "Description of a setting (tooltip)",
            ),
        )
        self._add_slider(
            self.tr("Daemon poll (s)", "Label of setting (must be short)"),
            1,
            100,
            int(self._config.daemon_poll_interval * 10),
            float_slot=self._on_daemon_poll_interval_changed,
            scale_factor=10,
            baseline=self.baseline_config.daemon_poll_interval,
            field="daemon_poll_interval",
            help=self.tr(
                "How often the background service checks for matching windows.",
                "Description of a setting (tooltip)",
            ),
        )
        self._add_slider(
            self.tr("Focus poll (s)", "Label of setting (must be short)"),
            1,
            1000,
            int(self._config.focus_poll_interval * 100),
            float_slot=self._on_focus_poll_interval_changed,
            scale_factor=100,
            baseline=self.baseline_config.focus_poll_interval,
            field="focus_poll_interval",
            help=self.tr(
                "How often the program checks which window is currently active.",
                "Description of a setting (tooltip)",
            ),
        )
        self._add_slider(
            self.tr("Pipeline idle (s)", "Label of setting (must be short)"),
            1,
            1000,
            int(self._config.pipeline_poll_interval * 100),
            float_slot=self._on_pipeline_poll_interval_changed,
            scale_factor=100,
            baseline=self.baseline_config.pipeline_poll_interval,
            field="pipeline_poll_interval",
            help=self.tr(
                "How often the program checks its internal state when no changes are detected.",
                "Description of a setting (tooltip)",
            ),
        )

        # ---- Error Recovery ----
        self._add_section(self.tr("Error Recovery", "Settings section"))
        self._add_slider(
            self.tr("Max capture failures", "Label of setting (must be short)"),
            1,
            100,
            self._config.max_capture_failures,
            slot=self._on_max_capture_failures_changed,
            scale_factor=1,
            baseline=self.baseline_config.max_capture_failures,
            field="max_capture_failures",
            help=self.tr(
                "Number of consecutive frame capture failures before the program stops.",
                "Description of a setting (tooltip)",
            ),
        )
        self._add_slider(
            self.tr("Capture failure delay (s)", "Label of setting (must be short)"),
            0,
            500,
            int(self._config.capture_failure_delay * 100),
            float_slot=self._on_capture_failure_delay_changed,
            scale_factor=100,
            baseline=self.baseline_config.capture_failure_delay,
            field="capture_failure_delay",
            help=self.tr(
                "Delay after a capture failure before trying again.",
                "Description of a setting (tooltip)",
            ),
        )
        self._add_slider(
            self.tr("Swapchain debounce (s)", "Label of setting (must be short)"),
            0,
            100,
            int(self._config.swapchain_debounce * 10),
            float_slot=self._on_swapchain_recreate_debounce_changed,
            scale_factor=10,
            baseline=self.baseline_config.swapchain_debounce,
            field="swapchain_debounce",
            help=self.tr(
                "Minimum time between two Vulkan swapchain recreations.\n"
                "This prevents unnecessary rebuilds of the rendering pipeline.",
                "Description of a setting (tooltip)",
            ),
        )

        self._refresh_option_states()

    def _on_frame_timeout(self, value: int):
        self._config.frame_timeout = value * 1_000_000
        self.config_changed.emit()

    def _on_tile_mode(self, state: int):
        self._config.use_tile_processing = bool(state)
        self._refresh_option_states()
        self.config_changed.emit()

    def _on_damage_tracking(self, state: int):
        self._config.use_damage_tracking = bool(state)
        self._refresh_option_states()
        self.config_changed.emit()

    def _on_tile_size(self, value: int):
        self._config.tile_size = value
        self.config_changed.emit()

    def _on_margin(self, value: int):
        self._config.tile_context_margin = value
        self.config_changed.emit()

    def _on_max_layers(self, value: int):
        self._config.max_tile_layers = value
        self.config_changed.emit()

    def _on_area_threshold(self, value: float):
        self._config.area_threshold = value
        self.config_changed.emit()

    def _on_daemon_poll_interval_changed(self, value: float):
        self._config.daemon_poll_interval = value
        self.config_changed.emit()

    def _on_focus_poll_interval_changed(self, value: float):
        self._config.focus_poll_interval = value
        self.config_changed.emit()

    def _on_pipeline_poll_interval_changed(self, value: float):
        self._config.pipeline_poll_interval = value
        self.config_changed.emit()

    def _on_max_capture_failures_changed(self, value: int):
        self._config.max_capture_failures = value
        self.config_changed.emit()

    def _on_capture_failure_delay_changed(self, value: float):
        self._config.capture_failure_delay = value
        self.config_changed.emit()

    def _on_swapchain_recreate_debounce_changed(self, value: float):
        self._config.swapchain_debounce = value
        self.config_changed.emit()

    def _refresh_option_states(self) -> None:
        """Enable tile options based on the active processing mode."""
        tile = self._config.use_tile_processing
        shared = tile or self._config.use_damage_tracking

        self._max_tile_layers_widget.setEnabled(tile)
        self._area_threshold_widget.setEnabled(tile)
        self._tile_size_widget.setEnabled(shared)
        self._tile_context_margin_widget.setEnabled(shared)
