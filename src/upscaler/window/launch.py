from __future__ import annotations

import logging
import os
import subprocess
import time
from typing import Dict, List, Optional, Sequence, Set, Tuple

from xcffib import Connection

from .connection import open_xcb_connection, close_xcb_connection
from .discovery import get_all_descendant_pids
from .info import (
    AtomCache,
    WindowInfo,
    get_window_class,
    get_window_pid,
    is_application_window,
    is_viewable,
    iter_client_windows,
    window_info_from_handle,
)
from .signatures import (
    LaunchSignature,
    LAUNCHER_EXE_RE,
    extract_signature,
    looks_like_steam_context,
)
from ..env import get_steam_overlay_env
from ..utils import WindowNotFound

logger = logging.getLogger(__name__)


def _snapshot_viewable_windows(conn: Connection, atoms: AtomCache) -> Set[int]:
    """Return the set of window IDs currently mapped and viewable."""
    return {w for w in iter_client_windows(conn, atoms) if is_viewable(conn, w)}


def _scan_pid_tree_once(
    conn: Connection,
    atoms: AtomCache,
    root_pid: int,
    baseline: Set[int],
    exclude_classes: Sequence[str] = (),
) -> Optional[WindowInfo]:
    """Find a viewable window whose ``_NET_WM_PID`` is a descendant of root_pid."""
    tree = get_all_descendant_pids(root_pid)
    if not tree:
        return None

    exclude_lower = {c.lower() for c in exclude_classes}
    for win in iter_client_windows(conn, atoms):
        if win in baseline or not is_viewable(conn, win):
            continue
        if get_window_pid(conn, win, atoms) not in tree:
            continue
        if exclude_lower:
            _class = get_window_class(conn, win, atoms)
            if _class:
                inst_l, cls_l = _class[0].lower(), _class[1].lower()
                if inst_l in exclude_lower or cls_l in exclude_lower:
                    continue
        info = window_info_from_handle(conn, win, atoms)
        if info is not None:
            return info
    return None


def _find_pids_by_signature(sig: LaunchSignature, exclude_pids: Set[int]) -> List[int]:
    """Return PIDs matching sig, the newest first."""
    env_needles: List[bytes] = [
        f"{k}={v}".encode("utf-8", "ignore") for k, v in sig.env_keys.items()
    ]
    cmd_needles: List[bytes] = [
        t.lower().encode("utf-8", "ignore") for t in sig.cmdline_tokens if t
    ]
    if not env_needles and not cmd_needles:
        return []

    matches: List[Tuple[int, int]] = []
    try:
        pid_entries = os.listdir("/proc")
    except OSError:
        return []

    for pid_str in pid_entries:
        if not pid_str.isdigit():
            continue
        pid = int(pid_str)
        if pid in exclude_pids:
            continue
        try:
            matched: bool = False
            if env_needles:
                try:
                    env = open(f"/proc/{pid}/environ", "rb").read()
                except (FileNotFoundError, ProcessLookupError):
                    continue
                if any(n in env for n in env_needles):
                    matched = True
            if not matched and cmd_needles:
                try:
                    cmd = open(f"/proc/{pid}/cmdline", "rb").read().lower()
                except (FileNotFoundError, ProcessLookupError):
                    continue
                if any(n in cmd for n in cmd_needles):
                    matched = True
            if not matched:
                continue

            start_time = 0
            try:
                with open(f"/proc/{pid}/stat", "rb") as f:
                    stat = f.read()
                close_parent = stat.rfind(b")")
                if close_parent >= 0:
                    fields = stat[close_parent + 2 :].split(b" ")
                    start_time = int(fields[19])
            except (FileNotFoundError, ValueError, IndexError):
                pass
            matches.append((start_time, pid))
        except PermissionError:
            continue

    matches.sort(reverse=True)
    result = [pid for _, pid in matches]
    if result:
        logger.debug("Phase B scan: found=%d %s", len(result), result[:5])
    return result


