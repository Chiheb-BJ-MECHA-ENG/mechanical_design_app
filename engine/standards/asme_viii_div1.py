"""
engine/standards/asme_viii_div1.py — ASME Section VIII Division 1 allowable
stresses, weld joint efficiencies, and key design rule parameters.
"""
from __future__ import annotations
from typing import Optional
from engine.standards.standard_base import StandardBase

# Simplified S-table (MPa) for common materials at 20°C
# In production: load from data/materials/allowable_stress_asme_viii.json
_ALLOWABLE = {
    "SA-516-70":  138.0,
    "SA-106-B":   117.0,
    "SA-240-304": 138.0,
    "SA-240-316": 120.0,
    "SA-285-C":   95.0,
    "SA-36":      115.0,
}

# Weld joint efficiencies per UW-12
_JOINT_EFFICIENCY = {
    ("butt", "full_RT"):     1.00,
    ("butt", "spot_RT"):     0.85,
    ("butt", "no_RT"):       0.70,
    ("fillet", "none"):      0.49,   # UG-27(c)(2) longitudinal fillet
}


class AsmeViiiDiv1(StandardBase):
    """ASME Section VIII Division 1 — Pressure Vessels."""

    @property
    def name(self) -> str:
        return "ASME VIII Div.1"

    @property
    def edition(self) -> str:
        return "2023"

    def allowable_stress(self, material: str, temperature: float) -> float:
        """Return S (MPa) for the named material at temperature (°C)."""
        base = _ALLOWABLE.get(material, 138.0)
        # Apply temperature derating
        from engine.materials.temperature_derating import derating_factor
        return base * derating_factor(temperature)

    def weld_joint_efficiency(self, joint_type: str, radiography: str) -> float:
        """Return E for the given joint type and RT level."""
        key = (joint_type.lower(), radiography.lower())
        return _JOINT_EFFICIENCY.get(key, 0.70)

    def Y_coefficient(self, temperature_C: float, material: str = "carbon_steel") -> float:
        """ASME UG-27 Y coefficient (0.4 for ductile materials below 480°C)."""
        return 0.4 if temperature_C < 480 else 0.7


asme_viii_div1 = AsmeViiiDiv1()
