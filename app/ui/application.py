"""Main window: event loop, spinning and the layout of the main screen."""
import os
import random
import sys
import time

os.environ["SDL_RENDER_SCALE_QUALITY"] = "1"        # smooth edges while the wheel turns

import pygame
from pygame._sdl2.video import Renderer, Window

from app.core.i18n import Translator
from app.core.library import Library
from app.core.settings import Settings
from app.paths import ASSETS, data_dir
from app.services.tmdb import Fetcher
from app.ui import key_notice, theme
from app.ui.card import HEIGHT as CARD_HEIGHT, WIDTH as CARD_WIDTH, Card
from app.ui.confetti import Confetti
from app.ui.dialogs import Dialogs
from app.ui.draw import Painter
from app.ui.menu import SideMenu
from app.ui.sound import Sounds
from app.ui.volume import Volume
from app.ui.wheel import Wheel

DURATION = 8.0          # length of a spin, seconds
TURNS = (8, 11)         # least and most full turns
TICK_RATE = 22          # ticks per second at the start; the rate then falls evenly to zero
SAVE_RETRY = 2.0        # seconds before a failed save of the list is repeated
LANGUAGE_LABELS = {"en": "EN", "uk": "UA", "cs": "CZ", "de": "DE", "pl": "PL", "kk": "KZ",
                   "tg": "TJ"}


def ticks_at(progress):
    """How many ticks should have sounded by now. progress goes from 0 to 1."""
    return int(TICK_RATE * DURATION / 2 * (1 - (1 - progress) ** 2))


