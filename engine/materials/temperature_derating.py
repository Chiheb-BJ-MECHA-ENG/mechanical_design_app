"""
engine/materials/temperature_derating.py — Temperature derating factor:
adjusts allowable stress for elevated or sub-zero temperature.
"""
from __future__ import annotations
from engine.utils.interpolation import linear_interp

# ASME VIII Div.1 Table UCS-23 (carbon steel, approximate)
_ASME_CS_DERATING = [
    (20,  1.000), (100, 0.960), (150, 0.920), (200, 0.890),
    (250, 0.860), (300, 0.830), (350, 0.800), (400, 0.760),
    (425, 0.730), (450, 0.680), (475, 0.600), (500, 0.500),
]


def derating_factor(temperature_C: float, material_type: str = "carbon_steel") -> float:
    """
    Return the derating factor f(T) for the given temperature.
    Multiply nominal allowable stress by this factor to get the
    temperature-adjusted allowable.
    """
    if material_type in ("carbon_steel", "CS"):
        return linear_interp(temperature_C, _ASME_CS_DERATING)
    # Default: no derating for other types (conservative approach: return 1.0)
    return 1.0


def adjusted_allowable(S_nominal: float, temperature_C: float,
                        material_type: str = "carbon_steel") -> float:
    """Return S_nominal × derating_factor(T)."""
    return S_nominal * derating_factor(temperature_C, material_type)
