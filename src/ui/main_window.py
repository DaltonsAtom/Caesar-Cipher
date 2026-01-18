#!/usr/bin/env python3
"""
main_window.py
--------------
Main Application Window.
FINAL VERSION 2.1:
- Added "RANDOMIZE KEY" button.
- Enabled Manual Shift for BOTH Encrypt and Decrypt.
- Enabled Live Update for BOTH modes.
- Fixed "Backspace Jerk" by breaking signal feedback loop.
"""

import sys
import random
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTextEdit, QFrame, QApplication,
    QGridLayout, QSpinBox, QCheckBox, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QAction, QIcon

from src.utils.config import WINDOW, COLORS
from src.cipher.caesar import CaesarCipher
from src.ui.wheel_widget import CipherWheel
from src.audio.sound_manager import SoundManager
from src.ui.styles import get_stylesheet


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.shift_val = 0
        self.is_encrypt_mode = True
        self.audio = SoundManager()

        # Window Setup
        self.setWindowTitle(WINDOW.TITLE)
        self.resize(1200, 900)
        self.setMinimumSize(950, 750)

        # Center Window
        screen_geometry = QApplication.primaryScreen().geometry()
        x = (screen_geometry.width() - self.width()) // 2
        y = (screen_geometry.height() - self.height()) // 2
        self.move(x, y)

        self.central_widget = QWidget()
        self.central_widget.setObjectName("CentralWidget")
        self.setCentralWidget(self.central_widget)

        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setSpacing(15)
        self.main_layout.setContentsMargins(25, 25, 25, 25)

        self._setup_menu_bar()
        self._setup_top_section()
        self._setup_center_section()
        self._setup_bottom_section()
        self._setup_status_bar()

        # Apply QSS
        self.setStyleSheet(get_stylesheet())

        self._connect_signals()
        self.input_text.setFocus()

        # Init State
        self._update_instruction_label(True)
        self.update_ui_state()

    def _setup_menu_bar(self):
        menu = self.menuBar()
        menu.setStyleSheet(f"background: {COLORS.GUNMETAL}; color: #FFF;")

        file_menu = menu.addMenu("File")
        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        help_menu = menu.addMenu("Help")
        about_action = QAction("About Protocol", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _setup_top_section(self):
        container = QFrame()
        container.setObjectName("PanelTop")
        layout = QVBoxLayout(container)

        header = QHBoxLayout()
        self.lbl_input_header = QLabel("PLAINTEXT DATA STREAM")
        self.lbl_input_header.setObjectName("HeaderLabel")

        header.addWidget(self.lbl_input_header)
        header.addStretch()

        self.char_counter = QLabel("LEN: 0", objectName="StatsLabel")
        header.addWidget(self.char_counter)

        btn_clear = QPushButton("PURGE INPUT")
        btn_clear.setObjectName("ActionButton")
        btn_clear.setToolTip("Clear all input text (Ctrl+L)")
        btn_clear.setShortcut("Ctrl+L")
        btn_clear.clicked.connect(self._clear_input)
        header.addWidget(btn_clear)

        self.input_text = QTextEdit()
        self.input_text.setPlaceholderText("ENTER TEXT SEQUENCE...")
        self.input_text.setObjectName("InputEditor")
        self.input_text.setFixedHeight(130)
        self.input_text.setTabChangesFocus(True)

        layout.addLayout(header)
        layout.addWidget(self.input_text)
        self.main_layout.addWidget(container)

    def _setup_center_section(self):
        container = QFrame()
        container.setObjectName("PanelCenter")
        layout = QHBoxLayout(container)

        # --- LEFT PANEL: Settings ---
        left_panel = QVBoxLayout()

        lbl_shift_title = QLabel("SHIFT KEY:")
        lbl_shift_title.setObjectName("StatsLabel")
        left_panel.addWidget(lbl_shift_title)

        # Manual Shift Input
        self.spin_shift = QSpinBox()
        self.spin_shift.setObjectName("ShiftInput")
        self.spin_shift.setRange(0, 25)
        self.spin_shift.setWrapping(True)
        self.spin_shift.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.spin_shift.setToolTip("Manually set the shift key (0-25)")
        self.spin_shift.valueChanged.connect(self._on_manual_shift_change)
        left_panel.addWidget(self.spin_shift)

        # NEW: Randomize Button
        self.btn_random = QPushButton("RANDOMIZE")
        self.btn_random.setObjectName("ActionButton")
        self.btn_random.setToolTip("Generate a random key (1-25)")
        self.btn_random.clicked.connect(self._randomize_key)
        left_panel.addWidget(self.btn_random)

        left_panel.addSpacing(10)

        # Auto-Encrypt Checkbox
        self.chk_auto = QCheckBox("LIVE UPDATE")
        self.chk_auto.setChecked(True)
        self.chk_auto.setToolTip("Automatically process text while typing or spinning")
        self.chk_auto.stateChanged.connect(self._on_auto_toggle)
        left_panel.addWidget(self.chk_auto)

        left_panel.addSpacing(20)

        # Matrix Table
        self.matrix_frame = QFrame()
        self.matrix_layout = QGridLayout(self.matrix_frame)
        self.matrix_layout.setSpacing(2)
        self.ct_labels = []

        for i in range(26):
            pt_char = CaesarCipher.ALPHABET[i]
            col = i % 13
            row_offset = 0 if i < 13 else 2

            lbl_pt = QLabel(pt_char)
            lbl_pt.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_pt.setStyleSheet(f"color: {COLORS.OFF_WHITE}; font-weight: bold;")
            self.matrix_layout.addWidget(lbl_pt, row_offset, col)

            lbl_ct = QLabel("-")
            lbl_ct.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_ct.setStyleSheet(
                f"color: {COLORS.TERMINAL_GREEN}; font-weight: bold; background: #111; border: 1px solid #333;")
            self.matrix_layout.addWidget(lbl_ct, row_offset + 1, col)
            self.ct_labels.append(lbl_ct)

        left_panel.addWidget(self.matrix_frame)
        left_panel.addStretch()

        # --- CENTER: Wheel ---
        wheel_layout = QVBoxLayout()
        self.wheel = CipherWheel()
        wheel_layout.addWidget(self.wheel)

        self.lbl_instruction = QLabel("READING: INNER (PLAIN) → OUTER (CIPHER)")
        self.lbl_instruction.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_instruction.setObjectName("InstructionLabel")
        wheel_layout.addWidget(self.lbl_instruction)

        # --- RIGHT: Controls ---
        right_panel = QVBoxLayout()
        right_panel.setSpacing(15)

        self.btn_encrypt = QPushButton("ENCRYPT")
        self.btn_encrypt.setObjectName("ModeButton")
        self.btn_encrypt.setProperty("mode", "encrypt")
        self.btn_encrypt.setProperty("active", True)
        self.btn_encrypt.clicked.connect(lambda: self._set_mode(True))

        self.btn_decrypt = QPushButton("DECRYPT")
        self.btn_decrypt.setObjectName("ModeButton")
        self.btn_decrypt.setProperty("mode", "decrypt")
        self.btn_decrypt.setProperty("active", False)
        self.btn_decrypt.clicked.connect(lambda: self._set_mode(False))

        right_panel.addStretch()
        right_panel.addWidget(self.btn_encrypt)
        right_panel.addWidget(self.btn_decrypt)

        self.btn_execute = QPushButton("EXECUTE")
        self.btn_execute.setObjectName("ExecuteButton")
        self.btn_execute.setFixedSize(140, 40)
        self.btn_execute.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_execute.clicked.connect(self._manual_run)
        self.btn_execute.hide()
        right_panel.addWidget(self.btn_execute)

        right_panel.addStretch()

        btn_l = QPushButton("ROTATE LEFT")
        btn_l.pressed.connect(lambda: self.start_manual_rotation(-1))
        btn_l.released.connect(self.stop_manual_rotation)

        btn_r = QPushButton("ROTATE RIGHT")
        btn_r.pressed.connect(lambda: self.start_manual_rotation(1))
        btn_r.released.connect(self.stop_manual_rotation)

        right_panel.addWidget(btn_l)
        right_panel.addWidget(btn_r)
        right_panel.addStretch()

        layout.addLayout(left_panel, 3)
        layout.addLayout(wheel_layout, 4)
        layout.addLayout(right_panel, 1)
        self.main_layout.addWidget(container, 1)

        self.rotation_timer = QTimer()
        self.rotation_timer.setInterval(150)
        self.rotation_timer.timeout.connect(lambda: self.wheel.rotate_by_steps(self.current_direction))
        self.current_direction = 0

    def _setup_bottom_section(self):
        container = QFrame()
        container.setObjectName("PanelBottom")
        layout = QVBoxLayout(container)

        header = QHBoxLayout()
        self.lbl_output_header = QLabel("ENCRYPTED OUTPUT", objectName="HeaderLabel")

        header.addWidget(self.lbl_output_header)
        header.addStretch()

        btn_copy = QPushButton("COPY OUTPUT")
        btn_copy.setToolTip("Copy result to clipboard (Ctrl+C)")
        btn_copy.setShortcut("Ctrl+C")
        btn_copy.clicked.connect(self._copy_to_clipboard)
        header.addWidget(btn_copy)

        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        self.output_text.setPlaceholderText("WAITING FOR DATA...")
        self.output_text.setObjectName("OutputEditor")
        self.output_text.setProperty("mode", "encrypt")
        self.output_text.setFixedHeight(130)

        layout.addLayout(header)
        layout.addWidget(self.output_text)
        self.main_layout.addWidget(container)

    def _setup_status_bar(self):
        self.status_bar = self.statusBar()
        self.status_bar.showMessage("SYSTEM READY.")
        self.status_bar.setStyleSheet(
            f"color: {COLORS.OFF_WHITE}; background: {COLORS.DARK_MATTE}; border-top: 1px solid #444;")

    def _connect_signals(self):
        self.input_text.textChanged.connect(self._handle_input_change)
        self.wheel.rotation_started.connect(self.audio.start_rotation_loop)
        self.wheel.rotation_stopped.connect(self._on_wheel_stop)
        self.wheel.tick_triggered.connect(self.audio.play_click)
        self.wheel.angle_changed.connect(self.audio.update_rotation_speed)
        self.wheel.shift_changed.connect(self._on_shift_changed)

    # --- Logic ---

    def start_manual_rotation(self, d):
        self.current_direction = d;
        self.rotation_timer.start();
        self.wheel.rotate_by_steps(d)

    def stop_manual_rotation(self):
        self.rotation_timer.stop()

    def _on_manual_shift_change(self, val):
        """Called when user types/spins the Shift SpinBox."""
        self.wheel.set_shift_target(val)

    def _randomize_key(self):
        """NEW: Generates a random shift key (1-25) and applies it."""
        new_key = random.randint(1, 25)

        # Audio feedback
        self.audio.play_type()

        # Update UI (This triggers the cascade: SpinBox -> Wheel -> Signal -> Processing)
        self.spin_shift.setValue(new_key)

        # Explicit status update to "Remember" the key
        self.status_bar.showMessage(f"KEY RANDOMIZED TO: {new_key} (REMEMBER THIS!)")

    def _on_auto_toggle(self, state):
        if self.chk_auto.isChecked():
            self.btn_execute.hide()
            self.run_processing()
        else:
            self.btn_execute.show()

    def _handle_input_change(self):
        text = self.input_text.toPlainText()
        self.char_counter.setText(f"LEN: {len(text)}")

        if any(c.islower() for c in text):
            tc = self.input_text.textCursor();
            p = tc.position()
            self.input_text.blockSignals(True)
            self.input_text.setPlainText(text.upper())
            self.input_text.blockSignals(False)
            tc.setPosition(p);
            self.input_text.setTextCursor(tc)

        if self.chk_auto.isChecked():
            self.run_processing()

    def _manual_run(self):
        self.audio.play_lock()
        self.run_processing(force=True)

    def _on_shift_changed(self, shift):
        self.shift_val = shift

        if not self.spin_shift.hasFocus():
            self.spin_shift.blockSignals(True)
            self.spin_shift.setValue(shift)
            self.spin_shift.blockSignals(False)

        self.update_ui_state()

        if self.chk_auto.isChecked():
            self.run_processing()

    def _on_wheel_stop(self):
        self.audio.stop_rotation_loop();
        self.audio.play_lock()

    def _set_mode(self, is_encrypt):
        self.is_encrypt_mode = is_encrypt

        # Update Button Styles
        self.btn_encrypt.setProperty("active", is_encrypt)
        self.btn_decrypt.setProperty("active", not is_encrypt)
        self.btn_encrypt.style().unpolish(self.btn_encrypt);
        self.btn_encrypt.style().polish(self.btn_encrypt)
        self.btn_decrypt.style().unpolish(self.btn_decrypt);
        self.btn_decrypt.style().polish(self.btn_decrypt)

        # Clean Slate
        self._clear_input()
        self.shift_val = 0
        self.wheel.set_shift_target(0)
        self.spin_shift.setValue(0)

        self._update_instruction_label(is_encrypt)

        # Configure UI Text/Colors
        if is_encrypt:
            self.lbl_input_header.setText("PLAINTEXT DATA STREAM")
            self.lbl_output_header.setText("ENCRYPTED OUTPUT")
            self.input_text.setPlaceholderText("ENTER TEXT SEQUENCE...")
            self.lbl_output_header.setStyleSheet(f"color: {COLORS.TERMINAL_GREEN};")

            self.output_text.setProperty("mode", "encrypt")
            self.output_text.style().unpolish(self.output_text);
            self.output_text.style().polish(self.output_text)

        else:
            self.lbl_input_header.setText("CIPHERTEXT DATA STREAM")
            self.lbl_output_header.setText("DECRYPTED OUTPUT")
            self.input_text.setPlaceholderText("PASTE ENCRYPTED CODE...")
            self.lbl_output_header.setStyleSheet(f"color: {COLORS.OFF_WHITE};")

            self.output_text.setProperty("mode", "decrypt")
            self.output_text.style().unpolish(self.output_text);
            self.output_text.style().polish(self.output_text)

        if self.chk_auto.isChecked():
            self.btn_execute.hide()
        else:
            self.btn_execute.show()

        self.update_ui_state()

    def _update_instruction_label(self, is_encrypt):
        if is_encrypt:
            self.lbl_instruction.setText("READING: INNER (PLAIN) → OUTER (CIPHER)")
            self.lbl_instruction.setStyleSheet(
                f"color: {COLORS.TERMINAL_GREEN}; font-weight: bold; letter-spacing: 1px;")
        else:
            self.lbl_instruction.setText("READING: OUTER (CIPHER) → INNER (PLAIN)")
            self.lbl_instruction.setStyleSheet(f"color: {COLORS.RUST_ORANGE}; font-weight: bold; letter-spacing: 1px;")

    def update_ui_state(self):
        norm_shift = CaesarCipher.validate_shift(self.shift_val)
        eff_shift = norm_shift if self.is_encrypt_mode else -norm_shift

        for i, lbl in enumerate(self.ct_labels):
            pt_char = CaesarCipher.ALPHABET[i]
            mapped_char = CaesarCipher.encrypt(pt_char, eff_shift)
            lbl.setText(mapped_char)

    def run_processing(self, force=False):
        text = self.input_text.toPlainText()
        if not text: self.output_text.clear(); return

        eff_shift = self.shift_val if self.is_encrypt_mode else -self.shift_val
        self.output_text.setPlainText(CaesarCipher.encrypt(text, eff_shift))

    def _clear_input(self):
        self.input_text.clear()
        self.output_text.clear()
        self.audio.play_type()

    def _copy_to_clipboard(self):
        QApplication.clipboard().setText(self.output_text.toPlainText())
        self.status_bar.showMessage("COPIED TO CLIPBOARD.")
        self.audio.play_click()

    def _show_about(self):
        QMessageBox.information(self, "About Caesar Protocol",
                                "CIPHER MACHINE v2.1\n\n"
                                "A physics-based cryptographic simulator.\n"
                                "Built with Python & PyQt6.")

    def closeEvent(self, e):
        self.audio.shutdown(); e.accept()