def _scan_for_new_window(
    conn: Connection,
    atoms: AtomCache,
    baseline: Set[int],
    signature: LaunchSignature,
    class_hint: Optional[str],
    target_pids: Set[int],
) -> Optional[WindowInfo]:
    """Return a window that matches the launch signature."""
    exclude_lower = {c.lower() for c in signature.exclude_classes}
    hint_lower = class_hint.lower() if class_hint else None
    target_classes = {c.lower() for c in signature.target_wm_classes}

    # --- Specific-target mode: positive match only ---------------------
    if signature.has_specific_target():
        fallback_win: Optional[int] = None
        for win in iter_client_windows(conn, atoms):
            if not is_viewable(conn, win):
                continue
            _class = get_window_class(conn, win, atoms)
            inst_lower = _class[0].lower() if _class else ""
            cls_lower = _class[1].lower() if _class else ""

            # Primary targets
            if target_classes and (
                inst_lower in target_classes or cls_lower in target_classes
            ):
                info = window_info_from_handle(conn, win, atoms)
                if info:
                    return info
            if target_pids:
                win_pid = get_window_pid(conn, win, atoms)
                if win_pid in target_pids:
                    if signature.launcher == "wine" and (
                        LAUNCHER_EXE_RE.match(cls_lower)
                        or LAUNCHER_EXE_RE.match(inst_lower)
                    ):
                        continue
                    info = window_info_from_handle(conn, win, atoms)
                    if info:
                        logger.debug("Phase B hit (pid=%d): '%s'", win_pid, info.title)
                        return info

            # Wine fallback
            if (
                fallback_win is None
                and signature.launcher == "wine"
                and win not in baseline
                and (cls_lower.endswith(".exe") or inst_lower.endswith(".exe"))
                and not LAUNCHER_EXE_RE.match(cls_lower)
                and not LAUNCHER_EXE_RE.match(inst_lower)
                and not (
                    exclude_lower
                    and (inst_lower in exclude_lower or cls_lower in exclude_lower)
                )
            ):
                fallback_win = win

        if fallback_win is not None:
            info = window_info_from_handle(conn, fallback_win, atoms)
            if info:
                logger.debug(
                    "Phase C/D fallback (.exe class): '%s' (%dx%d)",
                    info.title,
                    info.width,
                    info.height,
                )
                return info
        return None

    # --- Generic mode: new-window diff + optional class hint -----------
    new_win: Optional[int] = None
    hint_win: Optional[int] = None
    for win in iter_client_windows(conn, atoms):
        if not is_viewable(conn, win):
            continue
        is_baseline = win in baseline
        _class = get_window_class(conn, win, atoms)
        inst_lower = _class[0].lower() if _class else ""
        cls_lower = _class[1].lower() if _class else ""

        if (
            new_win is None
            and not is_baseline
            and is_application_window(conn, win, atoms)
            and not (
                exclude_lower
                and (inst_lower in exclude_lower or cls_lower in exclude_lower)
            )
        ):
            new_win = win

        if hint_win is None and hint_lower:
            if is_baseline:
                continue
            if exclude_lower and (
                inst_lower in exclude_lower or cls_lower in exclude_lower
            ):
                continue
            if hint_lower in inst_lower or hint_lower in cls_lower:
                hint_win = win

        if new_win is not None and (hint_win is not None or not hint_lower):
            break

    target = new_win if new_win is not None else hint_win
    return window_info_from_handle(conn, target, atoms) if target else None


def _safe_terminate(proc: subprocess.Popen, timeout: float = 3.0) -> None:
    """Terminate a spawned process, tolerating an already-exited child."""
    if proc.poll() is not None:
        return
    try:
        proc.terminate()
        proc.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        logger.warning(
            "Process %d did not exit within %.1fs, sending SIGKILL",
            proc.pid,
            timeout,
        )
        try:
            proc.kill()
            proc.wait(timeout=timeout)
        except (ProcessLookupError, subprocess.TimeoutExpired):
            pass


