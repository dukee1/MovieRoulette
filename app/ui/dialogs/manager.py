"""Opens and closes windows, passes events to the open one and asks for confirmation."""
import pygame

from app.ui.dialogs.add_movies import AddMovies
from app.ui.dialogs.confirm import Confirm
from app.ui.dialogs.help import Help
from app.ui.dialogs.language import Language
from app.ui.dialogs.my_list import MyList
from app.ui.dialogs.settings import SettingsDialog
from app.ui.transition import Transition


class Dialogs:
    def __init__(self, app):
        self.app = app
        self.windows = {"add": AddMovies(self), "mylist": MyList(self),
                        "settings": SettingsDialog(self), "help": Help(self),
                        "language": Language(self)}
        self.current = None
        self.question = None            # Confirm object on top of everything
        size = (app.width, app.height)
        self.transition = Transition(app.painter, size)
        self.question_transition = Transition(app.painter, size)

    # --- opening and closing ---
    def open(self, name):
        self.windows[name].on_open()
        self.show(self.windows[name])

    def show(self, window):
        """Bring up a window as it was left, without on_open."""
        if self.current is not window:
            self.fade_out()
            previous, self.current = self.current, window
            self.transition.enter()
            if previous:
                previous.on_close()
        self.set_typing(window.TYPING)

    def close(self):
        window = self.current
        if window is None:
            return
        if window is self.windows["help"]:      # back to settings, the typed key is kept
            self.show(self.windows["settings"])
            return
        self.fade_out()
        self.current = None
        self.set_typing(False)
        window.on_close()

    def fade_out(self):
        if self.current:
            self.transition.leave(self.current.draw, self.current.DIM, self.current.SLIDE)

    def set_typing(self, active):
        """Text input; a key that is held down repeats only while it is on."""
        for window in self.windows.values():
            for box in window.boxes:
                box.dragging = False
        if active:
            pygame.key.start_text_input()
            pygame.key.set_repeat(400, 35)
        else:
            pygame.key.stop_text_input()
            pygame.key.set_repeat()

    # --- confirmation ---
    def ask(self, title, text, label, action):
        """action runs if the user presses the red button with this label."""
        self.question = Confirm(self, title, text, label, action)
        self.question_transition.enter()

    def answer(self, yes):
        question = self.question
        self.question_transition.leave(question.draw, question.DIM, question.SLIDE)
        self.question = None
        if yes:
            question.action()

    # --- events ---
    def escape(self):
        """Close the topmost window. Returns False if nothing is open."""
        if self.question:
            self.answer(False)
        elif self.current:
            self.close()
        else:
            return False
        return True

    def handle(self, event):
        if self.current is None:
            return
        if event.type == pygame.MOUSEMOTION:
            for box in self.current.boxes:
                box.drag(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                for box in self.current.boxes:
                    box.dragging = False
        elif not self.question:
            self.current.handle(event)

    def scroll_by(self, amount):
        if self.current and not self.question:
            self.current.scroll_by(amount)

    def drop_file(self, path):
        """A file was dragged into the app window."""
        if self.question:
            return
        if self.current is not self.windows["add"]:
            self.open("add")
        self.windows["add"].load_file(path)

    # --- frame ---
    def update(self, dt):
        self.transition.update(dt)
        self.question_transition.update(dt)
        if self.current:
            self.current.update(dt)

    def draw(self):
        for window, transition in ((self.current, self.transition),
                                   (self.question, self.question_transition)):
            if window:
                self.app.painter.hits.clear()       # nothing under a window is clickable
                transition.draw(window.draw, window.DIM, window.SLIDE)
            else:
                transition.draw()
