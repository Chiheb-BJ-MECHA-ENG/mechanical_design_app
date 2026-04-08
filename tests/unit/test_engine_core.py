"""
tests/unit/test_engine_core.py — Unit tests for engine core:
result_model, check_model, base classes.
"""

import pytest
import sys
sys.path.insert(0, ".")

from engine.core.result_model import CalculationResult, CheckResult
from engine.core.check_model import make_check, info_check


def test_calculation_result_defaults():
    r = CalculationResult(module_id="test.module", status="ok")
    assert r.module_id == "test.module"
    assert r.status == "ok"
    assert r.results == {}
    assert r.checks == []


def test_check_result_pass():
    c = CheckResult(name="Yield", status="PASS", utilization=0.75, limit=1.0, formula_ref="UG-27")
    assert c.passed is True
    assert c.utilization == pytest.approx(0.75)


def test_check_result_fail():
    c = CheckResult(name="Buckling", status="FAIL", utilization=1.12, limit=1.0, formula_ref=None)
    assert c.passed is False


def test_make_check_pass():
    c = make_check("Stress", actual=120.0, allowable=160.0, formula_ref="ASME UG-27")
    assert c.status == "PASS"
    assert c.utilization == pytest.approx(0.75)


def test_make_check_fail():
    c = make_check("Stress", actual=180.0, allowable=160.0)
    assert c.status == "FAIL"
    assert c.utilization > 1.0


def test_make_check_zero_allowable():
    with pytest.raises(ZeroDivisionError):
        make_check("Test", actual=10.0, allowable=0.0)


def test_info_check():
    c = info_check("Material Note", "Using S355 per EN 10025")
    assert c.status == "INFO"
    assert c.utilization is None


def test_all_checks_pass():
    r = CalculationResult(module_id="m", status="ok")
    r.checks = [
        CheckResult("A", "PASS", 0.8, 1.0, None),
        CheckResult("B", "INFO", None, None, None),
    ]
    assert r.all_checks_pass() is True


def test_all_checks_fail_if_any_fail():
    r = CalculationResult(module_id="m", status="ok")
    r.checks = [
        CheckResult("A", "PASS", 0.8, 1.0, None),
        CheckResult("B", "FAIL", 1.2, 1.0, None),
    ]
    assert r.all_checks_pass() is False


def test_summary_string():
    r = CalculationResult(module_id="m", status="ok")
    r.checks = [
        CheckResult("A", "PASS", 0.5, 1.0, None),
        CheckResult("B", "FAIL", 1.1, 1.0, None),
        CheckResult("C", "PASS", 0.9, 1.0, None),
    ]
    s = r.summary()
    assert "2 passed" in s
    assert "1 failed" in s
