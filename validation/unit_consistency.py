"""
validation/unit_consistency.py — Unit consistency verification.
Detects mismatched unit systems in input dicts.
"""
from __future__ import annotations
from typing import Any, Dict, List

# Keys that are only sensible in SI (values in MPa range)
_SI_STRESS_KEYS = {"S_MPa", "Fy_MPa", "Sy_MPa", "Su_MPa", "Se_MPa", "E_MPa"}
# Keys that are only sensible in Imperial (values in ksi range)
_IMP_STRESS_KEYS = {"S_ksi", "Fy_ksi", "Fu_ksi"}


def detect_unit_system(inputs: Dict[str, Any]) -> str:
    """Detect whether inputs appear to be SI or Imperial."""
    if any(k in inputs for k in _IMP_STRESS_KEYS):
        return "IMPERIAL"
    if any(k in inputs for k in _SI_STRESS_KEYS):
        return "SI"
    return "UNKNOWN"


def check_stress_range(key: str, value: float, unit_system: str) -> List[str]:
    """
    Warn if a stress value looks out of range for the declared unit system.
    SI stress: typically 1–2000 MPa; Imperial: 0.1–300 ksi.
    """
    warnings = []
    if unit_system == "SI" and "MPa" in key:
        if value > 3000:
            warnings.append(f"'{key}' = {value} MPa seems very high for SI.")
        if 0 < value < 0.001:
            warnings.append(f"'{key}' = {value} MPa seems very low — did you mean kPa?")
    return warnings
