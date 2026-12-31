"""Smooth appearance and disappearance of windows.

While a window is moving it is drawn into an off-screen texture, so all of its parts fade as one
picture. A closing window leaves its last frame behind, and only that frame fades out.
"""
import pygame
from pygame._sdl2.video import Texture

DURATION = 0.2      # seconds


def ease(value):
    """Fast start, soft finish."""
    return 1 - (1 - value) ** 3


class Transition:
    def __init__(self, painter, size):
        self.painter, self.size = painter, size
        self.appear = 1.0           # 0 just opened, 1 fully visible
        self.leaving = 0.0          # 1 just closed, 0 gone
        self.skip = False           # ignore the time of one slow frame
        self.last = (0, 0)          # dim and slide of the closing window
        self.canvas = {}

    def enter(self):
        self.appear, self.skip = 0.0, True

    def leave(self, draw, dim, slide):
        """Remember how the window looks now and let that picture fade out."""
        hits = list(self.painter.hits)
        shown = self.capture("leaving", draw)
        self.painter.hits[:] = hits
        self.leaving = 1.0 if shown else 0.0
        self.last = (dim, slide)
        self.skip = True            # closing may redraw the wheel, which takes long too

    def update(self, dt):
        if self.skip:
            self.skip = False
            return
        self.appear = min(1.0, self.appear + dt / DURATION)
        self.leaving = max(0.0, self.leaving - dt / DURATION)

    def capture(self, name, draw):
        """Draw into a texture. Returns None if the graphics driver cannot do that."""
        renderer = self.painter.renderer
        try:
            if name not in self.canvas:
                self.canvas[name] = Texture(renderer, self.size, target=True)
                self.canvas[name].blend_mode = pygame.BLENDMODE_BLEND
            renderer.target = self.canvas[name]
        except pygame.error as error:
            print("transition:", error)
            return None
        try:
            renderer.draw_color = pygame.Color(0, 0, 0, 0)
            renderer.clear()
            draw()
        finally:
            renderer.target = None
        return self.canvas[name]

    def show(self, texture, level, slide):
        texture.alpha = round(255 * level)
        shift = self.painter.px(slide * (1 - level))
        texture.draw(dstrect=pygame.Rect((0, shift), self.size))

    def draw(self, draw=None, dim=0, slide=0):
        """draw paints the open window, None if there is only a closing one."""
        inside, outside = ease(self.appear), self.leaving ** 2
        if draw and self.leaving:           # one window replaces another: the background stays dark
            shade = max(dim, self.last[0])
        else:
            shade = dim * inside if draw else self.last[0] * outside
        if shade:
            self.painter.fill(pygame.Rect((0, 0), self.size), "#000000", round(shade))
        if self.leaving:
            self.show(self.canvas["leaving"], outside, self.last[1])
        if not draw:
            return
        texture = self.capture("entering", draw) if self.appear < 1 else None
        if texture:
            self.show(texture, inside, slide)
        else:
            draw()
