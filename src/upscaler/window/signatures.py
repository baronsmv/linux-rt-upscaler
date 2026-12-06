from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence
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
        """True if the signature pins down a particular app.

        When False (e.g. ``upscale steam`` with no ``rungameid``), the
        user probably wants to upscale the client itself, so baseline
        window filtering must not be applied.
        """
        return bool(self.env_keys or self.cmdline_tokens)


_STEAM_URL_RE = re.compile(r"steam://rungameid/(\d+)", re.IGNORECASE)
_STEAM_APPLAUNCH_RE = re.compile(r"^(?:-applaunch|--applaunch)\s+(\d+)$")
_HEROIC_URL_RE = re.compile(r"heroic://launch/([^\s]+)", re.IGNORECASE)
_LUTRIS_URL_RE = re.compile(r"lutris:rungame/([^\s]+)", re.IGNORECASE)
_EPIC_URL_RE = re.compile(r"com\.epicgames\.launcher://apps/([^\s?]+)", re.IGNORECASE)


def extract_signature(program: Sequence[str]) -> LaunchSignature:
    """Return a :class:`LaunchSignature` describing how program launches."""
    if not program:
        return LaunchSignature()

    exe = program[0]
    exe_basename = exe.rsplit("/", 1)[-1].lower()
    joined = " ".join(program)

    if exe_basename == "steam" or "steam://" in joined:
        return _steam_signature(program, joined)
    if exe_basename == "heroic" or "heroic://" in joined:
        return _heroic_signature(joined)
    if exe_basename == "lutris" or "lutris:" in joined:
        return _lutris_signature(joined)
    if exe_basename in ("legendary", "epic") or "com.epicgames.launcher" in joined:
        return _epic_signature(joined)

    return _generic_signature(program)


def _steam_signature(program: Sequence[str], joined: str) -> LaunchSignature:
    app_id: Optional[str] = None
    for i, arg in enumerate(program):
        m = _STEAM_APPLAUNCH_RE.match(arg)
        if m:
            app_id = m.group(1)
            break
        if arg in ("-applaunch", "--applaunch") and i + 1 < len(program):
            candidate = program[i + 1]
            if candidate.isdigit():
                app_id = candidate
                break
    if app_id is None:
        m = _STEAM_URL_RE.search(joined)
        if m:
            app_id = m.group(1)
    if app_id is None:
        return LaunchSignature(launcher="steam")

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


def _generic_signature(program: Sequence[str]) -> LaunchSignature:
    tokens = [arg.rsplit("/", 1)[-1] for arg in program if arg.lower().endswith(".exe")]
    return LaunchSignature(launcher="generic", cmdline_tokens=tokens)
