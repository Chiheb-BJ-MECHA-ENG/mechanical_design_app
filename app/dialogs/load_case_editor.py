"""
app/dialogs/load_case_editor.py — LoadCaseEditorDialog: modal to define
and edit load cases (forces, moments, pressure, temperature).
"""

from __future__ import annotations
from PySide6.QtWidgets import (
    QDialog, QDoubleSpinBox, QFormLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QVBoxLayout, QWidget,
)
from engine.loads.load_case import LoadCase


class LoadCaseEditorDialog(QDialog):
    """Dialog to create or edit a single LoadCase."""

    def __init__(self, load_case: LoadCase | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Load Case Editor")
        self.setMinimumWidth(380)
        self.setModal(True)
        self._lc = load_case or LoadCase()
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(8)

        self._label = QLineEdit(self._lc.label)
        form.addRow("Label:", self._label)

        def spin(val):
            s = QDoubleSpinBox()
            s.setRange(-1e9, 1e9)
            s.setDecimals(4)
            s.setValue(val)
            return s

        self._Fx = spin(self._lc.Fx);  form.addRow("Fx (N):",   self._Fx)
        self._Fy = spin(self._lc.Fy);  form.addRow("Fy (N):",   self._Fy)
        self._Fz = spin(self._lc.Fz);  form.addRow("Fz (N):",   self._Fz)
        self._Mx = spin(self._lc.Mx);  form.addRow("Mx (N·mm):",self._Mx)
        self._My = spin(self._lc.My);  form.addRow("My (N·mm):",self._My)
        self._Mz = spin(self._lc.Mz);  form.addRow("Mz (N·mm):",self._Mz)
        self._P  = spin(self._lc.P);   form.addRow("P (MPa):",  self._P)
        self._T  = spin(self._lc.T);   form.addRow("T (°C):",   self._T)

        layout.addLayout(form)

        btns = QHBoxLayout()
        ok = QPushButton("OK")
        ok.setProperty("accent", True)
        ok.clicked.connect(self._accept)
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        btns.addStretch()
        btns.addWidget(ok)
        btns.addWidget(cancel)
        layout.addLayout(btns)

    def _accept(self) -> None:
        self._lc.label = self._label.text()
        self._lc.Fx = self._Fx.value()
        self._lc.Fy = self._Fy.value()
        self._lc.Fz = self._Fz.value()
        self._lc.Mx = self._Mx.value()
        self._lc.My = self._My.value()
        self._lc.Mz = self._Mz.value()
        self._lc.P  = self._P.value()
        self._lc.T  = self._T.value()
        self.accept()

    def get_load_case(self) -> LoadCase:
        return self._lc
