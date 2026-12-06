from __future__ import annotations

import logging
import os
import re
import shutil
import struct
import subprocess
import time
from typing import Any, Callable, List, Optional, Tuple, Set, TYPE_CHECKING

import xcffib
from xcffib.xproto import Window

from .connection import close_xcb_connection, open_xcb_connection
from .info import (
    AtomCache,
    WindowInfo,
    enumerate_all_windows,
    get_window_class,
    get_window_geometry,
    get_window_name,
    get_window_pid,
    is_application_window,
    is_viewable,
)
from .signatures import LaunchSignature, extract_signature
from ..utils import WindowNotFound

if TYPE_CHECKING:
    from ..config import Config

logger = logging.getLogger(__name__)


def list_windows(
    conn: Optional[xcffib.Connection] = None,
    sort_by: Optional[Callable[[WindowInfo], Any]] = lambda w: (w.title or "").lower(),
) -> List[WindowInfo]:
    """
    Enumerate all visible application windows using _NET_CLIENT_LIST.

    If *conn* is provided, it is used directly and **not** closed.
    Otherwise, a temporary connection is opened and closed.

    Returns:
        List of WindowInfo objects for windows that are considered application
        windows (by size, type, and class). Returns empty list on failure.
    """
    logger.debug("Starting window enumeration")
    own_conn = False
    if conn is None:
        conn = open_xcb_connection()
        if not conn:
            logger.error("Cannot open XCB connection for window enumeration")
            return []
        own_conn = True

    atoms = AtomCache(conn)
    root = conn.get_setup().roots[0].root

    # Get top-level client windows via EWMH _NET_CLIENT_LIST
    cookie = conn.core.GetProperty(
        False, root, atoms.get("_NET_CLIENT_LIST"), xcffib.xproto.Atom.WINDOW, 0, 1024
    )
    reply = cookie.reply()
    if reply and reply.value_len:
        # Unpack the list of window IDs
        data = reply.value.buf()
        window_ids = list(struct.unpack(f"<{len(data)//4}I", data))
        windows = window_ids
    else:
        logger.warning(
            "No _NET_CLIENT_LIST property; falling back to recursive enumeration"
        )
        windows = enumerate_all_windows(conn)

    result: List[WindowInfo] = []
    for win in windows:
        try:
            if not is_application_window(conn, win, atoms):
                continue

            name = get_window_name(conn, win, atoms)
            if not name:
                continue

            geom = get_window_geometry(conn, win)
            if geom is None:
                continue
            _, _, w, h = geom
            result.append(WindowInfo(win, w, h, name))
            logger.debug(f"Found application window: {name} ({w}x{h})")
        except Exception as e:
            logger.debug(f"Error processing window {win}: {e}")

    if own_conn:
        close_xcb_connection(conn)

    if sort_by:
        result.sort(key=sort_by)

    logger.debug(f"Enumeration complete, found {len(result)} windows")
    return result


def get_active_window() -> Optional[WindowInfo]:
    """
    Return WindowInfo for the currently active (focused) window.

    Returns:
        WindowInfo object if an active window exists and is valid,
        otherwise None.
    """
    conn = open_xcb_connection()
    if not conn:
        logger.error("Cannot open XCB connection to get active window")
        return None

    try:
        atoms = AtomCache(conn)
        root = conn.get_setup().roots[0].root

        cookie = conn.core.GetProperty(
            False,
            root,
            atoms.get("_NET_ACTIVE_WINDOW"),
            xcffib.xproto.Atom.WINDOW,
            0,
            1,
        )
        reply = cookie.reply()
        if not reply or not reply.value_len:
            return None

        active_win = reply.value.to_atoms()[0]
        if active_win == 0:
            return None

        geom = get_window_geometry(conn, active_win)
        if geom is None:
            return None
        _, _, w, h = geom

        name = get_window_name(conn, active_win, atoms) or "unknown"
        return WindowInfo(active_win, w, h, name)
    except Exception as e:
        logger.error(f"Failed to get active window: {e}")
        return None
    finally:
        close_xcb_connection(conn)


