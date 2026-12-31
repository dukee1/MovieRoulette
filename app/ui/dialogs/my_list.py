"""All movies on the wheel, with search and removal."""
from app.ui import theme
from app.ui.dialogs.base import Dialog
from app.ui.textbox import TextBox

ROWS = 8


class MyList(Dialog):
    HEIGHT = 570
    TYPING = True

    def __init__(self, manager):
        super().__init__(manager)
        self.search_box = TextBox(limit=80)
        self.boxes = [self.search_box]
        self.scroll = 0
        self.dirty = False              # the wheel has to be redrawn after closing

    def title(self):
        return self.app.t("my_list", n=len(self.app.library.movies))

    def on_open(self):
        self.search_box.set("")
        self.scroll = 0

    def on_close(self):
        if self.dirty:
            self.dirty = False
            self.app.rebuild()

    def handle(self, event):
        before = self.search_box.text
        self.search_box.handle(event)
        if self.search_box.text != before:
            self.scroll = 0

    def scroll_by(self, amount):
        self.scroll = max(0, self.scroll - amount * 2)

    def remove(self, index):
        self.app.library.remove(index)
        self.app.card.clear()
        self.app.current = None
        self.dirty = True

    def draw_body(self, x, y, w):
        p, t = self.painter, self.app.t
        self.search_box.draw(p, x, y, w, 46, t("search_list"), size=14)
        wanted = self.search_box.text.strip().casefold()
        movies = self.app.library.movies
        found = sorted((i for i, m in enumerate(movies) if wanted in m["title"].casefold()),
                       key=lambda i: movies[i]["title"].casefold())
        self.scroll = max(0, min(self.scroll, len(found) - ROWS))
        if not found:
            p.text(t("empty_history"), x, y + 66, "mono", 13, theme.MUTED)
        for row, index in enumerate(found[self.scroll:self.scroll + ROWS]):
            ry = y + 58 + row * 50
            movie = movies[index]
            p.box(p.rect(x, ry, w, 44), theme.ROW, 12)
            label = movie["title"] + (f" ({movie['year']})" if movie.get("year") else "")
            p.text(label, x + 16, ry + 22, "mono", 13, anchor="midleft", max_width=w - 76)
            p.icon_button("x", x + w - 42, ry + 6, lambda n=index: self.remove(n),
                          32, theme.DANGER_BG, 16)
        if len(found) > ROWS:
            track = ROWS * 50 - 6
            thumb = max(30, track * ROWS / len(found))
            top = y + 58 + (track - thumb) * self.scroll / (len(found) - ROWS)
            p.box(p.rect(x + w + 10, top, 5, thumb), theme.BORDER, 2)
