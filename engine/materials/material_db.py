"""
engine/materials/material_db.py — MaterialDatabase: loads material JSON files
from data/materials/ and provides lookup by name, grade, and standard.
"""

from __future__ import annotations
import json
from pathlib import Path
from typing import Dict, List, Optional

from engine.materials.material_model import Material
import config


class MaterialDatabase:
    """
    In-memory material database loaded from JSON files in data/materials/.
    Falls back to the built-in presets when the JSON files are empty (placeholder state).
    """

    def __init__(self) -> None:
        self._db: Dict[str, Material] = {}
        self._load_presets()
        self._load_json_files()

    def _load_presets(self) -> None:
        """Load built-in material presets."""
        from engine.materials.material_model import (
            S235, S275, S355, A36, A572_Gr50, SA516_Gr70
        )
        for mat in (S235, S275, S355, A36, A572_Gr50, SA516_Gr70):
            key = f"{mat.name}_{mat.grade or ''}_{mat.standard or ''}"
            self._db[key] = mat

    def _load_json_files(self) -> None:
        """Load material data from JSON files in data/materials/."""
        for json_file in config.MATERIALS_DIR.glob("*.json"):
            if json_file.name == "index.json":
                continue
            try:
                data = json.loads(json_file.read_text())
                for entry in data.get("materials", []):
                    mat = Material(
                        name=entry.get("name", ""),
                        grade=entry.get("grade"),
                        standard=entry.get("standard"),
                        Fy=float(entry.get("Fy_MPa", 0)),
                        Fu=float(entry.get("Fu_MPa", 0)),
                        E=float(entry.get("E_MPa", 210000)),
                        nu=float(entry.get("nu", 0.3)),
                        alpha=float(entry.get("alpha", 12e-6)),
                        rho=float(entry.get("rho_kg_m3", 7850)),
                    )
                    key = f"{mat.name}_{mat.grade or ''}_{mat.standard or ''}"
                    self._db[key] = mat
            except (json.JSONDecodeError, KeyError):
                pass  # Placeholder files are empty — skip silently

    def lookup(self, name: str, grade: Optional[str] = None,
               standard: Optional[str] = None) -> Optional[Material]:
        """Find a material by name and optionally grade/standard."""
        key = f"{name}_{grade or ''}_{standard or ''}"
        if key in self._db:
            return self._db[key]
        # Partial match on name only
        for k, mat in self._db.items():
            if mat.name == name:
                return mat
        return None

    def list_all(self) -> List[Material]:
        return list(self._db.values())

    def list_names(self) -> List[str]:
        return sorted({m.name for m in self._db.values()})


# Module-level singleton
material_db = MaterialDatabase()
