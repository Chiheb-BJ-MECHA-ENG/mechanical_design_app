"""
app/workspace/workspace_view.py — Central workspace with tabbed module views.
Receives module_selected signals, opens/switches tabs, shows welcome screen
when empty. Each tab shows a placeholder or active module widget.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QLabel, QStackedWidget, QTabWidget, QVBoxLayout, QWidget,
)

from api.module_registry import registry
from app.workspace.welcome_screen import WelcomeScreen


class ModulePlaceholderWidget(QWidget):
    """
    Placeholder widget shown for modules not yet implemented.
    Displays the module name and description from the registry.
    """

    def __init__(self, module_path: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        entry = registry.get_module(module_path)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(12)
        layout.setContentsMargins(60, 60, 60, 60)

        # Module name
        name_label = QLabel(entry.name if entry else module_path)
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name_label.setStyleSheet(
            "font-size:22px; font-weight:700; color:#c8c8e8; margin-bottom:4px;"
        )
        layout.addWidget(name_label)

        # Domain / category breadcrumb
        if entry:
            crumb = QLabel(f"{entry.domain}  /  {entry.category}")
            crumb.setAlignment(Qt.AlignmentFlag.AlignCenter)
            crumb.setStyleSheet("font-size:13px; color:#6666aa;")
            layout.addWidget(crumb)

        # Description
        if entry:
            desc = QLabel(entry.description)
            desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
            desc.setWordWrap(True)
            desc.setStyleSheet("font-size:14px; color:#8888aa; max-width:520px;")
            layout.addWidget(desc)

        # Status badge
        badge_text = "⚙  Module under development" if (not entry or entry.status == "placeholder") else "✓  Active"
        badge = QLabel(badge_text)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setStyleSheet(
            "font-size:12px; color:#4f9ef8; border:1px solid #4f9ef8; "
            "border-radius:10px; padding:4px 14px; margin-top:16px;"
        )
        layout.addWidget(badge)
        layout.addStretch()


class WorkspaceView(QWidget):
    """
    Central workspace area. Shows welcome screen when empty,
    tabbed module views when one or more modules are open.
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._open_tabs: dict[str, int] = {}   # path → tab index
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.stack = QStackedWidget()

        # Welcome screen (index 0)
        self.welcome = WelcomeScreen()
        self.welcome.module_requested.connect(self.open_module)
        self.stack.addWidget(self.welcome)

        # Tab widget (index 1)
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)
        self.tabs.tabCloseRequested.connect(self._close_tab)
        self.stack.addWidget(self.tabs)

        layout.addWidget(self.stack)
        self.stack.setCurrentIndex(0)

    # ── Public slots ────────────────────────────────────────────────────────

    def open_module(self, module_path: str) -> None:
        """Open a tab for module_path. If already open, switch to it."""
        if module_path in self._open_tabs:
            tab_idx = self._open_tabs[module_path]
            self.tabs.setCurrentIndex(tab_idx)
            self.stack.setCurrentIndex(1)
            return

        entry = registry.get_module(module_path)
        tab_label = entry.name if entry else module_path.split(".")[-1].replace("_", " ").title()

        widget = ModulePlaceholderWidget(module_path)
        idx = self.tabs.addTab(widget, tab_label)
        self._open_tabs[module_path] = idx
        self.tabs.setCurrentIndex(idx)
        self.stack.setCurrentIndex(1)

    def _close_tab(self, index: int) -> None:
        widget = self.tabs.widget(index)
        # Remove from open_tabs tracking
        path_to_remove = None
        for path, idx in self._open_tabs.items():
            if idx == index:
                path_to_remove = path
                break
        if path_to_remove:
            del self._open_tabs[path_to_remove]
        # Re-index remaining tabs
        updated: dict[str, int] = {}
        for path, idx in self._open_tabs.items():
            updated[path] = idx if idx < index else idx - 1
        self._open_tabs = updated

        self.tabs.removeTab(index)
        if widget:
            widget.deleteLater()

        if self.tabs.count() == 0:
            self.stack.setCurrentIndex(0)
