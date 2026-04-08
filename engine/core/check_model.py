"""
engine/core/check_model.py — Utility helpers for building CheckResult objects.
Provides factory functions so modules don't construct CheckResult dicts manually.
"""

from __future__ import annotations
from typing import Optional

from engine.core.result_model import CheckResult


def make_check(
    name: str,
    actual: Optional[float],
    allowable: Optional[float],
    formula_ref: Optional[str] = None,
    note: Optional[str] = None,
    invert: bool = False,
) -> CheckResult:
    """
    Create a CheckResult from actual and allowable values.
    Pass if actual <= allowable (or actual >= allowable when invert=True).
    """
    if actual is None or allowable is None:
        status = "INFO"
        utilization = None
    else:
        if allowable == 0:
            raise ZeroDivisionError(
                f"Allowable value for check '{name}' is zero; cannot compute utilization ratio."
            )
        utilization = actual / allowable
        if invert:
            status = "PASS" if actual >= allowable else "FAIL"
        else:
            status = "PASS" if actual <= allowable else "FAIL"
    return CheckResult(
        name=name,
        status=status,
        utilization=utilization if actual is not None and allowable is not None else None,
        limit=allowable,
        formula_ref=formula_ref,
        note=note,
    )


def info_check(name: str, note: str, formula_ref: Optional[str] = None) -> CheckResult:
    """Create an informational (non-pass/fail) check entry."""
    return CheckResult(
        name=name,
        status="INFO",
        utilization=None,
        limit=None,
        formula_ref=formula_ref,
        note=note,
    )
