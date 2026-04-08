"""
engine/utils/validators.py — Physical reasonableness validators.
Raises ValueError with descriptive messages on invalid inputs.
"""

from __future__ import annotations
from typing import Optional


def require_positive(value: float, name: str) -> None:
    if value <= 0:
        raise ValueError(f"'{name}' must be positive (got {value}).")


def require_non_negative(value: float, name: str) -> None:
    if value < 0:
        raise ValueError(f"'{name}' must be ≥ 0 (got {value}).")


def require_in_range(value: float, lo: float, hi: float, name: str) -> None:
    if not (lo <= value <= hi):
        raise ValueError(f"'{name}' must be in [{lo}, {hi}] (got {value}).")


def require_less_than(a: float, b: float, name_a: str, name_b: str) -> None:
    if a >= b:
        raise ValueError(f"'{name_a}' ({a}) must be less than '{name_b}' ({b}).")


def require_unit_system(system: str) -> None:
    valid = ("SI", "IMPERIAL")
    if system not in valid:
        raise ValueError(f"unit_system must be one of {valid} (got '{system}').")


def require_wall_thickness(t: float, radius: float) -> None:
    """Wall thickness must be positive and less than inner radius."""
    require_positive(t, "wall_thickness")
    if t >= radius:
        raise ValueError(
            f"Wall thickness ({t}) must be less than radius ({radius})."
        )


def require_sling_angle(angle_from_vertical_deg: float) -> None:
    """Sling angle from vertical must be in [0, 89] degrees."""
    require_in_range(angle_from_vertical_deg, 0.0, 89.0, "sling_angle_from_vertical_deg")


def require_temperature(temp: float, unit_system: str = "SI") -> None:
    """Temperature must be above absolute zero."""
    lo = -273.15 if unit_system == "SI" else -459.67
    if temp <= lo:
        raise ValueError(
            f"Temperature {temp} is below absolute zero ({lo} {'°C' if unit_system=='SI' else '°F'})."
        )
