"""Text field: cursor, selection by mouse and keys, clipboard."""
import pygame

from app.ui import theme

DOUBLE_CLICK = 400      # ms
SELECTION = "#4a4420"


def shortcut(event, key, scancode):
    """Ctrl+letter also works while a Cyrillic keyboard layout is on."""
    return event.key == key or (event.key > 127 and getattr(event, "scancode", None) == scancode)


class TextBox:
    def __init__(self, multiline=False, limit=60_000):
        self.multiline, self.limit = multiline, limit
        self.masked = False         # show dots; copying is not allowed then
        self.dragging = False
        self.last_click = (-DOUBLE_CLICK, None)
        self.set("")

    def set(self, text):
        self.text = text
        self.cursor = self.anchor = len(text)       # the selection is between anchor and cursor
        self.first = self.start = self.row = 0      # scroll: first line, first character of the cursor line
        self.layout = None

    # --- selection ---
    def selection(self):
        return min(self.anchor, self.cursor), max(self.anchor, self.cursor)

    def move(self, position, keep=False):
        self.cursor = max(0, min(len(self.text), position))
        if not keep:
            self.anchor = self.cursor

    def select_all(self):
        self.anchor, self.cursor = 0, len(self.text)

    def select_word(self, position):
        if self.masked:
            return self.select_all()

        def inside(char):
            return char.isalnum() or char in "_-'’"

        start = end = position
        while start > 0 and inside(self.text[start - 1]):
            start -= 1
        while end < len(self.text) and inside(self.text[end]):
            end += 1
        self.anchor, self.cursor = start, end

    # --- editing ---
    def erase(self):
        low, high = self.selection()
        self.text = self.text[:low] + self.text[high:]
        self.move(low)

    def insert(self, text):
        text = text.replace("\r", "").replace("\0", "")
        if not self.multiline:
            text = text.replace("\n", "")
        self.erase()
        text = text[:max(0, self.limit - len(self.text))]
        self.text = self.text[:self.cursor] + text + self.text[self.cursor:]
        self.move(self.cursor + len(text))

    def copy(self):
        low, high = self.selection()
        if low == high or self.masked:
            return False
        try:
            pygame.scrap.put_text(self.text[low:high])
            return True
        except pygame.error:
            return False

    def paste(self):
        try:
            text = pygame.scrap.get_text() or ""
        except pygame.error:
            return
        self.insert(text if self.multiline else text.strip())

    # --- keyboard ---
    def handle(self, event):
        if event.type == pygame.TEXTINPUT:
            self.insert(event.text)
        elif event.type == pygame.KEYDOWN:
            if event.mod & (pygame.KMOD_CTRL | pygame.KMOD_META) and not event.mod & pygame.KMOD_ALT:
                self.handle_shortcut(event)
            else:
                self.handle_key(event)

    def handle_shortcut(self, event):
        shift = bool(event.mod & pygame.KMOD_SHIFT)
        if shortcut(event, pygame.K_a, pygame.KSCAN_A):
            self.select_all()
        elif shortcut(event, pygame.K_c, pygame.KSCAN_C):
            self.copy()
        elif shortcut(event, pygame.K_x, pygame.KSCAN_X):
            if self.copy():
                self.erase()
        elif shortcut(event, pygame.K_v, pygame.KSCAN_V):
            self.paste()
        elif event.key == pygame.K_HOME:
            self.move(0, shift)
        elif event.key == pygame.K_END:
            self.move(len(self.text), shift)

    def handle_key(self, event):
        key, c, t = event.key, self.cursor, self.text
        shift = bool(event.mod & pygame.KMOD_SHIFT)
        low, high = self.selection()
        line_start = t.rfind("\n", 0, c) + 1
        line_end = t.find("\n", c)
        line_end = len(t) if line_end < 0 else line_end
        if key in (pygame.K_BACKSPACE, pygame.K_DELETE):
            if low == high:             # nothing is selected: erase one character
                self.move(c + (-1 if key == pygame.K_BACKSPACE else 1), keep=True)
            self.erase()
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            if self.multiline:
                self.insert("\n")
        elif key == pygame.K_LEFT:
            self.move(low if low != high and not shift else c - 1, shift)
        elif key == pygame.K_RIGHT:
            self.move(high if low != high and not shift else c + 1, shift)
        elif key == pygame.K_HOME:
            self.move(line_start, shift)
        elif key == pygame.K_END:
            self.move(line_end, shift)
        elif key == pygame.K_UP:
            previous = t.rfind("\n", 0, max(0, line_start - 1)) + 1
            self.move(min(previous + c - line_start, line_start - 1) if line_start else 0, shift)
        elif key == pygame.K_DOWN:
            if line_end == len(t):
                self.move(len(t), shift)
            else:
                following = t.find("\n", line_end + 1)
                following = len(t) if following < 0 else following
                self.move(min(line_end + 1 + c - line_start, following), shift)

    # --- mouse ---
    def position_at(self, mouse):
        """Index of the character under the pointer, by the layout of the last frame."""
        rows, step, left, font = self.layout
        index = int((mouse[1] - rows[0][3]) // step)
        offset, start, line, _ = rows[max(0, min(index, len(rows) - 1))]
        x, end = mouse[0] - left, start
        while end < len(line):
            before, after = font.size(line[start:end])[0], font.size(line[start:end + 1])[0]
            if x < (before + after) / 2:
                break
            end += 1
        return offset + end

    def press(self):
        position = self.position_at(pygame.mouse.get_pos())
        now, (before, place) = pygame.time.get_ticks(), self.last_click
        self.last_click = (now, position)
        if now - before < DOUBLE_CLICK and place is not None and abs(place - position) <= 1:
            self.last_click = (-DOUBLE_CLICK, None)
            self.select_word(position)
            return
        self.move(position, bool(pygame.key.get_mods() & pygame.KMOD_SHIFT))
        self.dragging = True

    def drag(self, mouse):
        if self.dragging and self.layout:
            self.move(self.position_at(mouse), keep=True)

    # --- drawing ---
    def draw(self, painter, x, y, w, h, placeholder="", size=15):
        area = painter.rect(x, y, w, h)
        painter.box(area, theme.BACKGROUND, 14, border=theme.BORDER)
        font = painter.font("mono", size)
        step = size * 1.6
        visible = max(1, int((h - 20) // step)) if self.multiline else 1
        lines = ("•" * len(self.text) if self.masked else self.text).split("\n")
        row = self.text.count("\n", 0, self.cursor)
        column = self.cursor - (self.text.rfind("\n", 0, self.cursor) + 1)
        # scroll only when the cursor leaves the visible part
        self.first = max(row - visible + 1, min(self.first, row, max(0, len(lines) - visible)))
        if row != self.row:
            self.row, self.start = row, 0
        room = painter.px(w - 40)
        self.start = min(self.start, column)
        while font.size(lines[row][self.start:column])[0] > room:
            self.start += 1
        while self.start and font.size(lines[row][self.start - 1:])[0] <= room:
            self.start -= 1         # leave no empty space on the right after erasing

        top = y + 12 if self.multiline else y + h / 2 - size * 0.7
        if not self.text:
            painter.text(placeholder, x + 16, top, "mono", size, theme.BORDER, max_width=w - 32)
        low, high = self.selection()
        offset = sum(len(line) + 1 for line in lines[:self.first])
        rows = []
        for i, line in enumerate(lines[self.first:self.first + visible]):
            start = self.start if self.first + i == row else 0
            end = start
            while end < len(line) and font.size(line[start:end + 1])[0] <= painter.px(w - 32):
                end += 1
            ty = top + i * step
            rows.append((offset, start, line, painter.px(ty)))
            a, b = max(low - offset, start), min(high - offset, end)
            if low != high and a <= b and low - offset <= len(line) and high >= offset:
                left = font.size(line[start:a])[0] / painter.scale
                width = font.size(line[a:b])[0] / painter.scale
                if high - offset > len(line):
                    width += 6          # shows that the line break is selected too
                if width:
                    painter.fill(painter.rect(x + 16 + left, ty - 1, width, size * 1.4), SELECTION)
            painter.text(line[start:end], x + 16, ty, "mono", size)
            if self.first + i == row and pygame.time.get_ticks() % 1000 < 550:
                left = font.size(line[start:column])[0] / painter.scale
                painter.fill(painter.rect(x + 16 + left, ty, 2, size * 1.25), theme.YELLOW)
            offset += len(line) + 1
        self.layout = (rows, step * painter.scale, painter.px(x + 16), font)
        painter.hit(area, self.press)
