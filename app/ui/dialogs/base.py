"""What all windows have in common: the frame, the title and the close button."""
from app.ui import theme


class Dialog:
    WIDTH = 580
    HEIGHT = 400
    DIM = 190           # how dark the background gets, 0 to 255
    SLIDE = 28          # how far below its place the window starts
    TYPING = False      # the window has text fields

    def __init__(self, manager):
        self.manager, self.app = manager, manager.app
        self.painter = manager.app.painter
        self.boxes = []             # TextBox objects of this window

    # --- override what the window needs ---
    def title(self):
        return ""

    def on_open(self):
        pass

    def on_close(self):
        pass

    def handle(self, event):
        """Keyboard events while the window is open."""

    def scroll_by(self, amount):
        """Mouse wheel."""

    def update(self, dt):
        pass

    def draw_body(self, x, y, w):
        """Content below the title. x, y, w already include the padding."""

    # --- frame ---
    def draw(self):
        app, p = self.app, self.painter
        x = (app.width / p.scale - self.WIDTH) / 2
        y = max(10, (app.height / p.scale - self.HEIGHT) / 2)
        p.box(p.rect(x, y, self.WIDTH, self.HEIGHT), theme.PANEL, 24)
        p.text(self.title(), x + 28, y + 46, "bold", 23, anchor="midleft",
               max_width=self.WIDTH - 120)
        p.icon_button("x", x + self.WIDTH - 72, y + 24, self.manager.close)
        self.draw_body(x + 28, y + 90, self.WIDTH - 56)
