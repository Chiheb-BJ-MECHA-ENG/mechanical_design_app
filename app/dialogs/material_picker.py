"""
app/dialogs/material_picker.py — MaterialPickerDialog: searchable modal to
select a material from the engine material database.
Emits the selected Material on accept.
"""

from __future__ import annotations
from PySide6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QPushButton, QVBoxLayout, QWidget,
)
from PySide6.QtCore import Qt, Signal

from engine.materials.material_db import material_db
from engine.materials.material_model import Material


class MaterialPickerDialog(QDialog):
    """Searchable material selector dialog."""

    material_selected = Signal(object)   # emits Material

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Select Material")
        self.setMinimumSize(420, 480)
        self.setModal(True)
        self._all_materials = material_db.list_all()
        self._build_ui()
        self._populate()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)

        # Search bar
        search_row = QHBoxLayout()
        search_row.addWidget(QLabel("Search:"))
        self._search = QLineEdit()
        self._search.setPlaceholderText("Type material name…")
        self._search.textChanged.connect(self._filter)
        search_row.addWidget(self._search)
        layout.addLayout(search_row)

        # Material list
        self._list = QListWidget()
        self._list.itemDoubleClicked.connect(self._accept)
        layout.addWidget(self._list)

        # Buttons
        btn_row = QHBoxLayout()
        ok_btn = QPushButton("Select")
        ok_btn.setProperty("accent", True)
        ok_btn.clicked.connect(self._accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addStretch()
        btn_row.addWidget(ok_btn)
        btn_row.addWidget(cancel_btn)
        layout.addLayout(btn_row)

    def _populate(self, query: str = "") -> None:
        self._list.clear()
        q = query.lower()
        for mat in self._all_materials:
            label = str(mat)
            if q in label.lower():
                self._list.addItem(label)
                self._list.item(self._list.count() - 1).setData(
                    Qt.ItemDataRole.UserRole, mat
                )

    def _filter(self, text: str) -> None:
        self._populate(text)

    def _accept(self) -> None:
        item = self._list.currentItem()
        if item:
            mat = item.data(Qt.ItemDataRole.UserRole)
            if mat:
                self.material_selected.emit(mat)
        self.accept()
