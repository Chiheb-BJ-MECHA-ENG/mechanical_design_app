"""
engine/standards/standard_base.py — Abstract base class for all standard modules.
Every standard-specific module (ASME, EN, API, DNV…) inherits this interface.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class StandardBase(ABC):
    """Abstract base class that every standard-specific rule module must implement."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Full standard name string, e.g. 'ASME VIII Div.1'."""

    @property
    @abstractmethod
    def edition(self) -> str:
        """Edition year string, e.g. '2023'."""

    @abstractmethod
    def allowable_stress(self, material: str, temperature: float) -> float:
        """Return the allowable stress in MPa for the given material and temperature."""

    @abstractmethod
    def weld_joint_efficiency(self, joint_type: str, radiography: str) -> float:
        """Return the weld joint efficiency factor E."""

    def get_parameter(self, key: str) -> Optional[Any]:
        """Look up a standard-specific parameter by key. Returns None if not found."""
        pass  # TODO: implement per standard
