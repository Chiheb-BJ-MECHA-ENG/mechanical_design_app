"""
modules/pressure/vessels/ellipsoidal_head.py — 2:1 ellipsoidal head required thickness per ASME VIII UG-32(d).
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class EllipsoidalHead(BaseModule):
    """Calculation module: 2:1 ellipsoidal head required thickness per ASME VIII UG-32(d)."""

    @property
    def module_id(self) -> str:
        return "pressure.vessels.ellipsoidal_head"

    @property
    def domain(self) -> str:
        return "Pressure"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        for k in inputs:
            pass  # field-specific validation in each module


    def calculate(self, inputs):
        self.validate_inputs(inputs)
        P = inputs["P_MPa"]; D = inputs["D_mm"]
        S = inputs["S_MPa"]; E = inputs.get("E_weld", 1.0)
        CA = inputs.get("CA_mm", 0.0)
        # ASME VIII UG-32(d): t = P·D / (2·S·E - 0.2·P)
        denom = 2 * S * E - 0.2 * P
        if denom <= 0:
            raise ValueError(f"Denom 2SE-0.2P = {denom:.3f} <= 0")
        t_calc = P * D / denom
        t_min = t_calc + CA
        mawp = 2 * S * E * t_calc / (D + 0.2 * t_calc)
        formula_log = [
            "ASME VIII UG-32(d) — 2:1 Ellipsoidal Head",
            f"t = P·D / (2·S·E - 0.2·P) = {P}·{D} / {denom:.3f} = {t_calc:.4f} mm",
            f"t_min = t + CA = {t_min:.4f} mm",
            f"MAWP = {mawp:.4f} MPa",
        ]
        t_prov = inputs.get("t_provided_mm")
        checks = []
        if t_prov:
            checks.append(make_check("t_provided >= t_min", t_min, float(t_prov), "UG-32(d)"))
        return CalculationResult(
            module_id=self.module_id, status="ok", inputs=inputs,
            results={"t_calc_mm": round(t_calc,4), "t_min_mm": round(t_min,4),
                     "MAWP_MPa": round(mawp,4)},
            checks=checks, formula_log=formula_log,
            standard="ASME VIII Div.1", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
