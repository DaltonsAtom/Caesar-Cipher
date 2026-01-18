#!/usr/bin/env python3
"""
styles.py
---------
Centralized QSS (Qt Style Sheets) for the Caesar Cipher Application.
Defines the Industrial/Steampunk aesthetic.
"""

from src.utils.config import COLORS


def get_stylesheet():
    return f"""
    /* GLOBAL RESET */
    QWidget {{
        font-family: 'Segoe UI', 'Arial';
        outline: none;
    }}

    /* MAIN CONTAINER */
    QWidget#CentralWidget {{
        background-color: {COLORS.DARK_MATTE};
    }}

    /* PANELS (Top, Center, Bottom) */
    QFrame#PanelTop, QFrame#PanelCenter, QFrame#PanelBottom {{
        background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                                          stop:0 {COLORS.GUNMETAL}, 
                                          stop:1 #1f262a);
        border: 2px solid {COLORS.BRUSHED_STEEL};
        border-radius: 8px;
    }}

    /* HEADERS */
    QLabel#HeaderLabel {{
        color: {COLORS.BRASS_GOLD};
        font-family: 'Segoe UI Black', 'Arial Black';
        font-weight: bold;
        font-size: 13px;
        letter-spacing: 1px;
        text-transform: uppercase;
    }}

    /* STATS & INFO */
    QLabel#StatsLabel {{
        color: {COLORS.OFF_WHITE};
        font-family: 'Courier New';
        font-size: 12px;
    }}
    QLabel#InstructionLabel {{
        font-family: 'Segoe UI';
        font-size: 14px;
        font-weight: bold;
        margin-top: 5px;
    }}

    /* INPUT/OUTPUT EDITORS */
    QTextEdit {{
        background-color: #0F0F0F;
        color: {COLORS.OFF_WHITE};
        border: 1px solid #444;
        border-radius: 4px;
        font-family: 'Courier New';
        font-size: 15px;
        padding: 8px;
        selection-background-color: {COLORS.BRASS_GOLD};
        selection-color: #000;
    }}
    QTextEdit:focus {{
        border: 1px solid {COLORS.BRASS_GOLD};
    }}

    /* ENCRYPTED/DECRYPTED SPECIFIC STYLES */
    QTextEdit#OutputEditor[mode="encrypt"] {{
        color: {COLORS.TERMINAL_GREEN};
        border: 1px solid {COLORS.OXIDIZED_COPPER};
        background-color: #050E05;
    }}
    QTextEdit#OutputEditor[mode="decrypt"] {{
        color: {COLORS.OFF_WHITE};
        border: 1px solid {COLORS.BRUSHED_STEEL};
        background-color: #0F0F0F;
    }}

    /* MANUAL SHIFT INPUT (The Counter) */
    QSpinBox#ShiftInput {{
        background-color: #000;
        color: {COLORS.TERMINAL_GREEN};
        font-family: 'Courier New';
        font-size: 24px;
        font-weight: bold;
        border: 2px solid {COLORS.BRUSHED_STEEL};
        border-radius: 4px;
        padding: 5px;
    }}
    QSpinBox#ShiftInput::up-button, QSpinBox#ShiftInput::down-button {{
        background-color: {COLORS.GUNMETAL};
        width: 20px;
    }}
    QSpinBox#ShiftInput:disabled {{
        color: #555;
        border-color: #333;
    }}

    /* STANDARD BUTTONS */
    QPushButton {{
        background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #444, stop:1 #333);
        color: {COLORS.OFF_WHITE};
        border: 1px solid #555;
        border-radius: 4px;
        padding: 6px 15px;
        font-weight: bold;
        font-family: 'Segoe UI';
    }}
    QPushButton:hover {{
        background-color: #555;
        border-color: {COLORS.BRASS_GOLD};
    }}
    QPushButton:pressed {{
        background-color: {COLORS.BRASS_GOLD};
        color: #000;
    }}

    /* MODE BUTTONS */
    QPushButton#ModeButton {{
        border-radius: 15px; /* Pill shape */
        font-size: 12px;
        padding: 8px 20px;
    }}
    QPushButton#ModeButton[active="true"][mode="encrypt"] {{
        background-color: {COLORS.OXIDIZED_COPPER};
        border: 2px solid {COLORS.TERMINAL_GREEN};
        color: #FFF;
    }}
    QPushButton#ModeButton[active="true"][mode="decrypt"] {{
        background-color: {COLORS.RUST_ORANGE};
        border: 2px solid #FF8800;
        color: #FFF;
    }}
    QPushButton#ModeButton[active="false"] {{
        background-color: #222;
        color: #666;
        border: 1px solid #333;
    }}

    /* EXECUTE BUTTON (Orange) */
    QPushButton#ExecuteButton {{
        background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {COLORS.RUST_ORANGE}, stop:1 #A03000);
        color: white;
        border: 1px solid #FF8800;
        font-size: 13px;
        font-weight: 900;
        letter-spacing: 1px;
    }}
    QPushButton#ExecuteButton:hover {{
        background-color: #FF5500;
        border: 1px solid #FFF;
    }}

    /* CHECKBOX */
    QCheckBox {{
        color: {COLORS.OFF_WHITE};
        spacing: 8px;
    }}
    QCheckBox::indicator {{
        width: 18px;
        height: 18px;
        background: #222;
        border: 1px solid #555;
        border-radius: 3px;
    }}
    QCheckBox::indicator:checked {{
        background: {COLORS.BRASS_GOLD};
        border-color: {COLORS.BRASS_GOLD};
        image: url(none); /* In a real app, you'd use a check icon, we'll rely on color */
    }}
    """