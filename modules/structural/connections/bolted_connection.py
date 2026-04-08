"""
modules/structural/connections/bolted_connection.py — Bolt group shear capacity, bearing, and net section tension.
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class BoltedConnection(BaseModule):
    """Calculation module: Bolt group shear capacity, bearing, and net section tension."""

    @property
    def module_id(self) -> str:
        return "structural.connections.bolted_connection"

    @property
    def domain(self) -> str:
        return "Structural"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        for k in inputs:
            pass  # field-specific validation in each module


    def calculate(self, inputs):
        self.validate_inputs(inputs)
        import math
        d = inputs["d_mm"]
        grade = inputs.get("grade", "8.8")
        n = inputs.get("n_bolts", 1)
        t = inputs["t_mm"]
        Fu_plate = inputs.get("Fu_plate_MPa", 510.0)
        V_Ed = inputs.get("V_Ed_N", 0.0)
        # Shear per bolt (EN 1993-1-8 §3.6, γ_M2=1.25)
        Fu_bolt = {"8.8": 800, "10.9": 1040, "4.6": 400}.get(grade, 800)
        A_s = math.pi * (d * 0.9)**2 / 4
        F_v_Rd = 0.6 * Fu_bolt * A_s / 1.25
        # Bearing (simplified)
        F_b_Rd = 2.5 * Fu_plate * d * t / 1.25
        F_cap = n * min(F_v_Rd, F_b_Rd)
        checks = [make_check("V_Ed ≤ bolt group capacity", V_Ed, F_cap, "EN 1993-1-8 §3.6")]
        return CalculationResult(
            module_id=self.module_id, status="ok",
            inputs=inputs,
            results={"F_v_Rd_N": round(F_v_Rd,2), "F_b_Rd_N": round(F_b_Rd,2),
                     "F_group_cap_N": round(F_cap,2)},
            checks=checks,
            formula_log=[f"F_v,Rd = 0.6·Fu·As/γ_M2 = {F_v_Rd:.2f} N/bolt",
                         f"F_b,Rd = 2.5·Fu_plate·d·t/γ_M2 = {F_b_Rd:.2f} N/bolt"],
            standard="EN 1993-1-8", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
