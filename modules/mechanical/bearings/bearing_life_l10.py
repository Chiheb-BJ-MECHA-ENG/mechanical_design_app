"""
modules/mechanical/bearings/bearing_life_l10.py — Modified L10 life calculation with application factors per ISO 281:2007.
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class BearingLifeL10(BaseModule):
    """Calculation module: Modified L10 life calculation with application factors per ISO 281:2007."""

    @property
    def module_id(self) -> str:
        return "mechanical.bearings.bearing_life_l10"

    @property
    def domain(self) -> str:
        return "Mechanical"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        pass  # field-specific validation per sub-call


    def calculate(self, inputs):
        self.validate_inputs(inputs)
        C   = inputs["C_N"]              # Dynamic load rating (N)
        P   = inputs["P_eq_N"]           # Equivalent dynamic load (N)
        n   = inputs["n_rpm"]            # Speed (rpm)
        p   = inputs.get("p", 3.0)       # 3 for ball, 10/3 for roller
        a1  = inputs.get("a1", 1.0)      # Reliability factor (1.0 = 90% rel.)
        a_ISO = inputs.get("a_ISO", 1.0) # Application factor
        L10_rev = (C / P)**p             # revolutions ×10⁶
        L10h    = L10_rev * 1e6 / (60 * n)   # hours
        L_nm    = a1 * a_ISO * L10h      # modified life hours
        L_target = inputs.get("L_target_h", 20000)
        checks = [make_check("L10_modified >= target life",
                              L_target, L_nm, "ISO 281:2007", invert=True)]
        return CalculationResult(
            module_id=self.module_id, status="ok", inputs=inputs,
            results={"L10_rev_M": round(L10_rev,4), "L10h_h": round(L10h,1),
                     "L_modified_h": round(L_nm,1)},
            checks=checks,
            formula_log=[f"L10 = (C/P)^p = ({C}/{P})^{p} = {L10_rev:.4f} × 10⁶ rev",
                         f"L10h = L10×10⁶/(60n) = {L10h:.1f} h",
                         f"L_nm = a1·aSKF·L10h = {L_nm:.1f} h"],
            standard="ISO 281:2007", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
