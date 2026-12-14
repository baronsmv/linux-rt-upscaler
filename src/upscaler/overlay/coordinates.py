from typing import List, Tuple

from .utils import barrel_distort


class CoordinateMapper:
    """
    Maps overlay screen coordinates to target window coordinates.

    The mapper uses:
        - scaling_rect: rectangle (x, y, width, height) in overlay coordinates
          where the upscaled content is drawn.
        - content_width, content_height: logical size of the content before scaling.
        - crop_left, crop_top, crop_width, crop_height: region of the target window
          that corresponds to the content (after cropping).
        - client_width, client_height: actual dimensions of the target window.

    The mapping process:
        1. Check if the point falls inside scaling_rect.
        2. Compute normalized coordinates (0..1) within scaling_rect.
        3. Map normalized coordinates to content coordinates.
        4. Apply crop transformation to get target window coordinates.
        5. Clamp to client bounds.

    All dimensions are in pixels. The mapper is designed to be updated whenever
    the overlay geometry, content size, or target window changes.
    """

    def __init__(self) -> None:
        """Initialize with default (invalid) values. All dimensions must be set later."""
        # Scaling rectangle (x, y, width, height) in overlay screen coordinates
        self.scaling_rect: List[int] = [0, 0, 0, 0]

        # Logical content dimensions (before scaling)
        self.content_width: int = 0
        self.content_height: int = 0

        # Crop region within the target window (left, top, width, height)
        self.crop_left: int = 0
        self.crop_top: int = 0
        self.crop_width: int = 0
        self.crop_height: int = 0

        # Actual target window size (for clamping)
        self.client_width: int = 0
        self.client_height: int = 0

        # CRT warp state
        self.crt_active: bool = False
        self.crt_curvature: float = 0.0
        self.crt_corner_size: float = 0.0
        self.crt_corner_smooth: float = 1000.0

    def set_scaling_rect(self, rect: List[int]) -> None:
        """
        Update the rectangle where the content is drawn on the overlay.

        Args:
            rect: A list of four integers [x, y, width, height] in overlay coordinates.

        Raises:
            ValueError: If the list does not contain exactly four integers.
        """
        if len(rect) != 4:
            raise ValueError(f"Expected 4 integers, got {rect}")
        self.scaling_rect = rect

    def set_content_dimensions(self, width: int, height: int) -> None:
        """
        Update the logical content size (before any scaling).

        Args:
            width: Content width in pixels.
            height: Content height in pixels.
        """
        self.content_width = width
        self.content_height = height

    def set_crop(self, left: int, top: int, width: int, height: int) -> None:
        """
        Update the crop region of the target window that is shown.

        The crop region defines which part of the target window corresponds to
        the logical content. Typically, cropping removes window decorations or
        unwanted borders.

        Args:
            left: X offset from target window origin to start of content.
            top: Y offset from target window origin to start of content.
            width: Width of the cropped content region.
            height: Height of the cropped content region.
        """
        self.crop_left = left
        self.crop_top = top
        self.crop_width = width
        self.crop_height = height

    def set_target_size(self, width: int, height: int) -> None:
        """
        Update the actual target window dimensions (for clamping).

        Args:
            width: Full width of the target window in pixels.
            height: Full height of the target window in pixels.
        """
        self.client_width = width
        self.client_height = height

    def set_crt_params(
        self,
        active: bool,
        curvature: float,
        corner_size: float,
        corner_smooth: float,
    ) -> None:
        """Set CRT warp parameters.

        When ``active`` is False the mapper uses linear mapping regardless of
        the other parameters, matching what the shader does when CRT isn't
        the active scaler.
        """
        self.crt_active = active
        self.crt_curvature = curvature
        self.crt_corner_size = corner_size
        self.crt_corner_smooth = corner_smooth

    def _corner_fade_alpha(self, uv_x: float, uv_y: float, aspect: float) -> float:
        """Mirror of the CRT shader's corner fade factor."""
        if self.crt_corner_size <= 0.0:
            return 1.0
        ex = min(uv_x, 1.0 - uv_x)
        ey = min(uv_y, 1.0 - uv_y)
        if aspect >= 1.0:
            ey /= aspect
        else:
            ex *= aspect
        cs = self.crt_corner_size
        dx = cs - min(ex, cs)
        dy = cs - min(ey, cs)
        corner_dist = (dx * dx + dy * dy) ** 0.5
        cval = (cs - corner_dist) * self.crt_corner_smooth
        return max(0.0, min(1.0, cval))

    def map(self, screen_x: int, screen_y: int) -> Tuple[int, int, bool]:
        """
        Transform overlay screen coordinates to target window coordinates.

        Args:
            screen_x, screen_y: Coordinates relative to the overlay window.

        Returns:
            A tuple (target_x, target_y, inside) where:
                - target_x, target_y are the corresponding coordinates in the target window
                  (clamped to the target window bounds).
                - inside is True if the point lies inside the scaling rectangle,
                  otherwise False (and target_x, target_y are set to 0).

        Notes:
            If any needed dimension (scaling_rect, content size, crop region) is zero,
            the method returns (0, 0, False) to avoid division by zero.
        """
        # Validate that we have meaningful dimensions
        rx, ry, rw, rh = self.scaling_rect
        if rw == 0 or rh == 0:
            return 0, 0, False

        if self.content_width == 0 or self.content_height == 0:
            return 0, 0, False

        if self.crop_width == 0 or self.crop_height == 0:
            return 0, 0, False

        # Check if the point is inside the scaling rectangle
        if not (rx <= screen_x < rx + rw and ry <= screen_y < ry + rh):
            return 0, 0, False

        # Normalize within scaling rect (0..1)
        local_x = (screen_x - rx) / rw
        local_y = (screen_y - ry) / rh

        # Apply CRT warp if active
        if self.crt_active:
            aspect = rw / rh
            local_x, local_y = barrel_distort(
                local_x, local_y, self.crt_curvature, aspect
            )
            # Bezel: warped UV out of [0,1] means there's no content there
            if local_x < 0.0 or local_x > 1.0 or local_y < 0.0 or local_y > 1.0:
                return 0, 0, False
            # Corner fade: treat as outside content
            if self._corner_fade_alpha(local_x, local_y, aspect) < 0.5:
                return 0, 0, False

        # Map to content coordinates
        content_x = int(local_x * self.content_width)
        content_y = int(local_y * self.content_height)

        # Clamp to content bounds (should not be necessary, but safe)
        content_x = max(0, min(content_x, self.content_width - 1))
        content_y = max(0, min(content_y, self.content_height - 1))

        # Apply crop transformation to get target window coordinates
        target_x = self.crop_left + int(
            content_x * self.crop_width / self.content_width
        )
        target_y = self.crop_top + int(
            content_y * self.crop_height / self.content_height
        )

        # Clamp to target window bounds
        target_x = max(0, min(target_x, self.client_width - 1))
        target_y = max(0, min(target_y, self.client_height - 1))

        return target_x, target_y, True
