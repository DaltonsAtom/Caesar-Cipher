#!/usr/bin/env python3
"""
test_audio.py
-------------
Stand-alone script to verify the audio system without the GUI.
"""

import sys
import os
import time

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.audio.sound_manager import SoundManager


def test_system():
    print("Initializing Audio System...")
    audio = SoundManager()

    if not audio.enabled:
        print("Audio init failed.")
        return

    print("1. Testing Click...")
    audio.play_click()
    time.sleep(1)

    print("2. Testing Lock...")
    audio.play_lock()
    time.sleep(1)

    print("3. Testing Typing...")
    audio.play_type()
    time.sleep(1)

    print("4. Testing Grind Loop (Fade In 2s -> Fade Out)...")
    audio.start_rotation_loop()

    # Simulate velocity changes
    for i in range(10):
        speed = i / 10.0
        print(f"   Speed: {speed * 100}%")
        audio.update_rotation_speed(speed)
        time.sleep(0.2)

    audio.stop_rotation_loop()
    print("Loop stopped.")
    time.sleep(1)

    audio.shutdown()
    print("Test Complete.")


if __name__ == "__main__":
    test_system()