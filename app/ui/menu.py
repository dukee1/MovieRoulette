"""Side menu that slides in from the left."""
import webbrowser

import pygame

from app.ui import theme

WIDTH = 440
ROW = 50
AUTHORS = (("created_by", "Ivan Yermak", "https://github.com/dukee1"),
           ("inspired_by", "Yaryna Synelnykova", "https://github.com/s-yaryna"))


class SideMenu:
    def __init__(self, app):
        self.app = app
        self.open = False
        self.progress = 0.0         # 0 hidden, 1 fully visible
        self.scroll = {"history": 0, "deleted": 0}
        self.areas = {}

    def toggle(self, value=None):
        self.open = not self.open if value is None else value
        self.scroll = {"history": 0, "deleted": 0}

    def update(self, dt):
        step = dt * 6
        target = 1.0 if self.open else 0.0
        self.progress += max(-step, min(step, target - self.progress))

    def wheel_scroll(self, amount):
        mouse = pygame.mouse.get_pos()
        for name, area in self.areas.items():
            if area.collidepoint(mouse):
                self.scroll[name] = max(0, self.scroll[name] - amount)

    def ask_clear(self):
        t = self.app.t
        self.app.dialogs.ask(t("clear_title"), t("clear_text"), t("remove_yes"),
                             self.app.library.clear_history)

    def rows(self, name, items, y, height, x, removed=False):
        """Scrollable list. Returns the height it took."""
        p, t = self.app.painter, self.app.t
        self.areas[name] = p.rect(x, y, WIDTH, height)
        if not items:
            p.text(t("empty_history"), x + 24, y + 6, "mono", 13, theme.BORDER)
            return 30
        visible = max(1, int(height // ROW))
        self.scroll[name] = min(self.scroll[name], max(0, len(items) - visible))
        first = self.scroll[name]
        shown = items[first:first + visible]
        for i, movie in enumerate(shown):
            ry = y + i * ROW
            p.box(p.rect(x + 24, ry, WIDTH - 48, ROW - 6), theme.ROW, 12)
            label = movie["title"] + (f" ({movie['year']})" if movie.get("year") else "")
            p.text(label, x + 40, ry + 22, "mono", 13, anchor="midleft",
                   max_width=WIDTH - (240 if removed else 80))
            if removed:
                p.button(t("restore"), x + WIDTH - 184, ry + 6, 110, 32, theme.BLUE,
                         lambda n=first + i: self.app.restore(n), 12)
                p.icon_button("x", x + WIDTH - 66, ry + 6,
                              lambda n=first + i: self.app.library.purge(n),
                              32, theme.DANGER_BG, 16)
        if len(items) > visible:        # scroll bar
            track = visible * ROW - 6
            thumb = max(20, track * visible / len(items))
            offset = (track - thumb) * first / (len(items) - visible)
            p.fill(p.rect(x + WIDTH - 14, y + offset, 4, thumb), theme.BORDER)
        return len(shown) * ROW

    def draw(self):
        if self.progress <= 0:
            return
        app, p, t = self.app, self.app.painter, self.app.t
        height = app.height / p.scale
        p.hits.clear()                  # nothing under the menu is clickable
        p.fill(pygame.Rect(0, 0, app.width, app.height), "#000000", int(170 * self.progress))
        x = -WIDTH * (1 - self.progress)
        p.hit(pygame.Rect(0, 0, app.width, app.height), lambda: self.toggle(False))
        p.box(p.rect(x, 0, WIDTH, height), theme.PANEL)
        p.hit(p.rect(x, 0, WIDTH, height), lambda: None)

        p.text(t("menu"), x + 24, 42, "bold", 24, anchor="midleft")
        p.icon_button("settings", x + WIDTH - 120, 20, lambda: app.open_dialog("settings"))
        p.icon_button("x", x + WIDTH - 68, 20, lambda: self.toggle(False))
        p.button(t("add_films"), x + 24, 80, WIDTH - 48, 46, theme.PURPLE,
                 lambda: app.open_dialog("add"), 14)
        p.button(t("my_list", n=len(app.library.movies)), x + 24, 136, WIDTH - 48, 46,
                 theme.CONTROL, lambda: app.open_dialog("mylist"), 14)

        # the two lists share the free height
        space = max(ROW, (height - 232 - 46 - 44 - 112) / 2)
        p.text(t("history"), x + 24, 198, "bold", 15, theme.YELLOW)
        y = 226 + self.rows("history", app.library.history, 226, space, x)
        if app.library.history:
            width = max(150, p.font("bold", 12).size(t("clear_history"))[0] / p.scale + 36)
            p.button(t("clear_history"), x + WIDTH - 24 - width, y + 4, width, 32, theme.CONTROL,
                     self.ask_clear, 12)
            y += 40
        p.text(t("deleted"), x + 24, y + 12, "bold", 15, "#ff8a93")
        self.rows("deleted", app.library.deleted, y + 40, space, x, removed=True)

        p.fill(p.rect(x + 24, height - 102, WIDTH - 48, 1), theme.BORDER)
        for i, (label, name, url) in enumerate(AUTHORS):
            cy = height - 74 + i * 42
            width = p.text(t(label), x + 24, cy, "mono", 12, theme.MUTED, "midleft", max_width=170)
            p.text(name, x + 32 + width, cy, "bold", 12, theme.TEXT, "midleft",
                   max_width=WIDTH - 110 - width)
            link = p.rect(x + WIDTH - 66, cy - 18, 36, 36)
            p.draw_icon("github", link.center, 22, theme.WHITE if p.hovered(link) else "#777777")
            p.hit(link, lambda address=url: webbrowser.open(address))
