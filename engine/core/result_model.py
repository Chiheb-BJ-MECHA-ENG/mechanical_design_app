"""
engine/core/result_model.py — Standardised result and check data models.
Every calculation module returns a CalculationResult; every code check
produces a CheckResult. These models travel from the engine layer back to
the UI and reporting layer without modification.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional


@dataclass
class CheckResult:
    """
    Represents the outcome of a single code check (e.g. utilization ratio,
    pass/fail against a limit, or an informational note).
    """
    name: str                       # Human-readable check name
    status: str                     # "PASS" | "FAIL" | "INFO" | "WARN"
    utilization: Optional[float]    # Actual / Allowable (None if not applicable)
    limit: Optional[float]          # Allowable limit value (None if not applicable)
    formula_ref: Optional[str]      # Standard clause reference, e.g. "ASME VIII UG-27"
    note: Optional[str] = None      # Additional narrative for the check

    @property
    def passed(self) -> bool:
        return self.status == "PASS"


@dataclass
class CalculationResult:
    """
    Top-level result object returned by every calculation module.
    The dispatcher wraps this in a response dict for the UI layer.
    """
    module_id: str                          # Registry path, e.g. "structural.beams.simply_supported_beam"
    status: str                             # "ok" | "error" | "not_implemented"
    inputs: Dict[str, Any] = field(default_factory=dict)
    results: Dict[str, Any] = field(default_factory=dict)
    checks: List[CheckResult] = field(default_factory=list)
    formula_log: List[str] = field(default_factory=list)    # Ordered list of formula strings applied
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    standard: Optional[str] = None         # Active standard used for this calculation
    unit_system: Optional[str] = None      # "SI" | "IMPERIAL"

    def all_checks_pass(self) -> bool:
        return all(c.status in ("PASS", "INFO") for c in self.checks)

    def summary(self) -> str:
        n_pass = sum(1 for c in self.checks if c.status == "PASS")
        n_fail = sum(1 for c in self.checks if c.status == "FAIL")
        return f"{n_pass} passed, {n_fail} failed out of {len(self.checks)} checks."
