"""
engine/loads/thermal_loads.py — Thermal load definitions: uniform temperature
change and through-thickness temperature gradient.
"""
from __future__ import annotations
from dataclasses import dataclass


@dataclass
class UniformThermalLoad:
    """Uniform temperature change applied to the entire member."""
    T_reference_C: float = 20.0
    T_design_C: float = 20.0

    @property
    def delta_T(self) -> float:
        return self.T_design_C - self.T_reference_C


@dataclass
class ThermalGradientLoad:
    """Linear temperature gradient through the cross-section thickness."""
    T_inner_C: float
    T_outer_C: float
    thickness_mm: float

    @property
    def gradient_C_per_mm(self) -> float:
        return (self.T_outer_C - self.T_inner_C) / self.thickness_mm if self.thickness_mm else 0.0
