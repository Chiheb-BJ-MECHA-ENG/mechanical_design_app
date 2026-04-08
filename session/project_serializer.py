"""
session/project_serializer.py — Serialises and deserialises Project objects
to/from JSON files in the sessions directory.
"""

from __future__ import annotations
import json
from pathlib import Path
from typing import Optional

from session.project import Project
import config


class ProjectSerializer:
    """Handles JSON persistence for Project objects."""

    def save(self, project: Project, path: Optional[Path] = None) -> Path:
        """
        Save project to JSON. Uses project.file_path if path is None.
        Returns the path written.
        """
        target = path or project.file_path
        if target is None:
            target = config.SESSION_DIR / f"{project.name}.mechaworks"
        target = Path(target)
        target.parent.mkdir(parents=True, exist_ok=True)

        data = {
            "name": project.name,
            "unit_system": project.unit_system,
            "standard": project.standard,
            "created_at": project.created_at.isoformat(),
            "modified_at": project.modified_at.isoformat(),
            "notes": project.notes,
            "results": project.results,
        }
        target.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
        project.file_path = target
        return target

    def load(self, path: Path) -> Optional[Project]:
        """Load a Project from a JSON file. Returns None on failure."""
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            from datetime import datetime
            project = Project(
                name=data.get("name", "Unnamed"),
                unit_system=data.get("unit_system", "SI"),
                standard=data.get("standard"),
                notes=data.get("notes", ""),
                results=data.get("results", []),
            )
            project.file_path = Path(path)
            if "created_at" in data:
                project.created_at = datetime.fromisoformat(data["created_at"])
            if "modified_at" in data:
                project.modified_at = datetime.fromisoformat(data["modified_at"])
            return project
        except (json.JSONDecodeError, KeyError, OSError):
            return None
