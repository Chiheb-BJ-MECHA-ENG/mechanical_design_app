"""
tests/unit/test_validators.py — Unit tests for physical validators.
"""

import pytest, sys
sys.path.insert(0, ".")
from engine.utils.validators import (
    require_positive, require_non_negative, require_in_range,
    require_less_than, require_wall_thickness, require_sling_angle,
)
from engine.utils.math_helpers import (
    round_sig, von_mises, utilization_ratio, interpolate_linear,
)
from engine.utils.geometry import (
    circle_area, annulus_area, sling_leg_tension,
)
from engine.utils.interpolation import linear_interp


# ── validators ────────────────────────────────────────────────────────────
def test_require_positive_ok():
    require_positive(1.0, "x")   # no exception

def test_require_positive_fail():
    with pytest.raises(ValueError):
        require_positive(-1.0, "x")

def test_require_non_negative_zero_ok():
    require_non_negative(0.0, "x")

def test_require_in_range_ok():
    require_in_range(0.5, 0.0, 1.0, "E")

def test_require_in_range_fail():
    with pytest.raises(ValueError):
        require_in_range(1.5, 0.0, 1.0, "E")

def test_require_less_than_fail():
    with pytest.raises(ValueError):
        require_less_than(10, 5, "a", "b")

def test_require_wall_thickness_fail():
    with pytest.raises(ValueError):
        require_wall_thickness(600, 500)  # t >= r

def test_require_sling_angle_fail():
    with pytest.raises(ValueError):
        require_sling_angle(90.0)  # exactly 90 is invalid

# ── math helpers ──────────────────────────────────────────────────────────
def test_round_sig():
    assert round_sig(12345.6789, 4) == pytest.approx(12350.0, rel=1e-3)

def test_von_mises_pure_tension():
    assert von_mises(100, 0, 0) == pytest.approx(100.0)

def test_von_mises_pure_shear():
    assert von_mises(0, 0, 100) == pytest.approx(173.205, rel=1e-3)

def test_utilization_ratio():
    assert utilization_ratio(80, 160) == pytest.approx(0.5)

def test_utilization_ratio_zero_div():
    with pytest.raises(ZeroDivisionError):
        utilization_ratio(10, 0)

def test_interpolate_linear_midpoint():
    assert interpolate_linear(0.5, 0, 1, 0, 10) == pytest.approx(5.0)

# ── geometry ──────────────────────────────────────────────────────────────
def test_circle_area():
    import math
    assert circle_area(100) == pytest.approx(math.pi * 2500, rel=1e-6)

def test_annulus_area():
    a_full = circle_area(100)
    a_hole = circle_area(80)
    assert annulus_area(100, 80) == pytest.approx(a_full - a_hole, rel=1e-6)

def test_sling_vertical():
    import math
    # Vertical sling (0 deg): each leg = load/2
    t = sling_leg_tension(20000, 0)
    assert t == pytest.approx(10000.0)

def test_sling_60_deg():
    import math
    # 60 deg from vertical: tension = (load/2) / cos(60°) = load
    t = sling_leg_tension(10000, math.radians(60))
    assert t == pytest.approx(10000.0, rel=1e-4)

# ── interpolation ─────────────────────────────────────────────────────────
def test_linear_interp_exact():
    table = [(0, 0), (100, 200), (200, 100)]
    assert linear_interp(100, table) == pytest.approx(200.0)

def test_linear_interp_clamp_low():
    table = [(10, 5), (20, 10)]
    assert linear_interp(0, table) == pytest.approx(5.0)

def test_linear_interp_clamp_high():
    table = [(10, 5), (20, 10)]
    assert linear_interp(50, table) == pytest.approx(10.0)
