"""
validation/pydantic_models/lifting_inputs.py — Pydantic v2 input models
for lifting modules: padeyes, slings, rigging.
"""

from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel, Field, model_validator
from validation.pydantic_models.common_inputs import MaterialReference, UnitSystemEnum


class PadeyeInputs(BaseModel):
    SWL_tonnes: float = Field(..., gt=0, description="Safe Working Load (metric tonnes)")
    DAF: float = Field(default=1.3, ge=1.0, le=2.0,
        description="Dynamic Amplification Factor")
    sling_angle_from_vertical_deg: float = Field(default=0.0, ge=0.0, lt=90.0)
    skew_angle_deg: float = Field(default=5.0, ge=0.0, le=30.0,
        description="In-plane skew angle allowance (degrees)")
    R_mm: float = Field(..., gt=0, description="Radius of main plate at pin hole")
    r_mm: float = Field(..., gt=0, description="Pin hole radius")
    t_main_mm: float = Field(..., gt=0, description="Main plate thickness")
    t_cheek_mm: float = Field(default=0.0, ge=0,
        description="Cheek plate thickness each side; 0 = no cheek plates")
    weld_size_mm: float = Field(..., gt=0, description="Fillet weld leg size")
    material: MaterialReference = Field(default_factory=lambda: MaterialReference(name="S355"))
    standard: str = Field(default="DNV 2.7-1")
    unit_system: UnitSystemEnum = UnitSystemEnum.SI

    @model_validator(mode="after")
    def check_pin_fits_plate(self) -> "PadeyeInputs":
        if self.r_mm >= self.R_mm:
            raise ValueError("Pin hole radius (r) must be less than main plate radius (R).")
        return self


class SlingInputs(BaseModel):
    load_N: float = Field(..., gt=0, description="Total lifted load including rigging weight (N)")
    n_legs: int = Field(default=2, ge=1, le=4)
    sling_angle_from_vertical_deg: float = Field(..., ge=0.0, lt=90.0)
    sling_type: Literal["wire_rope", "chain_grade80", "chain_grade100",
                         "flat_synthetic", "round_synthetic"] = "wire_rope"
    WLL_single_leg_N: float = Field(..., gt=0,
        description="Catalogue WLL of one sling leg in straight pull")
    unit_system: UnitSystemEnum = UnitSystemEnum.SI


class RiggingArrangementInputs(BaseModel):
    total_load_N: float = Field(..., gt=0)
    n_lift_points: int = Field(default=4, ge=2, le=8)
    cog_x_mm: float = Field(default=0.0)
    cog_y_mm: float = Field(default=0.0)
    lift_point_coords: list = Field(
        default_factory=list,
        description="List of [x_mm, y_mm] coordinates for each lift point"
    )
    unit_system: UnitSystemEnum = UnitSystemEnum.SI
