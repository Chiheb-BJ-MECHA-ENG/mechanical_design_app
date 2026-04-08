"""
validation/physical_bounds.py — Physical reasonableness bounds for all
input quantities. Prevents nonsensical inputs from reaching the engine.
"""
from __future__ import annotations

BOUNDS = {
    # Pressures (MPa)
    "P_MPa":         (0.0,    1000.0),
    "P1_MPa_a":      (0.0,    1000.0),
    # Temperatures (°C)
    "T_C":           (-273.0, 1600.0),
    "T1_C":          (-273.0, 1600.0),
    "T2_C":          (-273.0, 1600.0),
    # Dimensions (mm)
    "D_mm":          (1.0,    100_000.0),
    "D_o_mm":        (1.0,    100_000.0),
    "span_mm":       (10.0,   100_000.0),
    "L_mm":          (1.0,    100_000.0),
    "R_mm":          (5.0,    5_000.0),
    "r_mm":          (1.0,    2_500.0),
    "t_main_mm":     (1.0,    500.0),
    "d_mm":          (1.0,    1000.0),
    # Stresses (MPa)
    "S_MPa":         (1.0,    2_000.0),
    "Fy_MPa":        (100.0,  2_000.0),
    "Sy_MPa":        (100.0,  2_000.0),
    # Loads
    "SWL_t":         (0.001,  10_000.0),
    "F_t_N":         (0.0,    1e10),
    "load_N":        (0.0,    1e10),
    # Speed
    "n_rpm":         (0.001,  100_000.0),
    # Angles
    "sling_angle_deg": (0.0,  89.9),
    "skew_deg":        (0.0,  30.0),
}


def check_bounds(key: str, value: float) -> bool:
    """Return True if value is within the defined physical bounds for key."""
    if key not in BOUNDS:
        return True   # no bounds defined — assume OK
    lo, hi = BOUNDS[key]
    return lo <= value <= hi


def get_bounds(key: str):
    return BOUNDS.get(key, (None, None))
