"""
app/components/standard_selector.py — StandardSelector: dropdown to select
the active calculation standard for the current module.
Emits standard_changed(str) when selection changes.
"""

from __future__ import annotations
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QWidget
from PySide6.QtCore import Signal
import config


class StandardSelector(QWidget):
    """Labelled combo box for choosing the active standard."""

    standard_changed = Signal(str)

    def __init__(self, standards: list | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._build_ui(standards or config.SUPPORTED_STANDARDS)

    def _build_ui(self, standards: list) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        lbl = QLabel("Standard:")
        lbl.setStyleSheet("font-size:12px;")
        layout.addWidget(lbl)

        self._combo = QComboBox()
        self._combo.addItems(standards)
        self._combo.currentTextChanged.connect(self.standard_changed)
        layout.addWidget(self._combo, stretch=1)

    def current_standard(self) -> str:
        return self._combo.currentText()

    def set_standards(self, standards: list) -> None:
        self._combo.clear()
        self._combo.addItems(standards)

    def set_current(self, standard: str) -> None:
        idx = self._combo.findText(standard)
        if idx >= 0:
            self._combo.setCurrentIndex(idx)
