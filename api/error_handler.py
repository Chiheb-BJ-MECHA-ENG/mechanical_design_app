"""
api/error_handler.py — Centralised error handling and logging for dispatcher exceptions.
Wraps exceptions into structured response dicts and logs to stderr.
"""

from __future__ import annotations
import sys
import traceback
from typing import Any, Callable, Dict


def handle_dispatch_exception(exc: Exception, module_path: str) -> Dict[str, Any]:
    """
    Convert an exception raised during dispatch into a structured error response.
    Prints the traceback to stderr for developer visibility.
    """
    tb = traceback.format_exc()
    print(f"[MechaWorks ERROR] module='{module_path}' {type(exc).__name__}: {exc}\n{tb}",
          file=sys.stderr)
    from api.response_builder import error_response
    return error_response(
        message=f"{type(exc).__name__}: {exc}",
        details=tb,
    )


def safe_dispatch(func: Callable, module_path: str, *args, **kwargs) -> Dict[str, Any]:
    """
    Call func(*args, **kwargs) inside a try-except.
    Returns the function's result on success, or a structured error response on failure.
    """
    try:
        return func(*args, **kwargs)
    except Exception as exc:
        return handle_dispatch_exception(exc, module_path)
