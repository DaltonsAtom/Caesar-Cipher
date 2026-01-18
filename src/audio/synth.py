#!/usr/bin/env python3
"""
synth.py
--------
Generates synthetic audio samples using NumPy.
UPDATED: 'Soothing' sound profile. Soft tocks and smooth rolling bearings.
"""

import numpy as np


class SoundSynth:
    SAMPLE_RATE = 44100

    @staticmethod
    def _normalize(audio):
        if np.max(np.abs(audio)) == 0: return audio
        return (audio * 32767 / np.max(np.abs(audio))).astype(np.int16)

    @staticmethod
    def _stereo(audio):
        return np.column_stack((audio, audio))

    @staticmethod
    def generate_click(duration=0.04, freq=200):
        """
        A soothing 'tock' sound.
        Short decay, lower frequency, no harsh noise.
        """
        t = np.linspace(0, duration, int(SoundSynth.SAMPLE_RATE * duration), False)

        # Simple sine wave with very fast decay (wood-block style)
        wave = np.sin(2 * np.pi * freq * t) * np.exp(-t * 80)

        # Very subtle noise for texture
        noise = np.random.uniform(-0.5, 0.5, len(t)) * 0.2 * np.exp(-t * 100)

        audio = wave + noise
        return SoundSynth._stereo(SoundSynth._normalize(audio))

    @staticmethod
    def generate_lock_sound(duration=0.2):
        """Soft thud for stopping."""
        t = np.linspace(0, duration, int(SoundSynth.SAMPLE_RATE * duration), False)
        # Deep, soft impact
        impact = np.sin(2 * np.pi * 50 * t) * np.exp(-t * 15)
        return SoundSynth._stereo(SoundSynth._normalize(impact))

    @staticmethod
    def generate_grind_loop(duration=2.0):
        """
        Smooth bearing roll.
        Removed harsh white noise. Uses filtered brown noise style.
        """
        t = np.linspace(0, duration, int(SoundSynth.SAMPLE_RATE * duration), False)

        # "Brownish" noise (smoother than white)
        # We simulate this by summing sine waves at non-harmonic frequencies
        noise = np.zeros_like(t)
        frequencies = [50, 55, 100, 110, 200]
        for f in frequencies:
            noise += np.sin(2 * np.pi * f * t + np.random.rand()) * (1.0 / f)

        # Amplitude modulation (the "rolling" feeling)
        modulation = 0.8 + 0.2 * np.sin(2 * np.pi * 4 * t)

        audio = noise * modulation
        return SoundSynth._stereo(SoundSynth._normalize(audio))

    @staticmethod
    def generate_type_sound():
        """Subtle blip."""
        t = np.linspace(0, 0.02, int(SoundSynth.SAMPLE_RATE * 0.02), False)
        wave = np.sin(2 * np.pi * 600 * t) * np.exp(-t * 30)
        return SoundSynth._stereo(SoundSynth._normalize(wave))