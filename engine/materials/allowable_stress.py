"""
engine/materials/allowable_stress.py — AllowableStress: derives S_allow from
yield/UTS and standard-specific safety factors.
"""
from __future__ import annotations
from typing import Optional
from engine.materials.material_model import Material


class AllowableStress:
    """Computes allowable design stress from material properties and standard."""

    @staticmethod
    def asme_viii(material: Material, temperature_C: float = 20.0) -> float:
        """ASME Section VIII Div.1 allowable stress: min(Sy/1.5, Su/3.5)."""
        candidates = []
        if material.Fy > 0:
            candidates.append(material.Fy / 1.5)
        if material.Fu > 0:
            candidates.append(material.Fu / 3.5)
        return min(candidates) if candidates else 0.0

    @staticmethod
    def en13445(material: Material, temperature_C: float = 20.0) -> float:
        """EN 13445 allowable: min(Rp0.2/1.5, Rm/2.4)."""
        candidates = []
        if material.Fy > 0:
            candidates.append(material.Fy / 1.5)
        if material.Fu > 0:
            candidates.append(material.Fu / 2.4)
        return min(candidates) if candidates else 0.0

    @staticmethod
    def en1993(material: Material) -> float:
        """EN 1993-1-1 design yield strength: fy / gamma_M0 (gamma_M0=1.0)."""
        return material.Fy / 1.0

    @staticmethod
    def aisc_asd(material: Material) -> float:
        """AISC ASD allowable bending stress: 0.66 Fy."""
        return 0.66 * material.Fy

    def get(self, material: Material, standard: str,
            temperature_C: float = 20.0) -> float:
        """Dispatch to the correct standard method."""
        s = standard.upper()
        if "ASME VIII" in s or "ASME 8" in s:
            return self.asme_viii(material, temperature_C)
        elif "EN 13445" in s:
            return self.en13445(material, temperature_C)
        elif "EN 1993" in s or "EUROCODE 3" in s:
            return self.en1993(material)
        elif "AISC" in s and "ASD" in s:
            return self.aisc_asd(material)
        else:
            return self.asme_viii(material, temperature_C)
