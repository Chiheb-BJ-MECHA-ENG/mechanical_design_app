"""tests/unit/mechanical/test_shafts.py — Shaft torsion and combined loading tests."""
import pytest, sys, math
sys.path.insert(0, ".")
from modules.mechanical.shafts.shaft_torsion import ShaftTorsion
from modules.mechanical.shafts.shaft_combined_loading import ShaftCombinedLoading


def test_solid_shaft_torsion():
    d = 50; T = 1e6; G = 81_000; L = 500
    J = math.pi * d**4 / 32
    tau_expected = T * (d/2) / J
    r = ShaftTorsion().calculate({"d_mm": d, "T_Nmm": T, "G_MPa": G,
                                    "L_mm": L, "Sy_MPa": 355})
    assert r.results["tau_MPa"] == pytest.approx(tau_expected, rel=1e-5)


def test_twist_angle():
    d = 40; T = 5e5; G = 81_000; L = 1000
    J = math.pi * d**4 / 32
    phi_expected = math.degrees(T * L / (G * J))
    r = ShaftTorsion().calculate({"d_mm": d, "T_Nmm": T, "G_MPa": G,
                                    "L_mm": L, "Sy_MPa": 355})
    assert r.results["phi_deg"] == pytest.approx(phi_expected, rel=1e-4)


def test_combined_pure_bending():
    d = 60; M = 2e6; Sy = 355
    I = math.pi * d**4 / 64
    sigma_b = M * (d/2) / I
    r = ShaftCombinedLoading().calculate({"d_mm": d, "M_Nmm": M,
                                           "T_Nmm": 0, "Sy_MPa": Sy, "L_mm": 500})
    assert r.results["sigma_bending_MPa"] == pytest.approx(sigma_b, rel=1e-5)


def test_combined_pure_torsion():
    d = 60; T = 2e6; Sy = 355
    J = math.pi * d**4 / 32
    tau = T * (d/2) / J
    sigma_vm = math.sqrt(3) * tau
    r = ShaftCombinedLoading().calculate({"d_mm": d, "T_Nmm": T,
                                           "M_Nmm": 0, "Sy_MPa": Sy, "L_mm": 500})
    assert r.results["sigma_vm_MPa"] == pytest.approx(sigma_vm, rel=1e-4)


def test_torsion_check_pass():
    r = ShaftTorsion().calculate({"d_mm": 80, "T_Nmm": 1e6,
                                    "L_mm": 500, "Sy_MPa": 355})
    assert r.checks[0].status == "PASS"
