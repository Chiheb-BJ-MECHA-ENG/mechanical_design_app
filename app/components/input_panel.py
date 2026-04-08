"""
app/components/input_panel.py — InputPanel: dynamic form widget that renders
input fields from a module's Pydantic input schema. Auto-generates labels,
line edits, spin boxes, and combo boxes based on field type and metadata.
"""

from __future__ import annotations
from typing import Any, Dict, Optional

from PySide6.QtWidgets import (
    QComboBox, QDoubleSpinBox, QFormLayout, QGroupBox,
    QLabel, QLineEdit, QPushButton, QScrollArea, QVBoxLayout, QWidget,
)
from PySide6.QtCore import Signal


class InputPanel(QWidget):
    """
    Dynamic input form for calculation modules.
    Populated by calling set_schema(fields_dict) or set_module(module_path).
    Emits calculate_requested(dict) when the user clicks Calculate.
    """

    calculate_requested = Signal(dict)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._fields: Dict[str, QWidget] = {}
        self._build_ui()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Scroll area for the form
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(scroll.Shape.NoFrame)

        container = QWidget()
        self._form_layout = QFormLayout(container)
        self._form_layout.setContentsMargins(12, 12, 12, 12)
        self._form_layout.setSpacing(8)
        self._form_layout.setLabelAlignment(
            self._form_layout.labelAlignment()
        )
        scroll.setWidget(container)
        root.addWidget(scroll, stretch=1)

        # Calculate button
        self._calc_btn = QPushButton("▶  Calculate")
        self._calc_btn.setProperty("accent", True)
        self._calc_btn.setFixedHeight(38)
        self._calc_btn.clicked.connect(self._on_calculate)
        root.addWidget(self._calc_btn)

    def add_field(self, name: str, label: str, field_type: str = "float",
                  default: Any = 0.0, unit: str = "",
                  choices: Optional[list] = None) -> None:
        """
        Add a single input field.
        field_type: "float" | "int" | "str" | "choice"
        """
        lbl_text = f"{label}  [{unit}]" if unit else label
        lbl = QLabel(lbl_text)

        if field_type == "choice" and choices:
            widget = QComboBox()
            widget.addItems([str(c) for c in choices])
        elif field_type == "int":
            widget = QDoubleSpinBox()
            widget.setDecimals(0)
            widget.setRange(-1e9, 1e9)
            widget.setValue(float(default or 0))
        elif field_type == "float":
            widget = QDoubleSpinBox()
            widget.setDecimals(4)
            widget.setRange(-1e9, 1e9)
            widget.setSingleStep(1.0)
            widget.setValue(float(default or 0.0))
        else:
            widget = QLineEdit(str(default or ""))

        self._fields[name] = widget
        self._form_layout.addRow(lbl, widget)

    def get_values(self) -> Dict[str, Any]:
        """Return current field values as a dict."""
        values: Dict[str, Any] = {}
        for name, widget in self._fields.items():
            if isinstance(widget, QDoubleSpinBox):
                values[name] = widget.value()
            elif isinstance(widget, QComboBox):
                values[name] = widget.currentText()
            elif isinstance(widget, QLineEdit):
                values[name] = widget.text()
        return values

    def clear(self) -> None:
        """Remove all fields."""
        while self._form_layout.rowCount():
            self._form_layout.removeRow(0)
        self._fields.clear()

    def _on_calculate(self) -> None:
        self.calculate_requested.emit(self.get_values())
