"""
engine/utils/unit_tables.py — Lookup tables mapping physical quantity names
to default SI and Imperial unit strings. Used by UI components for labels.
"""

from __future__ import annotations
from typing import Dict

SI_UNITS: Dict[str, str] = {
    "force":            "N",
    "force_kn":         "kN",
    "moment":           "N·mm",
    "moment_knm":       "kN·m",
    "pressure":         "MPa",
    "pressure_kpa":     "kPa",
    "length":           "mm",
    "length_m":         "m",
    "area":             "mm²",
    "area_cm2":         "cm²",
    "volume":           "mm³",
    "second_moment":    "mm⁴",
    "section_modulus":  "mm³",
    "stress":           "MPa",
    "temperature":      "°C",
    "mass":             "kg",
    "density":          "kg/m³",
    "velocity":         "m/s",
    "angle":            "°",
    "dimensionless":    "–",
    "torque":           "N·mm",
    "spring_rate":      "N/mm",
    "thermal_exp":      "1/°C",
    "heat_flux":        "W/m²",
    "thermal_cond":     "W/(m·K)",
    "frequency":        "Hz",
    "angular_velocity": "rad/s",
}

IMPERIAL_UNITS: Dict[str, str] = {
    "force":            "lbf",
    "force_kn":         "kip",
    "moment":           "lbf·in",
    "moment_knm":       "kip·ft",
    "pressure":         "psi",
    "pressure_kpa":     "psi",
    "length":           "in",
    "length_m":         "ft",
    "area":             "in²",
    "area_cm2":         "in²",
    "volume":           "in³",
    "second_moment":    "in⁴",
    "section_modulus":  "in³",
    "stress":           "ksi",
    "temperature":      "°F",
    "mass":             "lb",
    "density":          "lb/ft³",
    "velocity":         "ft/s",
    "angle":            "°",
    "dimensionless":    "–",
    "torque":           "lbf·in",
    "spring_rate":      "lbf/in",
    "thermal_exp":      "1/°F",
    "heat_flux":        "BTU/(h·ft²)",
    "thermal_cond":     "BTU/(h·ft·°F)",
    "frequency":        "Hz",
    "angular_velocity": "rad/s",
}


def get_unit(quantity: str, system: str = "SI") -> str:
    """Return the unit string for a physical quantity in the given unit system."""
    table = SI_UNITS if system == "SI" else IMPERIAL_UNITS
    return table.get(quantity, "–")
