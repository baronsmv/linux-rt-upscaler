"""Public helpers for discovering and acquiring target windows."""

from __future__ import annotations

import logging
import os
import subprocess
from typing import List, Optional, Tuple

from ..utils import WindowNotFound
from ..window import (
    AtomCache as _AtomCache,
    WindowInfo,
    close_xcb_connection as _close_xcb_connection,
    find_window_by_pid as _find_window_by_pid,
    find_window_by_title as _find_window_by_title,
    get_active_window as _get_active_window,
    get_window_class as _get_window_class,
    launch_and_find_window as _launch_and_find_window,
    list_windows as _list_windows,
    open_xcb_connection as _open_xcb_connection,
)

logger = logging.getLogger(__name__)


def list_windows() -> List[WindowInfo]:
    """Return a list of all currently visible application windows."""
    try:
        return _list_windows()
    except Exception as e:
        logger.warning(f"Failed to enumerate windows: {e}")
        return []


def get_active_window() -> Optional[WindowInfo]:
    """Return the currently active (focused) window, or ``None`` if none."""
    try:
        return _get_active_window()
    except Exception as e:
        logger.warning(f"Failed to get active window: {e}")
        return None


def find_window_by_title(
    contains: Optional[str] = None,
    regex: Optional[str] = None,
) -> WindowInfo:
    """
    Find the first visible window whose title matches the given criteria.

    Priority: `regex` is used if provided, otherwise `contains` (case-insensitive).
    At least one of `contains` or `regex` must be given.

    Args:
        contains: Substring to search for in the window title.
        regex: Regular expression to search for in the window title.

    Returns:
        WindowInfo of the first matching window.

    Raises:
        ValueError: If neither `contains` or `regex` are provided.
        WindowNotFound: If no matching window is found.
    """
    if contains is None and regex is None:
        raise ValueError("Either 'contains' or 'regex' must be provided.")

    result = _find_window_by_title(contains=contains, regex=regex)
    if result is None:
        criteria = f"regex='{regex}'" if regex else f"contains='{contains}'"
        raise WindowNotFound(f"No window found matching {criteria}.")
    return result


def find_window_by_pid(
    pid: int,
    pid_timeout: float = 5.0,
    class_hint: Optional[str] = None,
    class_timeout: float = 5.0,
    total_timeout: Optional[float] = 60.0,
    starting_phase: int = 1,
) -> WindowInfo:
    """
    Locate a window by process ID (and optionally by class hint) using a
    two-phase search.

    The search alternates between:

      1. **Phase 1 (PID+class)** — look for windows whose ``_NET_WM_PID``
         belongs to the process tree rooted at *pid*, optionally also
         filtering by *class_hint*. Runs for *pid_timeout* seconds.
      2. **Phase 2 (class only)** — if *class_hint* is given, look purely
         by WM_CLASS for *class_timeout* seconds. Ignored when
         *class_hint* is ``None`` (Phase 1 simply restarts).

    Phases repeat until a window is found or *total_timeout* expires.

    Args:
        pid: Process ID of the launched program.
        pid_timeout: Seconds to spend in Phase 1 before switching to
            Phase 2.
        class_hint: Optional substring to match against WM_CLASS
            (instance or class, case-insensitive).
        class_timeout: Seconds to spend in Phase 2 before switching back
            to Phase 1. Ignored when *class_hint* is ``None``.
        total_timeout: Maximum total search time. ``None`` means no limit.
        starting_phase: ``1`` (default) to start with PID+class, ``2`` to
            start with class-only matching. Use ``2`` when you have a PID
            you suspect belongs to a launcher that has already handed off
            to a running client — class matching will find the real
            window faster.

    Returns:
        WindowInfo of the first matching window.

    Raises:
        WindowNotFound: If no matching window appears within the total
            timeout.
    """
    return _find_window_by_pid(
        pid,
        pid_timeout=pid_timeout,
        class_hint=class_hint,
        class_timeout=class_timeout,
        total_timeout=total_timeout,
        starting_phase=starting_phase,
    )


def find_window_by_class(
    instance: Optional[str] = None, cls: Optional[str] = None
) -> WindowInfo:
    """
    Find the first visible window whose WM_CLASS matches the given criteria.

    At least one of `instance` or `cls` must be provided. Both are compared
    case-insensitively as substrings.

    Args:
        instance: Substring to match against the instance name.
        cls: Substring to match against the class name.

    Returns:
        WindowInfo of the first matching window.

    Raises:
        ValueError: If neither `instance` or `cls` are provided.
        WindowNotFound: If no matching window is found.
    """
    if instance is None and cls is None:
        raise ValueError("Either 'instance' or 'cls' must be provided.")

    conn = _open_xcb_connection()
    if conn is None:
        raise WindowNotFound("Cannot open XCB connection for window search.")

    try:
        atoms = _AtomCache(conn)
        for win in list_windows():
            try:
                _class = _get_window_class(conn, win.handle, atoms)
                if _class is None:
                    continue
                inst, cl = _class
                if instance is not None and instance.lower() not in inst.lower():
                    continue
                if cls is not None and cls.lower() not in cl.lower():
                    continue
                return win
            except Exception:
                continue
        raise WindowNotFound(
            f"No window found matching class instance='{instance}', class='{cls}'."
        )
    finally:
        _close_xcb_connection(conn)


def launch_window(
    program: List[str],
    class_hint: Optional[str] = None,
    total_timeout: Optional[float] = 60.0,
) -> Tuple[WindowInfo, subprocess.Popen]:
    """
    Launch a program and wait for its main window to appear.

    Launcher-aware: works with Steam, Heroic, Lutris, Epic, and
    Wine/Proton titles, even though those launchers hand off launching
    to a long-running client process and usually exit before the game
    window is created.

    If the window cannot be found within the timeout, the launched
    process is terminated.

    Args:
        program: List of command and arguments
            (e.g., ``["steam", "steam://rungameid/802880"]``).
        class_hint: WM_CLASS substring for the class-hint fallback.
            Defaults to the basename of ``program[0]``.
        total_timeout: Maximum total wait time. ``None`` is treated as
            ``60.0``.

    Returns:
        A tuple ``(WindowInfo, subprocess.Popen)``.

    Raises:
        WindowNotFound: If no window appears within the timeout or the
            program fails to start.
        ValueError: If ``program`` is empty.
    """
    if not program:
        raise ValueError("The 'program' list must not be empty.")
    if class_hint is None:
        class_hint = os.path.basename(program[0])
    return _launch_and_find_window(
        program=program,
        class_hint=class_hint,
        total_timeout=total_timeout,
    )
