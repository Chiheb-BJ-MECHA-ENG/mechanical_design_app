"""
engine/standards/en1993.py — EN 1993 (Eurocode 3) steel structure design rules.
Cross-section classification, member resistance, and interaction formulas.
"""
from __future__ import annotations
import math
from typing import Optional
from engine.standards.standard_base import StandardBase


class En1993(StandardBase):
    """EN 1993-1-1: Design of Steel Structures."""

    @property
    def name(self) -> str:
        return "EN 1993-1-1"

    @property
    def edition(self) -> str:
        return "2005+A1:2014"

    def allowable_stress(self, material: str, temperature: float) -> float:
        """Not used for EN 1993 (LRFD-based); returns fy for reference."""
        fy_map = {"S235": 235, "S275": 275, "S355": 355, "S420": 420, "S460": 460}
        return float(fy_map.get(material, 355))

    def weld_joint_efficiency(self, joint_type: str, radiography: str) -> float:
        return 1.0   # EN 1993 does not use joint efficiency factor

    def gamma_M0(self) -> float:
        return 1.0

    def gamma_M1(self) -> float:
        return 1.0

    def gamma_M2(self) -> float:
        return 1.25

    def N_pl_Rd(self, A_mm2: float, fy_MPa: float) -> float:
        """Design plastic resistance to axial force."""
        return A_mm2 * fy_MPa / self.gamma_M0()

    def M_pl_Rd(self, Wpl_mm3: float, fy_MPa: float) -> float:
        """Design plastic moment resistance."""
        return Wpl_mm3 * fy_MPa / self.gamma_M0()

    def V_pl_Rd(self, Av_mm2: float, fy_MPa: float) -> float:
        """Design shear resistance."""
        return Av_mm2 * fy_MPa / (math.sqrt(3) * self.gamma_M0())

    def chi_buckling(self, lambda_bar: float, alpha: float = 0.49) -> float:
        """Reduction factor χ for column buckling per §6.3.1."""
        phi = 0.5 * (1 + alpha * (lambda_bar - 0.2) + lambda_bar**2)
        chi = 1.0 / (phi + math.sqrt(phi**2 - lambda_bar**2))
        return min(chi, 1.0)


en1993 = En1993()
