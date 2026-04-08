"""
app/components/check_summary.py — CheckSummary: displays the list of
CheckResult objects with pass/fail icons and utilization ratios.
"""

from __future__ import annotations
from typing import List

from PySide6.QtWidgets import (
    QLabel, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)
from PySide6.QtGui import QColor, QBrush

from engine.core.result_model import CheckResult


_STATUS_COLORS = {
    "PASS": "#22aa55",
    "FAIL": "#e03333",
    "WARN": "#f0a000",
    "INFO": "#4f9ef8",
}
_STATUS_ICONS = {"PASS": "✓", "FAIL": "✗", "WARN": "⚠", "INFO": "ℹ"}


class CheckSummary(QWidget):
    """Displays code check results in a colour-coded table."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._header = QLabel("Code Checks")
        self._header.setStyleSheet("font-size:13px; font-weight:600; padding:6px;")
        layout.addWidget(self._header)

        self._table = QTableWidget(0, 4)
        self._table.setHorizontalHeaderLabels(["Check", "Status", "η = Act/Allow", "Clause"])
        self._table.horizontalHeader().setStretchLastSection(True)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setAlternatingRowColors(True)
        self._table.verticalHeader().setVisible(False)
        layout.addWidget(self._table)

    def show_checks(self, checks: List[CheckResult]) -> None:
        self._table.setRowCount(0)
        pass_count = sum(1 for c in checks if c.status == "PASS")
        fail_count = sum(1 for c in checks if c.status == "FAIL")
        self._header.setText(
            f"Code Checks  —  "
            f'<span style="color:#22aa55">{pass_count} PASS</span>  '
            f'<span style="color:#e03333">{fail_count} FAIL</span>'
        )

        for chk in checks:
            row = self._table.rowCount()
            self._table.insertRow(row)

            icon = _STATUS_ICONS.get(chk.status, "?")
            color = _STATUS_COLORS.get(chk.status, "#aaaaaa")

            name_item = QTableWidgetItem(chk.name)
            status_item = QTableWidgetItem(f"{icon}  {chk.status}")
            status_item.setForeground(QBrush(QColor(color)))

            util_text = f"{chk.utilization:.3f}" if chk.utilization is not None else "–"
            util_item = QTableWidgetItem(util_text)
            if chk.utilization is not None and chk.utilization > 1.0:
                util_item.setForeground(QBrush(QColor("#e03333")))

            clause_item = QTableWidgetItem(chk.formula_ref or "–")

            self._table.setItem(row, 0, name_item)
            self._table.setItem(row, 1, status_item)
            self._table.setItem(row, 2, util_item)
            self._table.setItem(row, 3, clause_item)

    def clear(self) -> None:
        self._table.setRowCount(0)
        self._header.setText("Code Checks")
