"""
engine/utils/math_helpers.py — Common mathematical helper functions used across
all calculation modules. Stateless pure functions only.
"""

from __future__ import annotations
import math
from typing import Union

Number = Union[int, float]


def safe_sqrt(x: float) -> float:
    """Return sqrt(x). Raises ValueError for negative x with a clear message."""
    if x < 0:
        raise ValueError(f"Cannot take sqrt of negative number: {x}")
    return math.sqrt(x)


def round_sig(x: float, sig: int = 4) -> float:
    """Round x to sig significant figures."""
    if x == 0:
        return 0.0
    d = math.ceil(math.log10(abs(x)))
    power = sig - d
    factor = 10 ** power
    return round(x * factor) / factor


def deg_to_rad(degrees: float) -> float:
    """Convert degrees to radians."""
    return math.radians(degrees)


def rad_to_deg(radians: float) -> float:
    """Convert radians to degrees."""
    return math.degrees(radians)


def sign(x: float) -> int:
    """Return +1, -1, or 0 for the sign of x."""
    if x > 0:
        return 1
    elif x < 0:
        return -1
    return 0


def clamp(value: float, lo: float, hi: float) -> float:
    """Clamp value to [lo, hi]."""
    return max(lo, min(hi, value))


def utilization_ratio(actual: float, allowable: float) -> float:
    """Return actual/allowable. Raises ZeroDivisionError if allowable == 0."""
    if allowable == 0:
        raise ZeroDivisionError("Allowable value is zero; cannot compute utilization ratio.")
    return actual / allowable


def von_mises(sigma_x: float, sigma_y: float, tau_xy: float) -> float:
    """2D von Mises equivalent stress: sqrt(sx²- sx·sy + sy² + 3·txy²)."""
    return math.sqrt(
        sigma_x**2 - sigma_x * sigma_y + sigma_y**2 + 3 * tau_xy**2
    )


def interpolate_linear(x: float, x0: float, x1: float, y0: float, y1: float) -> float:
    """Linear interpolation between (x0,y0) and (x1,y1)."""
    if x1 == x0:
        raise ValueError("x0 and x1 must be distinct for linear interpolation.")
    return y0 + (y1 - y0) * (x - x0) / (x1 - x0)


def parallel_axis(I_centroid: float, area: float, distance: float) -> float:
    """Parallel axis theorem: I = I_centroid + A * d²."""
    return I_centroid + area * distance**2
