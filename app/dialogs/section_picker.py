"""
app/dialogs/section_picker.py — SectionPickerDialog: searchable modal to
select a standard steel section from the CSV data files.
"""

from __future__ import annotations
from pathlib import Path
from PySide6.QtWidgets import (
    QComboBox, QDialog, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)
from PySide6.QtCore import Qt, Signal
import config

# Section family → CSV file mapping
_FAMILIES = {
    "IPE":          "IPE.csv",
    "HEA":          "HEA.csv",
    "HEB":          "HEB.csv",
    "HEM":          "HEM.csv",
    "UPN":          "UPN.csv",
    "W Shapes":     "W_shapes.csv",
    "HSS Round":    "HSS_round.csv",
    "HSS Square":   "HSS_square.csv",
    "CHS":          "CHS.csv",
    "RHS":          "RHS.csv",
}


class SectionPickerDialog(QDialog):
    """Searchable section picker with tabular data display."""

    section_selected = Signal(dict)   # emits row dict

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Select Section")
        self.setMinimumSize(700, 500)
        self.setModal(True)
        self._rows: list = []
        self._build_ui()
        self._load_family(list(_FAMILIES.keys())[0])

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)

        top = QHBoxLayout()
        top.addWidget(QLabel("Family:"))
        self._family_combo = QComboBox()
        self._family_combo.addItems(list(_FAMILIES.keys()))
        self._family_combo.currentTextChanged.connect(self._load_family)
        top.addWidget(self._family_combo)
        top.addWidget(QLabel("Search:"))
        self._search = QLineEdit()
        self._search.setPlaceholderText("designation…")
        self._search.textChanged.connect(self._filter)
        top.addWidget(self._search, stretch=1)
        layout.addLayout(top)

        self._table = QTableWidget()
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self._table.doubleClicked.connect(self._accept)
        layout.addWidget(self._table)

        btn_row = QHBoxLayout()
        ok = QPushButton("Select")
        ok.setProperty("accent", True)
        ok.clicked.connect(self._accept)
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        btn_row.addStretch()
        btn_row.addWidget(ok)
        btn_row.addWidget(cancel)
        layout.addLayout(btn_row)

    def _load_family(self, family: str) -> None:
        csv_name = _FAMILIES.get(family, "")
        csv_path = config.SECTIONS_DIR / csv_name
        self._rows = []
        self._headers = []
        if csv_path.exists():
            lines = csv_path.read_text().splitlines()
            if lines:
                self._headers = [h.strip() for h in lines[0].split(",")]
                for line in lines[1:]:
                    vals = [v.strip() for v in line.split(",")]
                    if any(vals):
                        self._rows.append(vals)
        self._populate_table(self._rows)

    def _populate_table(self, rows: list) -> None:
        self._table.clear()
        if not self._headers:
            self._table.setColumnCount(1)
            self._table.setHorizontalHeaderLabels(["No data loaded"])
            return
        self._table.setColumnCount(len(self._headers))
        self._table.setHorizontalHeaderLabels(self._headers)
        self._table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, val in enumerate(row):
                self._table.setItem(r, c, QTableWidgetItem(val))

    def _filter(self, text: str) -> None:
        filtered = [r for r in self._rows if text.lower() in r[0].lower()] if text else self._rows
        self._populate_table(filtered)

    def _accept(self) -> None:
        row = self._table.currentRow()
        if row >= 0 and self._headers:
            data = {self._headers[c]: self._table.item(row, c).text()
                    for c in range(self._table.columnCount())}
            self.section_selected.emit(data)
        self.accept()
