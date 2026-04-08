"""
modules/miscellaneous/skids_frames/equipment_skid.py — Equipment process skid frame beam sizing and deflection.
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class EquipmentSkid(BaseModule):
    """Calculation module: Equipment process skid frame beam sizing and deflection."""

    @property
    def module_id(self) -> str:
        return "miscellaneous.skids_frames.equipment_skid"

    @property
    def domain(self) -> str:
        return "Miscellaneous"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        for k in inputs:
            pass  # field-specific validation in each module


    def calculate(self, inputs):
        self.validate_inputs(inputs)
        import math
        W_N = inputs["W_N"]                  # Total equipment weight (N)
        L = inputs["L_mm"]                   # Skid beam span (mm)
        n_beams = inputs.get("n_beams", 2)   # Number of longitudinal beams
        E = inputs.get("E_MPa", 210_000)
        Iy = inputs["Iy_mm4"]
        Wy = inputs["Wy_mm3"]
        Fy = inputs["Fy_MPa"]
        gamma_M0 = inputs.get("gamma_M0", 1.0)
        # Load per beam (UDL equivalent)
        w = W_N / (n_beams * L)
        M_max = w * L**2 / 8
        V_max = w * L / 2
        sigma = M_max / Wy
        delta = 5 * w * L**4 / (384 * E * Iy)
        delta_limit = L / 500   # tighter limit for equipment skids
        f_yd = Fy / gamma_M0
        checks = [
            make_check("Bending stress", sigma, f_yd, "EN 1993-1-1"),
            make_check("Deflection", delta, delta_limit, "L/500 — equipment skid"),
        ]
        return CalculationResult(
            module_id=self.module_id, status="ok", inputs=inputs,
            results={"M_max_Nmm": round(M_max,2), "sigma_MPa": round(sigma,4),
                     "delta_mm": round(delta,6), "delta_limit_mm": round(delta_limit,4)},
            checks=checks,
            formula_log=[f"w = W/(n_beams·L) = {w:.3f} N/mm",
                         f"M_max = wL²/8 = {M_max:.2f} N·mm",
                         f"δ = 5wL⁴/384EI = {delta:.4f} mm"],
            standard="EN 1993-1-1", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
