"""
app/dialogs/project_settings.py — ProjectSettingsDialog: view and edit
current project metadata (name, unit system, active standard, notes).
"""

from __future__ import annotations
from PySide6.QtWidgets import (
    QComboBox, QDialog, QFormLayout, QLabel, QLineEdit,
    QPushButton, QTextEdit, QVBoxLayout, QWidget,
)
import config


class ProjectSettingsDialog(QDialog):
    def __init__(self, project=None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Project Settings")
        self.setMinimumWidth(400)
        self.setModal(True)
        self._project = project
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(10)

        self._name_edit = QLineEdit(self._project.name if self._project else "")
        form.addRow(QLabel("Project Name:"), self._name_edit)

        self._unit_combo = QComboBox()
        self._unit_combo.addItems(["SI", "IMPERIAL"])
        if self._project:
            self._unit_combo.setCurrentText(self._project.unit_system)
        form.addRow(QLabel("Unit System:"), self._unit_combo)

        self._standard_combo = QComboBox()
        self._standard_combo.addItem("(none)")
        self._standard_combo.addItems(config.SUPPORTED_STANDARDS)
        form.addRow(QLabel("Default Standard:"), self._standard_combo)

        self._notes_edit = QTextEdit()
        self._notes_edit.setFixedHeight(80)
        if self._project:
            self._notes_edit.setPlainText(self._project.notes)
        form.addRow(QLabel("Notes:"), self._notes_edit)

        layout.addLayout(form)

        save_btn = QPushButton("Save")
        save_btn.setProperty("accent", True)
        save_btn.clicked.connect(self._save)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        layout.addWidget(save_btn)
        layout.addWidget(cancel_btn)

    def _save(self) -> None:
        if self._project:
            self._project.name = self._name_edit.text()
            self._project.unit_system = self._unit_combo.currentText()
            self._project.notes = self._notes_edit.toPlainText()
            self._project.touch()
        self.accept()