def _detect_launcher_env_signature() -> Optional[LaunchSignature]:
    """Detect a launcher context from environment variables."""
    app_id = os.environ.get("SteamAppId") or os.environ.get("SteamGameId")
    if not app_id or not app_id.isdigit():
        return None
    logger.debug("Detected Steam environment: SteamAppId=%s", app_id)
    return LaunchSignature(
        launcher="steam",
        env_keys={"SteamAppId": app_id, "SteamGameId": app_id},
        cmdline_tokens=[f"steam_app_{app_id}"],
        exclude_classes=["steam", "steamwebhelper"],
        target_wm_classes=[f"steam_app_{app_id}"],
    )


def launch_and_find_window(
    program: List[str],
    class_hint: Optional[str] = None,
    total_timeout: Optional[float] = 60,
    env: Optional[Dict[str, str]] = None,
) -> Tuple[WindowInfo, subprocess.Popen]:
    """
    Launch a program and locate the window it produces.

    Runs a fixed phased strategy designed to survive launchers that
    hand off to a long-running client process (Steam, Heroic, Lutris,
    Epic) or fork a Wine/Proton wrapper:

    * **Phase A** — bounded process-tree scan of the spawned PID
      (native apps and Wine wrappers that ``exec`` the game directly).
      Windows whose WM_CLASS matches the launcher's own UI classes
      (``signature.exclude_classes``) are skipped.
    * **Phase B** — ``/proc`` scan for the launcher signature
      (``SteamAppId``, ``.exe`` path, launch slug, …), newest match first.
    * **Phase C** — new-window diff against a **baseline snapshot taken
      before spawn**, excluding the launcher client's window classes.
    * **Phase D** — WM_CLASS hint. Baseline windows are excluded when the
      signature pins down a specific target, and allowed otherwise (so
      ``upscale firefox`` still attaches to the running Firefox).

    Args:
        program: Full command line (``["steam", "steam://rungameid/…"]``).
        class_hint: WM_CLASS substring for Phase D. Defaults to the
            basename of ``program[0]``.
        total_timeout: Overall deadline. ``None`` is treated as 60 s.
        env: Optional mapping of environment variables for the launched
            process.

    Returns:
        ``(WindowInfo, Popen)`` on success.

    Raises:
        WindowNotFound: If no matching window appears within
            *total_timeout*, or the program fails to launch. When the
            spawned command looks like a game launcher (Steam, Heroic,
            Lutris, Epic, UMU, or ``wine game.exe``), the launched
            process is not terminated on timeout, so the user's game
            is preserved and can be attached later with
            ``upscale --target-title``.
    """
    if not program:
        raise WindowNotFound("No program specified.")
    if total_timeout is None:
        total_timeout = 60.0

    signature = extract_signature(program)
    logger.debug(
        "Signature: launcher=%s, env_keys=%s, cmdline_tokens=%s, target_wm_classes=%s",
        signature.launcher,
        signature.env_keys,
        signature.cmdline_tokens,
        signature.target_wm_classes,
    )

    if (
        signature.launcher == "generic"
        and not signature.target_wm_classes
        and looks_like_steam_context(program)
    ):
        env_sig = _detect_launcher_env_signature()
        if env_sig is not None:
            logger.debug(
                "Merging env-based Steam signature (SteamAppId=%s) with "
                "cmdline .exe tokens %s",
                env_sig.env_keys.get("SteamAppId"),
                signature.cmdline_tokens,
            )
            signature = LaunchSignature(
                launcher="steam",
                env_keys=env_sig.env_keys,
                cmdline_tokens=list(
                    dict.fromkeys(signature.cmdline_tokens + env_sig.cmdline_tokens)
                ),
                exclude_classes=env_sig.exclude_classes,
                target_wm_classes=env_sig.target_wm_classes,
            )

    conn = open_xcb_connection()
    if conn is None:
        raise WindowNotFound("Failed to open XCB connection for window search")

    try:
        atoms = AtomCache(conn)
        baseline = _snapshot_viewable_windows(conn, atoms)
        logger.debug(
            "Launch signature: launcher=%s, specific=%s, baseline=%d windows",
            signature.launcher,
            signature.has_specific_target(),
            len(baseline),
        )

        if class_hint is None:
            class_hint = os.path.basename(program[0])
        if env is None:
            env = os.environ.copy()
            for key, value in get_steam_overlay_env().items():
                if value is not None:
                    env[key] = value
                else:
                    env.pop(key, None)

        logger.info("Launching: %s", " ".join(program))
        try:
            proc = subprocess.Popen(program, env=env)
        except OSError as e:
            raise WindowNotFound(f"Failed to launch {program[0]!r}: {e}") from e
        proc.upscale_launcher_context = signature.is_launcher_context()  # type: ignore

        try:
            # Iterative method, bounded by total_timeout
            overall_deadline = time.monotonic() + total_timeout
            exclude_pids = {os.getpid(), proc.pid}
            candidate_pids: List[int] = []
            known_pids: Set[int] = set()
            last_sig_scan = 0.0
            sig_scan_interval = 0.5
            last_tree_scan = 0.0
            tree_scan_interval = 0.5

            while time.monotonic() < overall_deadline:
                now = time.monotonic()

                # Process-tree scan (throttled)
                if proc.poll() is None and now - last_tree_scan >= tree_scan_interval:
                    last_tree_scan = now
                    win = _scan_pid_tree_once(
                        conn,
                        atoms,
                        proc.pid,
                        baseline,
                        exclude_classes=signature.exclude_classes,
                    )
                    if win is not None:
                        logger.debug(
                            "Phase A hit: '%s' (%dx%d)",
                            win.title,
                            win.width,
                            win.height,
                        )
                        return win, proc

                # Signature-based /proc scan
                if signature.has_specific_target():
                    if now - last_sig_scan >= sig_scan_interval:
                        last_sig_scan = now
                        new_pids: List[int] = []
                        for pid in _find_pids_by_signature(signature, exclude_pids):
                            if pid not in known_pids:
                                known_pids.add(pid)
                                candidate_pids.append(pid)
                                for child in get_all_descendant_pids(pid):
                                    if child not in known_pids:
                                        known_pids.add(child)
                                        candidate_pids.append(child)
                                new_pids.append(pid)
                        if new_pids:
                            sig_scan_interval = 2.0
                            logger.debug(
                                "Phase B: added %d new candidates %s (total %d)",
                                len(new_pids),
                                new_pids,
                                len(candidate_pids),
                            )

                # New-window diff and class hint
                win = _scan_for_new_window(
                    conn, atoms, baseline, signature, class_hint, set(candidate_pids)
                )
                if win is not None:
                    logger.debug(
                        "Phase C/D hit: '%s' (%dx%d)", win.title, win.width, win.height
                    )
                    return win, proc

                time.sleep(0.2)

            raise WindowNotFound(
                f"No matching window appeared within {total_timeout:.0f}s "
                f"(launcher={signature.launcher})."
            )

        except WindowNotFound:
            if signature.is_launcher_context():
                logger.warning(
                    "No matching window appeared within %.0fs "
                    "(launcher=%s). The game may still be starting. "
                    "upscale is exiting without attaching, while the "
                    "launched process will continue running.\n\n"
                    "To attach once the game window is visible:\n"
                    '  upscale --target-title "<game title>"\n'
                    "To extend the initial wait:\n"
                    "  upscale --total-timeout SECONDS -- %s",
                    total_timeout,
                    signature.launcher,
                    " ".join(program),
                )
            else:
                logger.error(
                    "No matching window appeared within %.0fs "
                    "(launcher=%s). Terminating the launched process "
                    "(PID %d).",
                    total_timeout,
                    signature.launcher,
                    proc.pid,
                )
                _safe_terminate(proc)
            raise
        except Exception as e:
            if not signature.is_launcher_context():
                _safe_terminate(proc)
            raise WindowNotFound(f"Failed to find window for program: {e}") from e

    finally:
        close_xcb_connection(conn)
        logger.debug("Closed XCB connection after window search")
