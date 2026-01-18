#!/usr/bin/env python3
"""
control_panel.py
----------------
The input/output interface for the Cipher App.
Contains:
1. Input Text Area (Plaintext)
2. Output Text Area (Ciphertext - Read Only)
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit
from PyQt6.QtCore import pyqtSignal, Qt
from src.utils.config import COLORS


class ControlPanel(QWidget):
    """
    A widget containing the text input and output fields.
    """
    # Signal to notify Main Window when user types
    text_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QHBoxLayout(self)
        layout.setSpacing(20)

        # --- Left Side: INPUT ---
        input_container = self._create_text_section("PLAINTEXT INPUT", is_read_only=False)
        self.input_field = input_container.findChild(QTextEdit)
        self.input_field.textChanged.connect(self._on_text_changed)
        layout.addWidget(input_container)

        # --- Right Side: OUTPUT ---
        output_container = self._create_text_section("ENCRYPTED DATA", is_read_only=True)
        self.output_field = output_container.findChild(QTextEdit)
        layout.addWidget(output_container)

    def _create_text_section(self, title: str, is_read_only: bool) -> QWidget:
        """Helper to build a styled text box with a label."""
        container = QWidget()
        v_layout = QVBoxLayout(container)
        v_layout.setContentsMargins(0, 0, 0, 0)

        # Label
        label = QLabel(title)
        label.setStyleSheet(f"""
            color: {COLORS.BRASS_GOLD};
            font-weight: bold;
            font-family: 'Arial';
            font-size: 12px;
            letter-spacing: 2px;
        """)
        v_layout.addWidget(label)

        # Text Area
        text_edit = QTextEdit()
        text_edit.setReadOnly(is_read_only)
        text_edit.setPlaceholderText("AWAITING INPUT..." if not is_read_only else "LOCKED")

        # Determine colors based on ReadOnly state
        bg_color = "#000000" if is_read_only else "#111111"
        text_color = COLORS.TERMINAL_GREEN if is_read_only else COLORS.OFF_WHITE
        border_color = COLORS.OXIDIZED_COPPER if is_read_only else COLORS.BRUSHED_STEEL

        # Industrial Stylesheet for the text box
        text_edit.setStyleSheet(f"""
            QTextEdit {{
                background-color: {bg_color};
                color: {text_color};
                border: 2px solid {border_color};
                border-radius: 5px;
                font-family: 'Courier New', monospace;
                font-size: 14px;
                padding: 10px;
            }}
            QTextEdit:focus {{
                border: 2px solid {COLORS.BRASS_GOLD};
            }}
        """)

        v_layout.addWidget(text_edit)
        return container

    def _on_text_changed(self):
        """Emit signal with new text whenever user types."""
        text = self.input_field.toPlainText()
        self.text_changed.emit(text)

    def update_output(self, text: str):
        """Updates the result field."""
        self.output_field.setPlainText(text)

    def get_input_text(self) -> str:
        return self.input_field.toPlainText()