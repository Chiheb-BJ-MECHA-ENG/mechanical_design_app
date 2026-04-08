"""
reporting/export/pdf_exporter.py — PDF report exporter.
Uses WeasyPrint (preferred) or ReportLab as fallback to convert HTML to PDF.
"""

from __future__ import annotations
from pathlib import Path


class PdfExporter:
    """Exports an HTML string to a PDF file."""

    def export(self, html_content: str, output_path: Path) -> bool:
        """
        Write html_content to output_path as PDF.
        Returns True on success, False on failure.
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Try WeasyPrint first
        try:
            from weasyprint import HTML
            HTML(string=html_content).write_pdf(str(output_path))
            return True
        except ImportError:
            pass

        # Fallback: ReportLab minimal plain-text PDF
        try:
            from reportlab.pdfgen import canvas
            c = canvas.Canvas(str(output_path))
            c.setFont("Helvetica", 11)
            y = 800
            for line in html_content.splitlines():
                # Strip HTML tags naively for fallback
                import re
                text = re.sub(r"<[^>]+>", "", line).strip()
                if text:
                    c.drawString(40, y, text[:100])
                    y -= 16
                    if y < 40:
                        c.showPage()
                        y = 800
            c.save()
            return True
        except ImportError:
            pass

        return False
