"""
app/main_window.py — MechaWorks Platform main application window.
Hosts the sidebar navigation, central workspace, menu bar, and status bar.
All layout and wiring of top-level components happens here.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QLabel, QMainWindow, QMenu, QSplitter, QStatusBar, QWidget,
)
from PySide6.QtGui import QAction

import config
from app.navigation.sidebar import Sidebar
from app.workspace.workspace_view import WorkspaceView
from engine.core.unit_manager import unit_manager


class MainWindow(QMainWindow):
    """Top-level application window for MechaWorks Platform."""

    def __init__(self) -> None:
        super().__init__()
        self._setup_window()
        self._build_menu_bar()
        self._build_central_widget()
        self._build_status_bar()
        self._connect_signals()

    # ── Window setup ────────────────────────────────────────────────────────

    def _setup_window(self) -> None:
        self.setWindowTitle(config.APP_NAME)
        self.setMinimumSize(config.WINDOW_MIN_WIDTH, config.WINDOW_MIN_HEIGHT)
        self.resize(1440, 900)

    # ── Menu bar ─────────────────────────────────────────────────────────────

    def _build_menu_bar(self) -> None:
        mb = self.menuBar()

        # File
        file_menu: QMenu = mb.addMenu("&File")
        self._act_new    = QAction("New Project",  self, shortcut="Ctrl+N")
        self._act_open   = QAction("Open Project…", self, shortcut="Ctrl+O")
        self._act_save   = QAction("Save Project",  self, shortcut="Ctrl+S")
        self._act_saveas = QAction("Save Project As…", self, shortcut="Ctrl+Shift+S")
        self._act_exit   = QAction("Exit", self, shortcut="Ctrl+Q")
        self._act_exit.triggered.connect(self.close)
        for act in (self._act_new, self._act_open, self._act_save,
                    self._act_saveas, None, self._act_exit):
            if act is None:
                file_menu.addSeparator()
            else:
                file_menu.addAction(act)

        # View
        view_menu: QMenu = mb.addMenu("&View")
        self._act_toggle_sidebar = QAction("Toggle Sidebar", self, shortcut="Ctrl+B", checkable=True)
        self._act_toggle_sidebar.setChecked(True)
        self._act_toggle_sidebar.triggered.connect(self._on_toggle_sidebar)
        self._act_theme_dark  = QAction("Dark Theme",  self)
        self._act_theme_light = QAction("Light Theme", self)
        self._act_theme_dark.triggered.connect(lambda: self._apply_theme("dark"))
        self._act_theme_light.triggered.connect(lambda: self._apply_theme("light"))
        for act in (self._act_toggle_sidebar, None,
                    self._act_theme_dark, self._act_theme_light):
            if act is None:
                view_menu.addSeparator()
            else:
                view_menu.addAction(act)

        # Tools
        tools_menu: QMenu = mb.addMenu("&Tools")
        act_units_si  = QAction("Unit System: SI",       self)
        act_units_imp = QAction("Unit System: Imperial", self)
        act_units_si.triggered.connect(lambda: self._set_unit_system("SI"))
        act_units_imp.triggered.connect(lambda: self._set_unit_system("IMPERIAL"))
        act_prefs = QAction("Preferences…", self)
        for act in (act_units_si, act_units_imp, None, act_prefs):
            if act is None:
                tools_menu.addSeparator()
            else:
                tools_menu.addAction(act)

        # Help
        help_menu: QMenu = mb.addMenu("&Help")
        act_about = QAction(f"About {config.APP_NAME}", self)
        act_about.triggered.connect(self._show_about)
        act_docs = QAction("Documentation", self)
        help_menu.addAction(act_docs)
        help_menu.addAction(act_about)

    # ── Central widget ────────────────────────────────────────────────────────

    def _build_central_widget(self) -> None:
        container = QWidget()
        from PySide6.QtWidgets import QHBoxLayout
        hbox = QHBoxLayout(container)
        hbox.setContentsMargins(0, 0, 0, 0)
        hbox.setSpacing(0)

        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setHandleWidth(3)

        self.sidebar = Sidebar()
        self.workspace = WorkspaceView()

        self.splitter.addWidget(self.sidebar)
        self.splitter.addWidget(self.workspace)
        self.splitter.setStretchFactor(0, 0)
        self.splitter.setStretchFactor(1, 1)
        self.splitter.setSizes([config.SIDEBAR_DEFAULT_WIDTH, 1160])

        hbox.addWidget(self.splitter)
        self.setCentralWidget(container)

    # ── Status bar ────────────────────────────────────────────────────────────

    def _build_status_bar(self) -> None:
        sb = QStatusBar()
        self.setStatusBar(sb)

        self._status_units = QLabel(f"Units: {unit_manager.get_system()}")
        self._status_units.setStyleSheet("margin-right:12px;")
        sb.addPermanentWidget(self._status_units)

        self._status_version = QLabel(f"{config.APP_NAME}  {config.APP_VERSION}")
        self._status_version.setStyleSheet("margin-right:8px;")
        sb.addPermanentWidget(self._status_version)

        sb.showMessage("Ready", 3000)

    # ── Signal connections ────────────────────────────────────────────────────

    def _connect_signals(self) -> None:
        self.sidebar.module_selected.connect(self.workspace.open_module)
        self.sidebar.module_selected.connect(
            lambda path: self.statusBar().showMessage(f"Opened: {path}", 2000)
        )

    # ── Slots ─────────────────────────────────────────────────────────────────

    def _on_toggle_sidebar(self, checked: bool) -> None:
        self.sidebar.setVisible(checked)

    def _apply_theme(self, name: str) -> None:
        from app.themes.theme_manager import apply_theme
        apply_theme(name)

    def _set_unit_system(self, system: str) -> None:
        unit_manager.set_system(system)
        self._status_units.setText(f"Units: {system}")
        self.statusBar().showMessage(f"Unit system set to {system}", 2000)

    def _show_about(self) -> None:
        from app.dialogs.about_dialog import AboutDialog
        dlg = AboutDialog(self)
        dlg.exec()
