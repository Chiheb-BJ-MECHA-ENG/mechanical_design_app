"""
app/navigation/module_tree.py — ModuleTreeWidget: QTreeWidget subclass
with search/filter capability and status-based visual decoration.
Used by the sidebar to display the module hierarchy.
"""

from __future__ import annotations
from PySide6.QtWidgets import QTreeWidget, QTreeWidgetItem
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QBrush
from api.module_registry import registry


class ModuleTreeWidget(QTreeWidget):
    """Enhanced tree widget for module navigation with search filtering."""

    module_activated = Signal(str)   # emits registry path

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setHeaderHidden(True)
        self.setRootIsDecorated(True)
        self.setAnimated(True)
        self.itemActivated.connect(self._on_activated)

    def filter(self, query: str) -> None:
        """Show/hide items based on text match. Empty query = show all."""
        q = query.lower().strip()
        root = self.invisibleRootItem()
        for d in range(root.childCount()):
            domain_item = root.child(d)
            domain_visible = False
            for c in range(domain_item.childCount()):
                cat_item = domain_item.child(c)
                cat_visible = False
                for m in range(cat_item.childCount()):
                    mod_item = cat_item.child(m)
                    visible = (not q) or q in mod_item.text(0).lower()
                    mod_item.setHidden(not visible)
                    if visible:
                        cat_visible = True
                cat_item.setHidden(not cat_visible)
                if cat_visible:
                    domain_visible = True
            domain_item.setHidden(not domain_visible)

    def _on_activated(self, item: QTreeWidgetItem, _col: int) -> None:
        path = item.data(0, Qt.ItemDataRole.UserRole)
        if path:
            self.module_activated.emit(path)
