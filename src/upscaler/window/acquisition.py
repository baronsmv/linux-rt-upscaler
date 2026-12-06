from __future__ import annotations

import logging
import shutil
import subprocess
import time
from typing import List, Optional, Tuple, TYPE_CHECKING

import xcffib
from xcffib.xproto import Window

from .connection import close_xcb_connection, open_xcb_connection
from .discovery import list_windows, get_active_window, find_window_by_title
from .info import WindowInfo
from .launch import launch_and_find_window
from ..utils import WindowNotFound

if TYPE_CHECKING:
    from ..config import Config

logger = logging.getLogger(__name__)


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
