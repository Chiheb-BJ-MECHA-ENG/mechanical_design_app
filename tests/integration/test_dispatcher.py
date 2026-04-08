"""
tests/integration/test_dispatcher.py — Integration tests for the dispatcher.
"""

import pytest, sys
sys.path.insert(0, ".")
from api.dispatcher import dispatch
from api.module_registry import registry


def test_unknown_module():
    r = dispatch({"module": "does.not.exist", "inputs": {}})
    assert r["status"] == "error"
    assert "not registered" in r["errors"][0]


def test_no_module_key():
    r = dispatch({})
    assert r["status"] == "error"


def test_placeholder_returns_not_implemented():
    r = dispatch({"module": "structural.beams.cantilever_beam", "inputs": {}})
    assert r["status"] == "not_implemented"


def test_all_registered_modules_reachable():
    """Every module in the registry must produce a non-error dispatch response."""
    errors = []
    for entry in registry.list_all():
        r = dispatch({"module": entry.path, "inputs": {}})
        if r["status"] == "error":
            errors.append(entry.path)
    assert errors == [], f"Modules returned error status: {errors}"


def test_timestamp_present():
    r = dispatch({"module": "structural.beams.simply_supported_beam", "inputs": {}})
    assert "timestamp" in r
    assert r["timestamp"]


def test_registry_domain_count():
    assert len(registry.domains()) == 10


def test_registry_total_modules():
    assert len(registry.list_all()) >= 100
