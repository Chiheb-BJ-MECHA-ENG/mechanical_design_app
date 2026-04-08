"""
modules/lifting/rigging/cog_calculation.py — Centre of gravity calculation from component masses and coordinates.
"""
from __future__ import annotations
from typing import Any, Dict, List
from engine.core.base_module import BaseModule
from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check
from engine.utils.validators import require_positive, require_non_negative


class CogCalculation(BaseModule):
    """Calculation module: Centre of gravity calculation from component masses and coordinates."""

    @property
    def module_id(self) -> str:
        return "lifting.rigging.cog_calculation"

    @property
    def domain(self) -> str:
        return "Lifting"

    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        pass  # field-specific validation per sub-call


    def calculate(self, inputs):
        self.validate_inputs(inputs)
        components = inputs.get("components", [])
        # components: list of {"label":str, "mass_kg":float, "x_mm":float, "y_mm":float, "z_mm":float}
        total_m = sum(c["mass_kg"] for c in components)
        if total_m <= 0:
            raise ValueError("Total mass must be > 0")
        cog_x = sum(c["mass_kg"] * c.get("x_mm",0) for c in components) / total_m
        cog_y = sum(c["mass_kg"] * c.get("y_mm",0) for c in components) / total_m
        cog_z = sum(c["mass_kg"] * c.get("z_mm",0) for c in components) / total_m
        checks = []
        return CalculationResult(
            module_id=self.module_id, status="ok", inputs=inputs,
            results={"total_mass_kg": round(total_m,3),
                     "COG_x_mm": round(cog_x,3), "COG_y_mm": round(cog_y,3),
                     "COG_z_mm": round(cog_z,3)},
            checks=checks,
            formula_log=[f"Total mass = {total_m:.3f} kg",
                         f"COG = ({cog_x:.3f}, {cog_y:.3f}, {cog_z:.3f}) mm"],
            standard="DNV 2.7-1 / EN 12079", unit_system=self._unit_system,
        )


    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        return result.checks

    def get_formula_log(self, result: CalculationResult) -> List[str]:
        return result.formula_log
