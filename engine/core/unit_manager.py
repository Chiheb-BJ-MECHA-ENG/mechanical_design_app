"""
engine/core/unit_manager.py — Central unit management using the pint library.
All engine calculations work in SI internally. The UnitManager converts
inputs from the user's chosen system before calculation, and converts
outputs back for display.
"""

from __future__ import annotations
from typing import Optional

try:
    import pint
    _ureg = pint.UnitRegistry()
    _ureg.define("MPa = 1e6 Pa")
    _ureg.define("ksi = 6894757.29 Pa")
    _PINT_AVAILABLE = True
except ImportError:
    _PINT_AVAILABLE = False
    _ureg = None


class UnitManager:
    """
    Provides unit-system switching and value conversion for the platform.

    Internally all calculations are performed in SI (N, mm, MPa, °C).
    This manager converts to/from IMPERIAL on input/output boundaries.
    """

    _SUPPORTED_SYSTEMS = ("SI", "IMPERIAL")

    def __init__(self, system: str = "SI") -> None:
        if system not in self._SUPPORTED_SYSTEMS:
            raise ValueError(f"Unsupported unit system: {system!r}. "
                             f"Choose from {self._SUPPORTED_SYSTEMS}")
        self._system = system

    # ── Public API ──────────────────────────────────────────────────────────

    def convert(self, value: float, from_unit: str, to_unit: str) -> float:
        """
        Convert a scalar value from from_unit to to_unit using pint.
        Returns the converted float value (magnitude only).
        Raises RuntimeError if pint is not installed.
        """
        if not _PINT_AVAILABLE:
            raise RuntimeError("pint is not installed. Run: pip install pint")
        qty = value * _ureg(from_unit)
        return float(qty.to(_ureg(to_unit)).magnitude)

    def set_system(self, system: str) -> None:
        if system not in self._SUPPORTED_SYSTEMS:
            raise ValueError(f"Unsupported unit system: {system!r}")
        self._system = system

    def get_system(self) -> str:
        return self._system

    def label(self, quantity: str) -> str:
        """
        Return the display unit label for a physical quantity in the
        current unit system. quantity: 'force' | 'pressure' | 'length' | etc.
        """
        from config import UNIT_SYSTEMS
        return UNIT_SYSTEMS.get(self._system, {}).get(quantity, "–")


# Module-level default instance
unit_manager = UnitManager()
