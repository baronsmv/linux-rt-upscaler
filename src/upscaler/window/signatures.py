from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Set, Tuple
from urllib.parse import unquote


@dataclass(frozen=True)
class LaunchSignature:
    """
    Launcher-specific clues extracted from a command line.

    Attributes:
        launcher: Launcher family ("steam", "heroic", "lutris", "epic", or "generic").
        env_keys: Environment variable name to match in ``/proc/<pid>/environ``
            (e.g. ``{"SteamAppId": "802880"}``).
        cmdline_tokens: Substrings to match (case-insensitive) in ``/proc/<pid>/cmdline``
            (e.g. ``[".exe", "game.exe"]``).
        exclude_classes: WM_CLASS values that belong to the launcher client itself and
            must not be picked up as the game window (exact, case-insensitive).
    """

    launcher: str = "generic"
    env_keys: Dict[str, str] = field(default_factory=dict)
    cmdline_tokens: List[str] = field(default_factory=list)
    exclude_classes: List[str] = field(default_factory=list)
    target_wm_classes: List[str] = field(default_factory=list)

    def has_specific_target(self) -> bool:
        """True if the signature pins down a particular app."""
        return bool(self.env_keys or self.target_wm_classes)

    def is_launcher_context(self) -> bool:
        """True when the spawned process may be hosting a running game."""
        if self.launcher in ("steam", "heroic", "lutris", "epic", "umu", "wine"):
            return True
        return any(t.lower().endswith(".exe") for t in self.cmdline_tokens)


_STEAM_URL_RE = re.compile(r"steam://rungameid/(\d+)", re.IGNORECASE)
_STEAM_APPLAUNCH_RE = re.compile(r"^(?:-applaunch|--applaunch)\s+(\d+)$")
_STEAM_REAPER_APPID_RE = re.compile(r"\bAppId=(\d+)\b", re.IGNORECASE)
_HEROIC_URL_RE = re.compile(r"heroic://launch/([^\s]+)", re.IGNORECASE)
_LUTRIS_URL_RE = re.compile(r"lutris:rungame/([^\s]+)", re.IGNORECASE)
_EPIC_URL_RE = re.compile(r"com\.epicgames\.launcher://apps/([^\s?]+)", re.IGNORECASE)
_LAUNCHER_EXE_RE = re.compile(
    r"^(launcher|setup|config|install|installer|unins\d*|uninstall|uninstaller|start|boot)\.exe$",
    re.IGNORECASE,
)

_STEAM_CONTEXT_NAMES: Set[str] = {
    "steam",
    "steam-launch-wrapper",
    "reaper",
    "proton",
    "pressure-vessel",
    "_v2-entry-point",
}
_WINE_BASENAMES: Set[str] = {"wine", "wine64", "wine-preloader", "wine64-preloader"}
_WINE_IDENTITY_VARS: Tuple[str, ...] = ("HEROIC_APP_NAME", "WINEPREFIX")
_PROTON_IDENTITY_VARS: Tuple[str, ...] = (
    "HEROIC_APP_NAME",
    "WINEPREFIX",
    "STEAM_COMPAT_DATA_PATH",
    "PROTONPATH",
)


def _collect_env_keys(vars: Sequence[str]) -> Dict[str, str]:
    """Return non-empty env vars from the current process environment."""
    result: Dict[str, str] = {}
    for var in vars:
        value = os.environ.get(var)
        if value:
            result[var] = value
    return result


def looks_like_steam_context(program: Sequence[str]) -> bool:
    """Return True if the command plausibly belongs to a Steam launch."""
    if not program:
        return False
    basename = program[0].rsplit("/", 1)[-1].lower()
    if basename in _STEAM_CONTEXT_NAMES:
        return True
    return any(
        marker in arg.lower()
        for arg in program
        for marker in (
            "steamrt",
            "steamapps",
            "compatibilitytools.d",
            "steam-launch-wrapper",
        )
    )


def _extract_steam_appid(program: Sequence[str]) -> Optional[str]:
    """Extract a Steam AppID from any known command-line form."""
    joined = " ".join(program)
    m = _STEAM_URL_RE.search(joined)
    if m:
        return m.group(1)
    m = _STEAM_REAPER_APPID_RE.search(joined)
    if m:
        return m.group(1)
    for i, arg in enumerate(program):
        if arg in ("-applaunch", "--applaunch") and i + 1 < len(program):
            candidate = program[i + 1]
            if candidate.isdigit():
                return candidate
    for arg in program:
        m = _STEAM_APPLAUNCH_RE.match(arg)
        if m:
            return m.group(1)

    return None


