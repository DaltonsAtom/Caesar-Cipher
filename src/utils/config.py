#!/usr/bin/env python3
"""
config.py
---------
Configuration constants for the application.
Includes window settings, 'Industrial Metal' color palette,
audio parameters, and animation physics.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class WindowConfig:
    """Main application window settings."""
    WIDTH: int = 1200
    HEIGHT: int = 800
    TITLE: str = "CAESAR :: CIPHER PROTOCOL"
    FPS: int = 60


@dataclass(frozen=True)
class Colors:
    """
    Industrial Metal Color Palette.
    Theme: Gunmetal, Brass, Oxidized Copper, and Terminal Green.
    """
    # Backgrounds
    DARK_MATTE: str = "#1A1A1A"  # Deep charcoal background
    GUNMETAL: str = "#2C3539"  # Main UI panels
    BRUSHED_STEEL: str = "#4A4A4A"  # Secondary panels

    # Accents & Highlights
    BRASS_GOLD: str = "#B5A642"  # Primary interactive elements
    OXIDIZED_COPPER: str = "#4B6E6A"  # Secondary accents
    RUST_ORANGE: str = "#C04000"  # Warnings / Errors

    # Text & Terminal
    TERMINAL_GREEN: str = "#33FF33"  # Digital readouts
    TERMINAL_AMBER: str = "#FFB000"  # Alternative readout
    OFF_WHITE: str = "#E0E0E0"  # Standard text

    # Overlay
    VIGNETTE_ALPHA: int = 100  # Alpha value for shadow edges


@dataclass(frozen=True)
class AudioConfig:
    """Audio engine settings."""
    SAMPLE_RATE: int = 44100
    CHANNELS: int = 2
    BUFFER_SIZE: int = 1024

    # Volume Levels (0.0 to 1.0)
    MASTER_VOLUME: float = 0.8
    SFX_VOLUME: float = 1.0
    AMBIENCE_VOLUME: float = 0.5

    # Specific Sound triggers
    CLICK_PITCH_VARIANCE: float = 0.1  # Slight random pitch for realism


@dataclass(frozen=True)
class AnimationConfig:
    """Physics and Animation timing."""
    # Wheel Physics
    WHEEL_FRICTION: float = 0.95  # Deceleration factor
    WHEEL_MASS: float = 1.5
    MIN_VELOCITY: float = 0.01  # Cutoff to stop animation

    # Durations (in milliseconds)
    TRANSITION_DURATION: int = 300
    ERROR_SHAKE_DURATION: int = 400

    # Layout dimensions
    OUTER_WHEEL_RATIO: float = 0.8  # % of available screen height
    INNER_WHEEL_RATIO: float = 0.6


# Global instances for easy import
WINDOW = WindowConfig()
COLORS = Colors()
AUDIO = AudioConfig()
ANIMATION = AnimationConfig()