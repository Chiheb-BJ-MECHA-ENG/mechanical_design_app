"""
app/components/report_panel.py — ReportPanel: preview and export panel.
Shows an HTML preview of the report and provides export buttons.
"""

from __future__ import annotations
from pathlib import Path
from PySide6.QtWidgets import (
    QFileDialog, QHBoxLayout, QLabel, QPushButton, QTextBrowser, QVBoxLayout, QWidget,
)
from PySide6.QtCore import Signal

from engine.core.result_model import CalculationResult


class ReportPanel(QWidget):
    """Report preview and export panel."""

    export_requested = Signal(str, str)   # (format, file_path)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._result: CalculationResult | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        hdr = QLabel("Report")
        hdr.setStyleSheet("font-size:13px; font-weight:600; padding:6px;")
        layout.addWidget(hdr)

        # Export buttons
        btn_bar = QHBoxLayout()
        for fmt, label in (("pdf", "Export PDF"), ("docx", "Export DOCX"), ("xlsx", "Export Excel")):
            btn = QPushButton(label)
            btn.setFixedHeight(30)
            btn.clicked.connect(lambda _, f=fmt: self._on_export(f))
            btn_bar.addWidget(btn)
        btn_bar.addStretch()
        layout.addLayout(btn_bar)

        self._preview = QTextBrowser()
        layout.addWidget(self._preview)

    def show_result(self, result: CalculationResult) -> None:
        self._result = result
        from reporting.generator import ReportGenerator
        gen = ReportGenerator()
        gen.add_result(result)
        html = gen.render_html()
        self._preview.setHtml(html)

    def _on_export(self, fmt: str) -> None:
        ext_map = {"pdf": "PDF Files (*.pdf)", "docx": "Word Documents (*.docx)", "xlsx": "Excel Files (*.xlsx)"}
        path, _ = QFileDialog.getSaveFileName(self, f"Export {fmt.upper()}", "", ext_map.get(fmt, ""))
        if path:
            self.export_requested.emit(fmt, path)
