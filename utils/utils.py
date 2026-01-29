import argparse
import sys
from typing import Optional


def launched_from_console() -> bool:
    """Return True if the process is attached to an interactive console window."""

    try:
        # Windows: check real console window first
        if sys.platform == "win32":
            import ctypes

            has_console = ctypes.windll.kernel32.GetConsoleWindow() != 0
            # If packaged as a windowed app (no console), stdout/stderr are often not ttys
            return has_console or sys.stdout.isatty() or sys.stderr.isatty()
        # Unix/macOS: TTY is the usual signal of an interactive terminal
        return sys.stdout.isatty() or sys.stderr.isatty() or sys.stdin.isatty()
    except Exception:
        # Be conservative on error
        return False


def popup_missing_env_warning():
    """Show a modal warning that the `.env` file is missing."""

    from PySide6.QtWidgets import QApplication, QMessageBox

    app = QApplication.instance() or QApplication(sys.argv)
    QMessageBox.warning(
        None, "Missing .env", ".env file not found. Please create .env in the project root."
    )


def parse_args(argv: Optional[list] = None) -> argparse.Namespace:
    """Parse CLI arguments controlling whether to launch the GUI or server"""

    parser = argparse.ArgumentParser(description="Run Backtesting app (server and/or GUI).")
    parser.add_argument(
        "--mode",
        choices=("gui", "server"),
        default="both",
        help="Run mode: 'gui' (runs GUI, window for advanced setup appears), 'server' (runs server only)",
    )
    return parser.parse_args(argv)