"""tests/unit/pressure/test_piping.py — Piping calculation tests."""
import pytest, sys
sys.path.insert(0, ".")
from modules.pressure.piping.pipe_wall_thickness import PipeWallThickness
from modules.pressure.piping.pressure_drop import PressureDrop


def test_pipe_wall_basic_asme_b313():
    """ASME B31.3: P=5 MPa, D_o=114.3, S=138, E_w=1.0"""
    r = PipeWallThickness().calculate({
        "P_MPa": 5.0, "D_o_mm": 114.3, "S_MPa": 138.0, "E_w": 1.0,
        "Y": 0.4, "CA_mm": 0.0, "mill_tol_pct": 0.0
    })
    # t = 5×114.3/(2×(138×1+5×0.4)) = 571.5/(276+4) = 2.041 mm
    assert r.results["t_cal_mm"] == pytest.approx(2.041, rel=0.01)


def test_mill_tolerance_increases_t_min():
    r0 = PipeWallThickness().calculate({
        "P_MPa": 3.0, "D_o_mm": 219.1, "S_MPa": 138.0, "E_w": 1.0,
        "Y": 0.4, "CA_mm": 0.0, "mill_tol_pct": 0.0
    })
    r1 = PipeWallThickness().calculate({
        "P_MPa": 3.0, "D_o_mm": 219.1, "S_MPa": 138.0, "E_w": 1.0,
        "Y": 0.4, "CA_mm": 0.0, "mill_tol_pct": 12.5
    })
    assert r1.results["t_min_mm"] > r0.results["t_min_mm"]


def test_pressure_drop_laminar():
    """Re < 2300 → f = 64/Re (Hagen-Poiseuille)"""
    r = PressureDrop().calculate({
        "D_i_mm": 25.0, "L_m": 10.0, "Q_m3s": 1e-5,
        "rho_kg_m3": 1000, "mu_Pa_s": 0.01, "roughness_m": 4.6e-5
    })
    assert r.results["Re"] < 2300
    import math
    Re = r.results["Re"]
    assert r.results["f_Darcy"] == pytest.approx(64 / Re, rel=0.01)


def test_pressure_drop_turbulent():
    r = PressureDrop().calculate({
        "D_i_mm": 100.0, "L_m": 50.0, "Q_m3s": 0.02,
        "rho_kg_m3": 1000, "mu_Pa_s": 0.001, "roughness_m": 4.6e-5
    })
    assert r.results["Re"] > 4000
    assert r.results["dP_kPa"] > 0


def test_pipe_wall_invalid_pressure():
    with pytest.raises(ValueError):
        PipeWallThickness().validate_inputs({
            "P_MPa": -1, "D_o_mm": 100, "S_MPa": 138
        })
