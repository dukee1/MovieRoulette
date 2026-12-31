"""How to get a TMDB key: a scrollable window with steps and screenshots."""
import webbrowser

import pygame
from pygame._sdl2.video import Texture

from app.paths import ASSETS
from app.ui import theme
from app.ui.dialogs.base import Dialog
from app.ui.draw import rounded

TMDB_URL = "https://www.themoviedb.org/settings/api"
SUMMARY = ("A personal, non-commercial desktop app that picks a random movie from the user's "
           "watchlist. It uses the TMDB API to show posters, descriptions, ratings, directors "
           "and trailers.")
INNER = 780 - 56
# for every step: the screenshot and the button under it
STEPS = [(None, "open"), (None, None), ("step1", None), ("step2", None), ("step3", "copy"),
         ("step4", None), (None, None)]


class Help(Dialog):
    WIDTH = 780

    def __init__(self, manager):
        super().__init__(manager)
        self.scroll = self.limit = 0
        self.copied = False
        self.key = self.page = None
        self.buttons = []

    def on_open(self):
        self.scroll = 0
        self.copied = False
        self.prepare()              # takes a while, so do it before the window starts moving

    def prepare(self):
        """Render the content again if something in it has changed."""
        key = (self.app.t.language, self.copied)
        if key != self.key:
            self.key = key
            self.render()

    def scroll_by(self, amount):
        self.scroll = max(0, min(self.limit, self.scroll - amount * 70))

    def copy(self):
        try:
            pygame.scrap.put_text(SUMMARY)
            self.copied = True
        except pygame.error:
            pass

    def render(self):
        """All of the content is drawn once, into one tall picture."""
        p, t = self.app.painter, self.app.t
        font, bold = p.font("mono", 13), p.font("bold", 14)
        number = p.font("bold", 14)
        items, buttons, y = [], [], 0
        for i, (shot, button) in enumerate(STEPS):
            circle = p.rect(0, y, 28, 28)
            items.append(("circle", circle, str(i + 1)))
            lines = p.wrap(t(f"help_{i + 1}"), "mono", 13, INNER - 42)
            for n, line in enumerate(lines):
                items.append(("text", (p.px(42), p.px(y + 5 + n * 20)), line))
            y += max(28, len(lines) * 20 + 8) + 10
            if shot:
                image = pygame.image.load(str(ASSETS / "help" / f"{shot}.png"))
                width = p.px(INNER - 42)
                height = round(image.get_height() * width / image.get_width())
                items.append(("image", (p.px(42), p.px(y)),
                              pygame.transform.smoothscale(image.convert_alpha()
                                                           if pygame.display.get_surface()
                                                           else image, (width, height))))
                y += height / p.scale + 14
            if button:
                label = t("help_open") if button == "open" else t("copied" if self.copied
                                                                   else "help_copy")
                width = bold.size(label)[0] / p.scale + 44
                area = p.rect(0, y, width, 40)
                color = theme.TEAL if button == "open" else theme.PURPLE
                items.append(("button", area, (label, color)))
                buttons.append((button, area))
                y += 56
            y += 6

        surface = pygame.Surface((p.px(INNER), p.px(y)))
        surface.fill(theme.PANEL)
        for kind, where, what in items:
            if kind == "circle":
                surface.blit(rounded(where.size, theme.YELLOW, where.width), where)
                text = number.render(what, True, theme.BACKGROUND)
                surface.blit(text, text.get_rect(center=where.center))
            elif kind == "text":
                if what:
                    surface.blit(font.render(what, True, theme.TEXT), where)
            elif kind == "image":
                surface.blit(what, where)
            else:
                label, color = what
                surface.blit(rounded(where.size, color, where.height), where)
                text = bold.render(label, True, theme.WHITE)
                surface.blit(text, text.get_rect(center=where.center))
        self.page = Texture.from_surface(p.renderer, surface)
        self.buttons = buttons

    def draw(self):
        app, p = self.app, self.app.painter
        w = self.WIDTH
        self.prepare()
        screen_w, screen_h = app.width / p.scale, app.height / p.scale
        content = self.page.height / p.scale
        h = min(screen_h - 40, content + 124)
        x, y = (screen_w - w) / 2, (screen_h - h) / 2
        p.box(p.rect(x, y, w, h), theme.PANEL, 24)
        p.text(app.t("help_title"), x + 28, y + 46, "bold", 23, anchor="midleft",
               max_width=w - 120)
        p.icon_button("x", x + w - 72, y + 24, self.manager.close)

        view = p.rect(x + 28, y + 90, INNER, h - 114)
        self.limit = max(0, content - (h - 114))
        self.scroll = min(self.scroll, self.limit)
        offset = p.px(self.scroll)
        height = min(view.height, self.page.height - offset)
        self.page.draw(srcrect=pygame.Rect(0, offset, self.page.width, height),
                       dstrect=pygame.Rect(view.x, view.y, self.page.width, height))
        for name, area in self.buttons:
            shown = area.move(view.x, view.y - offset).clip(view)
            if shown.height < area.height // 2:
                continue
            if p.hovered(shown) and shown.height == area.height:
                p.box(shown, (255, 255, 255, 30), 20)
            p.hit(shown, self.copy if name == "copy" else lambda: webbrowser.open(TMDB_URL))
        if self.limit:                       # scroll bar
            track = view.height / p.scale
            thumb = max(40, track * track / content)
            top = y + 90 + (track - thumb) * self.scroll / self.limit
            p.box(p.rect(x + w - 16, top, 5, thumb), theme.BORDER, 2)
