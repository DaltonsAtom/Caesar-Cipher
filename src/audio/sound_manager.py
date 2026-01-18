#!/usr/bin/env python3
"""
sound_manager.py
----------------
Advanced Audio Management System.
Handles layering, loading from disk (with synth fallback),
and physics-based audio properties (pitch/volume by speed).
"""

import os
import pygame
import time
from src.audio.synth import SoundSynth
from src.utils.config import AUDIO


class SoundManager:
    """
    Central controller for all application audio.
    """
    # Channel IDs
    CH_LOOP = 0  # Continuous sounds (Grind)
    CH_FX_1 = 1  # One-shot sounds (Click)
    CH_FX_2 = 2  # Secondary FX (Lock)
    CH_UI = 3  # UI sounds (Typing)

    def __init__(self):
        self.enabled = True
        self.sounds = {}
        self.channels = {}

        try:
            # Initialize mixer with low latency buffer
            pygame.mixer.init(
                frequency=AUDIO.SAMPLE_RATE,
                size=-16,
                channels=AUDIO.CHANNELS,
                buffer=512
            )
            pygame.mixer.set_num_channels(8)

            # Reserve channels
            self.channels['loop'] = pygame.mixer.Channel(self.CH_LOOP)
            self.channels['fx_primary'] = pygame.mixer.Channel(self.CH_FX_1)
            self.channels['fx_secondary'] = pygame.mixer.Channel(self.CH_FX_2)
            self.channels['ui'] = pygame.mixer.Channel(self.CH_UI)

            self._load_resources()

        except Exception as e:
            print(f"[AUDIO SYSTEM] CRITICAL FAILURE: {e}")
            self.enabled = False

    def _load_resources(self):
        """
        Attempts to load .wav files.
        Falls back to Procedural Generation if files are missing.
        """
        sound_defs = {
            'click': ('click.wav', SoundSynth.generate_click),
            'lock': ('lock.wav', SoundSynth.generate_lock_sound),
            'grind': ('grind.wav', SoundSynth.generate_grind_loop),
            'type': ('type.wav', SoundSynth.generate_type_sound),
        }

        base_path = os.path.join("assets", "sounds")

        for name, (filename, generator) in sound_defs.items():
            full_path = os.path.join(base_path, filename)

            if os.path.exists(full_path):
                # Load from disk
                try:
                    self.sounds[name] = pygame.mixer.Sound(full_path)
                    print(f"[AUDIO] Loaded asset: {filename}")
                except:
                    print(f"[AUDIO] Corrupt asset {filename}, synthesizing...")
                    self.sounds[name] = pygame.mixer.Sound(array=generator())
            else:
                # Synthesize
                self.sounds[name] = pygame.mixer.Sound(array=generator())

        # Initial Volume Balances
        self.sounds['grind'].set_volume(0.3)
        self.sounds['click'].set_volume(0.6)
        self.sounds['lock'].set_volume(0.7)
        self.sounds['type'].set_volume(0.2)

    def play_click(self):
        """Triggers the sharp mechanical click."""
        if not self.enabled: return
        # Randomize pitch slightly for realism? (Pygame default doesn't support easy pitch shift)
        self.channels['fx_primary'].play(self.sounds['click'])

    def play_lock(self):
        """Triggers the heavy stop sound."""
        if not self.enabled: return
        self.channels['fx_secondary'].play(self.sounds['lock'])

    def play_type(self):
        """Triggers the digital blip."""
        if not self.enabled: return
        self.channels['ui'].play(self.sounds['type'])

    def start_rotation_loop(self):
        """Starts the continuous grinding sound if not already playing."""
        if not self.enabled: return

        if not self.channels['loop'].get_busy():
            # Play in infinite loop (-1), fade in over 200ms
            self.channels['loop'].play(self.sounds['grind'], loops=-1, fade_ms=200)

    def stop_rotation_loop(self):
        """Stops the grinding sound with a fade out."""
        if not self.enabled: return

        if self.channels['loop'].get_busy():
            self.channels['loop'].fadeout(300)
            # Trigger lock sound immediately
            self.play_lock()

    def update_rotation_speed(self, speed: float):
        """
        Updates the volume/pitch of the grind loop based on speed (0.0 to 1.0).
        """
        if not self.enabled: return
        # Clamp speed
        speed = max(0.0, min(1.0, speed))

        # Map speed to volume (0.2 to 1.0)
        vol = 0.2 + (speed * 0.8)
        self.channels['loop'].set_volume(vol)

    def shutdown(self):
        if self.enabled:
            pygame.mixer.fadeout(500)
            time.sleep(0.5)
            pygame.mixer.quit()