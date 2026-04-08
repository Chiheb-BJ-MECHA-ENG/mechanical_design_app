"""
app/themes/theme_manager.py — Loads and applies QSS themes to the QApplication.
Themes are stored as .qss files in this directory.
Switching themes at runtime is supported.
"""

from __future__ import annotations
from pathlib import Path
from typing import Optional

try:
    from PySide6.QtWidgets import QApplication
except ImportError:
    QApplication = None  # type: ignore

THEMES_DIR = Path(__file__).resolve().parent
AVAILABLE_THEMES = {
    "dark":  THEMES_DIR / "dark.qss",
    "light": THEMES_DIR / "light.qss",
}


def apply_theme(theme_name: str = "dark", app: Optional[object] = None) -> bool:
    """
    Load the QSS file for theme_name and apply it to app (or QApplication.instance()).
    Returns True on success, False if the theme file is not found.
    """
    qss_path = AVAILABLE_THEMES.get(theme_name)
    if qss_path is None or not qss_path.exists():
        return False

    target = app if app is not None else (QApplication.instance() if QApplication else None)
    if target is None:
        return False

    stylesheet = qss_path.read_text(encoding="utf-8")
    target.setStyleSheet(stylesheet)
    return True


def get_available_themes() -> list:
    return list(AVAILABLE_THEMES.keys())
