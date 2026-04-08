"""
engine/loads/dynamic_loads.py — Dynamic load definitions: harmonic, impulse,
and random vibration inputs.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional


@dataclass
class HarmonicLoad:
    """Sinusoidal harmonic excitation F(t) = F0 · sin(ω·t + φ)."""
    amplitude_N: float
    frequency_Hz: float
    phase_rad: float = 0.0
    label: str = "Harmonic"


@dataclass
class ImpulseLoad:
    """Short-duration impulse load defined by peak force and duration."""
    peak_force_N: float
    duration_s: float
    shape: str = "rectangular"   # "rectangular" | "triangular" | "sine"
    label: str = "Impulse"


@dataclass
class RandomVibrationLoad:
    """PSD-based random vibration input (power spectral density)."""
    psd_g2_per_Hz: float     # Input PSD level (g²/Hz)
    freq_lo_Hz: float        # Lower bound of flat PSD
    freq_hi_Hz: float        # Upper bound of flat PSD
    label: str = "PSD"
