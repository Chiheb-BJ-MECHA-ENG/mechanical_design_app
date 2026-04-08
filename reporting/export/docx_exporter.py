"""
reporting/export/docx_exporter.py — DOCX report exporter using python-docx.
Builds a structured Word document from CalculationResult objects.
"""

from __future__ import annotations
from pathlib import Path
from typing import Any, Dict, List

from engine.core.result_model import CalculationResult
import config


class DocxExporter:
    """Exports calculation results to a .docx Word document."""

    def export(
        self,
        results: List[CalculationResult],
        metadata: Dict[str, Any],
        output_path: Path,
    ) -> bool:
        """
        Write results to output_path as a Word document.
        Returns True on success.
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        try:
            from docx import Document
            from docx.shared import Pt, RGBColor
        except ImportError:
            return False

        doc = Document()

        # Title
        title = doc.add_heading(config.APP_NAME, level=0)
        doc.add_heading("Calculation Report", level=1)

        # Metadata table
        meta_table = doc.add_table(rows=4, cols=2)
        meta_table.style = "Table Grid"
        meta_data = [
            ("Project", metadata.get("project_name", "–")),
            ("Author",  metadata.get("author", config.APP_AUTHOR)),
            ("Version", config.APP_VERSION),
            ("Unit System", metadata.get("unit_system", "SI")),
        ]
        for i, (label, value) in enumerate(meta_data):
            meta_table.cell(i, 0).text = label
            meta_table.cell(i, 1).text = str(value)

        doc.add_paragraph()

        # One section per result
        for result in results:
            doc.add_heading(result.module_id, level=2)
            doc.add_paragraph(f"Status: {result.status.upper()}")
            doc.add_paragraph(f"Standard: {result.standard or '–'}")

            if result.results:
                doc.add_heading("Results", level=3)
                tbl = doc.add_table(rows=1, cols=2)
                tbl.style = "Table Grid"
                hdr = tbl.rows[0].cells
                hdr[0].text = "Parameter"
                hdr[1].text = "Value"
                for k, v in result.results.items():
                    row = tbl.add_row().cells
                    row[0].text = str(k)
                    row[1].text = str(v)

            if result.checks:
                doc.add_heading("Code Checks", level=3)
                for chk in result.checks:
                    symbol = "✓" if chk.status == "PASS" else "✗"
                    util = f"  (η = {chk.utilization:.3f})" if chk.utilization is not None else ""
                    doc.add_paragraph(
                        f"{symbol} {chk.name}{util}",
                        style="List Bullet",
                    )

            if result.warnings:
                doc.add_heading("Warnings", level=3)
                for w in result.warnings:
                    doc.add_paragraph(w, style="List Bullet")

            doc.add_page_break()

        doc.save(str(output_path))
        return True
