import ctypes
import faulthandler
import os
import sys
from typing import Dict, List, Optional

faulthandler.enable()

_original_ld_preload: Optional[str] = None
_original_steam_vk_overlay_disable: Optional[str] = None
_original_vk_loader_layers_disable: Optional[str] = None
_steam_overlay_stripped: bool = False


def _ensure_bundled_qt_first() -> None:
    """Re-exec once with PySide6's bundled Qt dir prepended to LD_LIBRARY_PATH."""
    if os.environ.get("_UPSCALER_QT_ENV_FIXED") or any(
        k.startswith("PySide6.Qt") for k in sys.modules
    ):
        return
    try:
        import PySide6
    except ImportError:
        return

    search_paths: List[str] = []
    if getattr(PySide6, "__file__", None):
        search_paths.append(os.path.dirname(PySide6.__file__))
    for p in getattr(PySide6, "__path__", []) or []:
        if p not in search_paths:
            search_paths.append(p)
    if not search_paths:
        return

    qt_lib: Optional[str] = None
    qt_plugins: Optional[str] = None
    for base in search_paths:
        cand_lib: str = os.path.join(base, "Qt", "lib")
        if os.path.isdir(cand_lib):
            qt_lib: str = cand_lib
            qt_plugins = os.path.join(base, "Qt", "plugins")
            break
    if qt_lib is None:
        return

    env: Dict[str, str] = os.environ.copy()
    env["LD_LIBRARY_PATH"] = qt_lib + (
        ":" + env["LD_LIBRARY_PATH"] if env.get("LD_LIBRARY_PATH") else ""
    )
    if qt_plugins:
        env.setdefault("QT_PLUGIN_PATH", qt_plugins)
    env["_UPSCALER_QT_ENV_FIXED"] = "1"
    os.execve(sys.executable, [sys.executable] + sys.argv, env)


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
    _ensure_bundled_qt_first()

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