def _get_all_descendant_pids(pid: int) -> Set[int]:
    """Return a set containing *pid* and all its descendant PIDs (recursively)."""
    pids = {pid}
    try:
        with open(f"/proc/{pid}/children", "r") as f:
            children = f.read().strip().split()
    except (FileNotFoundError, ProcessLookupError):
        return pids
    for child_pid_str in children:
        try:
            child_pid = int(child_pid_str)
        except ValueError:
            continue
        pids.update(_get_all_descendant_pids(child_pid))
    return pids


def find_window_by_pid(
    pid: int,
    pid_timeout: float = 5,
    class_hint: Optional[str] = None,
    class_timeout: float = 5,
    total_timeout: Optional[float] = 60,
    starting_phase: int = 1,
) -> WindowInfo:
    """
    Locate a window by process ID (and optionally by class hint) using a two-phase search.

    The search alternates between:
      1. Phase 1: look for windows whose PID matches the process tree,
         and optionally also check the class hint.
      2. Phase 2: if a class hint is given, look purely by class hint
         (ignoring PID) for `class_timeout` seconds.

    Phases repeat until a window is found or `total_timeout` expires.

    Args:
        pid: Process ID of the launched program.
        pid_timeout: Seconds to spend in phase 1 before switching to phase 2.
        class_hint: Optional string to match against WM_CLASS (instance or class).
        class_timeout: Seconds to spend in phase 2 before switching back.
        total_timeout: Maximum total search time. If None, no total timeout.
        starting_phase: 1 for PID+class first, 2 for pure class first.

    Returns:
        WindowInfo as soon as a matching, viewable window is found.

    Raises:
        TimeoutError: If no matching window appears within the total timeout.
    """
    # Gather all PIDs in the process tree
    try:
        os.kill(pid, 0)
        pids = _get_all_descendant_pids(pid)
        logger.debug(f"Process tree for PID {pid}: {pids}")
    except (ProcessLookupError, FileNotFoundError):
        logger.warning(f"Process {pid} not found; using only the provided PID")
        pids = {pid}

    class_hint_lower = class_hint.lower() if class_hint else None
    phase = starting_phase  # 1 = PID+class, 2 = pure class
    overall_start = time.time()

    def check_total_timeout() -> None:
        if total_timeout is not None and (time.time() - overall_start) > total_timeout:
            raise WindowNotFound(
                f"No matching window found within total timeout of {total_timeout} seconds"
            )

    # Single XCB connection for the entire search (more efficient)
    conn = open_xcb_connection()
    if not conn:
        raise WindowNotFound("Failed to open XCB connection for window search")
    atoms = AtomCache(conn)

    try:
        while True:
            check_total_timeout()
            phase_start = time.time()

            if phase == 1:
                logger.debug(f"Phase 1: Trying PID+class for {pid_timeout} seconds.")
                while time.time() - phase_start < pid_timeout:
                    check_total_timeout()
                    windows = enumerate_all_windows(conn)
                    for win in windows:
                        if not is_viewable(conn, win):
                            continue

                        # PID check
                        win_pid = get_window_pid(conn, win, atoms)
                        if win_pid is None or win_pid not in pids:
                            continue

                        # Optional class check (if hint provided)
                        if class_hint_lower:
                            klass_tuple = get_window_class(conn, win, atoms)
                            if not klass_tuple:
                                continue
                            instance, cls = klass_tuple
                            if not (
                                class_hint_lower in instance.lower()
                                or class_hint_lower in cls.lower()
                            ):
                                continue

                        # Match found
                        geom = get_window_geometry(conn, win)
                        if geom is None:
                            continue
                        _, _, w, h = geom
                        name = get_window_name(conn, win, atoms) or "unknown"
                        logger.debug(f"Found window in phase 1: {name}")
                        return WindowInfo(win, w, h, name)

                    time.sleep(0.2)

                # Phase 1 timed out
                if class_hint_lower:
                    phase = 2
                    logger.debug(
                        "Phase 1 timed out, switching to phase 2 (pure class search)"
                    )
                else:
                    logger.debug(
                        "Phase 1 timed out, restarting (no class hint available)"
                    )

            else:  # phase == 2
                logger.debug(
                    f"Phase 2: Trying pure class hint for {class_timeout} seconds"
                )
                while time.time() - phase_start < class_timeout:
                    check_total_timeout()
                    windows = enumerate_all_windows(conn)
                    for win in windows:
                        if not is_viewable(conn, win):
                            continue

                        if class_hint_lower:
                            klass_tuple = get_window_class(conn, win, atoms)
                            if not klass_tuple:
                                continue
                            instance, cls = klass_tuple
                            if not (
                                class_hint_lower in instance.lower()
                                or class_hint_lower in cls.lower()
                            ):
                                continue

                            geom = get_window_geometry(conn, win)
                            if geom is None:
                                continue
                            _, _, w, h = geom
                            name = get_window_name(conn, win, atoms) or "unknown"
                            logger.debug(f"Found window in phase 2: {name}")
                            return WindowInfo(win, w, h, name)

                    time.sleep(0.2)

                # Phase 2 timed out - go back to phase 1
                logger.debug("Phase 2 timed out, restarting phase 1")
                phase = 1

    finally:
        close_xcb_connection(conn)
        logger.debug("Closed XCB connection after window search")


