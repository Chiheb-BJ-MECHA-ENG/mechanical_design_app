"""
tests/unit/lifting/test_padeyes.py — Padeye full calculation verification.
Hand-calc reference: SWL=10t, DAF=1.3, no skew, R=75, r=35, t=30, Fy=355.
"""

import pytest, sys, math
sys.path.insert(0, ".")
from modules.lifting.padeyes.padeye_full_calc import PadeyeFullCalc


BASE = dict(SWL_t=10.0, DAF=1.3, skew_deg=5.0, sling_angle_deg=0.0,
            R_mm=75, r_mm=35, t_main_mm=30, t_cheek_mm=0,
            weld_mm=12, Fy_MPa=355, gamma_m=1.1)


def test_design_load():
    """F_design = 10 000 kg × 9.80665 × DAF × f_skew"""
    r = PadeyeFullCalc().calculate(BASE)
    g = 9.80665
    f_skew = 1.0 / math.cos(math.radians(5.0))
    expected_kN = 10000 * g * 1.3 * f_skew / 1000
    assert r.results["F_design_kN"] == pytest.approx(expected_kN, rel=0.001)


def test_all_checks_present():
    r = PadeyeFullCalc().calculate(BASE)
    names = [c.name for c in r.checks]
    assert "Bearing stress" in names
    assert "Shear-out stress" in names
    assert "Weld shear" in names
    assert "Pin shear" in names


def test_checks_pass_generous_geometry():
    """Large plate, thick material — all checks must pass."""
    inputs = dict(SWL_t=5.0, DAF=1.3, skew_deg=0.0, sling_angle_deg=0.0,
                  R_mm=120, r_mm=40, t_main_mm=50, t_cheek_mm=20,
                  weld_mm=20, Fy_MPa=355, gamma_m=1.1)
    r = PadeyeFullCalc().calculate(inputs)
    fails = [c for c in r.checks if c.status == "FAIL"]
    assert fails == [], f"Unexpected failures: {[c.name for c in fails]}"


def test_pin_smaller_than_hole():
    """r_mm >= R_mm must raise ValueError."""
    bad = {**BASE, "r_mm": 80, "R_mm": 75}
    with pytest.raises(ValueError):
        PadeyeFullCalc().validate_inputs(bad)


def test_t_eff_with_cheeks():
    inputs = {**BASE, "t_cheek_mm": 15.0}
    r = PadeyeFullCalc().calculate(inputs)
    assert r.results["t_eff_mm"] == pytest.approx(30 + 2 * 15, rel=1e-9)
