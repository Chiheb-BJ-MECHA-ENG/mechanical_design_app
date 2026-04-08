"""
session/project.py — Project dataclass.
Holds all metadata, settings, and calculation results for an active session.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class Project:
    """Represents a single MechaWorks project session."""
    name: str
    file_path: Optional[Path] = None
    unit_system: str = "SI"
    standard: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    modified_at: datetime = field(default_factory=datetime.utcnow)
    results: List[Dict[str, Any]] = field(default_factory=list)
    notes: str = ""

    def touch(self) -> None:
        self.modified_at = datetime.utcnow()

    @property
    def is_saved(self) -> bool:
        return self.file_path is not None and self.file_path.exists()
