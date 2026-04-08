"""
modules/lifting/slings/wire_rope_sling.py — Wire rope sling WLL, sling angle reduction factor, and utilization.
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class WireRopeSling(BaseModule):
    """Calculation module: Wire rope sling WLL, sling angle reduction factor, and utilization."""

    @property
    def module_id(self) -> str:
        return "lifting.slings.wire_rope_sling"

    @property
    def domain(self) -> str:
        return "Lifting"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        for k in inputs:
            pass  # field-specific validation in each module


    def calculate(self, inputs):
        self.validate_inputs(inputs)
        import math
        F_load = inputs["load_N"]
        n = inputs.get("n_legs", 2)
        angle_deg = inputs.get("sling_angle_deg", 0.0)
        WLL_N = inputs["WLL_N"]
        angle_rad = math.radians(angle_deg)
        cos_a = math.cos(angle_rad)
        if cos_a < 1e-9:
            raise ValueError("Sling angle >= 90 deg from vertical.")
        # Tension in each leg
        T_leg = F_load / (n * cos_a)
        util = T_leg / WLL_N
        checks = [make_check("Sling leg tension vs WLL", T_leg, WLL_N, "EN 13414 / ASME B30.9")]
        return CalculationResult(
            module_id=self.module_id, status="ok", inputs=inputs,
            results={"T_leg_N": round(T_leg,2), "utilization": round(util,4),
                     "angle_factor": round(1/cos_a,4)},
            checks=checks,
            formula_log=[f"T_leg = F/(n·cos α) = {F_load}/({{n}}·cos {angle_deg}°) = {T_leg:.2f} N"],
            standard="EN 13414", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
