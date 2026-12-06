from __future__ import annotations

import logging
import os
import re
import struct
import time
from typing import Any, Callable, List, Optional, Set

from xcffib import Connection, xproto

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
from ..utils import WindowNotFound

logger = logging.getLogger(__name__)


def list_windows(
    conn: Optional[Connection] = None,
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
        False, root, atoms.get("_NET_CLIENT_LIST"), xproto.Atom.WINDOW, 0, 1024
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
            xproto.Atom.WINDOW,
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


def get_all_descendant_pids(pid: int) -> Set[int]:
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
        pids.update(get_all_descendant_pids(child_pid))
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
        WindowNotFound: If no matching window appears within the total timeout.
    """
    # Gather all PIDs in the process tree
    try:
        os.kill(pid, 0)
        pids = get_all_descendant_pids(pid)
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
                            class_tuple = get_window_class(conn, win, atoms)
                            if not class_tuple:
                                continue
                            instance, cls = class_tuple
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
                            class_tuple = get_window_class(conn, win, atoms)
                            if not class_tuple:
                                continue
                            instance, cls = class_tuple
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
