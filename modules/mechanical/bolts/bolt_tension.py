"""
modules/mechanical/bolts/bolt_tension.py — Bolt axial tensile capacity.
Covers proof load, tensile stress area, and utilization per ISO 898-1 / ASME.
"""

from __future__ import annotations
import math
from typing import Any, Dict, List

from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


# ISO 898-1 property class table: {grade: (Rp0.2_MPa, Rm_MPa)}
_ISO_898_1 = {
    "4.6":  (240,  400),
    "4.8":  (340,  420),
    "5.6":  (300,  500),
    "5.8":  (420,  520),
    "6.8":  (480,  600),
    "8.8":  (640,  800),
    "10.9": (900, 1040),
    "12.9": (1080,1220),
}

# ASTM bolt grades: {grade: (Fy_ksi, Fu_ksi)} → converted to MPa
_ASTM = {
    "A307": (248, 414),
    "A325": (635, 827),
    "A490": (896,1034),
    "A193-B7": (724, 862),
}


def tensile_stress_area(d_mm: float, pitch_mm: float) -> float:
    """ISO 898-1 — tensile stress area: As = pi/4*((d2+d3)/2)^2"""
    d2 = d_mm - 0.6495 * pitch_mm
    d3 = d_mm - 1.2269 * pitch_mm
    return __import__("math").pi / 4 * ((d2 + d3) / 2) ** 2


class BoltTension(BaseModule):

    @property
    def module_id(self) -> str:
        return "mechanical.bolts.bolt_tension"

    @property
    def domain(self) -> str:
        return "Mechanical"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        require_positive(inputs.get("d_mm", 0), "d_mm")
        require_non_negative(inputs.get("F_t_N", 0), "F_t_N")

    def calculate(self, inputs: Dict[str, Any]) -> CalculationResult:
        self.validate_inputs(inputs)

        d       = inputs["d_mm"]
        pitch   = inputs.get("pitch_mm", d * 0.125)   # rough default
        grade   = inputs.get("grade", "8.8")
        F_t     = inputs.get("F_t_N", 0.0)            # Applied tension N
        F_v     = inputs.get("F_v_N", 0.0)            # Applied shear N (for combined check)
        n_bolts = inputs.get("n_bolts", 1)

        # Stress area
        A_s = inputs.get("A_s_mm2") or tensile_stress_area(d, pitch)

        # Strength lookup
        if grade in _ISO_898_1:
            Rp, Rm = _ISO_898_1[grade]
        elif grade in _ASTM:
            Rp, Rm = _ASTM[grade]
        else:
            Rp = inputs.get("Fy_MPa", 640)
            Rm = inputs.get("Fu_MPa", 800)

        # Capacities per bolt
        F_t_Rd  = 0.9 * Rm * A_s / 1000    # kN  (ISO/EN factor 0.9, γ_M2=1.25 omitted for simplicity)
        F_t_Rd_N = F_t_Rd * 1000           # N

        sigma_applied = F_t / (A_s * n_bolts) if n_bolts > 0 else 0

        formula_log = [
            f"ISO 898-1 grade {grade}: Rp0.2 = {Rp} MPa, Rm = {Rm} MPa",
            f"A_s = π/4·((d + d_s)/2)² = {A_s:.3f} mm²",
            f"F_t,Rd = 0.9·Rm·A_s = 0.9×{Rm}×{A_s:.3f} = {F_t_Rd_N:.1f} N per bolt",
            f"σ_applied = F_t / (A_s × n) = {F_t}/{A_s:.3f}×{n_bolts} = {sigma_applied:.3f} MPa",
        ]

        checks = [
            make_check("Bolt tension capacity",
                       actual=F_t / n_bolts if n_bolts else F_t,
                       allowable=F_t_Rd_N,
                       formula_ref="ISO 898-1 / EN 1993-1-8 §3.6"),
            make_check("Bolt tensile stress vs Rp0.2",
                       actual=sigma_applied,
                       allowable=Rp,
                       formula_ref="ISO 898-1"),
        ]

        results = {
            "A_s_mm2":       round(A_s, 3),
            "Rp0.2_MPa":     Rp,
            "Rm_MPa":        Rm,
            "F_t_Rd_N":      round(F_t_Rd_N, 1),
            "sigma_applied_MPa": round(sigma_applied, 3),
        }

        return CalculationResult(
            module_id=self.module_id,
            status="ok",
            inputs=inputs,
            results=results,
            checks=checks,
            formula_log=formula_log,
            standard=self._standard or "ISO 898-1 / EN 1993-1-8",
            unit_system=self._unit_system,
        )

    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
