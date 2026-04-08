"""
modules/pressure/piping/pressure_drop.py — Pipe pressure drop by Darcy-Weisbach with Moody friction factor.
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class PressureDrop(BaseModule):
    """Calculation module: Pipe pressure drop by Darcy-Weisbach with Moody friction factor."""

    @property
    def module_id(self) -> str:
        return "pressure.piping.pressure_drop"

    @property
    def domain(self) -> str:
        return "Pressure"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        pass  # field-specific validation per sub-call


    def calculate(self, inputs):
        self.validate_inputs(inputs)
        import math
        D_i = inputs["D_i_mm"] / 1000       # m
        L   = inputs["L_m"]                  # m
        Q   = inputs.get("Q_m3s", 0.001)     # m³/s
        rho = inputs.get("rho_kg_m3", 1000)  # kg/m³
        mu  = inputs.get("mu_Pa_s", 0.001)   # dynamic viscosity Pa·s
        eps = inputs.get("roughness_m", 4.6e-5)  # pipe roughness m (carbon steel)
        A_pipe = math.pi * D_i**2 / 4
        v = Q / A_pipe                        # m/s
        Re = rho * v * D_i / mu
        # Colebrook-White friction factor (iterative)
        if Re < 2300:
            f = 64 / Re                       # laminar
        else:
            # Initial guess: Swamee-Jain
            f = 0.25 / (math.log10(eps / (3.7 * D_i) + 5.74 / Re**0.9))**2
            for _ in range(20):
                rhs = -2 * math.log10(eps/(3.7*D_i) + 2.51/(Re*math.sqrt(f)))
                f_new = (1/rhs)**2
                if abs(f_new - f) < 1e-9:
                    break
                f = f_new
        dP = f * (L / D_i) * rho * v**2 / 2  # Pa
        dP_kPa = dP / 1000
        checks = []
        return CalculationResult(
            module_id=self.module_id, status="ok", inputs=inputs,
            results={"v_m_s": round(v,4), "Re": round(Re,1), "f_Darcy": round(f,6),
                     "dP_Pa": round(dP,2), "dP_kPa": round(dP_kPa,4)},
            checks=checks,
            formula_log=[f"Re = ρvD/μ = {Re:.0f}",
                         f"f = {f:.6f}  (Colebrook-White)",
                         f"ΔP = f·(L/D)·ρv²/2 = {dP:.2f} Pa  = {dP_kPa:.3f} kPa"],
            standard="Darcy-Weisbach / Colebrook-White", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
