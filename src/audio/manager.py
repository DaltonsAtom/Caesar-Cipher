#!/usr/bin/env python3
"""
manager.py
----------
High-level audio manager.
Initializes the mixer and provides simple methods to trigger specific SFX.
"""

import pygame
import numpy as np
from src.audio.synth import SoundSynth


class AudioManager:
    """
    Controls application audio.
    """

    def __init__(self):
        self.enabled = True
        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self._load_sounds()
        except Exception as e:
            print(f"[AUDIO ERROR] Could not initialize: {e}")
            self.enabled = False

    def _load_sounds(self):
        """Generates and caches Sound objects."""
        if not self.enabled: return

        # Generate raw arrays
        click_data = SoundSynth.generate_click()
        type_data = SoundSynth.generate_type_sound()

        # Convert to Pygame Sound objects
        self.sfx_rotate = pygame.sfx = pygame.mixer.Sound(array=click_data)
        self.sfx_type = pygame.mixer.Sound(array=type_data)

        # Set Volumes
        self.sfx_rotate.set_volume(0.4)
        self.sfx_type.set_volume(0.2)

    def play_rotate(self):
        """Play mechanical rotation sound."""
        if self.enabled:
            self.sfx_rotate.play()

    def play_type(self):
        """Play digital typing blip."""
        if self.enabled:
            self.sfx_type.play()

    def shutdown(self):
        pygame.mixer.quit()