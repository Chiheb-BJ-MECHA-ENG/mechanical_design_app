"""
engine/materials/material_model.py — Material dataclass with all mechanical
and physical properties needed for engineering calculations.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Material:
    """
    Full set of material properties for a single material/grade/standard combination.
    All stress values in MPa; temperature in °C; density in kg/m³.
    """
    name: str
    grade: Optional[str] = None
    standard: Optional[str] = None

    # Mechanical
    Fy: float = 0.0        # Yield strength (MPa)
    Fu: float = 0.0        # Ultimate tensile strength (MPa)
    E: float = 210000.0    # Young's modulus (MPa) — default steel
    G: float = 81000.0     # Shear modulus (MPa) — default steel
    nu: float = 0.3        # Poisson's ratio
    Fy_HT: float = 0.0     # Yield at high temperature (if known)

    # Physical
    alpha: float = 12e-6   # Coefficient of thermal expansion (1/°C) — default steel
    rho: float = 7850.0    # Density (kg/m³)
    lambda_: float = 50.0  # Thermal conductivity (W/m·K) — default steel

    # Fatigue reference (optional)
    endurance_limit: Optional[float] = None  # MPa

    def __str__(self) -> str:
        parts = [self.name]
        if self.grade:
            parts.append(self.grade)
        if self.standard:
            parts.append(f"({self.standard})")
        return " ".join(parts)

    @property
    def allowable_asme(self) -> float:
        """
        ASME VIII allowable stress: min(Fy/1.5, Fu/3.5).
        Approximate; actual values should come from ASME stress tables.
        """
        candidates = []
        if self.Fy > 0:
            candidates.append(self.Fy / 1.5)
        if self.Fu > 0:
            candidates.append(self.Fu / 3.5)
        return min(candidates) if candidates else 0.0


# ── Common material presets ──────────────────────────────────────────────────
S235 = Material("S235", grade="JR", standard="EN 10025", Fy=235.0, Fu=360.0)
S275 = Material("S275", grade="JR", standard="EN 10025", Fy=275.0, Fu=430.0)
S355 = Material("S355", grade="JR", standard="EN 10025", Fy=355.0, Fu=510.0)
A36  = Material("A36",  standard="ASTM A36",              Fy=250.0, Fu=400.0)
A572_Gr50 = Material("A572", grade="Gr.50", standard="ASTM A572", Fy=345.0, Fu=450.0)
SA516_Gr70 = Material("SA-516", grade="Gr.70", standard="ASTM A516", Fy=260.0, Fu=485.0)
