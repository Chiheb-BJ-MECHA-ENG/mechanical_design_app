"""
modules/lifting/padeyes/padeye_full_calc.py — Complete padeye design calculation.
Covers main plate, cheek plates, pin, and weld checks per DNV 2.7-1 / EN 12079-1.
"""

from __future__ import annotations
import math
from typing import Any, Dict, List

from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class PadeyeFullCalc(BaseModule):
    """
    Full padeye design calculation per DNV 2.7-1 / EN 12079-1.

    Checks performed:
    1. Design load (SWL × DAF × skew factor)
    2. Pin hole bearing stress
    3. Shear-out (tear-out) stress
    4. Net section tension through hole
    5. Weld group stress (simplified)
    6. Pin shear stress
    """

    @property
    def module_id(self) -> str:
        return "lifting.padeyes.padeye_full_calc"

    @property
    def domain(self) -> str:
        return "Lifting"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        require_positive(inputs.get("SWL_t", 0),     "SWL_t")
        require_positive(inputs.get("R_mm", 0),       "R_mm")
        require_positive(inputs.get("r_mm", 0),       "r_mm")
        require_positive(inputs.get("t_main_mm", 0),  "t_main_mm")
        require_positive(inputs.get("weld_mm", 0),    "weld_mm")
        require_positive(inputs.get("Fy_MPa", 0),     "Fy_MPa")
        if inputs.get("r_mm", 0) >= inputs.get("R_mm", 1):
            raise ValueError("Pin hole radius (r) must be less than plate radius (R).")

    def calculate(self, inputs: Dict[str, Any]) -> CalculationResult:
        self.validate_inputs(inputs)

        # ── Inputs ────────────────────────────────────────────────────────
        SWL_t   = inputs["SWL_t"]              # Safe Working Load, metric tonnes
        DAF     = inputs.get("DAF", 1.3)        # Dynamic amplification factor
        phi_skew = inputs.get("skew_deg", 5.0) # In-plane skew angle, degrees
        sling_a  = inputs.get("sling_angle_deg", 0.0)  # Sling angle from vertical

        R       = inputs["R_mm"]               # Main plate outer radius at hole
        r       = inputs["r_mm"]               # Pin hole radius
        t_m     = inputs["t_main_mm"]          # Main plate thickness
        t_c     = inputs.get("t_cheek_mm", 0.0) # Cheek plate thickness (each side)
        a_weld  = inputs["weld_mm"]            # Fillet weld leg size (mm)
        Fy      = inputs["Fy_MPa"]             # Yield strength

        # ── Safety factors (DNV 2.7-1) ───────────────────────────────────
        gamma_f  = inputs.get("gamma_f", 1.5)   # Load factor
        gamma_m  = inputs.get("gamma_m", 1.1)   # Material factor

        g = 9.80665  # m/s²

        # ── Design load ───────────────────────────────────────────────────
        F_SWL_N  = SWL_t * 1000 * g             # N
        skew_rad = math.radians(phi_skew)
        f_skew   = 1.0 / math.cos(skew_rad)    # Skew amplification
        sling_rad = math.radians(sling_a)
        f_sling  = 1.0 / math.cos(sling_rad)   # Sling angle amplification

        F_design = F_SWL_N * DAF * f_skew * f_sling  # N

        # ── Effective plate thickness ──────────────────────────────────────
        t_eff = t_m + 2 * t_c

        # ── Allowable stresses ────────────────────────────────────────────
        f_yd  = Fy / gamma_m                        # Design yield (MPa)
        f_allow_bearing = 0.9 * Fy / gamma_m        # Bearing
        f_allow_shear   = Fy / (math.sqrt(3) * gamma_m)  # Von Mises shear
        f_allow_tension = Fy / gamma_m              # Net tension

        # ── Pin hole bearing stress ───────────────────────────────────────
        # σ_b = F / (2r · t_eff)
        A_bearing = 2 * r * t_eff                   # mm²
        sigma_b   = F_design / A_bearing            # MPa

        # ── Shear-out (tear-out) stress ───────────────────────────────────
        # Two shear planes each side of hole: A_shear = (R - r) · t_eff × 2 planes
        A_shear_out = 2 * (R - r) * t_eff           # mm²
        tau_shear   = F_design / A_shear_out         # MPa

        # ── Net section tension ───────────────────────────────────────────
        # Net width at hole = 2(R - r); tension through pin hole plane
        A_net = 2 * (R - r) * t_eff                 # mm²
        sigma_net = F_design / A_net                # MPa  (conservative = same as shear-out area)

        # ── Weld stress (simplified — single fillet weld perimeter) ──────
        # Weld on base plate; treat as circular fillet weld on plate perimeter.
        # Effective throat a = 0.707 × leg
        a_throat  = 0.707 * a_weld
        # Weld perimeter ≈ 2R × 2 sides (simplified plate perimeter at base)
        L_weld    = 4 * R                           # mm
        A_weld    = a_throat * L_weld               # mm²
        tau_weld  = F_design / A_weld               # MPa  (shear on throat)

        # ── Pin shear stress ──────────────────────────────────────────────
        # Double shear pin: A_pin = 2 × π r² / 4
        r_pin     = inputs.get("r_pin_mm", r * 0.95)   # pin radius slightly < hole
        A_pin     = 2 * math.pi * r_pin**2 / 4         # mm² double shear
        tau_pin   = F_design / A_pin                    # MPa

        formula_log = [
            f"DNV 2.7-1 / EN 12079-1 — Padeye Full Calculation",
            f"F_SWL = {SWL_t} t × {g} m/s² = {F_SWL_N:.1f} N",
            f"F_design = F_SWL × DAF × f_skew × f_sling = {F_SWL_N:.1f} × {DAF} × {f_skew:.4f} × {f_sling:.4f} = {F_design:.1f} N  ({F_design/1000:.3f} kN)",
            f"t_eff = t_main + 2·t_cheek = {t_m} + 2×{t_c} = {t_eff} mm",
            f"σ_bearing = F / (2r·t_eff) = {F_design:.1f} / ({2*r}×{t_eff}) = {sigma_b:.3f} MPa  [allow: {f_allow_bearing:.2f} MPa]",
            f"τ_shear_out = F / (2·(R-r)·t_eff) = {F_design:.1f} / {A_shear_out:.1f} = {tau_shear:.3f} MPa  [allow: {f_allow_shear:.2f} MPa]",
            f"σ_net = F / (2·(R-r)·t_eff) = {sigma_net:.3f} MPa  [allow: {f_allow_tension:.2f} MPa]",
            f"τ_weld = F / (0.707·a·L_weld) = {F_design:.1f} / {A_weld:.1f} = {tau_weld:.3f} MPa  [allow: {f_allow_shear:.2f} MPa]",
            f"τ_pin = F / (2·π·r_pin²/4) = {F_design:.1f} / {A_pin:.2f} = {tau_pin:.3f} MPa  [allow: {f_allow_shear:.2f} MPa]",
        ]

        results = {
            "F_design_kN":       round(F_design / 1000, 3),
            "t_eff_mm":          round(t_eff, 2),
            "sigma_bearing_MPa": round(sigma_b, 3),
            "tau_shear_out_MPa": round(tau_shear, 3),
            "sigma_net_MPa":     round(sigma_net, 3),
            "tau_weld_MPa":      round(tau_weld, 3),
            "tau_pin_MPa":       round(tau_pin, 3),
            "f_allow_bearing_MPa": round(f_allow_bearing, 2),
            "f_allow_shear_MPa":   round(f_allow_shear, 2),
            "f_allow_tension_MPa": round(f_allow_tension, 2),
        }

        checks = [
            make_check("Bearing stress",    sigma_b,   f_allow_bearing, "DNV 2.7-1 §4.4"),
            make_check("Shear-out stress",  tau_shear, f_allow_shear,   "DNV 2.7-1 §4.4"),
            make_check("Net tension",       sigma_net, f_allow_tension, "DNV 2.7-1 §4.4"),
            make_check("Weld shear",        tau_weld,  f_allow_shear,   "DNV 2.7-1 §4.5"),
            make_check("Pin shear",         tau_pin,   f_allow_shear,   "DNV 2.7-1 §4.6"),
        ]

        return CalculationResult(
            module_id=self.module_id,
            status="ok",
            inputs=inputs,
            results=results,
            checks=checks,
            formula_log=formula_log,
            standard=self._standard or "DNV 2.7-1",
            unit_system=self._unit_system,
        )

    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
