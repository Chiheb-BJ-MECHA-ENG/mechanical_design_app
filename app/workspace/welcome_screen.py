"""
app/workspace/welcome_screen.py — Welcome screen shown when no tabs are open.
Displays app identity, version, and quick-access buttons for common modules.
"""

from __future__ import annotations
from typing import Callable, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame, QGridLayout, QLabel, QPushButton, QVBoxLayout, QWidget,
)

import config


# Quick-access module list (display name → registry path)
_QUICK_ACCESS = [
    ("Simply Supported Beam",    "structural.beams.simply_supported_beam"),
    ("Cylindrical Shell",        "pressure.vessels.cylindrical_shell"),
    ("Padeye Full Calculation",  "lifting.padeyes.padeye_full_calc"),
    ("Bolt Tension",             "mechanical.bolts.bolt_tension"),
    ("Pipe Wall Thickness",      "pressure.piping.pipe_wall_thickness"),
    ("API 650 Tank",             "pressure.tanks.api650_tank"),
]


class WelcomeScreen(QWidget):
    """Welcome / home screen displayed when the workspace has no open tabs."""

    module_requested = Signal(str)   # emits registry path on quick-access click

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.setSpacing(24)
        root.setContentsMargins(60, 60, 60, 60)

        # App title
        title = QLabel(config.APP_NAME)
        title.setProperty("heading", True)
        title.setStyleSheet("font-size:32px; font-weight:700; color:#4f9ef8; letter-spacing:1px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(title)

        # Version + tagline
        sub = QLabel(f"v{config.APP_VERSION}  ·  {config.APP_DESCRIPTION}")
        sub.setProperty("subheading", True)
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(sub)

        # Divider
        div = QFrame()
        div.setFrameShape(QFrame.Shape.HLine)
        div.setStyleSheet("border:none; background:#2e2e4e; max-height:1px; margin:8px 80px;")
        root.addWidget(div)

        # Quick access label
        qa_label = QLabel("Quick Access")
        qa_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        qa_label.setStyleSheet("font-size:14px; font-weight:600; color:#8888aa; letter-spacing:1px; margin-top:8px;")
        root.addWidget(qa_label)

        # Quick access buttons grid
        grid_container = QWidget()
        grid = QGridLayout(grid_container)
        grid.setSpacing(10)
        for idx, (label, path) in enumerate(_QUICK_ACCESS):
            btn = QPushButton(label)
            btn.setFixedHeight(40)
            btn.setStyleSheet(
                "QPushButton { text-align:left; padding-left:14px; border-radius:6px; }"
            )
            btn.clicked.connect(lambda checked, p=path: self.module_requested.emit(p))
            grid.addWidget(btn, idx // 3, idx % 3)
        root.addWidget(grid_container)

        # Footer
        footer = QLabel(f"© {config.APP_AUTHOR}")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("color:#4e4e6e; font-size:11px; margin-top:24px;")
        root.addWidget(footer)

        root.addStretch()
