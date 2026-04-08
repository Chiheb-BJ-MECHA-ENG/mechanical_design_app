"""
engine/utils/interpolation.py — Linear and bilinear interpolation utilities
for table-based standard lookups (allowable stress, flange rating, etc.).
"""

from __future__ import annotations
from typing import List, Tuple


def linear_interp(x: float, table: List[Tuple[float, float]]) -> float:
    """
    Interpolate y for given x from a sorted list of (x, y) pairs.
    Clamps to table bounds (no extrapolation).
    """
    if not table:
        raise ValueError("Empty interpolation table.")
    table = sorted(table, key=lambda p: p[0])
    if x <= table[0][0]:
        return table[0][1]
    if x >= table[-1][0]:
        return table[-1][1]
    for i in range(len(table) - 1):
        x0, y0 = table[i]
        x1, y1 = table[i + 1]
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return table[-1][1]


def bilinear_interp(
    x: float,
    y: float,
    grid_x: List[float],
    grid_y: List[float],
    values: List[List[float]],
) -> float:
    """
    Bilinear interpolation on a regular grid.
    grid_x, grid_y: sorted axis values.
    values[i][j]: value at (grid_x[i], grid_y[j]).
    Clamps to grid bounds.
    """
    def _clamp_idx(val: float, axis: List[float]) -> int:
        for k in range(len(axis) - 1):
            if axis[k] <= val <= axis[k + 1]:
                return k
        return max(0, len(axis) - 2)

    i = _clamp_idx(x, grid_x)
    j = _clamp_idx(y, grid_y)

    x0, x1 = grid_x[i], grid_x[i + 1]
    y0, y1 = grid_y[j], grid_y[j + 1]

    tx = (x - x0) / (x1 - x0) if x1 != x0 else 0.0
    ty = (y - y0) / (y1 - y0) if y1 != y0 else 0.0

    v00 = values[i][j]
    v10 = values[i + 1][j]
    v01 = values[i][j + 1]
    v11 = values[i + 1][j + 1]

    return (
        v00 * (1 - tx) * (1 - ty)
        + v10 * tx * (1 - ty)
        + v01 * (1 - tx) * ty
        + v11 * tx * ty
    )
