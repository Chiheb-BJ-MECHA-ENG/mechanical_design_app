"""tests/unit/mechanical/test_bolts.py — Bolt tension and shear tests."""
import pytest, sys, math
sys.path.insert(0, ".")
from modules.mechanical.bolts.bolt_tension import BoltTension, tensile_stress_area
from modules.mechanical.bolts.bolt_shear import BoltShear


def test_tensile_stress_area_m16():
    """ISO 898-1: M16×2.0 → A_s ≈ 157 mm²"""
    A_s = tensile_stress_area(16, 2.0)
    assert A_s == pytest.approx(157.0, rel=0.02)


def test_bolt_tension_capacity_8_8_m16():
    r = BoltTension().calculate({"d_mm": 16, "pitch_mm": 2.0, "grade": "8.8", "F_t_N": 0})
    assert r.status == "ok"
    assert r.results["Rm_MPa"] == 800
    # F_t,Rd ≈ 0.9 × 800 × 157 ≈ 113 040 N
    assert r.results["F_t_Rd_N"] == pytest.approx(113_040, rel=0.02)


def test_bolt_tension_check_pass():
    r = BoltTension().calculate({"d_mm": 20, "pitch_mm": 2.5, "grade": "8.8",
                                  "F_t_N": 50_000, "n_bolts": 1})
    checks = {c.name: c for c in r.checks}
    assert checks["Bolt tension capacity"].status == "PASS"


def test_bolt_tension_check_fail():
    r = BoltTension().calculate({"d_mm": 12, "pitch_mm": 1.75, "grade": "4.6",
                                  "F_t_N": 80_000, "n_bolts": 1})
    checks = {c.name: c for c in r.checks}
    assert checks["Bolt tension capacity"].status == "FAIL"


def test_bolt_shear_m20_8_8():
    r = BoltShear().calculate({"d_mm": 20, "grade": "8.8",
                                "n_shear_planes": 1, "V_Ed_N": 0})
    assert r.status == "ok"
    assert r.results["F_v_Rd_N"] > 0


def test_bolt_shear_double_shear():
    r1 = BoltShear().calculate({"d_mm": 16, "grade": "8.8", "n_shear_planes": 1, "V_Ed_N": 0})
    r2 = BoltShear().calculate({"d_mm": 16, "grade": "8.8", "n_shear_planes": 2, "V_Ed_N": 0})
    assert r2.results["F_v_Rd_N"] == pytest.approx(2 * r1.results["F_v_Rd_N"], rel=1e-6)
