"""The wheel is drawn into an image once, then the graphics card only rotates it."""
import math

import pygame
from PIL import Image, ImageDraw, ImageFont
from pygame._sdl2.video import Texture

from app.paths import ASSETS
from app.ui import theme

BLOCKS = 12


def block_color(block, blocks):
    """The last sector touches the first one, so it must not have the same color."""
    if block and block == blocks - 1 and block % len(theme.WHEEL) == 0:
        return theme.WHEEL[2]
    return theme.WHEEL[block % len(theme.WHEEL)]


def render(titles, radius):
    scale = 2
    r = radius * scale
    n = len(titles)
    image = Image.new("RGB", (2 * r, 2 * r), theme.CONTROL)
    draw = ImageDraw.Draw(image)
    blocks = min(BLOCKS, n) if n else BLOCKS
    for block in range(blocks):
        start, end = block * 360 / blocks, (block + 1) * 360 / blocks
        if n:
            start = -(-block * n // blocks) * 360 / n
            end = -(-(block + 1) * n // blocks) * 360 / n
        # a polygon, because pieslice sometimes draws stray lines
        arc = [start + (end - start) * i / 90 for i in range(91)]
        points = [(r, r)] + [(r + r * math.cos(math.radians(a)), r - r * math.sin(math.radians(a)))
                             for a in arc]
        draw.polygon(points, fill=block_color(block, blocks))
    if n:
        step = 360 / n
        size = int(max(4 * scale, min(16 * scale, r * math.radians(step))))
        font = ImageFont.truetype(str(ASSETS / "fonts" / theme.FONTS["text"]), size)
        longest = r - 50 * scale
        for i, title in enumerate(titles):
            while len(title) > 4 and font.getlength(title) > longest:
                title = title[:-2] + "…"
            angle = (i + 0.5) * step
            width = math.ceil(font.getlength(title)) + 2
            label = Image.new("L", (width, size + size // 2))
            ImageDraw.Draw(label).text((1, 0), title, font=font, fill=255)
            label = label.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
            distance = r - 6 * scale - width / 2
            x = r + distance * math.cos(math.radians(angle))
            y = r - distance * math.sin(math.radians(angle))
            image.paste("white", (round(x - label.width / 2), round(y - label.height / 2)), label)
    mask = Image.new("L", image.size)
    ImageDraw.Draw(mask).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
    image = image.convert("RGBA")
    image.putalpha(mask)
    return image.resize((2 * radius, 2 * radius), Image.Resampling.LANCZOS)


class Wheel:
    def __init__(self, painter, radius):
        self.painter, self.radius = painter, radius
        self.rotation = 0.0
        self.count = 0
        self.texture = None
        self.overlay = self.make_overlay()

    def build(self, titles):
        image = render(titles, self.radius)
        surface = pygame.image.frombytes(image.tobytes(), image.size, "RGBA")
        self.texture = Texture.from_surface(self.painter.renderer, surface)
        self.count = len(titles)

    def make_overlay(self):
        """The center and the pointer on the right."""
        p, r = self.painter, self.radius
        k = 3                       # drawn larger and scaled down for smooth edges
        size = (2 * r + p.px(80), p.px(70))
        surface = pygame.Surface((size[0] * k, size[1] * k), pygame.SRCALPHA)
        mid = (surface.get_width() // 2, surface.get_height() // 2)
        pygame.draw.circle(surface, theme.WHITE, mid, p.px(32) * k)
        pygame.draw.circle(surface, theme.BACKGROUND, mid, p.px(29) * k)
        tip = mid[0] + (r - p.px(14)) * k
        back, half = tip + p.px(46) * k, p.px(16) * k
        arrow = [(back, mid[1] - half), (back, mid[1] + half), (tip, mid[1])]
        pygame.draw.polygon(surface, theme.YELLOW, arrow)
        pygame.draw.polygon(surface, "black", arrow, max(1, p.px(2)) * k)
        return Texture.from_surface(p.renderer, pygame.transform.smoothscale(surface, size))

    def under_pointer(self):
        return int((-self.rotation) % 360 // (360 / self.count)) % self.count

    def target_for(self, index, place):
        """Rotation that puts movie number index under the pointer."""
        return -(index + place) * (360 / self.count)

    def draw(self, cx, cy):
        area = pygame.Rect(0, 0, 2 * self.radius, 2 * self.radius)
        area.center = (cx, cy)
        # SDL rotates clockwise, hence the minus
        self.texture.draw(dstrect=area, angle=-(self.rotation % 360))
        self.overlay.draw(dstrect=self.overlay.get_rect(center=(cx, cy)))
