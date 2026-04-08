"""
tests/unit/pressure/test_vessels.py — ASME VIII cylindrical shell hand-calc verification.
Reference: ASME Section VIII Div.1 UG-27 example.
"""

import pytest, sys
sys.path.insert(0, ".")
from modules.pressure.vessels.cylindrical_shell import CylindricalShell


def make_calc():
    return CylindricalShell(unit_system="SI", standard="ASME VIII Div.1")


def test_basic_thickness():
    """ASME VIII UG-27(c)(1): P=1.5 MPa, D=1200 mm, S=138 MPa, E=1.0 → t≈6.54 mm"""
    c = make_calc()
    r = c.calculate({"P_MPa": 1.5, "D_mm": 1200, "S_MPa": 138, "E_weld": 1.0})
    assert r.status == "ok"
    # t = 1.5×600 / (138×1.0 - 0.6×1.5) = 900 / 137.1 ≈ 6.565 mm
    assert r.results["t_circ_mm"] == pytest.approx(6.565, rel=0.01)


def test_mawp_back_calc():
    """MAWP from t_calc should be ≥ design pressure."""
    c = make_calc()
    r = c.calculate({"P_MPa": 1.0, "D_mm": 800, "S_MPa": 138, "E_weld": 1.0})
    assert r.results["MAWP_MPa"] >= 1.0


def test_corrosion_allowance():
    """t_min = t_calc + CA."""
    c = make_calc()
    r = c.calculate({"P_MPa": 1.0, "D_mm": 600, "S_MPa": 120, "E_weld": 1.0, "CA_mm": 3.0})
    assert r.results["t_min_mm"] == pytest.approx(
        r.results["t_calc_mm"] + 3.0, rel=0.001
    )


def test_en13445_path():
    """EN 13445 formula gives different (slightly higher) thickness than ASME."""
    c = CylindricalShell(standard="EN 13445")
    r = c.calculate({"P_MPa": 1.5, "D_mm": 1200, "S_MPa": 138, "E_weld": 1.0,
                     "standard": "EN 13445-3"})
    assert r.status == "ok"
    assert r.results["t_calc_mm"] > 0


def test_provided_thickness_check_pass():
    c = make_calc()
    r = c.calculate({
        "P_MPa": 1.5, "D_mm": 1200, "S_MPa": 138, "E_weld": 1.0,
        "t_provided_mm": 10.0
    })
    checks_by_name = {ch.name: ch for ch in r.checks}
    assert "Provided thickness ≥ t_min" in checks_by_name
    assert checks_by_name["Provided thickness ≥ t_min"].status == "PASS"


def test_provided_thickness_check_fail():
    c = make_calc()
    r = c.calculate({
        "P_MPa": 1.5, "D_mm": 1200, "S_MPa": 138, "E_weld": 1.0,
        "t_provided_mm": 5.0    # too thin
    })
    checks_by_name = {ch.name: ch for ch in r.checks}
    assert checks_by_name["Provided thickness ≥ t_min"].status == "FAIL"


def test_invalid_inputs():
    c = make_calc()
    with pytest.raises(ValueError):
        c.calculate({"P_MPa": -1, "D_mm": 1200, "S_MPa": 138})
