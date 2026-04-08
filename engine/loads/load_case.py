"""
engine/loads/load_case.py — LoadCase dataclass representing a single set of
applied forces, moments, pressure, and temperature at one load condition.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class LoadCase:
    """Single load condition for a calculation."""
    label: str = "LC1"
    Fx: float = 0.0        # Axial force (N)
    Fy: float = 0.0        # Shear Y (N)
    Fz: float = 0.0        # Shear Z (N)
    Mx: float = 0.0        # Torsion (N·mm)
    My: float = 0.0        # Bending Y (N·mm)
    Mz: float = 0.0        # Bending Z (N·mm)
    P: float = 0.0         # Internal pressure (MPa)
    T: float = 20.0        # Temperature (°C)
    is_hydrotest: bool = False

    def resultant_shear(self) -> float:
        """Resultant transverse shear: sqrt(Fy² + Fz²)."""
        return (self.Fy**2 + self.Fz**2) ** 0.5

    def resultant_moment(self) -> float:
        """Resultant bending moment: sqrt(My² + Mz²)."""
        return (self.My**2 + self.Mz**2) ** 0.5

    def scale(self, factor: float) -> "LoadCase":
        """Return a new LoadCase with all force/moment/pressure values multiplied by factor."""
        return LoadCase(
            label=f"{self.label}×{factor}",
            Fx=self.Fx * factor, Fy=self.Fy * factor, Fz=self.Fz * factor,
            Mx=self.Mx * factor, My=self.My * factor, Mz=self.Mz * factor,
            P=self.P * factor, T=self.T,
        )
