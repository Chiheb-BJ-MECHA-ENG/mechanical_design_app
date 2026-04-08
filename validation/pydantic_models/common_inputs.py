"""
validation/pydantic_models/common_inputs.py — Shared Pydantic v2 base models.
All domain-specific input models inherit from or compose these common models.
"""

from __future__ import annotations
from enum import Enum
from typing import Optional

try:
    from pydantic import BaseModel, Field, field_validator
except ImportError:
    from dataclasses import dataclass as BaseModel  # type: ignore
    Field = lambda *a, **kw: None  # type: ignore


class UnitSystemEnum(str, Enum):
    SI = "SI"
    IMPERIAL = "IMPERIAL"


class LoadCase(BaseModel):
    """A single set of applied actions at a given load condition."""
    label: str = Field(default="LC1", description="Load case identifier")
    axial_force: float = Field(default=0.0, description="Axial force (N or lbf)")
    shear_y: float = Field(default=0.0, description="Shear force in Y (N or lbf)")
    shear_z: float = Field(default=0.0, description="Shear force in Z (N or lbf)")
    moment_x: float = Field(default=0.0, description="Torsional moment (N·mm or lbf·in)")
    moment_y: float = Field(default=0.0, description="Bending moment about Y (N·mm or lbf·in)")
    moment_z: float = Field(default=0.0, description="Bending moment about Z (N·mm or lbf·in)")
    pressure: float = Field(default=0.0, ge=0.0, description="Internal pressure (MPa or psi)")
    temperature: float = Field(default=20.0, description="Design temperature (°C or °F)")
    is_hydrotest: bool = Field(default=False, description="Hydrotest condition flag")


class MaterialReference(BaseModel):
    """Reference to a material in the material database."""
    name: str = Field(..., description="Material name, e.g. 'S355'")
    grade: Optional[str] = Field(default=None, description="Material grade, e.g. 'JR'")
    standard: Optional[str] = Field(default=None, description="Material standard, e.g. 'EN 10025'")
    yield_strength: Optional[float] = Field(default=None, gt=0, description="Fy (MPa or ksi) — overrides DB if set")
    tensile_strength: Optional[float] = Field(default=None, gt=0, description="Fu (MPa or ksi) — overrides DB if set")


class GeometryBase(BaseModel):
    """Minimal geometry inputs shared across beam, column, vessel modules."""
    length: float = Field(..., gt=0, description="Member length or vessel height (mm or in)")
    unit_system: UnitSystemEnum = Field(default=UnitSystemEnum.SI)


class StandardReference(BaseModel):
    """Reference to a calculation standard."""
    name: str = Field(..., description="Standard name, e.g. 'ASME VIII Div.1'")
    edition: Optional[str] = Field(default=None, description="Edition year, e.g. '2023'")
    clause: Optional[str] = Field(default=None, description="Clause reference, e.g. 'UG-27'")
