"""
app/components/formula_viewer.py — FormulaViewer: renders formula log entries
as numbered steps using QTextBrowser with MathJax-compatible HTML.
"""

from __future__ import annotations
from typing import List
from PySide6.QtWidgets import QLabel, QTextBrowser, QVBoxLayout, QWidget


class FormulaViewer(QWidget):
    """Displays ordered formula steps from a module's formula_log."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        hdr = QLabel("Formula Log")
        hdr.setStyleSheet("font-size:13px; font-weight:600; padding:6px;")
        layout.addWidget(hdr)

        self._browser = QTextBrowser()
        self._browser.setOpenExternalLinks(False)
        layout.addWidget(self._browser)

    def show_formulas(self, formula_log: List[str]) -> None:
        if not formula_log:
            self._browser.setPlainText("No formulas logged for this calculation.")
            return
        lines = ["<ol style='font-family:monospace; line-height:1.8;'>"]
        for f in formula_log:
            lines.append(f"<li>{f}</li>")
        lines.append("</ol>")
        self._browser.setHtml("".join(lines))

    def clear(self) -> None:
        self._browser.clear()
