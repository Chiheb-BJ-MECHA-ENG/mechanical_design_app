"""
engine/core/base_module.py — Abstract base class that every calculation module must inherit.
This contract defines the four mandatory interface methods and shared properties.
A module that does not implement all four methods cannot be instantiated.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from engine.core.result_model import CalculationResult, CheckResult  # noqa: F401


class BaseModule(ABC):
    """
    Abstract base for every domain-specific calculation module.

    Lifecycle:
        1. Instantiate with a unit system and optional standard.
        2. Call validate_inputs(inputs) — raises ValueError on bad input.
        3. Call calculate(inputs) — returns a CalculationResult.
        4. Inspect get_checks() and get_formula_log() on the result.

    No module may import another module. Cross-module communication
    is exclusively via api/dispatcher.py.
    """

    def __init__(self, unit_system: str = "SI", standard: Optional[str] = None) -> None:
        self._unit_system = unit_system
        self._standard = standard

    # ── Abstract interface ─────────────────────────────────────────────────

    @abstractmethod
    def validate_inputs(self, inputs: Dict[str, Any]) -> None:
        """
        Validate input dict. Raise ValueError with a descriptive message
        if any input is out of range, missing, or inconsistent.
        Must be called before calculate().
        """

    @abstractmethod
    def calculate(self, inputs: Dict[str, Any]) -> CalculationResult:
        """
        Perform the calculation and return a fully-populated CalculationResult.
        Must call validate_inputs() internally before proceeding.
        """

    @abstractmethod
    def get_checks(self, result: CalculationResult) -> List[CheckResult]:
        """
        Return a list of code checks derived from a CalculationResult.
        Called after calculate() to populate the check summary panel.
        """

    @abstractmethod
    def get_formula_log(self, result: CalculationResult) -> List[str]:
        """
        Return an ordered list of formula strings applied during the calculation,
        suitable for display in the formula viewer and inclusion in reports.
        """

    # ── Properties ─────────────────────────────────────────────────────────

    @property
    @abstractmethod
    def module_id(self) -> str:
        """Registry path string, e.g. 'structural.beams.simply_supported_beam'."""

    @property
    @abstractmethod
    def domain(self) -> str:
        """Top-level domain name, e.g. 'Structural'."""

    @property
    def standard(self) -> Optional[str]:
        return self._standard

    @property
    def unit_system(self) -> str:
        return self._unit_system
