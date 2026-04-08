"""
validation/pydantic_models/structural_inputs.py — Pydantic v2 input models
for structural modules: beams, columns, connections, frames.
"""

from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel, Field
from validation.pydantic_models.common_inputs import LoadCase, MaterialReference, UnitSystemEnum


class BeamInputs(BaseModel):
    span_mm: float = Field(..., gt=0, description="Beam span (mm)")
    section_designation: Optional[str] = Field(None, description="Standard section, e.g. 'IPE300'")
    height_mm: Optional[float] = Field(None, gt=0)
    flange_width_mm: Optional[float] = Field(None, gt=0)
    web_thickness_mm: Optional[float] = Field(None, gt=0)
    flange_thickness_mm: Optional[float] = Field(None, gt=0)
    material: MaterialReference = Field(default_factory=lambda: MaterialReference(name="S355"))
    load_case: LoadCase = Field(default_factory=LoadCase)
    udl_N_per_mm: float = Field(default=0.0, ge=0)
    point_load_N: float = Field(default=0.0, ge=0)
    point_load_position_mm: float = Field(default=0.0, ge=0)
    boundary_condition: Literal["simply_supported", "cantilever", "fixed_fixed"] = "simply_supported"
    unit_system: UnitSystemEnum = UnitSystemEnum.SI


class ColumnInputs(BaseModel):
    length_mm: float = Field(..., gt=0)
    effective_length_factor: float = Field(default=1.0, gt=0, le=2.0,
        description="K factor: 0.5 (fixed-fixed) to 2.0 (free-fixed)")
    section_designation: Optional[str] = None
    height_mm: Optional[float] = Field(None, gt=0)
    flange_width_mm: Optional[float] = Field(None, gt=0)
    web_thickness_mm: Optional[float] = Field(None, gt=0)
    flange_thickness_mm: Optional[float] = Field(None, gt=0)
    axial_load_N: float = Field(..., gt=0)
    eccentricity_mm: float = Field(default=0.0, ge=0)
    material: MaterialReference = Field(default_factory=lambda: MaterialReference(name="S355"))
    unit_system: UnitSystemEnum = UnitSystemEnum.SI


class BoltedConnectionInputs(BaseModel):
    bolt_diameter_mm: float = Field(..., gt=0)
    bolt_grade: str = Field(default="8.8", description="e.g. '8.8', 'A325', 'A490'")
    n_bolts: int = Field(..., gt=0)
    shear_load_N: float = Field(default=0.0, ge=0)
    tension_load_N: float = Field(default=0.0, ge=0)
    plate_thickness_mm: float = Field(..., gt=0)
    plate_material: MaterialReference = Field(default_factory=lambda: MaterialReference(name="S355"))
    connection_type: Literal["bearing", "slip_critical"] = "bearing"
    unit_system: UnitSystemEnum = UnitSystemEnum.SI


class WeldedConnectionInputs(BaseModel):
    weld_size_mm: float = Field(..., gt=0, description="Leg size for fillet weld (mm)")
    weld_length_mm: float = Field(..., gt=0)
    shear_load_N: float = Field(default=0.0, ge=0)
    tension_load_N: float = Field(default=0.0, ge=0)
    moment_Nmm: float = Field(default=0.0, ge=0)
    filler_metal_grade: str = Field(default="E70")
    weld_type: Literal["fillet", "butt"] = "fillet"
    unit_system: UnitSystemEnum = UnitSystemEnum.SI
