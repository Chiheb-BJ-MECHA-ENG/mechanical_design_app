"""
modules/dynamics/vibration/natural_frequency_beam.py — Fundamental natural frequency of beam under various boundary conditions.
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class NaturalFrequencyBeam(BaseModule):
    """Calculation module: Fundamental natural frequency of beam under various boundary conditions."""

    @property
    def module_id(self) -> str:
        return "dynamics.vibration.natural_frequency_beam"

    @property
    def domain(self) -> str:
        return "Dynamics"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        for k in inputs:
            pass  # field-specific validation in each module


    def calculate(self, inputs):
        self.validate_inputs(inputs)
        import math
        L = inputs["L_mm"] / 1000          # m
        E = inputs.get("E_MPa", 210_000) * 1e6   # Pa
        I = inputs["Iy_mm4"] * 1e-12        # m⁴
        rho = inputs.get("rho_kg_m3", 7850)
        A = inputs["A_mm2"] * 1e-6          # m²
        bc = inputs.get("bc", "SS")         # SS=simply supported, C=cantilever, FF=fixed-fixed
        mu = rho * A                         # kg/m  mass per unit length
        coeff = {"SS": math.pi**2, "C": 3.5160, "FF": 4*math.pi**2}.get(bc, math.pi**2)
        omega_n = coeff * math.sqrt(E * I / (mu * L**4))   # rad/s
        f_n = omega_n / (2 * math.pi)       # Hz
        T_n = 1 / f_n if f_n > 0 else float("inf")
        checks = []
        f_excite = inputs.get("f_excite_Hz")
        if f_excite:
            r_freq = f_excite / f_n
            DAF = 1 / abs(1 - r_freq**2) if abs(1 - r_freq**2) > 0.05 else 20.0
            checks.append(make_check("Frequency ratio r ≠ 1 (resonance)", r_freq, 0.85,
                                     "EN 1991 / ISO 10137", invert=False) if r_freq > 0.85
                          else make_check("Frequency ratio safe", r_freq, 0.85,
                                          "ISO 10137"))
        return CalculationResult(
            module_id=self.module_id, status="ok", inputs=inputs,
            results={"omega_n_rad_s": round(omega_n,4), "f_n_Hz": round(f_n,4),
                     "T_n_s": round(T_n,6)},
            checks=checks,
            formula_log=[f"f_n = β²/(2π) · √(EI/μL⁴) = {f_n:.4f} Hz  (BC={bc})"],
            standard="EN 1990 / Blevins", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
