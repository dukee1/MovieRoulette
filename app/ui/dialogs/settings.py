"""Settings: confetti and the TMDB key."""
from app.ui import theme
from app.ui.dialogs.base import Dialog
from app.ui.switch import Switch
from app.ui.textbox import TextBox

# required by the TMDB API terms, must stay in English
NOTICE = "This product uses the TMDB API but is not endorsed or certified by TMDB."


class SettingsDialog(Dialog):
    HEIGHT = 450
    TYPING = True

    def __init__(self, manager):
        super().__init__(manager)
        self.key_box = TextBox(limit=600)
        self.boxes = [self.key_box]
        self.show_key = False
        self.confetti = Switch(self.painter)

    def title(self):
        return self.app.t("settings")

    def on_open(self):
        self.key_box.set(self.app.settings["tmdb_key"])
        self.show_key = False
        self.confetti.jump(self.app.settings["confetti"])

    def handle(self, event):
        self.key_box.handle(event)

    def update(self, dt):
        self.confetti.update(self.app.settings["confetti"], dt)

    def toggle_key(self):
        self.show_key = not self.show_key

    def save(self):
        self.manager.close()
        self.app.set_key(self.key_box.text.strip())

    def draw_body(self, x, y, w):
        p, t = self.painter, self.app.t
        p.text(t("confetti"), x, y + 15, "bold", 15, anchor="midleft", max_width=w - 70)
        self.confetti.draw(x + w - 52, y, self.app.toggle_confetti)
        p.fill(p.rect(x, y + 46, w, 1), theme.BORDER)
        y += 62
        p.text(t("tmdb_key"), x, y, "bold", 15)
        self.key_box.masked = not self.show_key
        self.key_box.draw(p, x, y + 30, w - 56, 52, t("key_placeholder"))
        p.icon_button("eye-off" if self.show_key else "eye", x + w - 46, y + 34, self.toggle_key,
                      44, theme.BACKGROUND, 22)
        link = t("key_link")
        area = p.rect(x, y + 96, min(w, p.font("mono", 13).size(link)[0] / p.scale), 24)
        color = theme.YELLOW if p.hovered(area) else "#bbbbbb"
        width = p.text(link, x, y + 98, "mono", 13, color, max_width=w)
        p.fill(p.rect(x, y + 119, width, 1), color)
        p.hit(area, lambda: self.manager.open("help"))
        p.button(t("save"), x, y + 140, w, 52, theme.RED, self.save, 15)
        p.fill(p.rect(x, y + 212, w, 1), theme.BORDER)
        logo = p.icon("tmdb", theme.WHITE, p.px(92))
        logo.draw(dstrect=logo.get_rect(midleft=(p.px(x), p.px(y + 250))))
        p.paragraph(NOTICE, x + 108, y + 236, w - 108, "mono", 11, theme.MUTED)
