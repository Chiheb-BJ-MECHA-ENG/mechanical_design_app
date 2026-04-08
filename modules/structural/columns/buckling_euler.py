"""
modules/structural/columns/buckling_euler.py — Euler elastic buckling.
Critical load, slenderness ratio, and classification per EN 1993-1-1 / AISC 360.
"""

from __future__ import annotations
import math
from typing import Any, Dict, List

from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive


class BucklingEuler(BaseModule):

    @property
    def module_id(self) -> str:
        return "structural.columns.buckling_euler"

    @property
    def domain(self) -> str:
        return "Structural"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        require_positive(inputs.get("L_mm", 0), "L_mm")
        require_positive(inputs.get("I_mm4", 0), "I_mm4")
        require_positive(inputs.get("E_MPa", 1), "E_MPa")

    def calculate(self, inputs: Dict[str, Any]) -> CalculationResult:
        self.validate_inputs(inputs)

        L     = inputs["L_mm"]
        I     = inputs["I_mm4"]               # Weak-axis or governing I
        E     = inputs.get("E_MPa", 210_000)
        K     = inputs.get("K", 1.0)          # Effective length factor
        A     = inputs.get("A_mm2")            # Cross-sectional area
        Fy    = inputs.get("Fy_MPa", 355.0)
        N_Ed  = inputs.get("N_Ed_N", 0.0)     # Applied axial compression (N)
        gamma_M1 = inputs.get("gamma_M1", 1.0)

        L_eff = K * L                          # mm  effective length
        r     = math.sqrt(I / A) if A else None
        lambda_slender = L_eff / r if r else None

        # Euler critical load
        N_cr = math.pi**2 * E * I / L_eff**2   # N

        # EN 1993-1-1 non-dimensional slenderness
        if A and Fy:
            lambda_1 = math.pi * math.sqrt(E / Fy)  # reference slenderness
            lambda_bar = (lambda_slender / lambda_1) if lambda_slender else 0.0
        else:
            lambda_bar = None

        formula_log = [
            f"Euler Buckling — L={L} mm, K={K}, L_eff={L_eff} mm",
            f"N_cr = π²·E·I / L_eff² = π²×{E}×{I} / {L_eff}² = {N_cr:.2f} N  ({N_cr/1000:.3f} kN)",
        ]
        if r:
            formula_log += [
                f"r = √(I/A) = √({I}/{A}) = {r:.3f} mm",
                f"λ = L_eff/r = {L_eff}/{r:.3f} = {lambda_slender:.2f}",
            ]
        if lambda_bar is not None:
            formula_log.append(
                f"λ̄ = λ/λ₁ = {lambda_slender:.2f}/{lambda_1:.2f} = {lambda_bar:.4f}"
            )

        results = {
            "L_eff_mm":      round(L_eff, 2),
            "N_cr_N":        round(N_cr, 2),
            "N_cr_kN":       round(N_cr / 1000, 4),
            "r_mm":          round(r, 4) if r else None,
            "lambda":        round(lambda_slender, 3) if lambda_slender else None,
            "lambda_bar":    round(lambda_bar, 4) if lambda_bar else None,
        }

        checks = []
        if N_Ed > 0:
            checks.append(
                make_check("N_Ed ≤ N_cr (elastic buckling)", N_Ed, N_cr,
                           "EN 1993-1-1 §6.3.1 / Euler")
            )

        return CalculationResult(
            module_id=self.module_id,
            status="ok",
            inputs=inputs,
            results=results,
            checks=checks,
            formula_log=formula_log,
            standard=self._standard or "EN 1993-1-1",
            unit_system=self._unit_system,
        )

    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
