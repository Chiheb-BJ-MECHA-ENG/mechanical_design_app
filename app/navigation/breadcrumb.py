"""
app/navigation/breadcrumb.py — BreadcrumbBar: horizontal path indicator
showing the current module location (Domain / Category / Module Name).
"""

from __future__ import annotations
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QWidget
from PySide6.QtCore import Signal
from api.module_registry import registry


class BreadcrumbBar(QWidget):
    """Displays Domain › Category › Module Name as clickable labels."""

    crumb_clicked = Signal(str)    # emits module path

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._layout = QHBoxLayout(self)
        self._layout.setContentsMargins(8, 4, 8, 4)
        self._layout.setSpacing(2)
        self._layout.addStretch()

    def set_path(self, module_path: str) -> None:
        """Update breadcrumbs for the given registry module path."""
        # Clear existing
        while self._layout.count() > 1:
            item = self._layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        entry = registry.get_module(module_path)
        if not entry:
            return

        parts = [
            (entry.domain,    None),
            (entry.category,  None),
            (entry.name,      module_path),
        ]

        for i, (label, path) in enumerate(parts):
            if i > 0:
                sep = QLabel("›")
                sep.setStyleSheet("color:#4e4e6e; margin:0 2px;")
                self._layout.insertWidget(self._layout.count() - 1, sep)

            if path:
                btn = QPushButton(label)
                btn.setFlat(True)
                btn.setStyleSheet(
                    "QPushButton { color:#4f9ef8; font-weight:600; border:none; padding:0 2px; }"
                    "QPushButton:hover { text-decoration:underline; }"
                )
                btn.clicked.connect(lambda _, p=path: self.crumb_clicked.emit(p))
                self._layout.insertWidget(self._layout.count() - 1, btn)
            else:
                lbl = QLabel(label)
                lbl.setStyleSheet("color:#8888aa;")
                self._layout.insertWidget(self._layout.count() - 1, lbl)

    def clear(self) -> None:
        while self._layout.count() > 1:
            item = self._layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
