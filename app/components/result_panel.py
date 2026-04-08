"""
app/components/result_panel.py — ResultPanel: displays CalculationResult
values in a formatted table with parameter names, values, and units.
"""

from __future__ import annotations
from typing import Optional

from PySide6.QtWidgets import (
    QLabel, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

from engine.core.result_model import CalculationResult


class ResultPanel(QWidget):
    """Displays calculation output values in a sortable table."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._status_label = QLabel("No results yet.")
        self._status_label.setStyleSheet("padding:6px; font-size:12px;")
        layout.addWidget(self._status_label)

        self._table = QTableWidget(0, 2)
        self._table.setHorizontalHeaderLabels(["Parameter", "Value"])
        self._table.horizontalHeader().setStretchLastSection(True)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setAlternatingRowColors(True)
        layout.addWidget(self._table)

    def show_result(self, result: CalculationResult) -> None:
        """Populate the table from a CalculationResult."""
        self._table.setRowCount(0)

        color_map = {"ok": "#22aa55", "error": "#e03333", "not_implemented": "#8888aa"}
        color = color_map.get(result.status, "#aaaaaa")
        self._status_label.setText(
            f'<span style="color:{color}; font-weight:600;">● {result.status.upper()}</span>'
            f"  —  {result.summary()}"
        )

        for key, value in result.results.items():
            row = self._table.rowCount()
            self._table.insertRow(row)
            self._table.setItem(row, 0, QTableWidgetItem(str(key)))
            self._table.setItem(row, 1, QTableWidgetItem(str(value)))

    def clear(self) -> None:
        self._table.setRowCount(0)
        self._status_label.setText("No results yet.")
