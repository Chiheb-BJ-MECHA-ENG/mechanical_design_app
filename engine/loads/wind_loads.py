"""
engine/loads/wind_loads.py — Wind load per EN 1991-1-4 / ASCE 7.
Stubs for velocity pressure, pressure coefficients, and force calculation.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
import math


@dataclass
class WindLoadEN1991:
    """EN 1991-1-4 wind action parameters."""
    v_b_m_s: float           # Basic wind velocity (m/s)
    terrain_category: str    # "0", "I", "II", "III", "IV"
    z_m: float               # Height above ground (m)
    rho_air: float = 1.25    # Air density (kg/m³)

    def q_p(self) -> float:
        """Peak velocity pressure q_p(z) — simplified (no turbulence factor)."""
        # Approximate c_e(z) from terrain category and height
        c_e = {"0": 1.8, "I": 1.6, "II": 1.3, "III": 1.0, "IV": 0.8}.get(
            self.terrain_category, 1.3
        )
        return 0.5 * self.rho_air * (self.v_b_m_s * c_e) ** 2   # Pa

    def wind_force(self, area_m2: float, Cf: float = 0.8) -> float:
        """Resultant wind force F = q_p × A × Cf  (N)."""
        return self.q_p() * area_m2 * Cf