def find_window_by_title(
    contains: Optional[str] = None,
    regex: Optional[str] = None,
) -> Optional[WindowInfo]:
    """Return the first visible window meeting the strongest criterion provided.

    Priority: regex > contains.
    """
    windows = list_windows()
    if not windows:
        return None

    if regex:
        pattern = re.compile(regex, re.IGNORECASE)
        for win in windows:
            if pattern.search(win.title):
                return win
        return None

    if contains:
        contains_lower = contains.lower()
        for win in windows:
            if contains_lower in win.title.lower():
                return win
        return None

    return None


def _iter_candidate_windows(conn: xcffib.Connection, atoms: AtomCache) -> List[int]:
    """Return candidate top-level windows via EWMH ``_NET_CLIENT_LIST``."""
    try:
        root = conn.get_setup().roots[0].root
        cookie = conn.core.GetProperty(
            False,
            root,
            atoms.get("_NET_CLIENT_LIST"),
            xcffib.xproto.Atom.WINDOW,
            0,
            2048,
        )
        reply = cookie.reply()
        if reply and reply.value_len:
            data = reply.value.buf()
            return list(struct.unpack(f"<{len(data)//4}I", data))
    except Exception as e:
        logger.debug("_NET_CLIENT_LIST lookup failed (%s); falling back", e)
    return enumerate_all_windows(conn)


def _snapshot_viewable_windows(conn: xcffib.Connection, atoms: AtomCache) -> Set[int]:
    """Return the set of window IDs currently mapped and viewable."""
    return {w for w in _iter_candidate_windows(conn, atoms) if is_viewable(conn, w)}


def _window_info_from_handle(
    conn: xcffib.Connection, win: int, atoms: AtomCache
) -> Optional[WindowInfo]:
    """Build a :class:`WindowInfo` from a window ID, or ``None`` on failure."""
    geom = get_window_geometry(conn, win)
    if geom is None:
        return None
    _, _, w, h = geom
    name = get_window_name(conn, win, atoms) or "unknown"
    return WindowInfo(win, w, h, name)


def _scan_pid_tree_once(
    conn: xcffib.Connection, atoms: AtomCache, root_pid: int, baseline: Set[int]
) -> Optional[WindowInfo]:
    """Find a viewable window whose ``_NET_WM_PID`` is a descendant of root_pid."""
    tree = _get_all_descendant_pids(root_pid)
    if not tree:
        return None
    for win in _iter_candidate_windows(conn, atoms):
        if win in baseline or not is_viewable(conn, win):
            continue
        if get_window_pid(conn, win, atoms) in tree:
            info = _window_info_from_handle(conn, win, atoms)
            if info is not None:
                return info
    return None


