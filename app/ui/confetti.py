"""Confetti: two bursts from the bottom corners, pieces spin and settle slowly."""
import math
import random

import pygame

from app.ui import theme
from app.ui.draw import rounded

COUNT = 100
LIFE = 6.5          # seconds
FADE = 1.2          # how many of them a piece spends fading out
DRAG = 1.9          # air resistance


class Piece:
    def __init__(self, index, width, height, scale):
        side = 1 if index % 2 else -1               # 1 flies from left to right
        angle = math.radians(random.uniform(50, 82))
        speed = random.uniform(1310, 2340) * height / 900
        self.x = -10 if side == 1 else width + 10
        self.y = height * 0.98
        self.vx = side * math.cos(angle) * speed * min(1.3, width / height)
        self.vy = -math.sin(angle) * speed
        self.fall = random.uniform(110, 190) * scale
        self.sway, self.phase = 42 * scale, random.uniform(0, 6)
        self.angle, self.spin = random.uniform(0, 360), random.uniform(-290, 290)
        self.flip, self.flip_speed = random.uniform(0, 6), random.uniform(6, 13)
        self.round = index % 5 == 0
        self.width = random.randint(7, 12) * scale
        self.height = self.width if self.round else random.randint(9, 17) * scale
        self.color = theme.CONFETTI[index % len(theme.CONFETTI)]
        self.age = 0.0

    def update(self, dt):
        self.age += dt
        slow = math.exp(-DRAG * dt)
        self.vx *= slow
        self.vy = self.vy * slow + self.fall * DRAG * dt
        swing = math.sin(self.age * 2.6 + self.phase) * self.sway * min(1, self.age)
        self.x += (self.vx + swing) * dt
        self.y += self.vy * dt
        self.angle += self.spin * dt
        self.flip += self.flip_speed * dt


class Confetti:
    def __init__(self, painter):
        self.painter = painter
        self.pieces = []

    def launch(self, width, height):
        self.pieces = [Piece(i, width, height, self.painter.scale) for i in range(COUNT)]

    def clear(self):
        self.pieces = []

    def update(self, dt, height):
        for piece in self.pieces:
            piece.update(dt)
        self.pieces = [p for p in self.pieces if p.y < height + 40 and p.age < LIFE]

    def texture(self, color, is_round, back):
        """The back of a piece is darker. The transparent edge keeps a rotated piece smooth."""
        def make():
            size = 32
            paint = pygame.Color(color)
            if back:
                paint = paint.lerp("black", 0.25)
            surface = pygame.Surface((size, size), pygame.SRCALPHA)
            surface.fill((paint.r, paint.g, paint.b, 0))
            surface.blit(rounded((size - 4, size - 4), paint, size if is_round else 0), (2, 2))
            return surface

        return self.painter.cached(("confetti", color, is_round, back), make)

    def draw(self):
        for piece in self.pieces:
            turn = math.cos(piece.flip)
            texture = self.texture(piece.color, piece.round, turn < 0)
            texture.alpha = int(255 * min(1, (LIFE - piece.age) / FADE))
            width = max(2, round(piece.width * 32 / 28))
            height = max(2, round(piece.height * 32 / 28 * (0.08 + 0.92 * abs(turn))))
            area = pygame.Rect(0, 0, width, height)
            area.center = (round(piece.x), round(piece.y))
            texture.draw(dstrect=area, angle=piece.angle % 360)
