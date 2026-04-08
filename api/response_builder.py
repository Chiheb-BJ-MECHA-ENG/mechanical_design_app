"""
api/response_builder.py — Factory functions for standardised dispatcher responses.
All responses from the dispatcher use these builders — no ad-hoc dicts.
"""

from __future__ import annotations
from datetime import datetime
from typing import Any, Dict, List, Optional


def _ts() -> str:
    return datetime.utcnow().isoformat(timespec="seconds") + "Z"


def ok_response(
    results: Dict[str, Any],
    checks: Optional[List] = None,
    warnings: Optional[List[str]] = None,
) -> Dict[str, Any]:
    return {
        "status": "ok",
        "results": results,
        "checks": checks or [],
        "warnings": warnings or [],
        "errors": [],
        "timestamp": _ts(),
    }


def not_implemented_response(module_path: str) -> Dict[str, Any]:
    return {
        "status": "not_implemented",
        "results": {},
        "checks": [],
        "warnings": [],
        "errors": [f"Module '{module_path}' is not yet implemented."],
        "timestamp": _ts(),
    }


def error_response(message: str, details: Optional[str] = None) -> Dict[str, Any]:
    errors = [message]
    if details:
        errors.append(details)
    return {
        "status": "error",
        "results": {},
        "checks": [],
        "warnings": [],
        "errors": errors,
        "timestamp": _ts(),
    }


def validation_error_response(field: str, issue: str) -> Dict[str, Any]:
    return error_response(f"Validation error on '{field}': {issue}")
