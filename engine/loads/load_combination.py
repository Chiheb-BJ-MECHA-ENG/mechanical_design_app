"""
engine/loads/load_combination.py — LoadCombination: weighted sum of LoadCase objects
per a given design standard (ULS, SLS, ASD, LRFD).
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from engine.loads.load_case import LoadCase


@dataclass
class LoadCombination:
    """
    A named linear combination of load cases with partial safety factors.
    combo = Σ(γi × LCi)
    """
    label: str
    standard: str = "EN 1990"           # e.g. "EN 1990", "AISC ASD", "AISC LRFD"
    combination_type: str = "ULS"        # "ULS" | "SLS" | "ASD" | "LRFD"
    _terms: List[Tuple[float, LoadCase]] = field(default_factory=list, repr=False)

    def add(self, load_case: LoadCase, gamma: float = 1.0) -> "LoadCombination":
        """Add a load case with its partial safety factor."""
        self._terms.append((gamma, load_case))
        return self

    def resolve(self) -> LoadCase:
        """Return the factored combined LoadCase."""
        combined = LoadCase(label=self.label)
        for gamma, lc in self._terms:
            scaled = lc.scale(gamma)
            combined.Fx += scaled.Fx
            combined.Fy += scaled.Fy
            combined.Fz += scaled.Fz
            combined.Mx += scaled.Mx
            combined.My += scaled.My
            combined.Mz += scaled.Mz
            combined.P  += scaled.P
        return combined


# ── Common EN 1990 ULS combination factors ──────────────────────────────────
EN1990_ULS_GAMMA = {
    "G":    1.35,   # Permanent unfavourable
    "G_fav": 1.0,   # Permanent favourable
    "Q":    1.50,   # Variable leading
    "Q_psi": 1.05,  # Variable accompanying (ψ₀ = 0.7 for offices)
    "W":    1.50,   # Wind
    "S":    1.50,   # Snow
    "E":    1.00,   # Seismic (non-linear)
}
