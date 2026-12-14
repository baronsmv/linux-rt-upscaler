from __future__ import annotations

from typing import Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from PySide6.QtCore import QSize


def is_relative_output_geometry(spec: str) -> bool:
    """Return True if the spec is relative to the screen."""
    if spec in ("fit", "stretch", "cover"):
        return True
    return spec.endswith("%") or spec.endswith("%!")


def is_valid_overlay_size(size: QSize) -> bool:
    """Min-max checks before trusting a saved size."""
    if size.width() < 320 or size.height() < 240:
        return False
    if size.width() > 16384 or size.height() > 16384:
        return False
    return True


def barrel_distort(
    uv_x: float, uv_y: float, k: float, aspect: float
) -> Tuple[float, float]:
    """Mirror of the CRT shader's barrel distortion."""
    if k <= 0.0:
        return uv_x, uv_y
    cx = uv_x - 0.5
    cy = uv_y - 0.5
    cx *= aspect
    r2 = cx * cx + cy * cy
    factor = 1.0 + k * 0.35 * r2
    cx *= factor
    cy *= factor
    cx /= aspect
    return cx + 0.5, cy + 0.5
