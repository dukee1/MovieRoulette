"""Card of the picked movie."""
import io
import webbrowser

import pygame
from pygame._sdl2.video import Texture

from app.services import links
from app.ui import theme

WIDTH, HEIGHT = 450, 640


class Card:
    def __init__(self, app):
        self.app = app
        self.clear()

    def clear(self):
        self.movie = self.info = self.options = self.status = self.poster = None
        self.copied = False

    def show(self, movie):
        self.clear()
        self.movie = movie
        self.load()

    def load(self):
        key = self.app.settings["tmdb_key"]
        self.info = self.options = self.poster = None
        if not key:
            self.status = "key_notice"
            return
        self.status = "loading"
        self.app.fetcher.request(key, self.movie, self.app.t.language)

    def receive(self, answer):
        self.info, self.options = answer.get("info"), answer.get("options")
        self.status = answer.get("error")
        if self.info and self.info["poster"]:
            try:
                image = pygame.image.load(io.BytesIO(self.info["poster"]))
                self.poster = Texture.from_surface(self.app.painter.renderer, image)
            except pygame.error:
                pass

    def pick(self, option):
        """The user told us which movie it is: remember that."""
        self.movie["tmdb_id"], self.movie["kind"] = option["tmdb_id"], option["kind"]
        if option["year"]:
            self.movie["year"] = option["year"]
        self.app.library.save()
        self.load()

    def copy(self):
        try:
            pygame.scrap.put_text(self.movie["title"])
            self.copied = True
        except pygame.error:
            pass

    def open(self, make_link):
        webbrowser.open(make_link(self.movie, self.info))

    def draw(self, x, y):
        p, t, info = self.app.painter, self.app.t, self.info or {}
        p.box(p.rect(x, y, WIDTH, HEIGHT), theme.PANEL, 24)
        left, top = x + 28, y + 28

        frame = p.rect(left, top, 150, 225)
        p.box(frame, theme.CONTROL, 12)
        if self.poster:
            self.poster.draw(dstrect=frame)

        tx, width = left + 170, WIDTH - 226
        size = 25 if len(p.wrap(self.movie["title"], "bold", 25, width)) <= 3 else 18
        ty = top + p.paragraph(self.movie["title"], tx, top, width, "bold", size,
                               theme.WHITE, max_lines=4, leading=1.25) + 10
        director = t("director", name=info["director"]) if info.get("director") else ""
        facts = [str(self.movie.get("year") or info.get("year") or ""), director, info.get("genres"),
                 f"{info['runtime']} {t('minutes')}" if info.get("runtime") else ""]
        for fact in filter(None, facts):
            color = theme.WHITE if fact == director else theme.MUTED
            ty += p.paragraph(fact, tx, ty, width, "mono", 13, color, max_lines=2) + 4
        if info.get("rating"):
            p.text(t("rating"), tx, ty + 2, "mono", 11, theme.MUTED)
            p.text(f"{info['rating']:.1f} / 10", tx, ty + 18, "monobold", 18, theme.YELLOW)
            ty += 42

        body = max(top + 245, ty + 12)          # a long title moves the description down
        if self.options:
            p.text(t("which_movie"), left, body, "bold", 15, theme.YELLOW)
            for i, option in enumerate(self.options):
                label = f"{option['title']} ({option['year'] or '?'})"
                p.button(label, left, body + 28 + i * 34, WIDTH - 56, 30, theme.ROW,
                         lambda o=option: self.pick(o), 12)
        else:
            if self.status:
                text = t(self.status)
            else:
                text = info.get("overview") or t("no_overview")
            lines = max(1, int((y + HEIGHT - 196 - body) // (13 * 1.55)))
            p.paragraph(text, left, body, WIDTH - 56, "mono", 13, max_lines=min(8, lines))

        half = (WIDTH - 66) / 2
        right = left + half + 10
        row = y + HEIGHT - 186
        p.button(t("copied" if self.copied else "copy"), left, row, half, 46,
                 theme.PURPLE, self.copy)
        p.button(t("trailer"), right, row, half, 46, theme.TRAILER,
                 lambda: self.open(links.trailer), icon="play")
        p.button(t("open_letterboxd"), left, row + 56, half, 46, theme.TEAL,
                 lambda: self.open(links.letterboxd))
        # the direct link is unknown while the data is loading
        imdb = None if self.status == "loading" else lambda: self.open(links.imdb)
        p.button(t("open_imdb"), right, row + 56, half, 46, theme.IMDB, imdb,
                 text_color="#111111" if imdb else theme.WHITE)
        p.button(t("delete"), left, row + 112, WIDTH - 56, 46, theme.BLUE,
                 self.app.delete_current)
