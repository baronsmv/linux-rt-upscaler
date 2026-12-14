from __future__ import annotations

from typing import Dict, Optional, Tuple, TYPE_CHECKING

from PySide6.QtWidgets import QWidget

from ..sidebar import SettingsTab
from ....config import DOWNSAMPLERS, UPSAMPLERS

if TYPE_CHECKING:
    from ...config import GUIConfig
    from ....config import Config

UPSAMPLER_NAMES: Dict[str, str] = {v: k for k, v in UPSAMPLERS.items()}
DOWNSAMPLER_NAMES: Dict[str, str] = {v: k for k, v in DOWNSAMPLERS.items()}


class ScalingTab(SettingsTab):

    def __init__(
        self,
        gui_config: GUIConfig,
        config: Config,
        baseline_config: Config,
        global_baseline: Config,
        profile_active: bool = False,
        parent: Optional[QWidget] = None,
    ) -> None:
        self._profile_active = profile_active
        super().__init__(
            gui_config,
            title=self.tr("Scaling", "Name of a settings tab"),
            config=config,
            baseline_config=baseline_config,
            global_baseline=global_baseline,
            parent=parent,
        )
        self._mask_types: Dict[str, str] = {
            "grille": self.tr(
                "Aperture grille", "Label of a mask type, must match with the tooltip."
            ),
            "slot": self.tr(
                "Slot mask", "Label of a mask type, must match with the tooltip."
            ),
            "shadow": self.tr(
                "Shadow mask", "Label of a mask type, must match with the tooltip."
            ),
        }
        self._mask_labels = {v: k for k, v in self._mask_types.items()}

    def _build_content(self) -> None:
        # ---- Sampler Selection ----
        self._add_section(self.tr("Sampler algorithm", "Settings section"))
        self._add_combo(
            self.tr("Upsampler", "Label of setting (must be short)"),
            list(UPSAMPLERS.keys()),
            UPSAMPLER_NAMES.get(self._config.upsampler, "Lanczos"),
            self._on_upsampler,
            baseline=UPSAMPLER_NAMES.get(self.baseline_config.upsampler, "Lanczos"),
            field="upsampler",
            help=self.tr(
                "Applied after SRCNN upscaling to reach the target output size (for example, 1440p → 4K).\n"
                "• Lanczos-2 — sharp, best for 2D art and text (recommended)\n"
                "• AMD FSR 1.0 — fast, best for 3D but may introduce artifacts on fine details\n"
                "• NVIDIA Image Scaling — oversharpens and introduces ringing, not recommended\n"
                "• CRT — CRT emulation with barrel distortion, scanlines, and an aperture grille",
                "Description of a setting (tooltip). "
                "Do not translate the filter names (Lanczos-2, FSR, NIS, CRT).",
            ),
        )
        self._add_combo(
            self.tr("Downsampler", "Label of setting (must be short)"),
            list(DOWNSAMPLERS.keys()),
            DOWNSAMPLER_NAMES.get(self._config.downsampler, "Catmull-Rom"),
            self._on_downsampler,
            baseline=DOWNSAMPLER_NAMES.get(
                self.baseline_config.downsampler, "Catmull-Rom"
            ),
            field="downsampler",
            help=self.tr(
                "Applied after SRCNN upscaling to reduce the image to the target output size (e.g., 1440p → 1080p).\n"
                "• Catmull-Rom (bicubic) — sharp and fast, excellent tradeoff for most cases (recommended)\n"
                "• Adaptive Lanczos — slower, best overall quality, handles extreme downscaling well\n"
                "• CRT — CRT emulation. Aliasing may appear when downscaling significantly",
                "Description of a setting (tooltip). "
                "Do not translate the filter names (Catmull-Rom, Adaptive Lanczos, CRT).",
            ),
        )

        # ---- Sampler Options ----
        self._add_section(self.tr("Sampler options", "Settings section"))
        self._blur_widget = self._add_slider(
            self.tr("Blur", "Label of setting (must be short)"),
            1,
            200,
            max(1, int(self._config.blur * 100)),
            scale_factor=100,
            float_slot=self._on_blur,
            baseline=self.baseline_config.blur,
            field="blur",
            help=self.tr(
                "Kernel width (blur factor) for Lanczos and Catmull-Rom.\n"
                "Lower values are sharper but may ring, while higher values are smoother.\n"
                "Recommended range: 0.8 - 1.2.",
                "Description of a setting (tooltip)",
            ),
        )
        self._antiring_widget = self._add_slider(
            self.tr("Antiring strength", "Label of setting (must be short)"),
            0,
            100,
            int(self._config.antiring_strength * 100),
            scale_factor=100,
            float_slot=self._on_antiring,
            baseline=self.baseline_config.antiring_strength,
            field="antiring_strength",
            help=self.tr(
                "Anti-ringing strength for Adaptive Lanczos and Catmull-Rom.\n"
                "Lower values preserve more detail but may allow ringing.\n"
                "Recommended range: 0.7 - 1.0.",
                "Description of a setting (tooltip)",
            ),
        )

        # ---- Sampler Options ----
        self._add_section(self.tr("Lanczos options", "Settings section"))
        self._tight_antiring_widget = self._add_cb(
            self.tr("Tight antiring", "Label of setting (must be short)"),
            self._config.tight_antiring,
            self._on_tight_antiring,
            baseline=self.baseline_config.tight_antiring,
            field="tight_antiring",
            help=self.tr(
                "Use only the central 2x2 area for anti-ringing.\n"
                "Keeps thin text and line art sharp. Turn off if you see ringing on high-contrast edges.",
                "Description of a setting (tooltip)",
            ),
        )
        self._radius_override_widget = self._add_cb(
            self.tr("Override Lanczos radius", "Label of setting (must be short)"),
            self._config.kernel_radius is not None,
            self._on_radius_override_toggle,
            baseline=self.baseline_config.kernel_radius is not None,
            field="kernel_radius",
            help=self.tr(
                "Force a specific Lanczos kernel radius instead of automatic selection.\n"
                "When off, the radius is chosen automatically (2 for upscaling, variable for downscaling).",
                "Description of a setting (tooltip)",
            ),
        )
        self._radius_slider = self._add_slider(
            self.tr("Radius", "Label of setting (must be short)"),
            2,
            10,
            self._config.kernel_radius if self._config.kernel_radius is not None else 2,
            slot=self._on_radius_slider,
            baseline=(
                self.baseline_config.kernel_radius
                if self.baseline_config.kernel_radius is not None
                else 2
            ),
            field="kernel_radius",
            help=self.tr(
                "Lanczos kernel radius (2 = standard Lanczos2, 3 = sharper 6-tap).\n"
                "Higher radii reduce aliasing but increase GPU load.",
                "Description of a setting (tooltip)",
            ),
        )

        # ---- CRT options ----
        self._add_section(self.tr("CRT options", "Settings section"))
        self._crt_widgets: Tuple[QWidget, ...] = (
            self._add_slider(
                self.tr("Curvature", "Label of setting (must be short)"),
                0,
                250,
                round(self._config.crt_curvature * 100),
                scale_factor=100,
                float_slot=self._on_crt_curvature,
                baseline=self.baseline_config.crt_curvature,
                field="crt_curvature",
                help=self.tr(
                    "How strongly the image bulges outward, mimicking the curved glass of a CRT tube.\n"
                    "Lower values stay flat, while higher values curve like an arcade cabinet.",
                    "Description of a setting (tooltip)",
                ),
            ),
            self._add_slider(
                self.tr("Corner size", "Label of setting (must be short)"),
                0,
                500,
                round(self._config.crt_corner_size * 1000),
                scale_factor=1000,
                float_slot=self._on_crt_corner_size,
                baseline=self.baseline_config.crt_corner_size,
                field="crt_corner_size",
                help=self.tr(
                    "How rounded the screen corners appear.\n"
                    "Lower values keep the edges squared, while higher values make the rounding more visible.",
                    "Description of a setting (tooltip)",
                ),
            ),
            self._add_slider(
                self.tr("Corner smoothness", "Label of setting (must be short)"),
                50,
                5000,
                self._config.crt_corner_smooth,
                slot=self._on_crt_corner_smooth,
                baseline=self.baseline_config.crt_corner_smooth,
                field="crt_corner_smooth",
                help=self.tr(
                    "How gradual the corner fade into the background is.\n"
                    "Lower values soften the transition considerably, while higher values push it to a hard edge.",
                    "Description of a setting (tooltip)",
                ),
            ),
            self._add_slider(
                self.tr("Scanline weight", "Label of setting (must be short)"),
                0,
                100,
                round(self._config.crt_scanline_weight * 100),
                scale_factor=100,
                float_slot=self._on_crt_scanline_weight,
                baseline=self.baseline_config.crt_scanline_weight,
                field="crt_scanline_weight",
                help=self.tr(
                    "How dark the horizontal scanline gaps appear.\n"
                    "Lower values add a subtle texture, while higher values produce heavy bands.",
                    "Description of a setting (tooltip)",
                ),
            ),
            self._add_slider(
                self.tr("Scanline period", "Label of setting (must be short)"),
                10,
                300,
                round(self._config.crt_scanline_period * 10),
                scale_factor=10,
                float_slot=self._on_crt_scanline_period,
                baseline=self.baseline_config.crt_scanline_period,
                field="crt_scanline_period",
                help=self.tr(
                    "How thick the scanlines appear.\n"
                    "Lower values give fine lines, while higher values look coarser.",
                    "Description of a setting (tooltip)",
                ),
            ),
            self._add_slider(
                self.tr("Scanline sharpness", "Label of setting (must be short)"),
                50,
                300,
                round(self._config.crt_scanline_sharpness * 100),
                scale_factor=100,
                float_slot=self._on_crt_scanline_sharpness,
                baseline=self.baseline_config.crt_scanline_sharpness,
                field="crt_scanline_sharpness",
                help=self.tr(
                    "How crisp the scanlines look.\n"
                    "Lower values give a soft glow, while higher values tighten the beam into sharp lines.",
                    "Description of a setting (tooltip)",
                ),
            ),
            self._add_combo(
                self.tr("Mask type", "Label of setting (must be short)"),
                list(self._mask_types.values()),
                self._mask_types.get(self._config.crt_mask_type, "Aperture grille"),
                self._on_crt_mask_type,
                baseline=self._mask_types.get(
                    self.baseline_config.crt_mask_type, "Aperture grille"
                ),
                field="crt_mask_type",
                help=self.tr(
                    "The phosphor pattern that produces the color stripes:\n"
                    "• Aperture grille is sharp and studio-like\n"
                    "• Slot mask is staggered like a consumer TV\n"
                    "• Shadow mask uses a diagonal dot pattern like a PC monitor",
                    "Description of a setting (tooltip)",
                ),
            ),
            self._add_slider(
                self.tr("Mask strength", "Label of setting (must be short)"),
                0,
                60,
                round(self._config.crt_mask_strength * 100),
                scale_factor=100,
                float_slot=self._on_crt_mask_strength,
                baseline=self.baseline_config.crt_mask_strength,
                field="crt_mask_strength",
                help=self.tr(
                    "How visible the RGB phosphor pattern is over darker areas.\n"
                    "Lower values are nearly imperceptible, while higher values make the color striping obvious.",
                    "Description of a setting (tooltip)",
                ),
            ),
            self._add_slider(
                self.tr("Edge falloff", "Label of setting (must be short)"),
                0,
                100,
                round(self._config.crt_edge_falloff * 100),
                scale_factor=100,
                float_slot=self._on_crt_edge_falloff,
                baseline=self.baseline_config.crt_edge_falloff,
                field="crt_edge_falloff",
                help=self.tr(
                    "How much dimmer the edges of the screen appear compared to the center.\n"
                    "Lower values keep the brightness even, while higher values darken the edges like a real CRT tube.",
                    "Description of a setting (tooltip)",
                ),
            ),
            self._add_slider(
                self.tr("Focus falloff", "Label of setting (must be short)"),
                0,
                100,
                round(self._config.crt_focus_falloff * 100),
                scale_factor=100,
                float_slot=self._on_crt_focus_falloff,
                baseline=self.baseline_config.crt_focus_falloff,
                field="crt_focus_falloff",
                help=self.tr(
                    "How much softer the scanlines look near the corners.\n"
                    "Lower values keep them sharp everywhere, while higher values blur the edges like a real CRT beam losing focus at distance.",
                    "Description of a setting (tooltip)",
                ),
            ),
            self._add_slider(
                self.tr("Brightness boost", "Label of setting (must be short)"),
                100,
                200,
                round(self._config.crt_brightness_boost * 100),
                scale_factor=100,
                float_slot=self._on_crt_brightness_boost,
                baseline=self.baseline_config.crt_brightness_boost,
                field="crt_brightness_boost",
                help=self.tr(
                    "Compensates for the brightness lost to scanlines and the mask.\n"
                    "Lower values leave the image darker, while higher values brighten it back up, though they may clip highlights.",
                    "Description of a setting (tooltip)",
                ),
            ),
            self._add_slider(
                self.tr("Halation strength", "Label of setting (must be short)"),
                0,
                100,
                round(self._config.crt_halation_strength * 100),
                scale_factor=100,
                float_slot=self._on_crt_halation_strength,
                baseline=self.baseline_config.crt_halation_strength,
                field="crt_halation_strength",
                help=self.tr(
                    "How much bright phosphors bleed into the dark gaps between scanlines.\n"
                    "Lower values keep the gaps distinct, while higher values fill them where the content is bright, mimicking the glow of a real CRT.",
                    "Description of a setting (tooltip)",
                ),
            ),
            self._add_slider(
                self.tr("Halation threshold", "Label of setting (must be short)"),
                0,
                100,
                round(self._config.crt_halation_threshold * 100),
                scale_factor=100,
                float_slot=self._on_crt_halation_threshold,
                baseline=self.baseline_config.crt_halation_threshold,
                field="crt_halation_threshold",
                help=self.tr(
                    "How bright a pixel must be before halation kicks in.\n"
                    "Lower values let dimmer content glow, while higher values restrict the effect to bright highlights and text.",
                    "Description of a setting (tooltip)",
                ),
            ),
        )

        self._refresh_option_states()

    def _on_upsampler(self, text: str):
        self._config.upsampler = UPSAMPLERS.get(text, "lanczos")
        self._refresh_option_states()
        self.config_changed.emit()

    def _on_downsampler(self, text: str):
        self._config.downsampler = DOWNSAMPLERS.get(text, "catmull")
        self._refresh_option_states()
        self.config_changed.emit()

    def _on_blur(self, value: float):
        self._config.blur = value
        self.config_changed.emit()

    def _on_antiring(self, value: float):
        self._config.antiring_strength = value
        self.config_changed.emit()

    def _on_tight_antiring(self, state: int):
        self._config.tight_antiring = bool(state)
        self.config_changed.emit()

    def _on_radius_override_toggle(self, state: int) -> None:
        enabled = bool(state)
        self._radius_slider.setEnabled(enabled)
        if enabled:
            self._config.kernel_radius = self._radius_slider.value()
        else:
            self._config.kernel_radius = None
        self.config_changed.emit()

    def _on_radius_slider(self, value: int) -> None:
        if self._radius_slider.isEnabled():
            self._config.kernel_radius = value
            self.config_changed.emit()

    def _on_crt_curvature(self, value: float):
        self._config.crt_curvature = value
        self.config_changed.emit()

    def _on_crt_corner_size(self, value: float):
        self._config.crt_corner_size = value
        self.config_changed.emit()

    def _on_crt_corner_smooth(self, value: int):
        self._config.crt_corner_smooth = value
        self.config_changed.emit()

    def _on_crt_scanline_weight(self, value: float):
        self._config.crt_scanline_weight = value
        self.config_changed.emit()

    def _on_crt_scanline_period(self, value: float):
        self._config.crt_scanline_period = value
        self.config_changed.emit()

    def _on_crt_scanline_sharpness(self, value: float):
        self._config.crt_scanline_sharpness = value
        self.config_changed.emit()

    def _on_crt_mask_type(self, text: str):
        self._config.crt_mask_type = self._mask_labels.get(text, "grille")
        self.config_changed.emit()

    def _on_crt_mask_strength(self, value: float):
        self._config.crt_mask_strength = value
        self.config_changed.emit()

    def _on_crt_edge_falloff(self, value: float):
        self._config.crt_edge_falloff = value
        self.config_changed.emit()

    def _on_crt_focus_falloff(self, value: float):
        self._config.crt_focus_falloff = value
        self.config_changed.emit()

    def _on_crt_brightness_boost(self, value: float):
        self._config.crt_brightness_boost = value
        self.config_changed.emit()

    def _on_crt_halation_strength(self, value: float):
        self._config.crt_halation_strength = value
        self.config_changed.emit()

    def _on_crt_halation_threshold(self, value: float):
        self._config.crt_halation_threshold = value
        self.config_changed.emit()

    def _refresh_option_states(self) -> None:
        """Enable or disable option widgets based on the active samplers."""
        up = self._config.upsampler
        down = self._config.downsampler

        lanczos_active = "lanczos" in (up, down)
        catmull_active = "catmull" in (up, down)
        crt_active = "crt" in (up, down)

        # Lanczos + Catmull-Rom
        filter_active = lanczos_active or catmull_active
        for widget in (self._blur_widget, self._antiring_widget):
            widget.setEnabled(filter_active)

        # Lanczos
        self._tight_antiring_widget.setEnabled(lanczos_active)
        self._radius_override_widget.setEnabled(lanczos_active)
        self._radius_slider.setEnabled(
            lanczos_active and self._config.kernel_radius is not None
        )

        # CRT
        for widget in self._crt_widgets:
            widget.setEnabled(crt_active)
