"""
validation/pydantic_models/pressure_inputs.py — Pydantic v2 input models
for pressure modules: vessels, tanks, piping, flanges.
"""

from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel, Field, model_validator
from validation.pydantic_models.common_inputs import MaterialReference, UnitSystemEnum


class CylindricalShellInputs(BaseModel):
    design_pressure_MPa: float = Field(..., gt=0)
    inner_diameter_mm: float = Field(..., gt=0)
    allowable_stress_MPa: float = Field(..., gt=0)
    weld_joint_efficiency: float = Field(default=1.0, gt=0, le=1.0)
    corrosion_allowance_mm: float = Field(default=0.0, ge=0)
    material: MaterialReference = Field(default_factory=lambda: MaterialReference(name="SA-516", grade="Gr.70"))
    standard: str = Field(default="ASME VIII Div.1")
    unit_system: UnitSystemEnum = UnitSystemEnum.SI


class PressureVesselHeadInputs(BaseModel):
    design_pressure_MPa: float = Field(..., gt=0)
    inner_diameter_mm: float = Field(..., gt=0)
    allowable_stress_MPa: float = Field(..., gt=0)
    weld_joint_efficiency: float = Field(default=1.0, gt=0, le=1.0)
    corrosion_allowance_mm: float = Field(default=0.0, ge=0)
    head_type: Literal["ellipsoidal_2_1", "hemispherical", "flat", "toriconical", "conical"] = "ellipsoidal_2_1"
    half_apex_angle_deg: Optional[float] = Field(None, gt=0, lt=90,
        description="Required for conical/toriconical heads (degrees)")
    standard: str = "ASME VIII Div.1"
    unit_system: UnitSystemEnum = UnitSystemEnum.SI


class PipeWallThicknessInputs(BaseModel):
    design_pressure_MPa: float = Field(..., gt=0)
    outer_diameter_mm: float = Field(..., gt=0)
    allowable_stress_MPa: float = Field(..., gt=0)
    weld_quality_factor: float = Field(default=1.0, gt=0, le=1.0)
    mill_tolerance_pct: float = Field(default=12.5, gt=0, lt=100,
        description="Mill undertolerance in % (typically 12.5% per ASME B36.10)")
    corrosion_allowance_mm: float = Field(default=0.0, ge=0)
    standard: str = "ASME B31.3"
    unit_system: UnitSystemEnum = UnitSystemEnum.SI


class API650TankInputs(BaseModel):
    nominal_diameter_m: float = Field(..., gt=0)
    design_liquid_height_m: float = Field(..., gt=0)
    specific_gravity: float = Field(default=1.0, gt=0, le=2.0)
    design_pressure_mbar: float = Field(default=0.0, ge=0,
        description="Internal design pressure above liquid (mbar); 0 for atmospheric")
    material: MaterialReference = Field(default_factory=lambda: MaterialReference(name="A36"))
    corrosion_allowance_mm: float = Field(default=1.6, ge=0)
    wind_speed_m_s: float = Field(default=45.0, gt=0)
    unit_system: UnitSystemEnum = UnitSystemEnum.SI


class FlangeRatingInputs(BaseModel):
    nominal_pipe_size_in: float = Field(..., gt=0, description="NPS in inches")
    pressure_class: Literal[150, 300, 600, 900, 1500, 2500] = 150
    material_group: str = Field(default="1.1", description="ASME B16.5 material group, e.g. '1.1'")
    temperature_degC: float = Field(default=20.0)
    unit_system: UnitSystemEnum = UnitSystemEnum.SI
