"""
modules/mechanical/shafts/shaft_bending.py — Shaft bending stress and deflection at critical sections.
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class ShaftBending(BaseModule):
    """Calculation module: Shaft bending stress and deflection at critical sections."""

    @property
    def module_id(self) -> str:
        return "mechanical.shafts.shaft_bending"

    @property
    def domain(self) -> str:
        return "Mechanical"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        for k in inputs:
            pass  # field-specific validation in each module


    def calculate(self, inputs):
        self.validate_inputs(inputs)
        import math
        d = inputs["d_mm"]; di = inputs.get("di_mm", 0.0)
        M = inputs.get("M_Nmm", 0.0); L = inputs["L_mm"]
        E = inputs.get("E_MPa", 210_000); Sy = inputs["Sy_MPa"]
        I = math.pi * (d**4 - di**4) / 64
        r_o = d / 2
        sigma_b = M * r_o / I if I > 0 else 0
        # Mid-span deflection (simply supported, central load P = M*4/L approx)
        delta = M * L**2 / (8 * E * I) if I > 0 else 0
        f_yd = Sy
        checks = [make_check("Bending stress", sigma_b, f_yd, "EN 1993")]
        return CalculationResult(
            module_id=self.module_id, status="ok", inputs=inputs,
            results={"I_mm4": round(I,4), "sigma_b_MPa": round(sigma_b,4),
                     "delta_mm": round(delta,6)},
            checks=checks,
            formula_log=[f"I = π(d⁴-di⁴)/64 = {I:.4f} mm⁴",
                         f"σ_b = M·r/I = {sigma_b:.4f} MPa"],
            standard="EN 1993", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
