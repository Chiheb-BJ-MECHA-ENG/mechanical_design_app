"""
modules/structural/beams/simply_supported_beam.py — Simply supported beam calculation.
Covers bending moment, shear force, and deflection under point loads and UDL.
References: Roark's Formulas for Stress and Strain; EN 1993-1-1.
"""

from __future__ import annotations
import math
from typing import Any, Dict, List

from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check
from engine.utils.validators import require_positive, require_non_negative
from engine.utils.section_properties import i_section, SectionProperties


class SimplySupportedBeam(BaseModule):
    """
    Simply supported beam under uniform distributed load (UDL) and/or a
    central point load. Checks bending stress, shear stress, and mid-span deflection.
    """

    @property
    def module_id(self) -> str:
        return "structural.beams.simply_supported_beam"

    @property
    def domain(self) -> str:
        return "Structural"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        require_positive(inputs.get("span_mm", 0), "span_mm")
        require_non_negative(inputs.get("udl_N_per_mm", 0), "udl_N_per_mm")
        require_non_negative(inputs.get("point_load_N", 0), "point_load_N")
        require_positive(inputs.get("Iy_mm4", 1), "Iy_mm4")
        require_positive(inputs.get("Wy_mm3", 1), "Wy_mm3")
        require_positive(inputs.get("A_mm2", 1), "A_mm2")
        require_positive(inputs.get("Fy_MPa", 1), "Fy_MPa")

    def calculate(self, inputs: Dict[str, Any]) -> CalculationResult:
        self.validate_inputs(inputs)

        L   = inputs["span_mm"]
        w   = inputs.get("udl_N_per_mm", 0.0)      # N/mm
        P   = inputs.get("point_load_N", 0.0)        # N at mid-span
        E   = inputs.get("E_MPa", 210_000.0)
        Iy  = inputs["Iy_mm4"]
        Wy  = inputs["Wy_mm3"]
        A   = inputs["A_mm2"]
        Fy  = inputs["Fy_MPa"]
        gamma_M0 = inputs.get("gamma_M0", 1.0)

        # ── Reactions ─────────────────────────────────────────────────────
        R_A = w * L / 2 + P / 2          # N

        # ── Internal forces ───────────────────────────────────────────────
        M_udl   = w * L**2 / 8           # N·mm  (mid-span, UDL)
        M_point = P * L / 4              # N·mm  (mid-span, central point)
        M_max   = M_udl + M_point        # N·mm

        V_max   = R_A                    # N  (at supports)

        # ── Stresses ──────────────────────────────────────────────────────
        sigma_max = M_max / Wy           # MPa
        tau_max   = 1.5 * V_max / A      # MPa  (rectangular web approx.)

        # ── Deflection ────────────────────────────────────────────────────
        delta_udl   = 5 * w * L**4 / (384 * E * Iy)
        delta_point = P * L**3 / (48 * E * Iy)
        delta_max   = delta_udl + delta_point    # mm

        delta_limit = L / 360            # mm  (typical serviceability limit)

        # ── Allowable stresses ────────────────────────────────────────────
        f_yd = Fy / gamma_M0             # MPa
        tau_allow = f_yd / math.sqrt(3)  # MPa  (Von Mises)

        formula_log = [
            f"R_A = w·L/2 + P/2 = {w}·{L}/2 + {P}/2 = {R_A:.2f} N",
            f"M_max = w·L²/8 + P·L/4 = {M_udl:.2f} + {M_point:.2f} = {M_max:.2f} N·mm",
            f"V_max = R_A = {V_max:.2f} N",
            f"σ_max = M_max / Wy = {M_max:.2f} / {Wy:.2f} = {sigma_max:.3f} MPa",
            f"τ_max ≈ 1.5 · V_max / A = {tau_max:.3f} MPa",
            f"δ_max = 5wL⁴/384EI + PL³/48EI = {delta_max:.3f} mm",
            f"f_yd = Fy / γ_M0 = {Fy} / {gamma_M0} = {f_yd:.2f} MPa",
            f"δ_limit = L/360 = {delta_limit:.2f} mm",
        ]

        results = {
            "R_A_N":           round(R_A, 2),
            "M_max_Nmm":       round(M_max, 2),
            "V_max_N":         round(V_max, 2),
            "sigma_max_MPa":   round(sigma_max, 4),
            "tau_max_MPa":     round(tau_max, 4),
            "delta_max_mm":    round(delta_max, 6),
            "delta_limit_mm":  round(delta_limit, 4),
            "f_yd_MPa":        round(f_yd, 2),
        }

        checks = self.get_checks_from_values(sigma_max, tau_max, delta_max,
                                              f_yd, tau_allow, delta_limit)

        r = CalculationResult(
            module_id=self.module_id,
            status="ok",
            inputs=inputs,
            results=results,
            checks=checks,
            formula_log=formula_log,
            standard=self._standard or "EN 1993-1-1",
            unit_system=self._unit_system,
        )
        return r

    def get_checks_from_values(self, sigma, tau, delta, f_yd, tau_allow, delta_limit):
        return [
            make_check("Bending stress (ULS)",  sigma, f_yd,      "EN 1993-1-1 §6.2.5"),
            make_check("Shear stress (ULS)",    tau,   tau_allow,  "EN 1993-1-1 §6.2.6"),
            make_check("Deflection (SLS)",      delta, delta_limit,"EN 1993-1-1 §7.2 / L/360"),
        ]

    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
