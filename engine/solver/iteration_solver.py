"""
engine/solver/iteration_solver.py — Iterative solvers (bisection, Newton-Raphson)
for implicit engineering equations such as required wall thickness.
"""
from __future__ import annotations
from typing import Callable, Optional
import math


def bisection(f: Callable[[float], float],
              lo: float, hi: float,
              tol: float = 1e-8,
              max_iter: int = 100) -> float:
    """
    Bisection method: find x in [lo, hi] such that f(x) ≈ 0.
    Raises ValueError if f(lo) and f(hi) have the same sign.
    """
    flo, fhi = f(lo), f(hi)
    if flo * fhi > 0:
        raise ValueError(f"f(lo)={flo:.4g} and f(hi)={fhi:.4g} have same sign; no root in [{lo},{hi}].")
    for _ in range(max_iter):
        mid = (lo + hi) / 2
        fm = f(mid)
        if abs(fm) < tol or (hi - lo) / 2 < tol:
            return mid
        if fm * flo < 0:
            hi, fhi = mid, fm
        else:
            lo, flo = mid, fm
    return (lo + hi) / 2


def newton_raphson(f: Callable[[float], float],
                   df: Callable[[float], float],
                   x0: float,
                   tol: float = 1e-8,
                   max_iter: int = 50) -> float:
    """Newton-Raphson root finding."""
    x = x0
    for _ in range(max_iter):
        fx = f(x)
        if abs(fx) < tol:
            return x
        dfx = df(x)
        if abs(dfx) < 1e-15:
            raise ValueError("Derivative is zero; Newton-Raphson failed.")
        x -= fx / dfx
    return x
