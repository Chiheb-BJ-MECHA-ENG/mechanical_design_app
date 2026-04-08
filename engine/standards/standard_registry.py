"""
engine/standards/standard_registry.py — Registry mapping standard name strings to
StandardBase subclasses. Provides lookup and domain-filtered listing.
"""

from __future__ import annotations
from typing import Dict, List, Optional, Type


class StandardRegistry:
    """Central registry for all supported engineering standards."""

    def __init__(self) -> None:
        self._registry: Dict[str, type] = {}
        self._domain_map: Dict[str, List[str]] = {}

    def register(self, name: str, cls: type, domains: List[str]) -> None:
        self._registry[name] = cls
        for d in domains:
            self._domain_map.setdefault(d, []).append(name)

    def get_standard(self, name: str) -> Optional[type]:
        return self._registry.get(name)

    def list_standards(self) -> List[str]:
        return list(self._registry.keys())

    def get_standards_for_domain(self, domain: str) -> List[str]:
        return self._domain_map.get(domain, [])


standard_registry = StandardRegistry()
