"""
engine/solver/formula_resolver.py — Resolves symbolic engineering formulas
from standard clause references to callable Python functions.
"""
from __future__ import annotations
from typing import Callable, Dict, Optional


class FormulaResolver:
    """
    Registry mapping standard clause strings (e.g. "ASME VIII UG-27")
    to callable formula functions.  Modules register their formulas here
    so the formula viewer can display them.
    """

    def __init__(self) -> None:
        self._registry: Dict[str, Callable] = {}

    def register(self, clause: str, func: Callable) -> None:
        self._registry[clause] = func

    def resolve(self, clause: str) -> Optional[Callable]:
        return self._registry.get(clause)

    def list_clauses(self):
        return list(self._registry.keys())


formula_resolver = FormulaResolver()