class Application:
    def __init__(self, folder=None):
        folder = folder or data_dir()
        self.settings = Settings(folder)
        self.library = Library(folder)
        self.t = Translator(self.settings["language"])
        pygame.mixer.pre_init(44100, -16, 1, 256)
        pygame.init()
        desktop = pygame.display.get_desktop_sizes()[0]
        # Windows may keep the Python icon if the window appears before it gets its own
        self.icon = pygame.image.load(str(ASSETS / "icons" / "app.png"))
        self.window = Window("Movie Roulette", size=desktop, fullscreen_desktop=True,
                             hidden=True)
        self.window.set_icon(self.icon)
        self.window.show()
        try:
            self.renderer = Renderer(self.window, vsync=True)
        except pygame.error:
            self.renderer = Renderer(self.window)
        self.width, self.height = self.window.size
        scale = min(self.width / 1440, self.height / 900)
        self.painter = Painter(self.renderer, scale)
        self.painter.language = self.t.language
        self.sounds = Sounds(self.settings)
        self.wheel = Wheel(self.painter, self.painter.px(310))
        self.fetcher = Fetcher()
        self.card = Card(self)
        self.menu = SideMenu(self)
        self.volume = Volume(self)
        self.dialogs = Dialogs(self)
        self.confetti = Confetti(self.painter)
        self.running = True
        self.spinning = False
        self.current = None             # index of the picked movie
        self.slide = 0.0                # 0 wheel in the center, 1 card fully open
        self.message = ""
        self.next_save = 0.0
        self.escape_held = False
        pygame.key.stop_text_input()
        self.rebuild()

    # --- actions ---
    def count_message(self):
        return self.t("films_count", n=self.wheel.count) if self.wheel.count else ""

    def rebuild(self):
        """Draw the wheel again after the list has changed."""
        self.spinning = False
        self.current = None
        self.fetcher.cancel()
        self.card.clear()
        self.confetti.clear()
        self.wheel.build([m["title"] for m in self.library.movies])
        self.message = self.count_message()

    def add_movies(self, movies, replace):
        added = self.library.add(movies, replace)
        self.rebuild()
        self.menu.toggle(False)
        self.message = self.t("added", n=added) if added else self.t("nothing_new")

    def delete_current(self):
        if self.current is None:
            return
        movie = self.library.remove(self.current)
        self.rebuild()
        self.message = self.t("removed", title=movie["title"])

    def restore(self, index):
        movie = self.library.restore(index)
        self.rebuild()
        self.message = self.t("restored", title=movie["title"])

    def set_language(self, code):
        self.t.language = self.painter.language = self.settings["language"] = code
        self.save_settings()
        self.message = self.count_message()
        if self.card.movie:
            self.card.load()

    def set_key(self, key):
        self.settings["tmdb_key"] = key
        self.save_settings()
        self.message = self.t("saved")
        if self.card.movie:
            self.card.load()

    def toggle_confetti(self):
        self.settings["confetti"] = not self.settings["confetti"]
        if not self.settings["confetti"]:
            self.confetti.clear()
        self.save_settings()

    def save_settings(self):
        try:
            self.settings.save()
        except OSError as error:
            print("settings:", error)

    def open_dialog(self, name):
        if not self.spinning:
            self.dialogs.open(name)

    def quit(self):
        self.running = False

    # --- spin ---
    def spin(self):
        if self.spinning or not self.wheel.count:
            return
        self.card.clear()
        self.fetcher.cancel()
        self.confetti.clear()
        self.current = None
        self.spinning = True
        self.winner = random.randrange(self.wheel.count)
        target = self.wheel.target_for(self.winner, random.uniform(0.15, 0.85))
        self.start_rotation = self.wheel.rotation
        self.distance = 360 * random.randint(*TURNS) + (target - self.wheel.rotation) % 360
        self.start_time = time.perf_counter()
        self.ticks = 0

    def update_spin(self):
        progress = min((time.perf_counter() - self.start_time) / DURATION, 1.0)
        self.wheel.rotation = self.start_rotation + self.distance * (1 - (1 - progress) ** 3)
        ticks = ticks_at(progress)
        if ticks != self.ticks:
            self.sounds.tick()
            self.ticks = ticks
        self.message = self.library.movies[self.wheel.under_pointer()]["title"]
        if progress >= 1.0:
            self.finish()

    def finish(self):
        self.spinning = False
        self.current = self.winner
        movie = self.library.movies[self.winner]
        self.message = movie["title"]
        self.library.remember(movie)
        self.card.show(movie)
        if self.settings["confetti"]:
            self.confetti.launch(self.width, self.height)
        self.sounds.fanfare()

    # --- frame ---
    def update(self, dt):
        if self.spinning:
            self.update_spin()
        if self.library.unsaved and time.perf_counter() >= self.next_save:
            self.next_save = time.perf_counter() + SAVE_RETRY
            self.library.save()
        answer = self.fetcher.poll()
        if answer and self.card.movie:
            self.card.receive(answer)
        target = 1.0 if self.card.movie else 0.0
        self.slide += (target - self.slide) * min(1.0, dt * 9)
        self.menu.update(dt)
        self.volume.update(dt)
        self.confetti.update(dt, self.height)
        self.dialogs.update(dt)

    def draw(self):
        p, t = self.painter, self.t
        p.hits.clear()
        self.renderer.draw_color = pygame.Color(theme.BACKGROUND)
        self.renderer.clear()
        width, height = self.width / p.scale, self.height / p.scale     # in design units

        # the wheel and its button move left when the card appears
        group = 680 + 70 + CARD_WIDTH
        centered = width / 2
        shifted = (width - group) / 2 + 320
        cx = centered + (shifted - centered) * self.slide
        cy = (height - 104) / 2 + 8
        self.wheel.draw(p.px(cx), p.px(cy))

        if not self.wheel.count:            # empty list: add movies instead of spinning
            p.button(t("add_films"), cx - 160, height - 92, 320, 68, theme.PURPLE,
                     lambda: self.open_dialog("add"), 22)
        else:
            label = t("spinning") if self.spinning else t("again" if self.card.movie else "spin")
            action = None if self.spinning else self.spin
            p.button(label, cx - 160, height - 92, 320, 68, theme.RED, action, 24)

        if self.card.movie:
            card_x = shifted + 320 + 70 + (1 - self.slide) * (width - shifted - 390)
            self.card.draw(card_x, (height - CARD_HEIGHT) / 2)
        if self.library.unsaved and not self.spinning:
            p.text(t("save_error"), cx, cy - 340, "bold", 18, "#ff8a93", "center", max_width=700)
        elif self.spinning or not self.card.movie:
            # the title under the pointer during a spin, otherwise a message
            text = self.message if self.wheel.count else t("empty_wheel")
            p.text(text, cx, cy - 340, "bold", 22, anchor="center", max_width=700)
        if not self.settings["tmdb_key"] and not self.card.movie and cx - 310 > 370:
            key_notice.draw(p, t, height, lambda: self.open_dialog("settings"))

        self.draw_top_buttons(width)
        self.volume.draw(width, height)
        self.confetti.draw()
        self.menu.draw()
        self.dialogs.draw()

    def draw_top_buttons(self, width):
        p = self.painter
        p.icon_button("menu", 20, 18, lambda: self.menu.toggle(True))
        area = p.rect(width - 208, 16, 80, 48)
        color = theme.YELLOW if p.hovered(area) else theme.WHITE
        p.text(LANGUAGE_LABELS[self.t.language], width - 166, 40, "bold", 16, color, "center")
        p.text("▼", width - 142, 41, "mono", 9, theme.MUTED, "center")
        p.hit(area, lambda: self.open_dialog("language"))
        p.icon_button("minus", width - 116, 18, self.window.minimize)
        p.icon_button("x", width - 64, 18, self.quit)

    # --- events ---
    def handle(self, event):
        if event.type == pygame.QUIT:
            self.quit()
        elif event.type == pygame.DROPFILE:
            if not self.spinning:
                self.dialogs.drop_file(event.file)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self.painter.click(event.pos)
        elif event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONUP):
            self.volume.handle(event)
            self.dialogs.handle(event)
        elif event.type == pygame.MOUSEWHEEL:
            if self.dialogs.current:
                self.dialogs.scroll_by(event.y)
            else:
                self.menu.wheel_scroll(event.y)
        elif event.type in (pygame.KEYDOWN, pygame.KEYUP) and event.key == pygame.K_ESCAPE:
            self.handle_escape(event.type == pygame.KEYDOWN)
        elif self.dialogs.current:
            self.dialogs.handle(event)
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            if not self.menu.open and not self.dialogs.question:
                self.spin()

    def handle_escape(self, pressed):
        """One press closes one thing, however long the key is held."""
        if pressed and not self.escape_held and not self.dialogs.escape():
            if self.menu.open:
                self.menu.toggle(False)
            else:
                self.window.minimize()
        self.escape_held = pressed

    def run(self):
        self.window.set_icon(self.icon)     # again, now that everything has loaded
        clock = pygame.time.Clock()
        while self.running:
            dt = min(clock.tick(240) / 1000, 0.05)
            for event in pygame.event.get():
                self.handle(event)
            self.update(dt)
            self.draw()
            self.renderer.present()
        self.save_settings()
        if self.library.unsaved:
            self.library.save()
        pygame.quit()


def run():
    if sys.platform == "win32":     # otherwise Windows blurs the picture on scaled screens
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("dukee1.MovieRoulette")
    Application().run()
