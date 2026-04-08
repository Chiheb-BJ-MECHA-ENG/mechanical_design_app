"""
modules/structural/beams/cantilever_beam.py — Cantilever beam under tip or
distributed load. Checks bending stress, shear stress, and tip deflection.
"""
from __future__ import annotations
import math
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check
from engine.utils.validators import require_positive, require_non_negative


class CantileverBeam(BaseModule):

    @property
    def module_id(self) -> str:
        return "structural.beams.cantilever_beam"

    @property
    def domain(self) -> str:
        return "Structural"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        require_positive(inputs.get("span_mm", 0), "span_mm")
        require_non_negative(inputs.get("udl_N_per_mm", 0), "udl_N_per_mm")
        require_non_negative(inputs.get("tip_load_N", 0), "tip_load_N")
        require_positive(inputs.get("Iy_mm4", 1), "Iy_mm4")
        require_positive(inputs.get("Wy_mm3", 1), "Wy_mm3")
        require_positive(inputs.get("A_mm2", 1), "A_mm2")
        require_positive(inputs.get("Fy_MPa", 1), "Fy_MPa")

    def calculate(self, inputs: Dict[str, Any]) -> CalculationResult:
        self.validate_inputs(inputs)
        L  = inputs["span_mm"]
        w  = inputs.get("udl_N_per_mm", 0.0)
        P  = inputs.get("tip_load_N", 0.0)
        E  = inputs.get("E_MPa", 210_000.0)
        Iy = inputs["Iy_mm4"]
        Wy = inputs["Wy_mm3"]
        A  = inputs["A_mm2"]
        Fy = inputs["Fy_MPa"]
        gamma_M0 = inputs.get("gamma_M0", 1.0)

        # Fixed-end reactions
        R_fix = w * L + P
        M_fix = w * L**2 / 2 + P * L          # N·mm  (at fixed end)
        V_max = R_fix

        sigma_max = M_fix / Wy
        tau_max   = 1.5 * V_max / A

        delta_udl   = w * L**4 / (8 * E * Iy)
        delta_point = P * L**3 / (3 * E * Iy)
        delta_tip   = delta_udl + delta_point
        delta_limit = L / 250                  # typical cantilever SLS limit

        f_yd      = Fy / gamma_M0
        tau_allow = f_yd / math.sqrt(3)

        formula_log = [
            f"Cantilever beam — L={L} mm, w={w} N/mm, P={P} N",
            f"M_fix = wL²/2 + PL = {w}×{L}²/2 + {P}×{L} = {M_fix:.2f} N·mm",
            f"V_max = wL + P = {V_max:.2f} N",
            f"σ_max = M/Wy = {sigma_max:.3f} MPa",
            f"τ_max ≈ 1.5V/A = {tau_max:.3f} MPa",
            f"δ_tip = wL⁴/8EI + PL³/3EI = {delta_tip:.4f} mm",
            f"δ_limit = L/250 = {delta_limit:.2f} mm",
        ]

        results = {
            "M_fix_Nmm":      round(M_fix, 2),
            "V_max_N":        round(V_max, 2),
            "sigma_max_MPa":  round(sigma_max, 4),
            "tau_max_MPa":    round(tau_max, 4),
            "delta_tip_mm":   round(delta_tip, 6),
            "delta_limit_mm": round(delta_limit, 4),
        }

        checks = [
            make_check("Bending stress (ULS)", sigma_max, f_yd,      "EN 1993-1-1 §6.2.5"),
            make_check("Shear stress (ULS)",   tau_max,   tau_allow,  "EN 1993-1-1 §6.2.6"),
            make_check("Tip deflection (SLS)", delta_tip, delta_limit,"EN 1993-1-1 §7.2 / L/250"),
        ]

        return CalculationResult(
            module_id=self.module_id, status="ok",
            inputs=inputs, results=results, checks=checks,
            formula_log=formula_log, standard=self._standard or "EN 1993-1-1",
            unit_system=self._unit_system,
        )

    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
