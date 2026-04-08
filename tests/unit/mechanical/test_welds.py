"""tests/unit/mechanical/test_welds.py — Fillet weld tests."""
import pytest, sys, math
sys.path.insert(0, ".")
from modules.mechanical.welds.fillet_weld import FilletWeld


def test_pure_shear_parallel_aws():
    r = FilletWeld().calculate({"a_mm": 7.07, "L_mm": 100, "F_para_N": 50_000,
                                  "filler": "E70XX", "standard": "AWS D1.1"})
    assert r.status == "ok"
    # tau = F/A = 50000/(7.07×100) = 70.7 MPa
    assert r.results["sigma_eq_MPa"] == pytest.approx(70.7, rel=0.01)


def test_allowable_aws_e70():
    r = FilletWeld().calculate({"a_mm": 10, "L_mm": 200, "F_para_N": 0,
                                  "filler": "E70XX", "standard": "AWS D1.1"})
    # Allow = 0.30 × 482 = 144.6 MPa
    assert r.results["allowable_MPa"] == pytest.approx(144.6, rel=0.01)


def test_check_pass_small_force():
    r = FilletWeld().calculate({"a_mm": 10, "L_mm": 200, "F_para_N": 10_000,
                                  "filler": "E70XX", "standard": "AWS D1.1"})
    assert r.checks[0].status == "PASS"


def test_en_path():
    r = FilletWeld().calculate({"a_mm": 8, "L_mm": 150, "F_norm_N": 60_000,
                                  "filler": "E70XX", "standard": "EN 1993-1-8",
                                  "beta_w": 0.85})
    assert r.status == "ok"
    assert r.results["sigma_eq_MPa"] > 0


def test_leg_to_throat_conversion():
    r1 = FilletWeld().calculate({"a_mm": 7.07, "L_mm": 100, "F_para_N": 10_000,
                                   "standard": "AWS D1.1"})
    r2 = FilletWeld().calculate({"leg_mm": 10.0, "L_mm": 100, "F_para_N": 10_000,
                                   "standard": "AWS D1.1"})
    # Both should give same A_weld
    assert r1.results["A_weld_mm2"] == pytest.approx(r2.results["A_weld_mm2"], rel=0.001)
