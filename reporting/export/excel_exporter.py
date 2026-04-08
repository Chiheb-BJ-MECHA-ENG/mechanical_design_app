"""
reporting/export/excel_exporter.py — Excel calculation summary exporter.
Uses pandas + openpyxl to write results and checks to a structured workbook.
"""

from __future__ import annotations
from pathlib import Path
from typing import List

from engine.core.result_model import CalculationResult


class ExcelExporter:
    """Exports calculation results to an Excel workbook (.xlsx)."""

    def export(self, results: List[CalculationResult], output_path: Path) -> bool:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        try:
            import pandas as pd
        except ImportError:
            return False

        with pd.ExcelWriter(str(output_path), engine="openpyxl") as writer:
            # Summary sheet
            summary_rows = []
            for r in results:
                summary_rows.append({
                    "Module": r.module_id,
                    "Status": r.status,
                    "Standard": r.standard or "–",
                    "Checks": len(r.checks),
                    "Passed": sum(1 for c in r.checks if c.status == "PASS"),
                    "Failed": sum(1 for c in r.checks if c.status == "FAIL"),
                    "Timestamp": r.timestamp.isoformat(),
                })
            pd.DataFrame(summary_rows).to_excel(writer, sheet_name="Summary", index=False)

            # One sheet per result
            for r in results:
                sheet_name = r.module_id.split(".")[-1][:31]  # Excel 31-char limit
                rows = []
                for k, v in r.results.items():
                    rows.append({"Parameter": k, "Value": v})
                if rows:
                    pd.DataFrame(rows).to_excel(writer, sheet_name=sheet_name, index=False)

            # Checks sheet
            check_rows = []
            for r in results:
                for c in r.checks:
                    check_rows.append({
                        "Module": r.module_id,
                        "Check": c.name,
                        "Status": c.status,
                        "Utilization": c.utilization,
                        "Limit": c.limit,
                        "Clause": c.formula_ref or "–",
                    })
            if check_rows:
                pd.DataFrame(check_rows).to_excel(writer, sheet_name="Checks", index=False)

        return True
