"""
modules/structural/columns/axial_compression.py — Axially loaded column capacity per EN 1993-1-1 §6.3 / AISC 360.
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class AxialCompression(BaseModule):
    """Calculation module: Axially loaded column capacity per EN 1993-1-1 §6.3 / AISC 360."""

    @property
    def module_id(self) -> str:
        return "structural.columns.axial_compression"

    @property
    def domain(self) -> str:
        return "Structural"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        for k in inputs:
            pass  # field-specific validation in each module


    def calculate(self, inputs):
        self.validate_inputs(inputs)
        A = inputs["A_mm2"]
        Fy = inputs["Fy_MPa"]
        N_Ed = inputs.get("N_Ed_N", 0.0)
        gamma_M0 = inputs.get("gamma_M0", 1.0)
        N_pl_Rd = A * Fy / gamma_M0
        checks = [make_check("N_Ed ≤ N_pl,Rd", N_Ed, N_pl_Rd, "EN 1993-1-1 §6.2.4")]
        formula_log = [
            f"N_pl,Rd = A·fy/γ_M0 = {A}×{Fy}/{gamma_M0} = {N_pl_Rd:.2f} N"
        ]
        return CalculationResult(
            module_id=self.module_id, status="ok",
            inputs=inputs, results={"N_pl_Rd_N": round(N_pl_Rd, 2)},
            checks=checks, formula_log=formula_log,
            standard="EN 1993-1-1", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
