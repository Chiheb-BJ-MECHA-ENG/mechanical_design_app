"""
modules/thermal/expansion/linear_expansion.py — Free linear thermal elongation: ΔL = α·L·ΔT.
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class LinearExpansion(BaseModule):
    """Calculation module: Free linear thermal elongation: ΔL = α·L·ΔT."""

    @property
    def module_id(self) -> str:
        return "thermal.expansion.linear_expansion"

    @property
    def domain(self) -> str:
        return "Thermal"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        for k in inputs:
            pass  # field-specific validation in each module


    def calculate(self, inputs):
        self.validate_inputs(inputs)
        alpha = inputs["alpha_per_C"]
        L = inputs["L_mm"]
        T1 = inputs.get("T1_C", 20.0)
        T2 = inputs["T2_C"]
        dT = T2 - T1
        dL = alpha * L * dT
        checks = []
        return CalculationResult(
            module_id=self.module_id, status="ok", inputs=inputs,
            results={"dT_C": round(dT,4), "dL_mm": round(dL,6)},
            checks=checks,
            formula_log=[f"ΔL = α·L·ΔT = {alpha}×{L}×{dT:.1f} = {dL:.4f} mm"],
            standard="Roark", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
