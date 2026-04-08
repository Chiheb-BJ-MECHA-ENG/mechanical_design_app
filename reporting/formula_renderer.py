"""
reporting/formula_renderer.py — FormulaRenderer: converts formula log entries
to LaTeX or HTML for display in the formula viewer and inclusion in reports.
"""

from __future__ import annotations
from typing import List


class FormulaRenderer:
    """
    Converts plain-text formula strings from a module's formula_log into
    LaTeX (for PDF reports) or MathJax-compatible HTML (for UI display).
    """

    def to_latex(self, formula: str) -> str:
        """
        Wrap a formula string in LaTeX math delimiters.
        Minimal transformation — full SymPy rendering to be added per module.
        """
        return f"$$ {formula} $$"

    def to_html(self, formula: str) -> str:
        """
        Wrap a formula string in MathJax delimiters for inline HTML rendering.
        """
        return f'\\[ {formula} \\]'

    def render_log(self, formula_log: List[str], fmt: str = "html") -> str:
        """
        Render a full formula log list as HTML or LaTeX.
        fmt: "html" | "latex"
        """
        renderer = self.to_html if fmt == "html" else self.to_latex
        lines = [renderer(f) for f in formula_log]
        if fmt == "html":
            return "<ol>" + "".join(f"<li>{l}</li>" for l in lines) + "</ol>"
        return "\n".join(lines)
