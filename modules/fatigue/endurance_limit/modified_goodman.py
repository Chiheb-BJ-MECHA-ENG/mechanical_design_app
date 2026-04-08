"""
modules/fatigue/endurance_limit/modified_goodman.py — Modified Goodman diagram check: mean + alternating stress.
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class ModifiedGoodman(BaseModule):
    """Calculation module: Modified Goodman diagram check: mean + alternating stress."""

    @property
    def module_id(self) -> str:
        return "fatigue.endurance_limit.modified_goodman"

    @property
    def domain(self) -> str:
        return "Fatigue"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        for k in inputs:
            pass  # field-specific validation in each module


    def calculate(self, inputs):
        self.validate_inputs(inputs)
        sigma_a = inputs["sigma_a_MPa"]
        sigma_m = inputs["sigma_m_MPa"]
        Se = inputs["Se_MPa"]
        Su = inputs["Su_MPa"]
        SF = inputs.get("safety_factor", 1.0)
        # Goodman: sigma_a/Se + sigma_m/Su = 1/n
        if Se <= 0 or Su <= 0:
            raise ValueError("Se and Su must be > 0")
        lhs = sigma_a / Se + sigma_m / Su
        n = 1.0 / lhs if lhs > 0 else float("inf")
        checks = [make_check("Goodman factor n >= SF", SF, n, "Modified Goodman", invert=True)]
        return CalculationResult(
            module_id=self.module_id, status="ok", inputs=inputs,
            results={"goodman_lhs": round(lhs,4), "safety_factor_n": round(n,4)},
            checks=checks,
            formula_log=[
                f"σ_a/Se + σ_m/Su = {sigma_a}/{Se} + {sigma_m}/{Su} = {lhs:.4f}",
                f"n = 1/(σ_a/Se + σ_m/Su) = {n:.4f}",
            ],
            standard="Modified Goodman", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
