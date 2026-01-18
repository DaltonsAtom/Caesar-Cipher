#!/usr/bin/env python3
"""
wheel_widget.py
---------------
Interactive Cipher Wheel Component.
UPDATED: Fixed NameError by importing QRectF.
"""

import math
from PyQt6.QtWidgets import QWidget, QSizePolicy
# FIXED: Added QRectF to imports below
from PyQt6.QtCore import Qt, QPointF, QRectF, QTimer, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QPen, QFont, QRadialGradient

from src.utils.config import COLORS
from src.cipher.caesar import CaesarCipher


class CipherWheel(QWidget):
    shift_changed = pyqtSignal(int)
    angle_changed = pyqtSignal(float)
    rotation_started = pyqtSignal()
    rotation_stopped = pyqtSignal()
    tick_triggered = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(300, 300)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMouseTracking(True)

        # State
        self.angle = 0.0
        self.velocity = 0.0
        self.is_dragging = False
        self.last_mouse_angle = 0.0
        self.mode = 'FREE'
        self.target_angle = 0.0

        # Physics
        self.FRICTION = 0.95
        self.TARGET_SPEED_FACTOR = 0.20
        self.MAX_TARGET_SPEED = 12.0

        # Wobble State
        self.is_wobbling = False
        self.wobble_time = 0.0

        # Audio State
        self.is_spinning_sound_playing = False

        # Timer
        self.anim_timer = QTimer()
        self.anim_timer.setInterval(16)
        self.anim_timer.timeout.connect(self._physics_loop)
        self.anim_timer.start()

        self.step_angle = 360.0 / 26.0
        self.previous_grid_index = 0

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_dragging = True;
            self.mode = 'FREE';
            self.velocity = 0;
            self.is_wobbling = False
            self.last_mouse_angle = self._get_mouse_angle(event.position())

    def mouseMoveEvent(self, event):
        if self.is_dragging:
            curr = self._get_mouse_angle(event.position())
            delta = curr - self.last_mouse_angle
            if delta > 180: delta -= 360
            if delta < -180: delta += 360
            self.angle += delta;
            self.last_mouse_angle = curr;
            self.velocity = delta
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton: self.is_dragging = False

    def _get_mouse_angle(self, pos: QPointF) -> float:
        center = QPointF(self.width() / 2, self.height() / 2)
        return math.degrees(math.atan2(pos.y() - center.y(), pos.x() - center.x()))

    def _physics_loop(self):
        if self.is_dragging: self._check_tick(); return

        if self.is_wobbling:
            self._handle_wobble()
            return

        if self.mode == 'FREE':
            self._handle_free_physics()
        elif self.mode == 'TARGET':
            self._handle_target_physics()

        speed = abs(self.velocity)
        if speed > 0.1 and not self.is_spinning_sound_playing:
            self.rotation_started.emit();
            self.is_spinning_sound_playing = True
        elif speed < 0.05 and self.is_spinning_sound_playing and not self.is_wobbling:
            stopped = False
            if self.mode == 'FREE' and abs(self.velocity) < 0.01:
                stopped = True
            elif self.mode == 'TARGET' and abs(self.target_angle - self.angle) < 0.1:
                stopped = True

            if stopped:
                self.rotation_stopped.emit()
                self.is_spinning_sound_playing = False
                self.is_wobbling = True
                self.wobble_time = 0
                self.target_angle = round(self.angle / self.step_angle) * self.step_angle

        if self.is_spinning_sound_playing: self.angle_changed.emit(speed)

    def _handle_free_physics(self):
        if abs(self.velocity) > 0.001:
            self.angle += self.velocity;
            self.velocity *= self.FRICTION
            self._check_tick();
            self.update()
        else:
            self._snap_to_grid()

    def _handle_target_physics(self):
        diff = self.target_angle - self.angle
        if abs(diff) < 0.05 and abs(self.velocity) < 0.1:
            self.angle = self.target_angle;
            self.velocity = 0;
            self.mode = 'FREE'
            self._update_shift_value();
            self.update();
            return

        ideal = diff * self.TARGET_SPEED_FACTOR
        ideal = max(-self.MAX_TARGET_SPEED, min(self.MAX_TARGET_SPEED, ideal))
        self.velocity = (self.velocity * 0.80) + (ideal * 0.20)
        self.angle += self.velocity;
        self._check_tick();
        self.update()

    def _handle_wobble(self):
        self.wobble_time += 0.5
        offset = 0.8 * math.exp(-self.wobble_time * 0.2) * math.sin(self.wobble_time * 1.5)
        base = round(self.angle / self.step_angle) * self.step_angle
        self.angle = base + offset
        self.update()
        if self.wobble_time > 15:
            self.is_wobbling = False;
            self.angle = base;
            self.velocity = 0;
            self._update_shift_value()

    def _snap_to_grid(self):
        idx = round(self.angle / self.step_angle)
        tgt = idx * self.step_angle
        diff = tgt - self.angle
        if abs(diff) > 0.01:
            self.angle += diff * 0.2; self.update()
        else:
            self.angle = tgt; self.velocity = 0; self._update_shift_value()

    def _check_tick(self):
        norm = self.angle % 360
        if norm < 0: norm += 360
        idx = int((norm + (self.step_angle / 2)) / self.step_angle) % 26
        if idx != self.previous_grid_index:
            self.tick_triggered.emit();
            self.previous_grid_index = idx;
            self._update_shift_value()

    def _update_shift_value(self):
        idx = round(self.angle / self.step_angle)
        self.shift_changed.emit((-idx) % 26)

    def set_shift_target(self, shift: int):
        if self.is_dragging: return
        self.target_angle = -shift * self.step_angle
        self.mode = 'TARGET';
        self.is_wobbling = False
        if abs(self.target_angle - self.angle) > 0.5 and not self.is_spinning_sound_playing:
            self.rotation_started.emit();
            self.is_spinning_sound_playing = True

    def rotate_by_steps(self, steps: int):
        if self.is_dragging: return
        base = self.target_angle if self.mode == 'TARGET' else round(self.angle / self.step_angle) * self.step_angle
        self.target_angle = base - (steps * self.step_angle)
        self.mode = 'TARGET';
        self.is_wobbling = False
        if not self.is_spinning_sound_playing:
            self.rotation_started.emit();
            self.is_spinning_sound_playing = True

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()
        center = QPointF(w / 2, h / 2)
        min_dim = min(w, h)

        outer_r = (min_dim / 2) * 0.90
        gap = 25
        inner_r = outer_r - 50
        fixed_r = inner_r - gap

        painter.translate(center)

        # OUTER RING
        painter.save()
        painter.rotate(self.angle)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(0, 0, 0, 50))
        painter.drawEllipse(QPointF(5, 5), outer_r, outer_r)

        grad = QRadialGradient(0, 0, outer_r)
        grad.setColorAt(0.7, QColor(COLORS.GUNMETAL))
        grad.setColorAt(1.0, QColor(COLORS.BRUSHED_STEEL))
        painter.setBrush(grad)
        pen = QPen(QColor(COLORS.BRUSHED_STEEL))
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawEllipse(QPointF(0, 0), outer_r, outer_r)

        painter.setBrush(QColor(COLORS.DARK_MATTE))
        painter.drawEllipse(QPointF(0, 0), inner_r, inner_r)
        self._draw_rivets(painter, outer_r - 10)
        self._draw_letters(painter, (outer_r + inner_r) / 2, CaesarCipher.ALPHABET, COLORS.BRASS_GOLD, is_outer=True)
        painter.restore()

        # INNER DISC
        painter.setBrush(QColor("#151515"))
        painter.setPen(QPen(QColor(COLORS.OXIDIZED_COPPER), 2))
        painter.drawEllipse(QPointF(0, 0), fixed_r, fixed_r)
        self._draw_letters(painter, fixed_r - 20, CaesarCipher.ALPHABET, COLORS.OFF_WHITE, is_outer=False)
        self._draw_indicator(painter, outer_r)

    def _draw_rivets(self, painter, radius):
        for i in range(0, 360, 45):
            rad = math.radians(i)
            x = radius * math.cos(rad)
            y = radius * math.sin(rad)
            painter.setBrush(QColor("#444"))
            painter.setPen(QPen(QColor("#222"), 1))
            painter.drawEllipse(QPointF(x - 4, y - 4), 8, 8)
            painter.setPen(QPen(QColor("#111"), 2))
            painter.save();
            painter.translate(x, y);
            painter.rotate(i);
            painter.drawLine(0, -3, 0, 3);
            painter.restore()

    def _draw_letters(self, painter, radius, chars, color, is_outer):
        font_size = max(10, int(radius / 10))
        font = QFont("Courier New", font_size, QFont.Weight.Bold)
        painter.setFont(font)
        step = 360 / 26
        for i, char in enumerate(chars):
            theta = i * step - 90
            rad = math.radians(theta)
            x = radius * math.cos(rad);
            y = radius * math.sin(rad)

            if is_outer:
                screen_angle = (theta + self.angle) % 360
            else:
                screen_angle = theta % 360
            dist = abs(screen_angle - 270)
            if dist > 180: dist = 360 - dist

            painter.setPen(QColor(COLORS.TERMINAL_GREEN) if dist < (step / 2) else QColor(color))
            painter.save();
            painter.translate(x, y);
            painter.rotate(90 + theta)
            # FIXED: QRectF is now imported and valid
            painter.drawText(QRectF(-20, -20, 40, 40), Qt.AlignmentFlag.AlignCenter, char)
            painter.restore()

    def _draw_indicator(self, painter, radius):
        painter.setBrush(QColor(COLORS.RUST_ORANGE));
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPolygon([QPointF(0, -radius + 5), QPointF(-10, -radius - 15), QPointF(10, -radius - 15)])