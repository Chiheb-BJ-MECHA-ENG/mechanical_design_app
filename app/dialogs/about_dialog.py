"""
app/dialogs/about_dialog.py — About dialog showing app identity and version info.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QLabel, QPushButton, QVBoxLayout, QWidget

import config


class AboutDialog(QDialog):
    """Simple modal about dialog."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"About {config.APP_NAME}")
        self.setFixedSize(400, 260)
        self.setModal(True)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(10)
        layout.setContentsMargins(32, 28, 32, 24)

        title = QLabel(config.APP_NAME)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size:20px; font-weight:700; color:#4f9ef8;")
        layout.addWidget(title)

        version = QLabel(f"Version {config.APP_VERSION}")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version.setStyleSheet("color:#8888aa;")
        layout.addWidget(version)

        desc = QLabel(config.APP_DESCRIPTION)
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setWordWrap(True)
        desc.setStyleSheet("font-size:13px; color:#c0c0d8;")
        layout.addWidget(desc)

        author = QLabel(f"Author: {config.APP_AUTHOR}")
        author.setAlignment(Qt.AlignmentFlag.AlignCenter)
        author.setStyleSheet("color:#8888aa; font-size:12px; margin-top:8px;")
        layout.addWidget(author)

        close_btn = QPushButton("Close")
        close_btn.setFixedWidth(100)
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignCenter)
