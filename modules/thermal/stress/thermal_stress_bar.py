"""
modules/thermal/stress/thermal_stress_bar.py — Thermal stress in a fully constrained bar or rod: σ = E·α·ΔT.
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class ThermalStressBar(BaseModule):
    """Calculation module: Thermal stress in a fully constrained bar or rod: σ = E·α·ΔT."""

    @property
    def module_id(self) -> str:
        return "thermal.stress.thermal_stress_bar"

    @property
    def domain(self) -> str:
        return "Thermal"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        pass  # field-specific validation per sub-call


    def calculate(self, inputs):
        self.validate_inputs(inputs)
        E     = inputs.get("E_MPa", 210_000)
        alpha = inputs.get("alpha_per_C", 12e-6)
        T1    = inputs.get("T1_C", 20.0)
        T2    = inputs["T2_C"]
        Fy    = inputs.get("Fy_MPa", 355.0)
        dT    = T2 - T1
        sigma = E * alpha * abs(dT)
        checks = [make_check("Thermal stress vs Fy", sigma, Fy, "Roark / EN 1993")]
        return CalculationResult(
            module_id=self.module_id, status="ok", inputs=inputs,
            results={"dT_C": round(dT,2), "sigma_thermal_MPa": round(sigma,4)},
            checks=checks,
            formula_log=[f"σ = E·α·|ΔT| = {E}×{alpha}×{abs(dT):.1f} = {sigma:.4f} MPa"],
            standard="Roark / EN 1993", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
