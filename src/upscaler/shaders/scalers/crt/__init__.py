from __future__ import annotations

import logging
import os
import struct
from typing import Dict, TYPE_CHECKING

from ..scaler import Scaler

if TYPE_CHECKING:
    from ....config import BackgroundColor, Config

logger = logging.getLogger(__name__)

CB_FORMAT = "ffff" + "IIII" + "iiii" + "ffff" + "ff" + "ff" + "ff" + "ff" + "ifff"
CB_SIZE = struct.calcsize(CB_FORMAT)
MASK_TYPES: Dict[str, int] = {"grille": 0, "slot": 1, "shadow": 2}

SHADER_DIR = os.path.dirname(__file__)
DEFAULT_SHADER_PATH = os.path.join(SHADER_DIR, "crt.spv")


class CRTScaler(Scaler):
    """CRT-emulation upscaler: barrel distortion + scanlines + phosphor mask."""

    prefer_at_one_to_one = True

    def __init__(self, shader_path: str = DEFAULT_SHADER_PATH) -> None:
        self.curvature: float = 0.4
        self.corner_size: float = 0.03
        self.corner_smooth: float = 1000.0
        self.scanline_weight: float = 0.3
        self.scanline_period: float = 3.0
        self.scanline_sharpness: float = 1.0
        self.mask_strength: float = 0.1
        self.mask_type: int = 0
        self.brightness_boost: float = 1.2
        self.halation_strength: float = 0.0
        self.halation_threshold: float = 0.7
        self.edge_falloff: float = 0.0
        self.focus_falloff: float = 0.0

        super().__init__(shader_path)

    @staticmethod
    def _cb_size() -> int:
        return CB_SIZE

    def _get_bindings(self):
        return [self.source_texture], [self.target_texture], []

    def configure(self, config: Config) -> None:
        self.curvature = config.crt_curvature
        self.corner_size = config.crt_corner_size
        self.corner_smooth = config.crt_corner_smooth
        self.scanline_weight = config.crt_scanline_weight
        self.scanline_period = config.crt_scanline_period
        self.scanline_sharpness = config.crt_scanline_sharpness
        self.mask_type = MASK_TYPES.get(config.crt_mask_type, 0)
        self.mask_strength = config.crt_mask_strength
        self.edge_falloff = config.crt_edge_falloff
        self.focus_falloff = config.crt_focus_falloff
        self.brightness_boost = config.crt_brightness_boost
        self.halation_strength = config.crt_halation_strength
        self.halation_threshold = config.crt_halation_threshold

    def update_constants(
        self,
        background_color: BackgroundColor,
        src_width: int,
        src_height: int,
        dst_width: int,
        dst_height: int,
        dst_x: int,
        dst_y: int,
        dst_w: int,
        dst_h: int,
    ) -> None:
        data = struct.pack(
            CB_FORMAT,
            *background_color,
            src_width,
            src_height,
            dst_width,
            dst_height,
            dst_x,
            dst_y,
            dst_w,
            dst_h,
            self.curvature,
            self.corner_size,
            self.corner_smooth,
            self.scanline_weight,
            self.scanline_period,
            self.scanline_sharpness,
            self.mask_strength,
            self.brightness_boost,
            self.halation_strength,
            self.halation_threshold,
            0.0,
            0.0,
            self.mask_type,
            self.edge_falloff,
            self.focus_falloff,
            0.0,
        )
        self._cb.upload(data)
