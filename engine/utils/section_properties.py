"""
engine/utils/section_properties.py — Section property calculations for standard
and custom cross-sections. Returns area, moments of inertia, section moduli, radii of gyration.
"""

from __future__ import annotations
import math
from dataclasses import dataclass
from typing import Optional


@dataclass
class SectionProperties:
    """Container for all section properties of a cross-section."""
    designation: str
    A_mm2: float            # Cross-sectional area
    Iy_mm4: float           # Second moment of area about strong axis
    Iz_mm4: float           # Second moment of area about weak axis
    Wy_mm3: float           # Elastic section modulus, strong axis
    Wz_mm3: float           # Elastic section modulus, weak axis
    iy_mm: float            # Radius of gyration, strong axis
    iz_mm: float            # Radius of gyration, weak axis
    It_mm4: float = 0.0     # St. Venant torsion constant
    Iw_mm6: float = 0.0     # Warping constant
    h_mm: float = 0.0       # Total height
    b_mm: float = 0.0       # Flange width
    tw_mm: float = 0.0      # Web thickness
    tf_mm: float = 0.0      # Flange thickness


def rectangular_section(b: float, h: float) -> SectionProperties:
    """Properties of a solid rectangular section b × h (width × height)."""
    A = b * h
    Iy = b * h**3 / 12
    Iz = h * b**3 / 12
    return SectionProperties(
        designation=f"RECT {b}x{h}",
        A_mm2=A,
        Iy_mm4=Iy,
        Iz_mm4=Iz,
        Wy_mm3=Iy / (h / 2),
        Wz_mm3=Iz / (b / 2),
        iy_mm=math.sqrt(Iy / A),
        iz_mm=math.sqrt(Iz / A),
        h_mm=h, b_mm=b,
    )


def circular_section(diameter: float) -> SectionProperties:
    """Properties of a solid circular section."""
    r = diameter / 2
    A = math.pi * r**2
    I = math.pi * r**4 / 4
    It = math.pi * r**4 / 2  # Polar moment = torsion constant for circle
    return SectionProperties(
        designation=f"CIR D{diameter}",
        A_mm2=A,
        Iy_mm4=I,
        Iz_mm4=I,
        Wy_mm3=I / r,
        Wz_mm3=I / r,
        iy_mm=r / 2,
        iz_mm=r / 2,
        It_mm4=It,
        h_mm=diameter, b_mm=diameter,
    )


def hollow_circular_section(outer_diameter: float, inner_diameter: float) -> SectionProperties:
    """Properties of a hollow circular (CHS) section."""
    ro, ri = outer_diameter / 2, inner_diameter / 2
    A = math.pi * (ro**2 - ri**2)
    I = math.pi * (ro**4 - ri**4) / 4
    It = math.pi * (ro**4 - ri**4) / 2
    return SectionProperties(
        designation=f"CHS {outer_diameter}x{(outer_diameter-inner_diameter)/2:.1f}",
        A_mm2=A,
        Iy_mm4=I,
        Iz_mm4=I,
        Wy_mm3=I / ro,
        Wz_mm3=I / ro,
        iy_mm=math.sqrt(I / A),
        iz_mm=math.sqrt(I / A),
        It_mm4=It,
        h_mm=outer_diameter, b_mm=outer_diameter,
    )


def i_section(h: float, b: float, tw: float, tf: float) -> SectionProperties:
    """
    Properties of a doubly-symmetric I-section (IPE / HEA / HEB / W-shape).
    h: total height, b: flange width, tw: web thickness, tf: flange thickness.
    """
    hw = h - 2 * tf  # Web height
    A = 2 * b * tf + hw * tw
    Iy = (b * h**3 - (b - tw) * hw**3) / 12
    Iz = (2 * tf * b**3 + hw * tw**3) / 12
    Wy = Iy / (h / 2)
    Wz = Iz / (b / 2)
    It = (2 * b * tf**3 + hw * tw**3) / 3  # Approximate St. Venant
    Iw = tf * b**3 * (h - tf)**2 / 24       # Approximate warping constant
    return SectionProperties(
        designation=f"I {h}x{b}x{tw}x{tf}",
        A_mm2=A, Iy_mm4=Iy, Iz_mm4=Iz,
        Wy_mm3=Wy, Wz_mm3=Wz,
        iy_mm=math.sqrt(Iy / A),
        iz_mm=math.sqrt(Iz / A),
        It_mm4=It, Iw_mm6=Iw,
        h_mm=h, b_mm=b, tw_mm=tw, tf_mm=tf,
    )
