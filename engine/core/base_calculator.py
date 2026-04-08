"""
engine/core/base_calculator.py — Abstract base class for atomic step calculators.
A BaseCalculator handles one specific computation step within a module
(e.g. cylindrical shell thickness, or Euler buckling load).
Multiple calculators may be composed inside a single BaseModule.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any, Dict, List

from engine.core.result_model import CheckResult  # noqa: F401


class BaseCalculator(ABC):
    """
    Abstract base for fine-grained atomic calculation steps.

    Usage:
        calc = SomeConcrete Calculator()
        results = calc.run(inputs)
        checks  = calc.check(results)
    """

    @abstractmethod
    def run(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the calculation step.
        Returns a flat dict of named output values (value + unit pairs recommended).
        """

    @abstractmethod
    def check(self, results: Dict[str, Any]) -> List[CheckResult]:
        """
        Evaluate code checks against the results produced by run().
        Returns a list of CheckResult objects.
        """
