#!/usr/bin/env python3

from .env import setup_environment

setup_environment()

import logging
import signal
import sys
import time

from PySide6.QtCore import QCoreApplication, Qt
from PySide6.QtWidgets import QApplication

from .config import setup_config
from .pipeline import create_pipeline_session
from .utils import ConfigError, WindowNotFound, install_translators
from .window import WindowInfo

logger = logging.getLogger(__name__)


def main() -> None:
    # Start time for init log
    overall_start = time.perf_counter()

    # Window acquisition and config setup
    try:
        config, base_config, profiles, profile_name, win_info, proc = setup_config()
    except WindowNotFound as e:
        logger.error(str(e))
        sys.exit(1)
    except ConfigError as e:
        logger.error(str(e))
        sys.exit(2)
    except KeyboardInterrupt:
        logger.info("Interrupted by user.")
        sys.exit(130)

    # Daemon window
    if config.daemon and win_info is None:
        win_info = WindowInfo(0, 0, 0, "daemon-pending")

    # Create the Qt application
    QCoreApplication.setAttribute(Qt.AA_DisableSessionManager)
    app = QApplication([])
    app.setApplicationName("upscaler-gui")
    app.setDesktopFileName("io.github.baronsmv.linux-rt-upscaler")
    install_translators(app)
    logger.debug("Qt application initialized")

    # Launch pipeline session
    try:
        session = create_pipeline_session(
            config, win_info, base_config, profiles, profile_name
        )
    except Exception as e:
        logger.error(e)
        if proc is not None:
            proc.terminate()
            proc.wait()
        sys.exit(1)

    # Pipeline and overlay exit connections
    session.pipeline.finished.connect(QApplication.quit)
    session.overlay.closed.connect(QApplication.quit)

    # Log the init time
    logger.debug(
        f"Total initialization time: {time.perf_counter() - overall_start:.2f}s"
    )

    # Event loop
    exit_code = 0
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    try:
        exit_code = app.exec()
        logger.debug(f"Qt event loop exited with code {exit_code}")
    except Exception as e:
        logger.error(f"Unexpected error in Qt event loop: {e}", exc_info=True)
        exit_code = 1
    finally:
        session.shutdown()
        if proc is not None:
            is_launcher = getattr(proc, "upscale_launcher_context", False)
            if is_launcher:
                logger.debug(
                    "Leaving launcher wrapper %d running (game may still be active)",
                    proc.pid,
                )
            elif proc.poll() is None:
                logger.debug(f"Terminating launched process {proc.pid}")
                proc.terminate()
                proc.wait()
            else:
                logger.debug(f"Launched process {proc.pid} already exited")
        sys.exit(exit_code)


if __name__ == "__main__":
    main()
