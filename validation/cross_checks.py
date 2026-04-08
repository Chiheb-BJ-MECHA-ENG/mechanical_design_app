"""
validation/cross_checks.py — Cross-parameter consistency checks.
Catches combinations that pass individual field validation but are physically
inconsistent (e.g. pin radius >= plate radius).
"""
from __future__ import annotations
from typing import Any, Dict, List, Tuple


CrossCheckResult = Tuple[bool, str]   # (passed, error_message)


def check_padeye_geometry(inputs: Dict[str, Any]) -> CrossCheckResult:
    R = inputs.get("R_mm", 1); r = inputs.get("r_mm", 0)
    if r >= R:
        return False, f"Pin hole radius r={r} must be < plate radius R={R}"
    return True, ""


def check_vessel_wall(inputs: Dict[str, Any]) -> CrossCheckResult:
    D = inputs.get("D_mm", 1); t = inputs.get("t_provided_mm")
    if t and t >= D / 2:
        return False, f"Wall thickness t={t} >= vessel radius D/2={D/2}"
    return True, ""


def check_bolt_geometry(inputs: Dict[str, Any]) -> CrossCheckResult:
    d = inputs.get("d_mm", 1); pitch = inputs.get("pitch_mm", 0)
    if pitch > d:
        return False, f"Thread pitch={pitch} > nominal diameter={d}"
    return True, ""


def check_shaft_hollow(inputs: Dict[str, Any]) -> CrossCheckResult:
    d = inputs.get("d_mm", 1); di = inputs.get("di_mm", 0)
    if di >= d:
        return False, f"Inner diameter di={di} >= outer diameter d={d}"
    return True, ""


ALL_CHECKS = [
    check_padeye_geometry,
    check_vessel_wall,
    check_bolt_geometry,
    check_shaft_hollow,
]


def run_all(inputs: Dict[str, Any]) -> List[str]:
    """Run all cross-checks and return list of error messages (empty = all OK)."""
    errors = []
    for check in ALL_CHECKS:
        ok, msg = check(inputs)
        if not ok:
            errors.append(msg)
    return errors
