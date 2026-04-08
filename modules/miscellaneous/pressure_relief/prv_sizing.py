"""
modules/miscellaneous/pressure_relief/prv_sizing.py — Pressure relief valve orifice area sizing per API 520 Part I.
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class PrvSizing(BaseModule):
    """Calculation module: Pressure relief valve orifice area sizing per API 520 Part I."""

    @property
    def module_id(self) -> str:
        return "miscellaneous.pressure_relief.prv_sizing"

    @property
    def domain(self) -> str:
        return "Miscellaneous"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        pass  # field-specific validation per sub-call


    def calculate(self, inputs):
        self.validate_inputs(inputs)
        import math
        W   = inputs["W_kg_h"]           # Required relief rate (kg/h)
        P1  = inputs["P1_MPa_a"]         # Relieving pressure absolute (MPa)
        T1  = inputs.get("T1_K", 423.0)  # Relieving temperature (K)
        MW  = inputs.get("MW", 44.0)     # Molecular weight
        Z   = inputs.get("Z", 1.0)       # Compressibility
        k   = inputs.get("k", 1.3)       # Cp/Cv ratio
        Kd  = inputs.get("Kd", 0.975)    # Discharge coefficient
        Kb  = inputs.get("Kb", 1.0)      # Back-pressure correction
        Kc  = inputs.get("Kc", 1.0)      # Combination correction
        # API 520 Eq. (1) — gas (critical flow)
        # A = W·√(T1·Z/MW) / (C·Kd·P1·Kb·Kc)
        C_const = 520 * math.sqrt(k * (2/(k+1))**((k+1)/(k-1)))
        A_mm2 = (W * math.sqrt(T1 * Z / MW)) / (C_const * Kd * P1 * 1000 * Kb * Kc) * 1e6
        checks = []
        return CalculationResult(
            module_id=self.module_id, status="ok", inputs=inputs,
            results={"A_required_mm2": round(A_mm2,4), "C_const": round(C_const,3)},
            checks=checks,
            formula_log=["API 520 Part I — Gas PRV Sizing",
                         f"C = 520√(k·(2/(k+1))^((k+1)/(k-1))) = {C_const:.3f}",
                         f"A = W·√(T·Z/MW)/(C·Kd·P·Kb·Kc) = {A_mm2:.4f} mm²"],
            standard="API 520 Part I", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
