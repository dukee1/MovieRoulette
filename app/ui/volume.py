"""Speaker button in the bottom right corner with a slider that appears on hover."""
import pygame

from app.ui import theme


class Volume:
    def __init__(self, app):
        self.app, self.painter, self.settings = app, app.painter, app.settings
        self.open = self.dragging = False
        self.shown = 0.0                # 0 hidden, 1 fully visible
        self.track = (0, 1)             # top and length of the track in pixels

    def toggle_mute(self):
        self.settings["muted"] = not self.settings["muted"]
        self.app.save_settings()

    def start_drag(self):
        self.dragging = True
        self.drag(pygame.mouse.get_pos()[1])

    def drag(self, mouse_y):
        top, length = self.track
        self.settings["level"] = round(max(0.0, min(1.0, 1 - (mouse_y - top) / length)), 2)
        self.settings["muted"] = False

    def handle(self, event):
        if not self.dragging:
            return
        if event.type == pygame.MOUSEMOTION:
            self.drag(event.pos[1])
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
            self.app.save_settings()

    def update(self, dt):
        goal = 1.0 if self.open else 0.0
        self.shown += max(-dt * 7, min(dt * 7, goal - self.shown))

    def draw(self, width, height):
        p = self.painter
        x, y = width - 64, height - 64
        button = p.rect(x, y, 44, 44)
        zone = p.rect(x - 10, y - 176, 64, 224)
        mouse = pygame.mouse.get_pos()
        self.open = (button.collidepoint(mouse) or self.dragging
                     or (self.open and zone.collidepoint(mouse)))
        p.icon_button("volume-x" if self.settings["muted"] else "volume", x, y, self.toggle_mute)
        if self.shown <= 0:
            return
        ease = 1 - (1 - self.shown) ** 3
        level = 0 if self.settings["muted"] else self.settings["level"]
        panel = p.rect(x - 4, y - 168 + 14 * (1 - ease), 52, 172)       # includes the shadow
        texture = p.cached(("slider", panel.size, round(level * 100)),
                           lambda: self.image(panel.size, level))
        texture.alpha = int(255 * ease)
        texture.draw(dstrect=panel)
        self.track = (p.px(y - 168 + 26), p.px(110))
        if self.open:
            p.hit(panel, self.start_drag)

    def image(self, size, level):
        """The slider is drawn three times larger and scaled down for smooth edges."""
        k = self.painter.scale * 3
        big = pygame.Surface((int(52 * k), int(172 * k)), pygame.SRCALPHA)

        def pill(color, x, y, w, h):
            pygame.draw.rect(big, color, (x * k, y * k, w * k, h * k), border_radius=int(w * k / 2))

        for grow, alpha in ((6, 16), (4, 22), (2, 30)):                 # soft shadow
            pill((0, 0, 0, alpha), 8 - grow, 8 - grow / 2, 36 + 2 * grow, 156 + 2 * grow)
        pill((28, 28, 28, 255), 8, 8, 36, 156)
        top, length = 26, 110
        pill((58, 58, 58, 255), 24, top, 4, length)
        filled = int(length * level * k)
        if filled:
            gradient = pygame.Surface((1, 2), pygame.SRCALPHA)
            gradient.set_at((0, 0), pygame.Color(theme.YELLOW))
            gradient.set_at((0, 1), pygame.Color("#f4a261"))
            gradient = pygame.transform.smoothscale(gradient, (int(4 * k), filled))
            big.blit(gradient, (int(24 * k), int((top + length) * k) - filled))
        knob = (26 * k, (top + length * (1 - level)) * k)
        pygame.draw.circle(big, (0, 0, 0, 90), (knob[0], knob[1] + 2 * k), 8 * k)
        pygame.draw.circle(big, theme.WHITE, knob, 8 * k)
        return pygame.transform.smoothscale(big, size)
