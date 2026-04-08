"""
engine/loads/seismic_loads.py — Seismic load per EN 1998 / ASCE 7.
Equivalent lateral force procedure.
"""
from __future__ import annotations
from dataclasses import dataclass


@dataclass
class SeismicLoadEN1998:
    """EN 1998-1 equivalent lateral force parameters."""
    ag: float          # Peak ground acceleration (m/s²)
    S: float = 1.0     # Soil factor
    gamma_I: float = 1.0  # Importance factor
    q: float = 1.5     # Behaviour factor (ductility)

    def design_ag(self) -> float:
        """Design ground acceleration a_gd = γ_I · ag."""
        return self.gamma_I * self.ag

    def base_shear(self, W_N: float, T1: float) -> float:
        """
        Approximate base shear: V = S_d(T1) × m
        S_d(T1) simplified: a_gd × S × 2.5 / q  (plateau response)
        """
        Sd = self.design_ag() * self.S * 2.5 / self.q
        m = W_N / 9.81
        return Sd * m   # N
