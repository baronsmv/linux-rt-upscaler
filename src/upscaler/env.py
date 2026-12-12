import ctypes
import faulthandler
import os
import sys
from typing import Dict, Optional

faulthandler.enable()

_original_ld_preload: Optional[str] = None
_original_steam_vk_overlay_disable: Optional[str] = None
_original_vk_loader_layers_disable: Optional[str] = None
_steam_overlay_stripped: bool = False


def _strip_steam_overlay() -> None:
    """Remove Steam overlay injection from this process."""
    global _original_ld_preload
    global _original_steam_vk_overlay_disable
    global _original_vk_loader_layers_disable
    global _steam_overlay_stripped

    if _steam_overlay_stripped:
        return
    _steam_overlay_stripped = True

    # OpenGL/GLX overlay
    original_preload = os.environ.get("LD_PRELOAD", "")
    if "gameoverlayrenderer.so" in original_preload:
        _original_ld_preload = original_preload
        parts = [
            p for p in original_preload.split(":") if "gameoverlayrenderer.so" not in p
        ]
        if parts:
            os.environ["LD_PRELOAD"] = ":".join(parts)
        else:
            os.environ.pop("LD_PRELOAD", None)

    # Vulkan overlay
    _original_steam_vk_overlay_disable = os.environ.get(
        "DISABLE_VK_LAYER_VALVE_steam_overlay_1"
    )
    os.environ["DISABLE_VK_LAYER_VALVE_steam_overlay_1"] = "1"

    _original_vk_loader_layers_disable = os.environ.get("VK_LOADER_LAYERS_DISABLE")
    extra = "VK_LAYER_VALVE_steam_overlay_64:VK_LAYER_VALVE_steam_overlay_32"
    existing = _original_vk_loader_layers_disable or ""
    os.environ["VK_LOADER_LAYERS_DISABLE"] = (
        f"{existing}:{extra}" if existing else extra
    )


def setup_environment() -> None:
    """Force X11 session and configure Vulkan drivers for X11 WSI."""
    os.environ["QT_QPA_PLATFORM"] = "xcb"  # Qt to X11
    os.environ["XDG_SESSION_TYPE"] = "x11"  # Force toolkits to use X11
    os.environ.pop("WAYLAND_DISPLAY", None)  # Remove Wayland socket reference

    # Vulkan driver-specific overrides
    os.environ["MESA_VK_WSI"] = "x11"  # Mesa drivers (RADV/ANV)
    os.environ["RADV_DEBUG"] = "no_wayland_wsi"  # Fallback for older Mesa
    os.environ["__GLX_VENDOR_LIBRARY_NAME"] = "nvidia"  # NVIDIA proprietary driver

    _strip_steam_overlay()

    try:
        x11 = ctypes.CDLL("libX11.so.6")
        x11.XInitThreads()
    except Exception as e:
        print(f"Warning: Could not initialize X11 threading: {e}", file=sys.stderr)


def get_steam_overlay_env() -> Dict[str, Optional[str]]:
    """Return the Steam overlay env vars saved at startup."""
    return {
        "LD_PRELOAD": _original_ld_preload,
        "DISABLE_VK_LAYER_VALVE_steam_overlay_1": _original_steam_vk_overlay_disable,
        "VK_LOADER_LAYERS_DISABLE": _original_vk_loader_layers_disable,
    }
