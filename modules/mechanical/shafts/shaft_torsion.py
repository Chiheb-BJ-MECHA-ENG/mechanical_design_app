"""
modules/mechanical/shafts/shaft_torsion.py — Solid and hollow shaft torsional shear stress and angle of twist.
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class ShaftTorsion(BaseModule):
    """Calculation module: Solid and hollow shaft torsional shear stress and angle of twist."""

    @property
    def module_id(self) -> str:
        return "mechanical.shafts.shaft_torsion"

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
        T = inputs.get("T_Nmm", 0.0); L = inputs["L_mm"]
        G = inputs.get("G_MPa", 81_000)
        Sy = inputs["Sy_MPa"]
        J = math.pi * (d**4 - di**4) / 32
        r_o = d / 2
        tau = T * r_o / J if J > 0 else 0
        phi_rad = T * L / (G * J) if J > 0 else 0
        phi_deg = math.degrees(phi_rad)
        tau_allow = 0.577 * Sy   # Von Mises
        checks = [make_check("Torsional shear stress", tau, tau_allow, "Shigley §3")]
        return CalculationResult(
            module_id=self.module_id, status="ok", inputs=inputs,
            results={"J_mm4": round(J,4), "tau_MPa": round(tau,4),
                     "phi_deg": round(phi_deg,4)},
            checks=checks,
            formula_log=[f"J = π(d⁴-di⁴)/32 = {J:.4f} mm⁴",
                         f"τ = T·r/J = {tau:.4f} MPa",
                         f"φ = TL/GJ = {phi_deg:.4f}°"],
            standard="Shigley / EN", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
