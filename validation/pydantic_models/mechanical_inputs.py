"""
validation/pydantic_models/mechanical_inputs.py — Pydantic v2 input models
for mechanical modules: bolts, welds, shafts, bearings, gears.
"""

from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel, Field
from validation.pydantic_models.common_inputs import MaterialReference, UnitSystemEnum


class BoltInputs(BaseModel):
    nominal_diameter_mm: float = Field(..., gt=0)
    thread_pitch_mm: float = Field(..., gt=0)
    bolt_grade: str = Field(default="8.8")
    proof_load_MPa: Optional[float] = Field(None, gt=0)
    tensile_stress_area_mm2: Optional[float] = Field(None, gt=0,
        description="If None, calculated from nominal diameter and pitch")
    applied_tension_N: float = Field(default=0.0, ge=0)
    applied_shear_N: float = Field(default=0.0, ge=0)
    unit_system: UnitSystemEnum = UnitSystemEnum.SI


class ShaftInputs(BaseModel):
    diameter_mm: float = Field(..., gt=0)
    inner_diameter_mm: float = Field(default=0.0, ge=0,
        description="Inner diameter for hollow shaft; 0 = solid")
    length_mm: float = Field(..., gt=0)
    torque_Nmm: float = Field(default=0.0, ge=0)
    bending_moment_Nmm: float = Field(default=0.0, ge=0)
    axial_force_N: float = Field(default=0.0)
    material: MaterialReference = Field(default_factory=lambda: MaterialReference(name="S355"))
    surface_finish_factor: float = Field(default=0.9, gt=0, le=1.0)
    unit_system: UnitSystemEnum = UnitSystemEnum.SI


class FilletWeldInputs(BaseModel):
    leg_size_mm: float = Field(..., gt=0)
    length_mm: float = Field(..., gt=0)
    shear_parallel_N: float = Field(default=0.0, ge=0,
        description="Force parallel to weld axis")
    shear_transverse_N: float = Field(default=0.0, ge=0,
        description="Force perpendicular to weld axis")
    normal_force_N: float = Field(default=0.0,
        description="Tensile/compressive force normal to weld plane")
    filler_metal: str = Field(default="E70XX")
    standard: str = Field(default="AWS D1.1")
    unit_system: UnitSystemEnum = UnitSystemEnum.SI


class BearingInputs(BaseModel):
    bearing_designation: Optional[str] = Field(None, description="e.g. '6305' or '22220'")
    dynamic_load_rating_C_N: Optional[float] = Field(None, gt=0,
        description="C value from bearing catalogue (N)")
    static_load_rating_C0_N: Optional[float] = Field(None, gt=0)
    radial_load_N: float = Field(default=0.0, ge=0)
    axial_load_N: float = Field(default=0.0, ge=0)
    speed_rpm: float = Field(..., gt=0)
    load_factor: float = Field(default=1.0, gt=0)
    desired_life_hours: float = Field(default=20000.0, gt=0)
    bearing_type: Literal["ball", "roller", "thrust"] = "ball"
    unit_system: UnitSystemEnum = UnitSystemEnum.SI
