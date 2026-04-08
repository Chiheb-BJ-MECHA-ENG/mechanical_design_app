"""
engine/solver/optimization_solver.py — Constrained optimisation helpers
for minimum-weight or minimum-cost engineering design problems.
"""
from __future__ import annotations
from typing import Callable, List, Optional, Tuple


def golden_section_min(f: Callable[[float], float],
                       lo: float, hi: float,
                       tol: float = 1e-6) -> float:
    """
    Golden-section search for the minimum of a unimodal function on [lo, hi].
    Returns the x that minimises f(x).
    """
    phi = (5**0.5 - 1) / 2        # golden ratio conjugate ≈ 0.618
    a, b = lo, hi
    c = b - phi * (b - a)
    d = a + phi * (b - a)
    while abs(b - a) > tol:
        if f(c) < f(d):
            b = d
        else:
            a = c
        c = b - phi * (b - a)
        d = a + phi * (b - a)
    return (a + b) / 2


def discrete_min(f: Callable[[float], float],
                 candidates: List[float]) -> Tuple[float, float]:
    """
    Evaluate f over a discrete list of candidates and return (best_x, best_f).
    Used for selecting the lightest standard section from a table.
    """
    best_x = candidates[0]
    best_f = f(candidates[0])
    for x in candidates[1:]:
        fx = f(x)
        if fx < best_f:
            best_f, best_x = fx, x
    return best_x, best_f
