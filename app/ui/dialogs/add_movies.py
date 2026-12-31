"""Adding movies: typed as a list or read from a file."""
from pathlib import Path

from app.core import importer
from app.ui import theme
from app.ui.dialogs.base import Dialog
from app.ui.textbox import TextBox

PREVIEW = 5         # movies shown from a file before it is added


def choose_file():
    """System file dialog. None if it was cancelled."""
    import tkinter
    from tkinter import filedialog
    root = tkinter.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    try:
        return filedialog.askopenfilename(
            parent=root, filetypes=[("CSV, JSON, TXT", "*.csv *.json *.txt")]) or None
    finally:
        root.destroy()


class AddMovies(Dialog):
    HEIGHT = 602
    TYPING = True

    def __init__(self, manager):
        super().__init__(manager)
        self.list_box = TextBox(multiline=True)
        self.boxes = [self.list_box]
        self.tab = "list"
        self.replace = False
        self.pending = None             # (file name, movies) that are not added yet
        self.error = None

    def title(self):
        return self.app.t("add_films").lstrip("+ ")

    def on_open(self):
        self.replace, self.pending, self.error = False, None, None

    def handle(self, event):
        if self.tab == "list":
            self.list_box.handle(event)

    # --- actions ---
    def set_tab(self, name):
        self.tab = name

    def set_replace(self, value):
        self.replace = value

    def load_file(self, path):
        """Read a file and show what is in it. Only the button at the bottom adds the movies."""
        self.tab, self.pending, self.error = "file", None, None
        try:
            self.pending = (Path(path).name, importer.load_file(path))
        except (OSError, ValueError, RecursionError) as error:
            self.error = self.app.t("file_error", error=str(error)[:120])

    def browse(self):
        try:
            path = choose_file()
        except Exception as error:      # no tkinter or no desktop
            print("file dialog:", error)
            self.error = self.app.t("no_dialog")
            return
        if path:
            self.load_file(path)

    def ready(self):
        return bool(self.list_box.text.strip() if self.tab == "list" else self.pending)

    def submit(self):
        movies = importer.parse_lines(self.list_box.text) if self.tab == "list" else self.pending[1]
        t, count = self.app.t, len(self.app.library.movies)
        if self.replace and count:      # replacing erases the whole list, so ask first
            self.manager.ask(t("replace_title"), t("replace_text", n=count), t("replace_yes"),
                             lambda: self.add(movies))
        else:
            self.add(movies)

    def add(self, movies):
        self.manager.close()
        if self.tab == "list":
            self.list_box.set("")
        self.pending = None
        self.app.add_movies(movies, self.replace)

    # --- drawing ---
    def draw_body(self, x, y, w):
        p, t = self.painter, self.app.t
        for i, tab in enumerate(("list", "file")):
            p.button(t("tab_" + tab), x + i * (w / 2 + 4), y, w / 2 - 4, 42,
                     theme.PURPLE if self.tab == tab else theme.CONTROL,
                     lambda name=tab: self.set_tab(name), 14)
        y += 56
        if self.tab == "list":
            p.text(t("list_hint"), x, y, "mono", 12, theme.MUTED, max_width=w)
            self.list_box.draw(p, x, y + 26, w, 192)
        else:
            p.box(p.rect(x, y, w, 218), theme.BACKGROUND, 16, border=theme.BORDER)
            if self.pending:
                self.draw_preview(x, y, w)
            else:
                self.draw_empty(x, y, w)
        y += 232
        for i, (mode, replace) in enumerate((("merge", False), ("replace", True))):
            area = p.rect(x, y + i * 68, w, 60)
            active = self.replace == replace
            p.box(area, theme.ROW, 14, border=theme.YELLOW if active else None)
            p.text(t("mode_" + mode), x + 18, y + i * 68 + 9, "bold", 15, max_width=w - 36)
            p.text(t(f"mode_{mode}_desc"), x + 18, y + i * 68 + 35, "mono", 11, theme.MUTED,
                   max_width=w - 36)
            p.hit(area, lambda value=replace: self.set_replace(value))
        p.button(t("add_to_wheel"), x, y + 144, w, 52, theme.PURPLE,
                 self.submit if self.ready() else None, 15)

    def draw_empty(self, x, y, w):
        """Hint or error with the button under it, centered in the box."""
        p, t = self.painter, self.app.t
        text = self.error or t("drop_hint")
        lines = min(4, len(p.wrap(text, "mono", 14, w - 60)))
        top = y + (218 - lines * 22 - 20 - 44) / 2
        p.paragraph(text, x + 30, top, w - 60, "mono", 14,
                    "#ff8a93" if self.error else theme.TEXT, max_lines=4, centered=True)
        p.button(t("choose_file"), x + w / 2 - 110, top + lines * 22 + 20, 220, 44, theme.PURPLE,
                 self.browse, 14)

    def draw_preview(self, x, y, w):
        p, t = self.painter, self.app.t
        name, movies = self.pending
        p.text(name, x + 18, y + 16, "monobold", 14, max_width=w - 210)
        p.text(t("films_count", n=len(movies)), x + 18, y + 42, "mono", 12, theme.MUTED)
        p.button(t("other_file"), x + w - 170, y + 18, 152, 36, theme.CONTROL, self.browse, 12)
        p.fill(p.rect(x + 18, y + 72, w - 36, 1), theme.BORDER)
        for i, movie in enumerate(movies[:PREVIEW]):
            label = movie["title"] + (f" ({movie['year']})" if movie.get("year") else "")
            p.text(label, x + 18, y + 84 + i * 22, "mono", 12, theme.TEXT, max_width=w - 36)
        if len(movies) > PREVIEW:
            p.text("…", x + 18, y + 84 + PREVIEW * 22, "mono", 12, theme.TEXT)
