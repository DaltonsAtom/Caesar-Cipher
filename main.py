#!/usr/bin/env python3
"""
main.py
-------
Application Entry Point.
Now includes Icon Loading logic for the packaged app.
"""

import sys
import os
import logging
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
from src.ui.main_window import MainWindow

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SYSTEM")


def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)


def main():
    logger.info("Initializing CAESAR PROTOCOL...")
    app = QApplication(sys.argv)
    app.setApplicationName("Caesar Cipher Protocol")

    # --- LOAD ICON ---
    # We look for 'logo.png' in the bundle
    icon_path = resource_path("logo.png")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))
    else:
        logger.warning(f"Icon not found at {icon_path}")
    # -----------------

    try:
        window = MainWindow()
        window.show()
        logger.info("UI Interface Active.")
        sys.exit(app.exec())
    except Exception as e:
        logger.critical(f"Fatal Error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()