def _find_pids_by_signature(sig: LaunchSignature, exclude_pids: Set[int]) -> List[int]:
    """Return PIDs matching sig, the newest first."""
    env_needles = [
        f"{k}={v}".encode("utf-8", "ignore") for k, v in sig.env_keys.items()
    ]
    cmd_needles = [t.lower().encode("utf-8", "ignore") for t in sig.cmdline_tokens if t]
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
            if env_needles:
                try:
                    env = open(f"/proc/{pid}/environ", "rb").read()
                except (FileNotFoundError, ProcessLookupError):
                    continue
                if not any(n in env for n in env_needles):
                    continue
            if cmd_needles:
                try:
                    cmd = open(f"/proc/{pid}/cmdline", "rb").read().lower()
                except (FileNotFoundError, ProcessLookupError):
                    continue
                if not any(n in cmd for n in cmd_needles):
                    continue

            try:
                with open(f"/proc/{pid}/stat", "rb") as f:
                    stat = f.read()
                close_paren = stat.rfind(b")")
                if close_paren >= 0:
                    fields = stat[close_paren + 2 :].split(b" ")
                    starttime = int(fields[19])
                else:
                    starttime = 0
            except (FileNotFoundError, ValueError, IndexError):
                starttime = 0
            matches.append((starttime, pid))
        except PermissionError:
            continue

    matches.sort(reverse=True)
    return [pid for _, pid in matches]


def _find_window_for_pid(
    conn: xcffib.Connection, atoms: AtomCache, pid: int, baseline: Set[int]
) -> Optional[WindowInfo]:
    """One-shot lookup: window whose ``_NET_WM_PID`` equals *pid*."""
    for win in _iter_candidate_windows(conn, atoms):
        if win in baseline or not is_viewable(conn, win):
            continue
        if get_window_pid(conn, win, atoms) != pid:
            continue
        info = _window_info_from_handle(conn, win, atoms)
        if info is not None:
            return info
    return None


