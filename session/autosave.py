"""
session/autosave.py — Autosave timer: periodically serialises the active project.
Uses a QTimer when the Qt event loop is running; otherwise a threading.Timer.
"""

from __future__ import annotations
from typing import Callable, Optional
import config


class AutoSave:
    """
    Triggers a save callback every AUTOSAVE_INTERVAL_SECONDS seconds.
    Call start() after the project is loaded; stop() on project close.
    """

    def __init__(self, save_callback: Callable[[], None]) -> None:
        self._callback = save_callback
        self._timer: Optional[object] = None

    def start(self) -> None:
        """Start the autosave timer using QTimer if Qt is available."""
        try:
            from PySide6.QtCore import QTimer
            self._timer = QTimer()
            self._timer.setInterval(config.AUTOSAVE_INTERVAL_SECONDS * 1000)
            self._timer.timeout.connect(self._callback)
            self._timer.start()
        except ImportError:
            import threading
            self._start_threading_timer()

    def _start_threading_timer(self) -> None:
        import threading
        def _repeat():
            self._callback()
            self._start_threading_timer()
        self._timer = threading.Timer(config.AUTOSAVE_INTERVAL_SECONDS, _repeat)
        self._timer.daemon = True
        self._timer.start()

    def stop(self) -> None:
        """Stop the autosave timer."""
        if self._timer is None:
            return
        try:
            self._timer.stop()         # QTimer
        except AttributeError:
            try:
                self._timer.cancel()   # threading.Timer
            except AttributeError:
                pass
        self._timer = None
