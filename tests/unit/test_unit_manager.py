"""
tests/unit/test_unit_manager.py — Unit tests for UnitManager.
"""

import pytest, sys
sys.path.insert(0, ".")
from engine.core.unit_manager import UnitManager


def test_default_system():
    um = UnitManager()
    assert um.get_system() == "SI"


def test_set_system():
    um = UnitManager()
    um.set_system("IMPERIAL")
    assert um.get_system() == "IMPERIAL"


def test_invalid_system():
    um = UnitManager()
    with pytest.raises(ValueError):
        um.set_system("METRIC")


def test_convert_MPa_to_psi():
    um = UnitManager()
    psi = um.convert(1.0, "MPa", "psi")
    assert abs(psi - 145.038) < 0.5


def test_convert_mm_to_in():
    um = UnitManager()
    inches = um.convert(25.4, "mm", "inch")
    assert abs(inches - 1.0) < 0.001


def test_convert_kN_to_N():
    um = UnitManager()
    n = um.convert(1.0, "kN", "N")
    assert abs(n - 1000.0) < 0.1


def test_label_si():
    um = UnitManager("SI")
    assert um.label("force") == "N"
    assert um.label("stress") == "MPa"


def test_label_imperial():
    um = UnitManager("IMPERIAL")
    assert um.label("force") == "lbf"
    assert um.label("stress") == "ksi"
