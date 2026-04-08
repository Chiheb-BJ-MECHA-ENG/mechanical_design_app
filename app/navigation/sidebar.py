"""
app/navigation/sidebar.py — Left-panel navigation tree.
Built dynamically from api/module_registry.py — not hardcoded.
Emits module_selected(str) signal with the registry path when a leaf is clicked.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame, QLabel, QPushButton, QTreeWidget, QTreeWidgetItem,
    QVBoxLayout, QWidget,
)

from api.module_registry import registry
import config


class Sidebar(QWidget):
    """
    Collapsible left navigation panel.
    Reads the module registry to build the tree; never hardcodes module names.
    """

    module_selected = Signal(str)   # emits registry path string

    # Domain display order
    _DOMAIN_ORDER = [
        "Structural", "Pressure", "Mechanical", "Lifting",
        "Foundations", "Fatigue", "Thermal", "Dynamics",
        "Civil & Structural", "Miscellaneous",
    ]

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._collapsed = False
        self._build_ui()
        self._populate_tree()

    # ── UI setup ────────────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        self.setMinimumWidth(config.SIDEBAR_MIN_WIDTH)
        self.setMaximumWidth(config.SIDEBAR_MAX_WIDTH)
        self.setFixedWidth(config.SIDEBAR_DEFAULT_WIDTH)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header
        header = QFrame()
        header.setFixedHeight(44)
        header.setObjectName("SidebarHeader")
        hl = QVBoxLayout(header)
        hl.setContentsMargins(12, 0, 4, 0)
        title = QLabel("Modules")
        title.setStyleSheet("font-size:13px; font-weight:600; color:#8888aa; letter-spacing:1px;")
        hl.addWidget(title)
        layout.addWidget(header)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("border:none; background:#2e2e4e; max-height:1px;")
        layout.addWidget(sep)

        # Tree
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setRootIsDecorated(True)
        self.tree.setAnimated(True)
        self.tree.setUniformRowHeights(True)
        self.tree.itemClicked.connect(self._on_item_clicked)
        layout.addWidget(self.tree, stretch=1)

        # Collapse button
        self.collapse_btn = QPushButton("◀  Collapse")
        self.collapse_btn.setFixedHeight(32)
        self.collapse_btn.clicked.connect(self.toggle_collapse)
        layout.addWidget(self.collapse_btn)

    def _populate_tree(self) -> None:
        """Build tree hierarchy from registry: Domain → Category → Module."""
        self.tree.clear()
        entries = {e.path: e for e in registry.list_all()}

        for domain in self._DOMAIN_ORDER:
            domain_item = QTreeWidgetItem(self.tree, [domain])
            domain_item.setFlags(domain_item.flags() & ~Qt.ItemFlag.ItemIsSelectable)
            domain_item.setExpanded(False)
            font = domain_item.font(0)
            font.setBold(True)
            domain_item.setFont(0, font)
            domain_item.setData(0, Qt.ItemDataRole.UserRole, None)

            categories = registry.categories_for_domain(domain)
            for cat in categories:
                cat_item = QTreeWidgetItem(domain_item, [cat])
                cat_item.setFlags(cat_item.flags() & ~Qt.ItemFlag.ItemIsSelectable)
                cat_item.setData(0, Qt.ItemDataRole.UserRole, None)

                modules = registry.modules_for_category(domain, cat)
                for entry in modules:
                    mod_item = QTreeWidgetItem(cat_item, [entry.name])
                    mod_item.setData(0, Qt.ItemDataRole.UserRole, entry.path)
                    mod_item.setToolTip(0, entry.description)
                    if entry.status == "active":
                        mod_item.setForeground(0, mod_item.foreground(0))
                    else:
                        color = mod_item.foreground(0)
                        # Placeholder items are slightly dimmed
                        mod_item.setToolTip(0, f"[Coming soon] {entry.description}")

    # ── Signals / slots ──────────────────────────────────────────────────────

    def _on_item_clicked(self, item: QTreeWidgetItem, _col: int) -> None:
        path = item.data(0, Qt.ItemDataRole.UserRole)
        if path:
            self.module_selected.emit(path)

    # ── Collapse / expand ────────────────────────────────────────────────────

    def toggle_collapse(self) -> None:
        self._collapsed = not self._collapsed
        if self._collapsed:
            self.setFixedWidth(0)
            self.collapse_btn.setText("▶")
        else:
            self.setFixedWidth(config.SIDEBAR_DEFAULT_WIDTH)
            self.collapse_btn.setText("◀  Collapse")
