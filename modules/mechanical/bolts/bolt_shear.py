"""
modules/mechanical/bolts/bolt_shear.py — Bolt shear capacity in bearing-type and slip-critical connections.
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class BoltShear(BaseModule):
    """Calculation module: Bolt shear capacity in bearing-type and slip-critical connections."""

    @property
    def module_id(self) -> str:
        return "mechanical.bolts.bolt_shear"

    @property
    def domain(self) -> str:
        return "Mechanical"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        for k in inputs:
            pass  # field-specific validation in each module


    def calculate(self, inputs):
        self.validate_inputs(inputs)
        import math
        d = inputs["d_mm"]
        grade = inputs.get("grade", "8.8")
        n_shear = inputs.get("n_shear_planes", 1)
        V_Ed = inputs.get("V_Ed_N", 0.0)
        Fu_bolt = {"8.8": 800, "10.9": 1040, "4.6": 400, "A325": 827, "A490": 1034}.get(grade, 800)
        A_s = math.pi * (d * 0.9)**2 / 4
        # EN 1993-1-8 §3.6: F_v,Rd = 0.6·Fu·A_s·n_shear / γ_M2
        F_v_Rd = 0.6 * Fu_bolt * A_s * n_shear / 1.25
        checks = [make_check("V_Ed ≤ F_v,Rd", V_Ed, F_v_Rd, "EN 1993-1-8 §3.6")]
        return CalculationResult(
            module_id=self.module_id, status="ok", inputs=inputs,
            results={"A_s_mm2": round(A_s,3), "F_v_Rd_N": round(F_v_Rd,2)},
            checks=checks,
            formula_log=[f"F_v,Rd = 0.6·{Fu_bolt}·{A_s:.3f}·{n_shear}/1.25 = {F_v_Rd:.2f} N"],
            standard="EN 1993-1-8", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
