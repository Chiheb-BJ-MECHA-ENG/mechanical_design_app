"""
modules/foundations/anchor_bolts/anchor_bolt_tension.py — Cast-in anchor bolt tensile capacity: steel and concrete breakout.
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class AnchorBoltTension(BaseModule):
    """Calculation module: Cast-in anchor bolt tensile capacity: steel and concrete breakout."""

    @property
    def module_id(self) -> str:
        return "foundations.anchor_bolts.anchor_bolt_tension"

    @property
    def domain(self) -> str:
        return "Foundations"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        for k in inputs:
            pass  # field-specific validation in each module


    def calculate(self, inputs):
        self.validate_inputs(inputs)
        import math
        d = inputs["d_mm"]
        grade = inputs.get("grade", "8.8")
        h_ef = inputs.get("h_ef_mm", 8*d)   # embedment depth
        fc = inputs.get("fc_MPa", 25.0)       # concrete compressive strength
        N_Ed = inputs.get("N_Ed_N", 0.0)
        # Steel capacity
        Fu_bolt = {"8.8":800,"10.9":1040,"A307":414,"A325":827,"A490":1034}.get(grade,800)
        A_s = math.pi * (d*0.9)**2 / 4
        N_steel = 0.9 * Fu_bolt * A_s / 1.25
        # ACI 318 concrete breakout (single anchor in tension, unconfined)
        N_cb = 10 * math.sqrt(fc) * h_ef**1.5   # N  (Fuchs equation, ACI 318 Eq. D-4)
        N_cap = min(N_steel, N_cb)
        checks = [
            make_check("N_Ed vs steel capacity",   N_Ed, N_steel, "ISO 898-1"),
            make_check("N_Ed vs concrete breakout",N_Ed, N_cb,    "ACI 318-19 §17.6.2"),
        ]
        return CalculationResult(
            module_id=self.module_id, status="ok", inputs=inputs,
            results={"N_steel_N": round(N_steel,2), "N_cb_N": round(N_cb,2),
                     "N_cap_N": round(N_cap,2)},
            checks=checks,
            formula_log=[
                f"N_steel = 0.9·Fu·As/γ = {N_steel:.2f} N",
                f"N_cb = 10√fc·h_ef^1.5 = 10×√{fc}×{h_ef}^1.5 = {N_cb:.2f} N",
            ],
            standard="ACI 318-19 / ISO 898-1", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
