"""On/off switch with a knob that slides smoothly."""
import pygame

from app.ui import theme

DURATION = 0.2      # seconds
STEPS = 24          # colors in between; a fixed set keeps the texture cache small


class Switch:
    def __init__(self, painter):
        self.painter = painter
        self.position = 0.0         # 0 off, 1 on

    def jump(self, active):
        """Show the state at once, without movement."""
        self.position = float(active)

    def update(self, active, dt):
        step = dt / DURATION
        self.position += max(-step, min(step, active - self.position))

    def draw(self, x, y, action):
        p = self.painter
        part = self.position ** 2 * (3 - 2 * self.position)         # soft start and finish
        mix = round(part * STEPS) / STEPS
        area = p.rect(x, y, 52, 30)
        p.box(area, pygame.Color(theme.BORDER).lerp(theme.YELLOW, mix), 15)
        p.box(p.rect(x + 4 + 22 * part, y + 4, 22, 22),
              pygame.Color(theme.WHITE).lerp(theme.BACKGROUND, mix), 11)
        p.hit(area, action)
