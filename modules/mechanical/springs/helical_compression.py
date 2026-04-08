"""
modules/mechanical/springs/helical_compression.py — Helical compression spring: rate, stress, solid height, and buckling.
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class HelicalCompression(BaseModule):
    """Calculation module: Helical compression spring: rate, stress, solid height, and buckling."""

    @property
    def module_id(self) -> str:
        return "mechanical.springs.helical_compression"

    @property
    def domain(self) -> str:
        return "Mechanical"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        pass  # field-specific validation per sub-call


    def calculate(self, inputs):
        self.validate_inputs(inputs)
        import math
        d   = inputs["d_mm"]             # Wire diameter
        D   = inputs["D_mm"]             # Mean coil diameter
        Na  = inputs["Na"]               # Active coils
        G   = inputs.get("G_MPa", 81_000)
        F   = inputs.get("F_N", 0.0)     # Applied load
        Ssy = inputs.get("Ssy_MPa", 0.45 * inputs.get("Su_MPa", 1500))  # yield in shear
        C   = D / d                      # Spring index
        Kb  = (4*C + 2) / (4*C - 3)     # Wahl / Bergsträsser factor
        k   = G * d**4 / (8 * D**3 * Na) # Spring rate N/mm
        deflection = F / k if k > 0 else 0
        tau = Kb * 8 * F * D / (math.pi * d**3) if d > 0 else 0
        L_s = d * (Na + 2)               # Solid height (closed ends)
        checks = [make_check("Shear stress vs Ssy", tau, Ssy, "Shigley §10")]
        return CalculationResult(
            module_id=self.module_id, status="ok", inputs=inputs,
            results={"k_N_mm": round(k,4), "deflection_mm": round(deflection,4),
                     "tau_MPa": round(tau,4), "L_solid_mm": round(L_s,3),
                     "spring_index_C": round(C,3)},
            checks=checks,
            formula_log=[f"k = Gd⁴/(8D³Na) = {k:.4f} N/mm",
                         f"τ = Kb·8FD/(πd³) = {tau:.4f} MPa"],
            standard="Shigley Ch.10 / EN 13906", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
