"""
modules/mechanical/shafts/shaft_combined_loading.py — Shaft von Mises equivalent
stress under combined bending and torsion (ASME elliptic criterion, Shigley Ch.6).
"""

from __future__ import annotations
import math
from typing import Any, Dict, List

from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class ShaftCombinedLoading(BaseModule):

    @property
    def module_id(self) -> str:
        return "mechanical.shafts.shaft_combined_loading"

    @property
    def domain(self) -> str:
        return "Mechanical"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        require_positive(inputs.get("d_mm", 0), "d_mm")
        require_positive(inputs.get("Sy_MPa", 0), "Sy_MPa")

    def calculate(self, inputs: Dict[str, Any]) -> CalculationResult:
        self.validate_inputs(inputs)

        d  = inputs["d_mm"]
        di = inputs.get("di_mm", 0.0)   # inner diameter (hollow shaft)
        M  = inputs.get("M_Nmm", 0.0)   # Bending moment
        T  = inputs.get("T_Nmm", 0.0)   # Torsion
        P  = inputs.get("P_N", 0.0)     # Axial force
        Sy = inputs["Sy_MPa"]           # Yield strength
        Se = inputs.get("Se_MPa", Sy * 0.5)  # Endurance limit (default 0.5Sy)
        Kt = inputs.get("Kt", 1.0)      # Stress concentration (bending)
        Kts = inputs.get("Kts", 1.0)    # Stress concentration (torsion)
        SF = inputs.get("safety_factor", 1.0)  # Applied design safety factor

        r_o = d / 2
        r_i = di / 2

        # Section properties
        I   = math.pi * (d**4 - di**4) / 64     # mm⁴
        J   = math.pi * (d**4 - di**4) / 32     # mm⁴ polar
        A   = math.pi * (d**2 - di**2) / 4      # mm²

        # Stress components
        sigma_b   = Kt  * M * r_o / I      if I > 0 else 0.0   # bending
        tau_t     = Kts * T * r_o / J      if J > 0 else 0.0   # torsion
        sigma_a   = P / A                  if A > 0 else 0.0   # axial
        sigma_max = sigma_b + sigma_a                            # total normal

        # Von Mises equivalent stress
        sigma_vm = math.sqrt(sigma_max**2 + 3 * tau_t**2)

        # ASME elliptic fatigue criterion (mean=0 assumption for fully reversed)
        # (Kt·σ_b / Se)² + (Kts·τ_t / (0.577·Sy))² = 1/n²
        denom_e = Se if Se > 0 else 1.0
        denom_t = 0.577 * Sy
        asme_lhs = (Kt * sigma_b / denom_e)**2 + (Kts * tau_t / denom_t)**2
        n_asme = 1.0 / math.sqrt(asme_lhs) if asme_lhs > 0 else float("inf")

        formula_log = [
            f"Shaft Combined Loading — d={d} mm, di={di} mm",
            f"I  = π(d⁴-di⁴)/64  = {I:.4f} mm⁴",
            f"J  = π(d⁴-di⁴)/32  = {J:.4f} mm⁴",
            f"A  = π(d²-di²)/4   = {A:.4f} mm²",
            f"σ_b = Kt·M·r/I  = {Kt}×{M}×{r_o}/{I:.4f} = {sigma_b:.3f} MPa",
            f"τ_t = Kts·T·r/J = {Kts}×{T}×{r_o}/{J:.4f} = {tau_t:.3f} MPa",
            f"σ_axial = P/A = {P}/{A:.4f} = {sigma_a:.3f} MPa",
            f"σ_vm = √(σ_total² + 3τ²) = {sigma_vm:.3f} MPa",
            f"ASME elliptic safety factor n = {n_asme:.3f}",
        ]

        results = {
            "sigma_bending_MPa":  round(sigma_b,  4),
            "sigma_axial_MPa":    round(sigma_a,  4),
            "tau_torsion_MPa":    round(tau_t,    4),
            "sigma_vm_MPa":       round(sigma_vm, 4),
            "n_ASME_elliptic":    round(n_asme,   4),
            "Sy_MPa":             Sy,
            "Se_MPa":             Se,
        }

        checks = [
            make_check("Von Mises stress vs Sy",  sigma_vm, Sy / SF,    "Shigley §6"),
            make_check("ASME elliptic n ≥ SF",    SF, n_asme, "ASME §7", invert=True),
        ]

        return CalculationResult(
            module_id=self.module_id,
            status="ok",
            inputs=inputs,
            results=results,
            checks=checks,
            formula_log=formula_log,
            standard="ASME / Shigley",
            unit_system=self._unit_system,
        )

    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
