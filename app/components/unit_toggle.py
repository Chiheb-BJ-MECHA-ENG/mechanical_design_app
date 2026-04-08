"""
app/components/unit_toggle.py — UnitToggle: compact widget to switch between
SI and Imperial unit systems. Emits unit_system_changed(str) on switch.
"""

from __future__ import annotations
from PySide6.QtWidgets import QButtonGroup, QPushButton, QHBoxLayout, QWidget
from PySide6.QtCore import Signal


class UnitToggle(QWidget):
    """Two-button toggle: SI | Imperial."""

    unit_system_changed = Signal(str)   # "SI" or "IMPERIAL"

    def __init__(self, default: str = "SI", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._build_ui(default)

    def _build_ui(self, default: str) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._group = QButtonGroup(self)
        self._group.setExclusive(True)

        for label, value in (("SI", "SI"), ("Imperial", "IMPERIAL")):
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setFixedHeight(28)
            btn.setFixedWidth(72)
            btn.setStyleSheet(
                "QPushButton { border-radius:0; }"
                "QPushButton:checked { background:#4f9ef8; color:#fff; }"
            )
            if value == default:
                btn.setChecked(True)
            btn.clicked.connect(lambda _, v=value: self.unit_system_changed.emit(v))
            self._group.addButton(btn)
            layout.addWidget(btn)

    def set_system(self, system: str) -> None:
        for btn in self._group.buttons():
            btn.setChecked(btn.text().upper().replace(" ", "") == system.replace("_", ""))