def _steam_signature_with_appid(app_id: str) -> LaunchSignature:
    """Build the canonical Steam signature for a specific game."""
    return LaunchSignature(
        launcher="steam",
        env_keys={"SteamAppId": app_id, "SteamGameId": app_id},
        cmdline_tokens=[f"steam_app_{app_id}"],
        exclude_classes=["steam", "steamwebhelper"],
        target_wm_classes=[f"steam_app_{app_id}"],
    )


def _heroic_signature(joined: str) -> LaunchSignature:
    app_name: Optional[str] = None
    m = _HEROIC_URL_RE.search(joined)
    if m:
        app_name = unquote(m.group(1))
    return LaunchSignature(
        launcher="heroic",
        cmdline_tokens=[app_name] if app_name else [],
        exclude_classes=["heroic"],
    )


def _umu_signature(program: Sequence[str]) -> LaunchSignature:
    """Build a signature for a game launched through UMU/Heroic."""
    gameid = os.environ.get("GAMEID")
    target_classes: List[str] = ["steam_proton", "steam_app_default"]
    if gameid and gameid not in ("default", "0"):
        target_classes.append(f"steam_app_{gameid}")
    cmd_tokens = [
        arg.rsplit("/", 1)[-1] for arg in program if arg.lower().endswith(".exe")
    ]
    return LaunchSignature(
        launcher="umu",
        env_keys=_collect_env_keys(_PROTON_IDENTITY_VARS),
        cmdline_tokens=cmd_tokens,
        target_wm_classes=target_classes,
    )


def _lutris_signature(joined: str) -> LaunchSignature:
    slug: Optional[str] = None
    m = _LUTRIS_URL_RE.search(joined)
    if m:
        slug = unquote(m.group(1))
    return LaunchSignature(
        launcher="lutris",
        cmdline_tokens=[slug] if slug else [],
        exclude_classes=["lutris"],
    )


def _epic_signature(joined: str) -> LaunchSignature:
    app_name: Optional[str] = None
    m = _EPIC_URL_RE.search(joined)
    if m:
        app_name = unquote(m.group(1))
    return LaunchSignature(
        launcher="epic",
        cmdline_tokens=[app_name] if app_name else [],
        exclude_classes=["epicgameslauncher"],
    )


def _wine_signature(program: Sequence[str]) -> LaunchSignature:
    """Build a signature for a direct Wine launch."""
    exe_tokens: List[str] = [
        arg.rsplit("/", 1)[-1] for arg in program if arg.lower().endswith(".exe")
    ]
    game_exe_tokens: List[str] = [
        t for t in exe_tokens if not _LAUNCHER_EXE_RE.match(t)
    ]
    target_classes: List[str] = list(game_exe_tokens)
    target_classes.extend(["steam_proton", "steam_app_default"])
    wine_wmclass = os.environ.get("WINE_WMCLASS")
    if wine_wmclass:
        target_classes.append(wine_wmclass)
    return LaunchSignature(
        launcher="wine",
        env_keys=_collect_env_keys(_WINE_IDENTITY_VARS),
        cmdline_tokens=exe_tokens,
        target_wm_classes=target_classes,
    )


def _generic_signature(program: Sequence[str]) -> LaunchSignature:
    tokens = [arg.rsplit("/", 1)[-1] for arg in program if arg.lower().endswith(".exe")]
    return LaunchSignature(
        launcher="generic", cmdline_tokens=tokens, target_wm_classes=tokens
    )


def extract_signature(program: Sequence[str]) -> LaunchSignature:
    """Return a :class:`LaunchSignature` describing how program launches."""
    if not program:
        return LaunchSignature()

    exe_basename = program[0].rsplit("/", 1)[-1].lower()
    joined = " ".join(program)
    basenames = {arg.rsplit("/", 1)[-1].lower() for arg in program}

    if basenames & _WINE_BASENAMES:
        return _wine_signature(program)
    if "umu_run.py" in joined:
        return _umu_signature(program)
    if "steam://" in joined or looks_like_steam_context(program):
        app_id = _extract_steam_appid(program)
        if app_id is not None:
            return _steam_signature_with_appid(app_id)
        if exe_basename == "steam":
            return LaunchSignature(launcher="steam")
    if exe_basename == "heroic" or "heroic://" in joined:
        return _heroic_signature(joined)
    if exe_basename == "lutris" or "lutris:" in joined:
        return _lutris_signature(joined)
    if exe_basename in ("legendary", "epic") or "com.epicgames.launcher" in joined:
        return _epic_signature(joined)

    return _generic_signature(program)
