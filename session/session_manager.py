"""
session/session_manager.py — Project session lifecycle management.
Handles new/open/save/close project operations and holds current project state.
"""

from __future__ import annotations
from pathlib import Path
from typing import Optional

import config
from session.project import Project


class SessionManager:
    """
    Manages the active project session.
    One project is active at a time; all calculation results attach to it.
    """

    def __init__(self) -> None:
        self._project: Optional[Project] = None

    def new_project(self) -> Project:
        self._project = Project(name="Untitled Project")
        return self._project

    def open_project(self, path: Path | str) -> Optional[Project]:
        pass  # TODO: implement via ProjectSerializer

    def save_project(self, path: Optional[Path | str] = None) -> bool:
        pass  # TODO: implement via ProjectSerializer

    def close_project(self) -> None:
        self._project = None

    @property
    def project(self) -> Optional[Project]:
        return self._project

    @property
    def has_project(self) -> bool:
        return self._project is not None
