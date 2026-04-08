"""
tests/unit/structural/test_beams.py — Simply supported beam verification.
"""

import pytest, sys, math
sys.path.insert(0, ".")
from modules.structural.beams.simply_supported_beam import SimplySupportedBeam


def base_inputs(span=4000, udl=5.0, E=210000, Iy=8360e4, Wy=557e3, A=5380, Fy=355):
    return dict(span_mm=span, udl_N_per_mm=udl, E_MPa=E,
                Iy_mm4=Iy, Wy_mm3=Wy, A_mm2=A, Fy_MPa=Fy)


def test_udl_moment():
    """M_max = w·L²/8"""
    inp = base_inputs(span=4000, udl=5.0)
    b = SimplySupportedBeam()
    r = b.calculate(inp)
    expected = 5.0 * 4000**2 / 8
    assert r.results["M_max_Nmm"] == pytest.approx(expected, rel=1e-6)


def test_udl_shear():
    """V_max = w·L/2"""
    inp = base_inputs(span=4000, udl=5.0)
    r = SimplySupportedBeam().calculate(inp)
    assert r.results["V_max_N"] == pytest.approx(5.0 * 4000 / 2, rel=1e-6)


def test_udl_deflection():
    """δ = 5wL⁴/(384EI)"""
    span, w, E, I = 4000, 5.0, 210000, 8360e4
    expected = 5 * w * span**4 / (384 * E * I)
    inp = base_inputs(span=span, udl=w, E=E, Iy=I)
    r = SimplySupportedBeam().calculate(inp)
    assert r.results["delta_max_mm"] == pytest.approx(expected, rel=1e-5)


def test_point_load_moment():
    """M_max += P·L/4 at mid-span"""
    inp = base_inputs(span=3000, udl=0.0)
    inp["point_load_N"] = 10000
    r = SimplySupportedBeam().calculate(inp)
    assert r.results["M_max_Nmm"] == pytest.approx(10000 * 3000 / 4, rel=1e-6)


def test_checks_present():
    r = SimplySupportedBeam().calculate(base_inputs())
    names = [c.name for c in r.checks]
    assert "Bending stress (ULS)" in names
    assert "Deflection (SLS)" in names


def test_bending_check_pass_low_load():
    """Very light load — bending check must PASS."""
    inp = base_inputs(udl=0.1)
    r = SimplySupportedBeam().calculate(inp)
    bending = next(c for c in r.checks if "Bending" in c.name)
    assert bending.status == "PASS"


def test_invalid_span():
    with pytest.raises(ValueError):
        SimplySupportedBeam().validate_inputs(
            {"span_mm": -1, "udl_N_per_mm": 1, "Iy_mm4": 1, "Wy_mm3": 1, "A_mm2": 1, "Fy_MPa": 355}
        )
