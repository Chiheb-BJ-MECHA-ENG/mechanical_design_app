"""
app/dialogs/preferences_dialog.py — PreferencesDialog: application-level
preferences editor (theme, unit system, decimal places, autosave interval).
"""

from __future__ import annotations
from PySide6.QtWidgets import (
    QComboBox, QDialog, QFormLayout, QLabel, QPushButton,
    QSpinBox, QVBoxLayout, QWidget,
)
from PySide6.QtCore import Qt
import config


class PreferencesDialog(QDialog):
    """Modal preferences editor."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Preferences")
        self.setMinimumWidth(360)
        self.setModal(True)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        form = QFormLayout()
        form.setSpacing(10)

        self._theme_combo = QComboBox()
        self._theme_combo.addItems(["dark", "light"])
        self._theme_combo.setCurrentText(config.DEFAULT_THEME)
        form.addRow(QLabel("Theme:"), self._theme_combo)

        self._unit_combo = QComboBox()
        self._unit_combo.addItems(["SI", "IMPERIAL"])
        self._unit_combo.setCurrentText(config.DEFAULT_UNIT_SYSTEM)
        form.addRow(QLabel("Unit System:"), self._unit_combo)

        self._decimal_spin = QSpinBox()
        self._decimal_spin.setRange(1, 8)
        self._decimal_spin.setValue(config.DEFAULT_DECIMAL_PLACES)
        form.addRow(QLabel("Decimal Places:"), self._decimal_spin)

        self._autosave_spin = QSpinBox()
        self._autosave_spin.setRange(30, 600)
        self._autosave_spin.setSingleStep(30)
        self._autosave_spin.setSuffix(" s")
        self._autosave_spin.setValue(config.AUTOSAVE_INTERVAL_SECONDS)
        form.addRow(QLabel("Autosave Interval:"), self._autosave_spin)

        layout.addLayout(form)

        btn_row = QVBoxLayout()
        save_btn = QPushButton("Apply & Close")
        save_btn.setProperty("accent", True)
        save_btn.clicked.connect(self._apply)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(save_btn)
        btn_row.addWidget(cancel_btn)
        layout.addLayout(btn_row)

    def _apply(self) -> None:
        from app.themes.theme_manager import apply_theme
        apply_theme(self._theme_combo.currentText())
        self.accept()
