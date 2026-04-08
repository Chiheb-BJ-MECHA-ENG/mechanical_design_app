"""
modules/mechanical/welds/fillet_weld.py — Fillet weld throat stress and capacity check.
Per AWS D1.1 directional strength method and EN 1993-1-8 §4.5.3.
"""

from __future__ import annotations
import math
from typing import Any, Dict, List

from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check
from engine.utils.validators import require_positive, require_non_negative


# Filler metal nominal strength (MPa) by classification
_FILLER_FU = {
    "E43": 430, "E50": 500, "E60": 415, "E70": 482,
    "E70XX": 482, "E80XX": 551, "E90XX": 620, "E100XX": 689,
    "ER70S": 482, "ER80S": 551,
}


class FilletWeld(BaseModule):

    @property
    def module_id(self) -> str:
        return "mechanical.welds.fillet_weld"

    @property
    def domain(self) -> str:
        return "Mechanical"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        if not inputs.get("a_mm") and not inputs.get("leg_mm"):
            raise ValueError("Provide either 'a_mm' (effective throat) or 'leg_mm' (leg size).")
        require_positive(inputs.get("L_mm", 0),  "L_mm")

    def calculate(self, inputs: Dict[str, Any]) -> CalculationResult:
        self.validate_inputs(inputs)

        a     = inputs.get("a_mm", 0.0)         # Effective throat (mm)
        leg   = inputs.get("leg_mm")            # Leg size if throat not given
        if leg:
            a = 0.707 * leg                     # Effective throat from leg

        L     = inputs["L_mm"]                  # Weld length
        F_parallel  = inputs.get("F_para_N", 0.0)    # Shear parallel to weld axis
        F_transverse = inputs.get("F_trans_N", 0.0)  # Shear transverse to weld axis
        F_normal    = inputs.get("F_norm_N", 0.0)    # Normal (tension/compression) to weld plane
        filler = inputs.get("filler", "E70XX")
        std    = inputs.get("standard", self._standard or "AWS D1.1")
        beta_w = inputs.get("beta_w", 0.85)     # EN 1993-1-8 correlation factor (0.85 for S355)
        gamma_M2 = inputs.get("gamma_M2", 1.25)

        fu_weld = _FILLER_FU.get(filler, 482)   # MPa

        A_weld = a * L                          # mm²  effective throat area

        # Stress components on effective throat plane
        sigma_perp = F_normal    / A_weld        # MPa  normal stress perpendicular to throat
        tau_perp   = F_transverse / A_weld       # MPa  shear perpendicular to weld axis
        tau_para   = F_parallel  / A_weld        # MPa  shear parallel to weld axis

        # ── EN 1993-1-8 §4.5.3 von Mises criterion ───────────────────────
        if "EN" in std or "euro" in std.lower():
            sigma_eq = math.sqrt(
                sigma_perp**2 + 3 * (tau_perp**2 + tau_para**2)
            )
            f_vw_d = fu_weld / (math.sqrt(3) * beta_w * gamma_M2)
            allow = f_vw_d
            clause = "EN 1993-1-8 §4.5.3"
            formula_log = [
                f"EN 1993-1-8 §4.5.3 — Fillet Weld",
                f"a_eff = {a:.3f} mm,  L = {L} mm,  A_w = {A_weld:.2f} mm²",
                f"σ_⊥ = F_norm/A_w = {sigma_perp:.3f} MPa",
                f"τ_⊥ = F_trans/A_w = {tau_perp:.3f} MPa",
                f"τ_∥ = F_para/A_w  = {tau_para:.3f} MPa",
                f"σ_eq = √(σ_⊥² + 3(τ_⊥² + τ_∥²)) = {sigma_eq:.3f} MPa",
                f"f_vw,d = fu/(√3·β_w·γ_M2) = {fu_weld}/(√3·{beta_w}·{gamma_M2}) = {f_vw_d:.3f} MPa",
            ]
        else:
            # AWS D1.1 — vector sum approach
            R = math.sqrt(F_parallel**2 + F_transverse**2 + F_normal**2)
            sigma_eq = R / A_weld
            # AWS D1.1 Table 2.5: allowable for fillet weld = 0.30 × Fu_weld
            allow = 0.30 * fu_weld
            clause = "AWS D1.1 Table 2.5"
            formula_log = [
                f"AWS D1.1 — Fillet Weld",
                f"a_eff = {a:.3f} mm,  L = {L} mm,  A_w = {A_weld:.2f} mm²",
                f"R = √(F_para² + F_trans² + F_norm²) = {R:.2f} N",
                f"f_resultant = R / A_w = {sigma_eq:.3f} MPa",
                f"F_w,allow = 0.30 × Fu_weld = 0.30 × {fu_weld} = {allow:.2f} MPa",
            ]

        results = {
            "a_eff_mm":        round(a, 4),
            "A_weld_mm2":      round(A_weld, 3),
            "sigma_perp_MPa":  round(sigma_perp, 4),
            "tau_perp_MPa":    round(tau_perp, 4),
            "tau_para_MPa":    round(tau_para, 4),
            "sigma_eq_MPa":    round(sigma_eq, 4),
            "allowable_MPa":   round(allow, 4),
        }

        checks = [
            make_check("Fillet weld equivalent stress", sigma_eq, allow, clause),
        ]

        return CalculationResult(
            module_id=self.module_id,
            status="ok",
            inputs=inputs,
            results=results,
            checks=checks,
            formula_log=formula_log,
            standard=std,
            unit_system=self._unit_system,
        )

    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
