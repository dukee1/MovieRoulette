"""Small window that asks before something is erased."""
from app.ui import theme
from app.ui.dialogs.base import Dialog


class Confirm(Dialog):
    WIDTH = 420
    DIM = 165
    SLIDE = 16

    def __init__(self, manager, title, text, label, action):
        super().__init__(manager)
        self.heading, self.text, self.label, self.action = title, text, label, action

    def draw(self):
        app, p, t, w = self.app, self.painter, self.app.t, self.WIDTH
        h = 150 + len(p.wrap(self.text, "mono", 13, w - 48)) * 21
        x, y = (app.width / p.scale - w) / 2, (app.height / p.scale - h) / 2
        p.box(p.rect(x, y, w, h), "#242424", 20, border="#3a3a3a", width=1)
        p.text(self.heading, x + 24, y + 24, "bold", 19, max_width=w - 48)
        p.paragraph(self.text, x + 24, y + 64, w - 48, "mono", 13, "#bbbbbb")
        # both buttons on the right: the red one, then Cancel
        font = p.font("bold", 13)
        cancel = max(110, font.size(t("cancel"))[0] / p.scale + 44)
        yes = max(110, font.size(self.label)[0] / p.scale + 44)
        row = y + h - 64
        p.button(t("cancel"), x + w - 24 - cancel, row, cancel, 40, "#3a3a3a",
                 lambda: self.manager.answer(False))
        p.button(self.label, x + w - 34 - cancel - yes, row, yes, 40, theme.RED,
                 lambda: self.manager.answer(True))
