"""List of languages under the button in the top right corner."""
import pygame

from app.core.i18n import ORDER
from app.ui import theme
from app.ui.dialogs.base import Dialog


class Language(Dialog):
    DIM = 0
    SLIDE = -12         # drops down from the button

    def choose(self, code):
        self.manager.close()
        self.app.set_language(code)

    def draw(self):
        app, p = self.app, self.painter
        p.hit(pygame.Rect(0, 0, app.width, app.height), self.manager.close)
        codes = [c for c in ORDER if c in app.t.languages]
        x, y = app.width / p.scale - 344, 70
        p.box(p.rect(x, y, 240, len(codes) * 58 + 16), theme.PANEL, 18, border="#3a3a3a")
        for i, code in enumerate(codes):
            names = app.t.languages[code]
            area = p.rect(x + 8, y + 8 + i * 58, 224, 56)
            active = code == app.t.language
            if active or p.hovered(area):
                p.box(area, "#333333", 12)
            p.text(names["name"], x + 24, y + 14 + i * 58, "bold", 16)
            p.text(names["english"], x + 24, y + 39 + i * 58, "text", 11, "#bbbbbb")
            if active:
                p.box(p.rect(x + 208, y + 31 + i * 58, 10, 10), theme.YELLOW, 5)
            p.hit(area, lambda c=code: self.choose(c))
