"""
reporting/export/html_exporter.py — HTML report exporter.
Writes a standalone, self-contained HTML file with inline CSS.
"""

from __future__ import annotations
from pathlib import Path


class HtmlExporter:
    """Exports an HTML string to a standalone .html file."""

    def export(self, html_content: str, output_path: Path) -> bool:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            output_path.write_text(html_content, encoding="utf-8")
            return True
        except OSError:
            return False
