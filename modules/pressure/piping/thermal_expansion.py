"""
modules/pressure/piping/thermal_expansion.py — Pipe thermal elongation and guided-cantilever minimum loop size.
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class ThermalExpansion(BaseModule):
    """Calculation module: Pipe thermal elongation and guided-cantilever minimum loop size."""

    @property
    def module_id(self) -> str:
        return "pressure.piping.thermal_expansion"

    @property
    def domain(self) -> str:
        return "Pressure"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        pass  # field-specific validation per sub-call


    def calculate(self, inputs):
        self.validate_inputs(inputs)
        import math
        L   = inputs["L_mm"]
        T1  = inputs.get("T1_C", 20.0)
        T2  = inputs["T2_C"]
        alpha = inputs.get("alpha_per_C", 12e-6)   # carbon steel default
        D_o = inputs.get("D_o_mm", 100.0)
        E   = inputs.get("E_MPa", 210_000)
        dT  = T2 - T1
        dL  = alpha * L * dT
        # Guided-cantilever: L_loop = sqrt(3·E·D_o·dL / (2·S_allow))
        S_allow = inputs.get("S_allow_MPa", 138.0)
        if S_allow > 0 and D_o > 0:
            L_loop = math.sqrt(3 * E * D_o * abs(dL) / (2 * S_allow)) if dL != 0 else 0
        else:
            L_loop = 0
        checks = []
        return CalculationResult(
            module_id=self.module_id, status="ok", inputs=inputs,
            results={"dT_C": round(dT,2), "dL_mm": round(dL,4),
                     "L_loop_min_mm": round(L_loop,2)},
            checks=checks,
            formula_log=[f"ΔL = α·L·ΔT = {alpha}×{L}×{dT} = {dL:.4f} mm",
                         f"L_loop = √(3ED·ΔL/2S) = {L_loop:.2f} mm"],
            standard="ASME B31.3 App. D", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
