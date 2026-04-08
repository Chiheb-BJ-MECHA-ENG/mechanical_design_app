"""
modules/pressure/piping/pipe_wall_thickness.py — Minimum pipe wall thickness.
Per ASME B31.3 Eq.(3a) with mill tolerance and corrosion allowance.
"""

from __future__ import annotations
from typing import Any, Dict, List

from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class PipeWallThickness(BaseModule):

    @property
    def module_id(self) -> str:
        return "pressure.piping.pipe_wall_thickness"

    @property
    def domain(self) -> str:
        return "Pressure"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        require_positive(inputs.get("P_MPa", 0), "P_MPa")
        require_positive(inputs.get("D_o_mm", 0), "D_o_mm")
        require_positive(inputs.get("S_MPa", 0), "S_MPa")

    def calculate(self, inputs: Dict[str, Any]) -> CalculationResult:
        self.validate_inputs(inputs)

        P      = inputs["P_MPa"]
        D_o    = inputs["D_o_mm"]           # Outside diameter
        S      = inputs["S_MPa"]            # Allowable stress at temperature
        E_w    = inputs.get("E_w", 1.0)     # Weld quality factor
        Y      = inputs.get("Y", 0.4)       # ASME B31.3 Y coefficient (ductile ≥ 900°F: 0.7)
        CA     = inputs.get("CA_mm", 0.0)   # Corrosion/erosion allowance
        MT_pct = inputs.get("mill_tol_pct", 12.5)  # Mill undertolerance %
        mech   = inputs.get("mech_allow_mm", 0.0)  # Mechanical/thread allowance

        std = inputs.get("standard", self._standard or "ASME B31.3")

        # ASME B31.3 Eq.(3a): t = P·D_o / (2·(S·E_w + P·Y))
        denom = 2 * (S * E_w + P * Y)
        if denom <= 0:
            raise ValueError(f"Denominator 2(S·E_w + P·Y) = {denom:.4f} ≤ 0.")

        t_cal  = P * D_o / denom            # Pressure design thickness (mm)
        t_m    = t_cal + CA + mech          # Required thickness before mill tolerance
        t_min  = t_m / (1.0 - MT_pct / 100.0)  # Minimum ordered thickness

        # Inside diameter at t_min
        D_i    = D_o - 2 * t_min

        # MAWP: back-calculate from t_cal (no CA, no MT)
        mawp   = 2 * S * E_w * t_cal / (D_o - 2 * Y * t_cal)

        t_provided = inputs.get("t_provided_mm")

        formula_log = [
            f"ASME B31.3 Eq.(3a) — Pipe Wall Thickness",
            f"t_cal = P·D_o / (2·(S·E_w + P·Y))",
            f"     = {P}·{D_o} / (2·({S}·{E_w} + {P}·{Y})) = {t_cal:.4f} mm",
            f"t_m  = t_cal + CA + mech = {t_cal:.4f} + {CA} + {mech} = {t_m:.4f} mm",
            f"t_min = t_m / (1 - MT%) = {t_m:.4f} / {1-MT_pct/100:.4f} = {t_min:.4f} mm",
            f"MAWP = 2·S·E_w·t / (D_o - 2Y·t) = {mawp:.4f} MPa",
        ]

        checks: List[CheckResult] = []
        if t_provided is not None:
            t_prov = float(t_provided)
            checks.append(
                make_check("t_provided ≥ t_min", t_min, t_prov,
                           "ASME B31.3 Eq.(3a)", invert=True)
            )

        results = {
            "t_cal_mm":   round(t_cal, 4),
            "t_m_mm":     round(t_m, 4),
            "t_min_mm":   round(t_min, 4),
            "D_i_mm":     round(D_i, 4),
            "MAWP_MPa":   round(mawp, 4),
        }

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
