"""Drawing of text, buttons and boxes. Sizes are given for a 1440x900 screen."""
import io
from collections import OrderedDict

import pygame
from pygame._sdl2.video import Texture

from app.paths import ASSETS
from app.ui import theme


def lighten(color):
    c = pygame.Color(color)
    return pygame.Color(*(min(255, v + 26) for v in (c.r, c.g, c.b)))


def rounded(size, color, radius, border=None, width=0):
    """Rectangle with smooth corners: they are drawn four times larger and scaled down."""
    surface = pygame.Surface(size, pygame.SRCALPHA)
    area = surface.get_rect()
    radius = min(radius, area.width // 2, area.height // 2)

    def paint(target, k):
        whole = target.get_rect()
        pygame.draw.rect(target, border or color, whole, border_radius=radius * k)
        if border:
            inner = whole.inflate(-2 * width * k, -2 * width * k)
            pygame.draw.rect(target, color, inner, border_radius=max(0, radius - width) * k)

    color = pygame.Color(color)
    border = pygame.Color(border) if border else None
    paint(surface, 1)
    if radius <= 0:
        return surface
    k, edge = 4, border or color
    big = pygame.Surface((2 * radius * k, 2 * radius * k), pygame.SRCALPHA)
    big.fill((edge.r, edge.g, edge.b, 0))
    paint(big, k)
    corners = pygame.transform.smoothscale(big, (2 * radius, 2 * radius))
    for right in (0, 1):
        for low in (0, 1):
            place = pygame.Rect(right * (area.width - radius), low * (area.height - radius),
                                radius, radius)
            surface.fill((0, 0, 0, 0), place)
            surface.blit(corners, place, (right * radius, low * radius, radius, radius))
    return surface


class Painter:
    def __init__(self, renderer, scale):
        self.renderer, self.scale = renderer, scale
        self.language = "en"
        self.fonts = {}
        self.cache = OrderedDict()
        self.hits = []          # (area, action) pairs, filled in while drawing

    def px(self, value):
        return int(round(value * self.scale))

    def rect(self, x, y, w, h):
        return pygame.Rect(self.px(x), self.px(y), self.px(w), self.px(h))

    def font(self, style, size):
        name = theme.FONTS[style]
        if style.startswith("mono"):
            name = theme.MONO_FALLBACK.get(self.language, name)
        key = (name, size)
        if key not in self.fonts:
            self.fonts[key] = pygame.font.Font(str(ASSETS / "fonts" / name), max(8, self.px(size)))
        return self.fonts[key]

    def cached(self, key, make):
        texture = self.cache.get(key)
        if texture is None:
            texture = self.cache[key] = Texture.from_surface(self.renderer, make())
            if len(self.cache) > 600:
                self.cache.popitem(last=False)
        else:
            self.cache.move_to_end(key)
        return texture

    # --- simple shapes ---
    def fill(self, area, color, alpha=255):
        self.renderer.draw_blend_mode = 1          # alpha blending
        c = pygame.Color(color)
        self.renderer.draw_color = pygame.Color(c.r, c.g, c.b, alpha)
        self.renderer.fill_rect(area)

    def box(self, area, color, radius=0, border=None, width=2):
        """area is already in pixels."""
        if area.width <= 0 or area.height <= 0:
            return
        radius = self.px(radius)
        key = ("box", area.size, str(color), radius, border, width)

        self.cached(key, lambda: rounded(area.size, color, radius, border,
                                         max(1, self.px(width)))).draw(dstrect=area)

    # --- icons from assets/icons ---
    def icon(self, name, color, size):
        """Icon in the given color; size is the width in pixels."""
        def make():
            source = (ASSETS / "icons" / f"{name}.svg").read_text(encoding="utf-8")
            source = source.replace("currentColor", color)
            head, rest = source.split(">", 1)
            box = [float(v) for v in head.split('viewBox="')[1].split('"')[0].split()]
            height = max(1, round(size * box[3] / box[2]))
            head = head.replace(' width="24"', "").replace(' height="24"', "")
            source = f'{head} width="{size}" height="{height}">{rest}'
            return pygame.image.load(io.BytesIO(source.encode()), "icon.svg")

        return self.cached(("icon", name, color, size), make)

    def draw_icon(self, name, center, size=22, color=theme.WHITE):
        texture = self.icon(name, color, max(1, self.px(size)))
        texture.draw(dstrect=texture.get_rect(center=center))

    # --- text ---
    def wrap(self, text, style, size, max_width):
        font, limit = self.font(style, size), self.px(max_width)
        lines = []
        for paragraph in str(text).split("\n"):
            line = ""
            for word in paragraph.split(" "):
                candidate = f"{line} {word}" if line else word
                if font.size(candidate)[0] <= limit:
                    line = candidate
                    continue
                if line:
                    lines.append(line)
                line = word
                while len(line) > 1 and font.size(line)[0] > limit:      # a very long word
                    cut = len(line)
                    while cut > 1 and font.size(line[:cut])[0] > limit:
                        cut -= 1
                    lines.append(line[:cut])
                    line = line[cut:]
            lines.append(line)
        return lines

    def text(self, text, x, y, style="text", size=16, color=theme.WHITE, anchor="topleft",
             max_width=None):
        """One line. Text wider than max_width is cut and ends with an ellipsis."""
        font = self.font(style, size)
        text = str(text)
        if max_width and font.size(text)[0] > self.px(max_width):
            while text and font.size(text + "…")[0] > self.px(max_width):
                text = text[:-1]
            text += "…"
        if not text:
            return 0
        texture = self.cached(("text", text, style, size, color, self.language),
                              lambda: font.render(text, True, pygame.Color(color)))
        area = texture.get_rect()
        setattr(area, anchor, (self.px(x), self.px(y)))
        texture.draw(dstrect=area)
        return area.width / self.scale

    def paragraph(self, text, x, y, width, style="text", size=14, color=theme.TEXT,
                  max_lines=20, leading=1.55, centered=False):
        """Text on several lines. Returns the height it took."""
        lines = self.wrap(text, style, size, width)
        if len(lines) > max_lines:
            lines = lines[:max_lines]
            lines[-1] = lines[-1].rstrip(" .,") + "…"
        for i, line in enumerate(lines):
            self.text(line, x + width / 2 if centered else x, y + i * size * leading, style, size,
                      color, "midtop" if centered else "topleft")
        return len(lines) * size * leading

    # --- buttons ---
    def hovered(self, area):
        return area.collidepoint(pygame.mouse.get_pos())

    def hit(self, area, action):
        self.hits.append((area, action))

    def button(self, label, x, y, w, h, color, action=None, size=13, text_color=theme.WHITE,
               radius=None, style="bold", icon=None):
        area = self.rect(x, y, w, h)
        fill = color
        if action is None:
            fill = theme.BORDER
        elif self.hovered(area):
            fill = lighten(color)
        self.box(area, tuple(fill) if not isinstance(fill, str) else fill,
                 h / 2 if radius is None else radius)
        font_size = size
        extra = 26 if icon else 0          # room for the icon to the left of the label
        while font_size > 9 and self.font(style, font_size).size(label)[0] > self.px(w - 16 - extra):
            font_size -= 1
        width = self.text(label, x + w / 2 + extra / 2, y + h / 2, style, font_size, text_color,
                          "center", max_width=w - 8 - extra)
        if icon:
            self.draw_icon(icon, (self.px(x + w / 2 - width / 2 - 2), area.centery), 17, text_color)
        if action:
            self.hit(area, action)

    def icon_button(self, icon, x, y, action, size=44, color="#2a2a2a", glyph=22):
        """Round button with an icon."""
        area = self.rect(x, y, size, size)
        self.box(area, "#444444" if self.hovered(area) else color, size / 2)
        self.draw_icon(icon, area.center, glyph)
        self.hit(area, action)

    def click(self, position):
        for area, action in reversed(self.hits):     # the topmost element wins
            if area.collidepoint(position):
                action()
                return True
        return False
