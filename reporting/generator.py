"""
reporting/generator.py — ReportGenerator: orchestrates report assembly from
CalculationResult objects. Renders HTML via Jinja2 templates then delegates
to exporters for PDF, DOCX, and Excel output.
"""

from __future__ import annotations
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    from jinja2 import Environment, FileSystemLoader
    _JINJA2 = True
except ImportError:
    _JINJA2 = False

import config
from engine.core.result_model import CalculationResult


class ReportGenerator:
    """
    Assembles a formatted calculation report from one or more CalculationResult objects.

    Usage:
        gen = ReportGenerator()
        gen.add_result(result)
        html = gen.render_html()
        gen.export_pdf(Path("report.pdf"))
    """

    def __init__(self) -> None:
        self._results: List[CalculationResult] = []
        self._metadata: Dict[str, Any] = {
            "project_name": "Untitled Project",
            "author": config.APP_AUTHOR,
            "app_name": config.APP_NAME,
            "app_version": config.APP_VERSION,
        }
        if _JINJA2:
            self._env = Environment(
                loader=FileSystemLoader(str(config.ROOT_DIR / "reporting" / "templates")),
                autoescape=True,
            )

    def add_result(self, result: CalculationResult) -> None:
        self._results.append(result)

    def set_metadata(self, **kwargs: Any) -> None:
        self._metadata.update(kwargs)

    def render_html(self) -> str:
        """Render the report as an HTML string."""
        if not _JINJA2:
            return self._render_html_fallback()
        try:
            template = self._env.get_template("base_template.html")
            return template.render(
                title=f"Calculation Report — {self._metadata.get('project_name','')}",
                results=self._results,
                **self._metadata,
            )
        except Exception:
            return self._render_html_fallback()

    def _render_html_fallback(self) -> str:
        """Minimal HTML report without Jinja2."""
        lines = [f"<h1>{config.APP_NAME} — Calculation Report</h1>"]
        for r in self._results:
            lines.append(f"<h2>{r.module_id}</h2>")
            lines.append(f"<p>Status: {r.status}</p>")
            lines.append(f"<p>{r.summary()}</p>")
        return "\n".join(lines)

    def export_pdf(self, output_path: Path) -> bool:
        """Export report to PDF. Returns True on success."""
        from reporting.export.pdf_exporter import PdfExporter
        return PdfExporter().export(self.render_html(), output_path)

    def export_docx(self, output_path: Path) -> bool:
        """Export report to DOCX. Returns True on success."""
        from reporting.export.docx_exporter import DocxExporter
        return DocxExporter().export(self._results, self._metadata, output_path)

    def export_excel(self, output_path: Path) -> bool:
        """Export results summary to Excel. Returns True on success."""
        from reporting.export.excel_exporter import ExcelExporter
        return ExcelExporter().export(self._results, output_path)
