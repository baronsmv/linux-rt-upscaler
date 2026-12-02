from __future__ import annotations

from typing import Optional, TYPE_CHECKING

from PySide6.QtWidgets import QWidget

from ..sidebar import SettingsTab
from ...utils import normalize_to_hex
from ....config import OverlayMode

if TYPE_CHECKING:
    from ...config import GUIConfig
    from ....config import Config


class PresentationTab(SettingsTab):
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
            title=self.tr("Presentation", "Name of a settings tab"),
            config=config,
            baseline_config=baseline_config,
            global_baseline=global_baseline,
            parent=parent,
        )

    def _build_content(self) -> None:
        # ---- Overlay ----
        self._add_section(self.tr("Overlay", "Settings section"))
        self._add_combo(
            self.tr("Overlay mode", "Label of setting (must be short)"),
            [e.value for e in OverlayMode],
            self._config.overlay_mode,
            self._on_overlay_mode,
            baseline=self.baseline_config.overlay_mode,
            field="overlay_mode",
            help=self.tr(
                "Overlay window behaviour:\n"
                "• always-on-top: always visible above other windows, keeps focus on the target window (recommended)\n"
                "• top-transparent: same as always-on-top, but click-through (mouse passes to window below)\n"
                "• fullscreen: covers entire monitor, keyboard may not reach the target window\n"
                "• windowed: normal window with decorations, keyboard may not reach the target window",
                "Description of a setting (tooltip). "
                "Do not translate 'always-on-top', 'top-transparent', 'fullscreen', 'windowed': "
                "they are internal overlay mode identifiers.",
            ),
        )
        self._add_combo(
            self.tr("Output geometry", "Label of setting (must be short)"),
            ["fit", "stretch", "cover"],
            self._config.output_geometry,
            self._on_geometry_changed,
            baseline=self.baseline_config.output_geometry,
            field="output_geometry",
            help=self.tr(
                "How the upscaled content fits the overlay:\n"
                "• fit: show the entire image, adding black bars if necessary\n"
                "• stretch: fill the whole area, aspect ratio may be distorted\n"
                "• cover: fill the whole area and crop any excess",
                "Description of a setting (tooltip). "
                "Do not translate 'fit', 'stretch', 'cover': "
                "they are internal output geometry identifiers.",
            ),
        )

        # ---- Cursor ----
        self._add_section(self.tr("Cursor", "Settings section"))
        self._add_cb(
            self.tr("Custom cursor", "Label of setting (must be short)"),
            self._config.custom_cursor,
            self._on_custom_cursor_toggle,
            baseline=self.baseline_config.custom_cursor,
            field="custom_cursor",
            help=self.tr(
                "Display the target window's cursor in the overlay.",
                "Description of a setting (tooltip)",
            ),
        )
        self._cursor_scale_cb = self._add_cb(
            self.tr("Manual cursor scale", "Label of setting (must be short)"),
            self._config.cursor_scale is not None,
            self._on_custom_cursor_scale_toggle,
            baseline=self.baseline_config.cursor_scale is not None,
            field="cursor_scale",
            help=self.tr(
                "Override the automatic cursor scale.\n"
                "When disabled, the cursor is scaled proportionally to the "
                "upscaled content, capped at 2x (recommended).",
                "Description of a setting (tooltip)",
            ),
        )
        self._cursor_scale_cb.setEnabled(self._config.custom_cursor)
        scale_current = (
            self._config.cursor_scale if self._config.cursor_scale is not None else 1.0
        )
        scale_baseline = (
            self.baseline_config.cursor_scale
            if self.baseline_config.cursor_scale is not None
            else 1.0
        )
        self._cursor_scale_slider = self._add_slider(
            self.tr("Cursor scale", "Label of setting (must be short)"),
            50,
            300,
            int(round(scale_current * 100)),
            scale_factor=100,
            float_slot=self._on_cursor_scale,
            baseline=scale_baseline,
            field="cursor_scale",
            help=self.tr(
                "Manual cursor scale factor.\n"
                "Examples: 1.0 for native size, 2.0 for double (matches a 2x upscale).",
                "Description of a setting (tooltip)",
            ),
        )
        self._cursor_scale_slider.setEnabled(
            self._config.custom_cursor and self._config.cursor_scale is not None
        )
        self._add_cb(
            self.tr("Hide cursor", "Label of setting (must be short)"),
            self._config.hide_cursor is not None,
            self._on_hide_cursor_toggle,
            baseline=self.baseline_config.hide_cursor is not None,
            field="hide_cursor",
            help=self.tr(
                "Automatically hide the mouse cursor after a period of inactivity.",
                "Description of a setting (tooltip)",
            ),
        )
        bl_ms = self.baseline_config.hide_cursor
        if bl_ms is not None and bl_ms > 0:
            bl_seconds = bl_ms / 1000.0
        elif bl_ms == 0:
            bl_seconds = 0.0
        else:
            bl_seconds = 2.0
        self._hide_cursor_timeout = self._add_slider(
            self.tr("Hide timeout (s)", "Label of setting (must be short)"),
            0,
            10000,
            self._config.hide_cursor if self._config.hide_cursor is not None else 2000,
            scale_factor=1000,
            float_slot=self._on_hide_cursor_timeout,
            baseline=bl_seconds,
            field="hide_cursor",
            help=self.tr(
                "Time in seconds after which the cursor disappears.\n"
                "Set to 0.00 to always hide the cursor.",
                "Description of a setting (tooltip)",
            ),
        )
        self._hide_cursor_timeout.setEnabled(self._config.hide_cursor is not None)

        # ---- Crop ----
        self._add_section(self.tr("Crop", "Settings section"))
        self._add_slider(
            self.tr("Top", "Crop border label"),
            0,
            200,
            self._config.crop_top,
            self._on_crop_top,
            baseline=self.baseline_config.crop_top,
            field="crop_top",
            help=self.tr(
                "Pixels to crop from the top border of the target window.",
                "Description of a setting (tooltip)",
            ),
        )
        self._add_slider(
            self.tr("Bottom", "Crop border label"),
            0,
            200,
            self._config.crop_bottom,
            self._on_crop_bottom,
            baseline=self.baseline_config.crop_bottom,
            field="crop_bottom",
            help=self.tr(
                "Pixels to crop from the bottom border of the target window.",
                "Description of a setting (tooltip)",
            ),
        )
        self._add_slider(
            self.tr("Left", "Crop border label"),
            0,
            200,
            self._config.crop_left,
            self._on_crop_left,
            baseline=self.baseline_config.crop_left,
            field="crop_left",
            help=self.tr(
                "Pixels to crop from the left border of the target window.",
                "Description of a setting (tooltip)",
            ),
        )
        self._add_slider(
            self.tr("Right", "Crop border label"),
            0,
            200,
            self._config.crop_right,
            self._on_crop_right,
            baseline=self.baseline_config.crop_right,
            field="crop_right",
            help=self.tr(
                "Pixels to crop from the right border of the target window.",
                "Description of a setting (tooltip)",
            ),
        )

        # ---- Offsets ----
        self._add_section(self.tr("Offset", "Settings section"))
        for label, field, slot in [
            (
                self.tr("X offset", "Label of setting (must be short)"),
                "offset_x",
                self._on_offset_x,
            ),
            (
                self.tr("Y offset", "Label of setting (must be short)"),
                "offset_y",
                self._on_offset_y,
            ),
        ]:
            self._add_slider(
                label,
                -200,
                200,
                getattr(self._config, field),
                slot,
                baseline=getattr(self.baseline_config, field),
                field=field,
                help=(
                    self.tr(
                        "Horizontal offset in pixels (positive moves right, negative moves left).",
                        "Description of a setting (tooltip)",
                    )
                    if field == "offset_x"
                    else self.tr(
                        "Vertical offset in pixels (positive moves down, negative moves up).",
                        "Description of a setting (tooltip)",
                    )
                ),
            )

        # ---- Background Color ----
        self._add_section(self.tr("Background color", "Settings section"))
        bg = normalize_to_hex(self._config.background_color)
        baseline_bg = normalize_to_hex(self.baseline_config.background_color)
        self._add_color_picker(
            self.tr("Color", "Label of setting (must be short)"),
            bg,
            self._on_bg_color,
            baseline=baseline_bg,
            field="background_color",
            help=self.tr(
                "Background color behind the upscaled image (letterbox bars).\n"
                "Supports transparency.",
                "Description of a setting (tooltip)",
            ),
        )

    def _on_overlay_mode(self, text: str):
        self._config.overlay_mode = text
        self.config_changed.emit()

    def _on_hide_cursor_toggle(self, state: int) -> None:
        enabled = bool(state)
        self._hide_cursor_timeout.setEnabled(enabled)
        if enabled:
            self._config.hide_cursor = self._hide_cursor_timeout.value()
        else:
            self._config.hide_cursor = None
        self.config_changed.emit()

    def _on_hide_cursor_timeout(self, value: int) -> None:
        if self._hide_cursor_timeout.isEnabled():
            self._config.hide_cursor = int(value * 1000)
            self.config_changed.emit()

    def _on_custom_cursor_toggle(self, state: int) -> None:
        enabled = bool(state)
        self._config.custom_cursor = enabled
        self._cursor_scale_cb.setEnabled(enabled)
        self._cursor_scale_slider.setEnabled(
            enabled and self._cursor_scale_cb.isChecked()
        )
        self.config_changed.emit()

    def _on_custom_cursor_scale_toggle(self, state: int) -> None:
        enabled = bool(state)
        self._cursor_scale_slider.setEnabled(enabled)
        if enabled:
            self._config.cursor_scale = self._cursor_scale_slider.value() / 100.0
        else:
            self._config.cursor_scale = None
        self.config_changed.emit()

    def _on_cursor_scale(self, value: float) -> None:
        if self._cursor_scale_slider.isEnabled():
            self._config.cursor_scale = value
            self.config_changed.emit()

    def _on_geometry_changed(self, text: str) -> None:
        self._config.output_geometry = text
        self.config_changed.emit()

    def _on_crop_top(self, value: int):
        self._config.crop_top = value
        self.config_changed.emit()

    def _on_crop_bottom(self, value: int):
        self._config.crop_bottom = value
        self.config_changed.emit()

    def _on_crop_left(self, value: int):
        self._config.crop_left = value
        self.config_changed.emit()

    def _on_crop_right(self, value: int):
        self._config.crop_right = value
        self.config_changed.emit()

    def _on_offset_x(self, value: int):
        self._config.offset_x = value
        self.config_changed.emit()

    def _on_offset_y(self, value: int):
        self._config.offset_y = value
        self.config_changed.emit()

    def _on_bg_color(self, text: str):
        self._config.background_color = text
        self.config_changed.emit()
