"""
api/dispatcher.py — Central calculation dispatcher for MechaWorks Platform.
Receives structured call dicts from the UI, validates the target module,
and returns standardised response dicts. All UI-to-engine communication
passes through here exclusively.
"""

from __future__ import annotations
from datetime import datetime
from typing import Any, Dict

from api.module_registry import registry


# ── Response builders ────────────────────────────────────────────────────────

def _ok_response(results: Dict, checks: list, warnings: list) -> Dict[str, Any]:
    return {"status": "ok", "results": results, "checks": checks,
            "warnings": warnings, "errors": [], "timestamp": datetime.utcnow().isoformat()}


def _not_implemented_response(module_path: str) -> Dict[str, Any]:
    return {
        "status": "not_implemented",
        "results": {},
        "checks": [],
        "warnings": [],
        "errors": [f"Module '{module_path}' is registered but not yet implemented."],
        "timestamp": datetime.utcnow().isoformat(),
    }


def _error_response(message: str) -> Dict[str, Any]:
    return {"status": "error", "results": {}, "checks": [],
            "warnings": [], "errors": [message],
            "timestamp": datetime.utcnow().isoformat()}


# ── Main dispatch function ───────────────────────────────────────────────────

def dispatch(call: Dict[str, Any]) -> Dict[str, Any]:
    """
    Route a calculation call to the appropriate module.

    Expected call dict:
        {
            "module":   str,   # registry path, e.g. "structural.beams.simply_supported_beam"
            "standard": str,   # e.g. "ASME VIII Div.1"  (optional)
            "inputs":   dict,  # raw input values from the UI
            "options":  dict,  # display/report options  (optional)
        }

    Returns a standardised response dict:
        {
            "status":    str,   # "ok" | "error" | "not_implemented"
            "results":   dict,
            "checks":    list,
            "warnings":  list,
            "errors":    list,
            "timestamp": str,
        }
    """
    module_path: str = call.get("module", "")
    if not module_path:
        return _error_response("No module path specified in call dict.")

    entry = registry.get_module(module_path)
    if entry is None:
        return _error_response(f"Module '{module_path}' is not registered.")

    if entry.status == "placeholder":
        return _not_implemented_response(module_path)

    # Future: dynamically import and call the active module here.
    # For now, any module marked "active" would be resolved below.
    return _error_response(f"Module '{module_path}' is marked active but has no implementation loaded.")
