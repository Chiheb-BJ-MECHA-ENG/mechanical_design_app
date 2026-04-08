"""
validation/input_schema.py — JSON schema validation helpers for module input dicts.
"""
from __future__ import annotations
from typing import Any, Dict, List


def validate_required_keys(inputs: Dict[str, Any], required: List[str]) -> List[str]:
    """
    Check that all required keys are present in inputs.
    Returns a list of missing key names.
    """
    return [k for k in required if k not in inputs or inputs[k] is None]


def validate_positive_keys(inputs: Dict[str, Any], keys: List[str]) -> List[str]:
    """
    Check that all listed keys have positive numeric values.
    Returns a list of keys that fail the check.
    """
    failed = []
    for k in keys:
        v = inputs.get(k)
        try:
            if v is None or float(v) <= 0:
                failed.append(k)
        except (TypeError, ValueError):
            failed.append(k)
    return failed


def build_validation_error(missing: List[str], non_positive: List[str]) -> str:
    parts = []
    if missing:
        parts.append(f"Missing required inputs: {', '.join(missing)}")
    if non_positive:
        parts.append(f"Must be positive: {', '.join(non_positive)}")
    return "  |  ".join(parts) if parts else ""
