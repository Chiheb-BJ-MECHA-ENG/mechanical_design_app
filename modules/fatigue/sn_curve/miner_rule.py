"""
modules/fatigue/sn_curve/miner_rule.py — Palmgren-Miner linear damage summation: D = Σ(ni/Ni) ≤ 1.
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class MinerRule(BaseModule):
    """Calculation module: Palmgren-Miner linear damage summation: D = Σ(ni/Ni) ≤ 1."""

    @property
    def module_id(self) -> str:
        return "fatigue.sn_curve.miner_rule"

    @property
    def domain(self) -> str:
        return "Fatigue"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        pass  # field-specific validation per sub-call


    def calculate(self, inputs):
        self.validate_inputs(inputs)
        cycles = inputs.get("cycles", [])
        # cycles: list of {"n_applied": float, "N_allowable": float, "label": str}
        D_total = 0.0
        formula_log = ["Palmgren-Miner Rule: D = Σ(ni/Ni)"]
        for c in cycles:
            ni = c.get("n_applied", 0)
            Ni = c.get("N_allowable", 1)
            Di = ni / Ni if Ni > 0 else 0
            D_total += Di
            formula_log.append(f"  {c.get('label','?')}: {ni}/{Ni} = {Di:.6f}")
        formula_log.append(f"D_total = {D_total:.6f}")
        D_limit = inputs.get("D_limit", 1.0)
        checks = [make_check("Miner damage sum D ≤ D_limit", D_total, D_limit,
                              "Palmgren-Miner / IIW")]
        return CalculationResult(
            module_id=self.module_id, status="ok", inputs=inputs,
            results={"D_total": round(D_total,6), "D_limit": D_limit},
            checks=checks, formula_log=formula_log,
            standard="Palmgren-Miner / IIW", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
