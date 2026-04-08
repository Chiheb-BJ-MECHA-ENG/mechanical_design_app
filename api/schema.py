"""
api/schema.py — Request and response schema definitions for the dispatcher.
Typed dataclasses used for documenting the call/response contract.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class DispatchRequest:
    """Typed representation of a dispatcher call dict."""
    module: str
    inputs: Dict[str, Any] = field(default_factory=dict)
    standard: Optional[str] = None
    options: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "module": self.module,
            "inputs": self.inputs,
            "standard": self.standard,
            "options": self.options,
        }


@dataclass
class DispatchResponse:
    """Typed representation of a dispatcher response dict."""
    status: str                         # "ok" | "error" | "not_implemented"
    results: Dict[str, Any] = field(default_factory=dict)
    checks: List[Dict[str, Any]] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    timestamp: str = ""

    @property
    def ok(self) -> bool:
        return self.status == "ok"

    @property
    def not_implemented(self) -> bool:
        return self.status == "not_implemented"