def _scan_for_new_window(
    conn: xcffib.Connection,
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
        for win in _iter_candidate_windows(conn, atoms):
            if not is_viewable(conn, win):
                continue
            klass = get_window_class(conn, win, atoms)
            inst_lower = klass[0].lower() if klass else ""
            cls_lower = klass[1].lower() if klass else ""

            if target_classes and (
                inst_lower in target_classes or cls_lower in target_classes
            ):
                info = _window_info_from_handle(conn, win, atoms)
                if info:
                    return info

            if target_pids:
                win_pid = get_window_pid(conn, win, atoms)
                if win_pid in target_pids:
                    info = _window_info_from_handle(conn, win, atoms)
                    if info:
                        return info
        return None

    # --- Generic mode: new-window diff + optional class hint -----------
    new_win: Optional[int] = None
    hint_win: Optional[int] = None
    for win in _iter_candidate_windows(conn, atoms):
        if not is_viewable(conn, win):
            continue
        is_baseline = win in baseline
        klass = get_window_class(conn, win, atoms)
        inst_lower = klass[0].lower() if klass else ""
        cls_lower = klass[1].lower() if klass else ""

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
    return _window_info_from_handle(conn, target, atoms) if target else None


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


def launch_and_find_window(
    program: List[str],
    pid_timeout: float = 5,
    class_hint: Optional[str] = None,
    class_timeout: float = 5,
    total_timeout: Optional[float] = 60,
    starting_phase: int = 1,
) -> Tuple[WindowInfo, subprocess.Popen]:
    """
    Launch a program and locate the window it produces.

    Args:
        program: Full command line (``["steam", "steam://rungameid/…"]``).
        pid_timeout: Upper bound for Phase A. Capped at 2s.
        class_hint: WM_CLASS substring for Phase D. Defaults to the
            basename of ``program[0]``.
        class_timeout: TODO: Unused, remove it later.
        total_timeout: Overall deadline. ``None`` is treated as 60 s.
        starting_phase: TODO: Unused, remove it later.

    Returns:
        ``(WindowInfo, Popen)`` on success.

    Raises:
        WindowNotFound: If no matching window appears within
            *total_timeout*, or the program fails to launch.
    """
    if not program:
        raise WindowNotFound("No program specified.")
    if total_timeout is None:
        total_timeout = 60.0

    signature = extract_signature(program)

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

        logger.info("Launching: %s", " ".join(program))
        try:
            proc = subprocess.Popen(program)
        except OSError as e:
            raise WindowNotFound(f"Failed to launch {program[0]!r}: {e}") from e

        try:
            # Bounded process-tree scan method
            if starting_phase == 1:
                deadline = time.monotonic() + min(pid_timeout, 2.0)
                while time.monotonic() < deadline:
                    win = _scan_pid_tree_once(conn, atoms, proc.pid, baseline)
                    if win is not None:
                        logger.debug(
                            "Phase A hit: '%s' (%dx%d)",
                            win.title,
                            win.width,
                            win.height,
                        )
                        return win, proc
                    time.sleep(0.2)

            # Iterative method, bounded by total_timeout
            overall_deadline = time.monotonic() + total_timeout
            exclude_pids = {os.getpid(), proc.pid}
            candidate_pids: List[int] = []
            known_pids: Set[int] = set()
            last_sig_scan = 0.0
            sig_scan_interval = 0.5

            while time.monotonic() < overall_deadline:
                now = time.monotonic()

                # Signature-based /proc scan
                if signature.has_specific_target():
                    if now - last_sig_scan >= sig_scan_interval:
                        last_sig_scan = now
                        for pid in _find_pids_by_signature(signature, exclude_pids):
                            if pid not in known_pids:
                                known_pids.add(pid)
                                candidate_pids.append(pid)
                        if candidate_pids:
                            sig_scan_interval = 2.0
                            logger.debug("Phase B candidates: %s", candidate_pids)

                    for pid in candidate_pids:
                        win = _find_window_for_pid(conn, atoms, pid, baseline)
                        if win is not None:
                            logger.debug(
                                "Phase B hit (pid=%d): '%s' (%dx%d)",
                                pid,
                                win.title,
                                win.width,
                                win.height,
                            )
                            return win, proc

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
            _safe_terminate(proc)
            raise
        except Exception as e:
            _safe_terminate(proc)
            raise WindowNotFound(f"Failed to find window for program: {e}") from e

    finally:
        close_xcb_connection(conn)
        logger.debug("Closed XCB connection after window search")


def _select_window_interactive(windows: List[WindowInfo]) -> Optional[WindowInfo]:
    """
    Interactively let the user choose a window from the list.

    Args:
        windows: List of WindowInfo objects to choose from.

    Returns:
        The selected WindowInfo, or None if the user quits.
    """
    windows.sort(key=lambda w: w.title.lower())
    logger.info("\nAvailable windows:")
    for i, w in enumerate(windows):
        logger.info(f"{i:3d}: {w.title} ({w.width}x{w.height})")

    while True:
        try:
            choice = input("\nEnter window number (or 'q' to quit): ").strip()
            if choice.lower() == "q":
                logger.debug("User quit window selection")
                return None
            idx = int(choice)
            if 0 <= idx < len(windows):
                selected = windows[idx]
                logger.debug(f"User selected window {idx}: {selected.title}")
                return selected
            logger.info(f"Please enter a number between 0 and {len(windows)-1}")
        except ValueError:
            logger.info("Invalid input. Please enter a number")


def _get_active_window_after_delay(config: Config) -> WindowInfo:
    """
    Wait target_delay seconds and then return the currently active window.

    Args:
        config: Configuration containing target_delay and log level.

    Returns:
        WindowInfo of the active window.

    Raises:
        WindowNotFound: If no active window is found, or if the user
            interrupts the wait.
    """
    logger.info(
        f"No program specified. Will scale the currently active window "
        f"in {config.target_delay} seconds..."
    )
    try:
        time.sleep(config.target_delay)
    except KeyboardInterrupt as e:
        raise WindowNotFound("Interrupted while waiting for active window.") from e

    win_info = get_active_window()
    if win_info is None:
        raise WindowNotFound("No visible windows found.")

    logger.debug(f"Got active window: {win_info.title}")
    return win_info


def activate_window(win_handle: int) -> None:
    """
    Activate (raise + focus) the target window using the most reliable method.

    - Tries `xdotool windowactivate --sync` first because it respects EWMH and
      works across all window managers, including KWin on XWayland.
    - If `xdotool` is unavailable or the call fails, falls back to a direct
      XCB `SetInputFocus`, which at least gives keyboard focus even if the
      window doesn't pop to the front.

    Args:
        win_handle: X11 window ID to activate.
    """
    # Primary method: xdotool
    if shutil.which("xdotool"):
        try:
            subprocess.run(
                ["xdotool", "windowactivate", "--sync", str(win_handle)],
                check=True,
                timeout=3,
                capture_output=True,
            )
            logger.debug(f"Activated window {win_handle:#x} via xdotool")
            return
        except subprocess.TimeoutExpired:
            logger.debug(
                f"xdotool timed out activating window {win_handle:#x}; "
                "falling back to XCB focus"
            )
        except subprocess.CalledProcessError as e:
            logger.debug(
                f"xdotool failed to activate window {win_handle:#x} (exit code {e.returncode}). "
                "Falling back to XCB focus"
            )
        except FileNotFoundError:
            pass

    # Fallback: just give the window input focus
    conn = open_xcb_connection()
    if conn is None:
        logger.debug("Cannot focus window: XCB connection unavailable")
        return

    try:
        conn.core.SetInputFocus(
            revert_to=xcffib.xproto.InputFocus.Parent,
            focus=win_handle,
            time=xcffib.xproto.Time.CurrentTime,
        )
        conn.flush()
        logger.debug(f"Focused window {win_handle:#x} (raise not guaranteed)")
    except Exception as e:
        logger.debug(f"Failed to focus window {win_handle:#x} via XCB: {e}")
    finally:
        close_xcb_connection(conn)


def acquire_target_window(
    config: Config,
) -> Tuple[Optional[WindowInfo], Optional[subprocess.Popen]]:
    """
    Determine which window to upscale based on configuration.

    This is the main entry point for window acquisition. It supports three
    modes:
      - `config.select = True`: Show interactive list of windows for the user.
      - `config.program` is set: Launch the program and wait for its window.
      - Otherwise: Wait `target_delay` seconds and take the currently active window.

    Args:
        config: Configuration object.

    Returns:
        A tuple (WindowInfo, optional Popen). If daemon mode is enabled,
        returns (None, None). Otherwise, always returns a valid WindowInfo.

    Raises:
        WindowNotFound: If no target window can be determined.
    """
    if config.daemon:
        logger.debug("Daemon: Skipping window acquisition")
        return None, None  # no initial target

    start_time = time.perf_counter()

    if config.target_title or config.target_title_regex:
        logger.debug("Attaching to window by title criteria")
        win_info = find_window_by_title(
            contains=config.target_title,
            regex=config.target_title_regex,
        )
        if win_info is None:
            raise WindowNotFound("No window matching the title criteria found.")

        activate_window(win_info.handle)
        logger.debug(
            f"Window acquired via attach title in {time.perf_counter() - start_time:.2f}s"
        )
        return win_info, None

    if config.select:
        logger.debug("Selecting window interactively")
        logger.info("Enumerating open windows")
        windows = list_windows()
        if not windows:
            raise WindowNotFound("No visible windows found.")

        win_info = _select_window_interactive(windows)
        if win_info is None:
            raise WindowNotFound("Window selection was cancelled.")
        logger.debug(
            f"Window acquired interactively in {time.perf_counter() - start_time:.2f}s"
        )

        # Activate (raise + focus) the chosen window
        activate_window(win_info.handle)
        return win_info, None

    elif config.program:
        logger.debug(f"Launching and finding window for program: {config.program}")
        result = launch_and_find_window(
            program=config.program,
            pid_timeout=config.pid_timeout,
            class_hint=config.program[0],
            class_timeout=config.class_timeout,
            total_timeout=config.total_timeout,
            starting_phase=config.starting_phase,
        )
        logger.debug(
            f"Window acquired via program launch in {time.perf_counter() - start_time:.2f}s"
        )
        return result

    else:
        logger.debug(
            f"Acquiring currently active window (waiting {config.target_delay} seconds)"
        )
        win_info = _get_active_window_after_delay(config)
        if win_info:
            logger.debug(
                f"Active window acquired in {time.perf_counter() - start_time:.2f}s"
            )
        return win_info, None
