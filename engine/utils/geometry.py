"""
engine/utils/geometry.py — Geometric utility functions used by multiple modules.
Pure functions operating on floats; no Qt or UI dependencies.
"""

from __future__ import annotations
import math


def circle_area(diameter: float) -> float:
    """Cross-sectional area of a solid circle."""
    return math.pi * diameter**2 / 4


def annulus_area(outer_diameter: float, inner_diameter: float) -> float:
    """Cross-sectional area of a hollow circular (annular) section."""
    return math.pi * (outer_diameter**2 - inner_diameter**2) / 4


def rectangle_area(width: float, height: float) -> float:
    return width * height


def rectangle_Ix(width: float, height: float) -> float:
    """Second moment of area of rectangle about centroidal x-axis."""
    return width * height**3 / 12


def rectangle_Iy(width: float, height: float) -> float:
    """Second moment of area of rectangle about centroidal y-axis."""
    return height * width**3 / 12


def circle_Ix(diameter: float) -> float:
    """Second moment of area of solid circle: π·D⁴/64."""
    return math.pi * diameter**4 / 64


def annulus_Ix(outer_diameter: float, inner_diameter: float) -> float:
    """Second moment of area of hollow circle: π(D⁴-d⁴)/64."""
    return math.pi * (outer_diameter**4 - inner_diameter**4) / 64


def distance_2d(x1: float, y1: float, x2: float, y2: float) -> float:
    return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)


def angle_between_vectors(vx1: float, vy1: float, vx2: float, vy2: float) -> float:
    """Angle in radians between two 2D vectors."""
    dot = vx1 * vx2 + vy1 * vy2
    mag1 = math.sqrt(vx1**2 + vy1**2)
    mag2 = math.sqrt(vx2**2 + vy2**2)
    if mag1 == 0 or mag2 == 0:
        raise ValueError("Zero-length vector passed to angle_between_vectors.")
    cos_theta = max(-1.0, min(1.0, dot / (mag1 * mag2)))
    return math.acos(cos_theta)


def centroid_composite(areas: list, x_coords: list, y_coords: list) -> tuple:
    """
    Centroid of a composite section.
    Returns (x_bar, y_bar).
    """
    total_area = sum(areas)
    if total_area == 0:
        raise ValueError("Total area is zero.")
    x_bar = sum(a * x for a, x in zip(areas, x_coords)) / total_area
    y_bar = sum(a * y for a, y in zip(areas, y_coords)) / total_area
    return x_bar, y_bar


def sling_leg_tension(load: float, half_angle_rad: float) -> float:
    """
    Force in one sling leg for a two-leg symmetric sling.
    half_angle_rad: angle from vertical to each sling leg.
    """
    cos_a = math.cos(half_angle_rad)
    if cos_a < 1e-9:
        raise ValueError("Sling angle too large (≥ 90° from vertical).")
    return (load / 2) / cos_a
