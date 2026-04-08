"""
main.py — MechaWorks Platform application entry point.
Initialises QApplication, applies theme, registers modules,
creates the main window, and starts the event loop.
"""

from __future__ import annotations
import sys
import traceback

# ── PySide6 must be imported before anything that touches Qt ────────────────
try:
    from PySide6.QtWidgets import QApplication, QMessageBox
    from PySide6.QtCore import Qt
except ImportError as exc:
    print(f"FATAL: PySide6 is not installed.\n  {exc}\n  Run: pip install PySide6")
    sys.exit(1)

import config
from app.themes.theme_manager import apply_theme
from api.module_registry import registry           # triggers _register_all()
from session.session_manager import SessionManager
from app.main_window import MainWindow


def _global_exception_hook(exc_type, exc_value, exc_tb) -> None:
    """Show a modal error dialog for unhandled exceptions instead of crashing silently."""
    msg = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    print(f"Unhandled exception:\n{msg}", file=sys.stderr)
    app = QApplication.instance()
    if app:
        dlg = QMessageBox()
        dlg.setWindowTitle("Unhandled Exception")
        dlg.setIcon(QMessageBox.Icon.Critical)
        dlg.setText(f"An unexpected error occurred:\n\n{exc_value}")
        dlg.setDetailedText(msg)
        dlg.exec()


def main() -> int:
    # Install global exception hook
    sys.excepthook = _global_exception_hook

    # Create QApplication
    app = QApplication(sys.argv)
    app.setApplicationName(config.APP_NAME)
    app.setApplicationVersion(config.APP_VERSION)
    app.setOrganizationName(config.APP_AUTHOR)

    # High-DPI support (PySide6 handles this automatically; explicit flag for older Qt)
    try:
        app.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)
    except AttributeError:
        pass

    # Apply default theme
    if not apply_theme(config.DEFAULT_THEME, app):
        print(f"Warning: theme '{config.DEFAULT_THEME}' could not be loaded.", file=sys.stderr)

    # Initialise session manager
    session = SessionManager()
    session.new_project()

    # Show main window
    window = MainWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
