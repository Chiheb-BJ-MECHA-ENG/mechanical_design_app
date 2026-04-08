"""tests/unit/structural/test_columns.py — Column buckling tests."""
import pytest, sys, math
sys.path.insert(0, ".")
from modules.structural.columns.buckling_euler import BucklingEuler


def test_euler_critical_load():
    """Pinned-pinned: N_cr = π²EI/L²"""
    L = 3000; E = 210_000; I = 5413e4
    N_cr_expected = math.pi**2 * E * I / L**2
    r = BucklingEuler().calculate({"L_mm": L, "I_mm4": I, "E_MPa": E,
                                    "K": 1.0, "A_mm2": 3770, "Fy_MPa": 355})
    assert r.results["N_cr_N"] == pytest.approx(N_cr_expected, rel=1e-5)


def test_fixed_fixed_doubles_load():
    """Fixed-fixed K=0.5: N_cr = 4×(pinned-pinned N_cr)"""
    L = 3000; E = 210_000; I = 5413e4
    r_pp = BucklingEuler().calculate({"L_mm": L, "I_mm4": I, "E_MPa": E, "K": 1.0,
                                       "A_mm2": 3770, "Fy_MPa": 355})
    r_ff = BucklingEuler().calculate({"L_mm": L, "I_mm4": I, "E_MPa": E, "K": 0.5,
                                       "A_mm2": 3770, "Fy_MPa": 355})
    assert r_ff.results["N_cr_N"] == pytest.approx(4 * r_pp.results["N_cr_N"], rel=1e-5)


def test_applied_load_check_pass():
    r = BucklingEuler().calculate({"L_mm": 2000, "I_mm4": 8360e4,
                                    "E_MPa": 210_000, "K": 1.0,
                                    "A_mm2": 5380, "Fy_MPa": 355,
                                    "N_Ed_N": 100_000})
    assert r.checks[0].status == "PASS"


def test_applied_load_check_fail():
    """Apply load higher than N_cr."""
    L = 5000; I = 1e5; E = 210_000
    N_cr = math.pi**2 * E * I / L**2
    r = BucklingEuler().calculate({"L_mm": L, "I_mm4": I, "E_MPa": E, "K": 1.0,
                                    "A_mm2": 1000, "Fy_MPa": 355,
                                    "N_Ed_N": N_cr * 2})
    assert r.checks[0].status == "FAIL"


def test_slenderness_computed():
    r = BucklingEuler().calculate({"L_mm": 3000, "I_mm4": 5413e4,
                                    "E_MPa": 210_000, "K": 1.0,
                                    "A_mm2": 3770, "Fy_MPa": 355})
    assert r.results["lambda"] is not None
    assert r.results["lambda"] > 0
