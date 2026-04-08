"""
session/history_manager.py — HistoryManager: calculation history log with
undo/redo support for the current session.
"""

from __future__ import annotations
from collections import deque
from typing import Any, Deque, Dict, List, Optional


class HistoryManager:
    """
    Maintains an ordered list of calculation results for the current session.
    Supports undo (pop last) and limited redo via a forward stack.
    """

    def __init__(self, max_history: int = 200) -> None:
        self._history: Deque[Dict[str, Any]] = deque(maxlen=max_history)
        self._redo_stack: List[Dict[str, Any]] = []

    def push(self, entry: Dict[str, Any]) -> None:
        """Add a new entry (calculation result snapshot) to history."""
        self._history.append(entry)
        self._redo_stack.clear()

    def undo(self) -> Optional[Dict[str, Any]]:
        """Remove and return the last history entry."""
        if not self._history:
            return None
        entry = self._history.pop()
        self._redo_stack.append(entry)
        return entry

    def redo(self) -> Optional[Dict[str, Any]]:
        """Re-apply the last undone entry."""
        if not self._redo_stack:
            return None
        entry = self._redo_stack.pop()
        self._history.append(entry)
        return entry

    def list_all(self) -> List[Dict[str, Any]]:
        return list(self._history)

    def clear(self) -> None:
        self._history.clear()
        self._redo_stack.clear()

    def __len__(self) -> int:
        return len(self._history)
