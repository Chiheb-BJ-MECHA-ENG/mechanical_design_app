"""
modules/pressure/vessels/cylindrical_shell.py — Cylindrical pressure vessel shell.
Required wall thickness per ASME VIII Div.1 UG-27 and EN 13445-3 §7.4.2.
"""

from __future__ import annotations
import math
from typing import Any, Dict, List

from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class CylindricalShell(BaseModule):
    """
    Minimum required wall thickness for a cylindrical pressure vessel shell.
    Supports ASME VIII Div.1 (circumferential stress governs for t < R/2)
    and EN 13445-3 §7.4.2.
    """

    @property
    def module_id(self) -> str:
        return "pressure.vessels.cylindrical_shell"

    @property
    def domain(self) -> str:
        return "Pressure"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        require_positive(inputs.get("P_MPa", 0), "P_MPa")
        require_positive(inputs.get("D_mm", 0),  "D_mm")
        require_positive(inputs.get("S_MPa", 0), "S_MPa")
        e = inputs.get("E_weld", inputs.get("E", 1.0))
        if not (0 < e <= 1.0):
            raise ValueError(f"Weld joint efficiency E must be in (0, 1] (got {e}).")

    def calculate(self, inputs: Dict[str, Any]) -> CalculationResult:
        self.validate_inputs(inputs)

        P  = inputs["P_MPa"]                        # Design pressure
        D  = inputs["D_mm"]                         # Inside diameter
        S  = inputs["S_MPa"]                        # Allowable stress
        E  = inputs.get("E_weld", inputs.get("E", 1.0))   # Weld joint efficiency
        Y  = inputs.get("Y", 0.4)                   # ASME Y coefficient (0.4 for t<0.5R)
        CA = inputs.get("CA_mm", inputs.get("corrosion_mm", 0.0))  # Corrosion allowance
        std = inputs.get("standard", self._standard or "ASME VIII Div.1")

        R = D / 2.0   # Inside radius

        if "ASME" in std:
            # ASME VIII Div.1 UG-27(c)(1) — circumferential stress (hoop)
            # t = P·R / (S·E - 0.6·P)
            denom = S * E - 0.6 * P
            if denom <= 0:
                raise ValueError(
                    f"Denominator S·E - 0.6·P = {denom:.3f} ≤ 0. "
                    "Check pressure and allowable stress."
                )
            t_circ = P * R / denom

            # ASME VIII Div.1 UG-27(c)(2) — longitudinal stress
            # t = P·R / (2·S·E + 0.4·P)
            t_long = P * R / (2 * S * E + 0.4 * P)

            t_calc = max(t_circ, t_long)
            governing = "circumferential" if t_circ >= t_long else "longitudinal"

            formula_log = [
                f"ASME VIII Div.1 UG-27 — Cylindrical Shell",
                f"t_circ = P·R / (S·E - 0.6·P) = {P}·{R} / ({S}·{E} - 0.6·{P}) = {t_circ:.4f} mm",
                f"t_long = P·R / (2·S·E + 0.4·P) = {P}·{R} / (2·{S}·{E} + 0.4·{P}) = {t_long:.4f} mm",
                f"Governing: {governing}  →  t_calc = {t_calc:.4f} mm",
                f"t_min = t_calc + CA = {t_calc:.4f} + {CA} = {t_calc + CA:.4f} mm",
            ]

        else:  # EN 13445-3 §7.4.2
            # e = P·Di / (2·f·z - P)
            f_allow = S
            z = E
            denom_en = 2 * f_allow * z - P
            if denom_en <= 0:
                raise ValueError(f"EN 13445: denominator 2·f·z - P = {denom_en:.3f} ≤ 0.")
            t_circ = P * D / denom_en
            t_calc = t_circ
            t_long = P * D / (4 * f_allow * z + 2 * P)   # Longitudinal
            governing = "circumferential"

            formula_log = [
                f"EN 13445-3 §7.4.2 — Cylindrical Shell",
                f"e = P·Di / (2·f·z - P) = {P}·{D} / (2·{f_allow}·{z} - {P}) = {t_circ:.4f} mm",
                f"t_min = e + CA = {t_circ:.4f} + {CA} = {t_circ + CA:.4f} mm",
            ]

        t_min = t_calc + CA

        # MAWP (back-calculation from t_calc, no CA)
        if "ASME" in std:
            mawp = S * E * t_calc / (R + 0.6 * t_calc)
        else:
            mawp = 2 * S * E * t_calc / (D + t_calc)

        # Provided thickness check
        t_provided = inputs.get("t_provided_mm")
        checks: List[CheckResult] = [
            info_check("Governing stress", f"Wall thickness governed by {governing} stress."),
        ]
        if t_provided is not None:
            checks.append(
                make_check(
                    "Provided thickness ≥ t_min",
                    actual=t_min,
                    allowable=float(t_provided),
                    formula_ref="UG-27 / §7.4.2",
                    invert=False,
                )
            )

        results = {
            "t_circ_mm":    round(t_circ, 4),
            "t_long_mm":    round(t_long if "ASME" in std else t_long, 4),
            "t_calc_mm":    round(t_calc, 4),
            "t_min_mm":     round(t_min, 4),
            "MAWP_MPa":     round(mawp, 4),
            "governing":    governing,
            "standard":     std,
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
