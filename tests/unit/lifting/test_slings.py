"""tests/unit/lifting/test_slings.py — Wire rope sling tests."""
import pytest, sys, math
sys.path.insert(0, ".")
from modules.lifting.slings.wire_rope_sling import WireRopeSling


def test_vertical_sling_tension():
    """Two vertical slings: T_leg = F/(2×cos0°) = F/2"""
    r = WireRopeSling().calculate({"load_N": 100_000, "n_legs": 2,
                                    "sling_angle_deg": 0.0, "WLL_N": 80_000})
    assert r.results["T_leg_N"] == pytest.approx(50_000, rel=1e-6)


def test_45_deg_sling():
    F = 40_000; n = 2; a = 45
    T_expected = F / (n * math.cos(math.radians(a)))
    r = WireRopeSling().calculate({"load_N": F, "n_legs": n,
                                    "sling_angle_deg": a, "WLL_N": 50_000})
    assert r.results["T_leg_N"] == pytest.approx(T_expected, rel=1e-5)


def test_utilization_check_pass():
    r = WireRopeSling().calculate({"load_N": 10_000, "n_legs": 2,
                                    "sling_angle_deg": 30.0, "WLL_N": 20_000})
    assert r.checks[0].status == "PASS"


def test_utilization_check_fail():
    r = WireRopeSling().calculate({"load_N": 100_000, "n_legs": 2,
                                    "sling_angle_deg": 60.0, "WLL_N": 30_000})
    assert r.checks[0].status == "FAIL"


def test_angle_factor():
    r = WireRopeSling().calculate({"load_N": 10_000, "n_legs": 2,
                                    "sling_angle_deg": 60.0, "WLL_N": 50_000})
    assert r.results["angle_factor"] == pytest.approx(2.0, rel=0.001)
