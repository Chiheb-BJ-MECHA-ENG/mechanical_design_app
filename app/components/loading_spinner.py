"""
app/components/loading_spinner.py — LoadingSpinner: animated overlay widget
shown during long-running calculations to block accidental interaction.
"""

from __future__ import annotations
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget
from PySide6.QtCore import Qt, QTimer, Signal


class LoadingSpinner(QWidget):
    """Semi-transparent overlay with rotating dots animation."""

    FRAMES = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._frame_idx = 0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._advance)
        self._build_ui()

    def _build_ui(self) -> None:
        self.setStyleSheet(
            "background: rgba(0,0,0,0.55); border-radius:8px;"
        )
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._icon = QLabel(self.FRAMES[0])
        self._icon.setStyleSheet("font-size:36px; color:#4f9ef8; background:transparent;")
        self._icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._icon)

        self._msg = QLabel("Calculating…")
        self._msg.setStyleSheet("font-size:14px; color:#e0e0f0; background:transparent;")
        self._msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._msg)

    def start(self, message: str = "Calculating…") -> None:
        self._msg.setText(message)
        self._timer.start(80)
        self.show()
        self.raise_()

    def stop(self) -> None:
        self._timer.stop()
        self.hide()

    def _advance(self) -> None:
        self._frame_idx = (self._frame_idx + 1) % len(self.FRAMES)
        self._icon.setText(self.FRAMES[self._frame_idx])
