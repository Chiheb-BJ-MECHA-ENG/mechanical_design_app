"""
engine/materials/weld_material.py — Weld filler material properties and
matching / over-matching logic per standard.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional


@dataclass
class WeldMaterial:
    """Filler metal properties."""
    designation: str        # e.g. "E70XX", "E43", "S2Mo"
    Fu_MPa: float           # Nominal tensile strength
    Fy_MPa: Optional[float] = None
    standard: str = ""

    def is_matching(self, base_Fu_MPa: float, tolerance: float = 0.05) -> bool:
        """Return True if filler strength matches base metal within tolerance."""
        return abs(self.Fu_MPa - base_Fu_MPa) / base_Fu_MPa <= tolerance

    def is_overmatching(self, base_Fu_MPa: float) -> bool:
        return self.Fu_MPa >= base_Fu_MPa


# Common filler metals
AWS_FILLERS = {
    "E60XX":  WeldMaterial("E60XX",  415, standard="AWS A5.1"),
    "E70XX":  WeldMaterial("E70XX",  482, standard="AWS A5.1"),
    "E80XX":  WeldMaterial("E80XX",  551, standard="AWS A5.1"),
    "E90XX":  WeldMaterial("E90XX",  620, standard="AWS A5.1"),
    "E100XX": WeldMaterial("E100XX", 689, standard="AWS A5.1"),
    "ER70S":  WeldMaterial("ER70S",  482, standard="AWS A5.18"),
    "E43":    WeldMaterial("E43",    430, standard="EN ISO 2560"),
    "E46":    WeldMaterial("E46",    470, standard="EN ISO 2560"),
    "E50":    WeldMaterial("E50",    500, standard="EN ISO 2560"),
}


def get_filler(designation: str) -> Optional[WeldMaterial]:
    return AWS_FILLERS.get(designation)
