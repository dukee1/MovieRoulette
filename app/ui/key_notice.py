"""Hint in the bottom left corner that a TMDB key is missing."""
from app.ui import theme

WIDTH = 340
INNER = 304
LINE = 23
ICONS = 15 + 7 + 13 + 7 + 15 + 7        # menu, arrow and gear with the gaps


def draw(p, t, height, action):
    """The icons follow the text if they fit into its last line."""
    font = p.font("mono", 12)
    lines = p.wrap(t("key_notice_short"), "mono", 12, INNER)
    label = t("settings")
    offset = font.size(lines[-1] + " ")[0] / p.scale
    if offset + ICONS + font.size(label)[0] / p.scale > INNER:
        lines.append("")
        offset = 0
    h = 28 + len(lines) * LINE
    top = height - 22 - h
    area = p.rect(20, top, WIDTH, h)
    p.box(area, theme.PANEL, 16, border=theme.YELLOW, width=1)
    for i, line in enumerate(lines):
        p.text(line, 38, top + 14 + (i + 0.5) * LINE, "mono", 12, theme.TEXT, "midleft")
    x, row = 38 + offset, top + 14 + (len(lines) - 0.5) * LINE
    p.draw_icon("menu", (p.px(x + 7.5), p.px(row)), 15, theme.TEXT)
    p.draw_icon("arrow-right", (p.px(x + 28.5), p.px(row)), 13, theme.TEXT)
    p.draw_icon("settings", (p.px(x + 49.5), p.px(row)), 15, theme.TEXT)
    p.text(label, x + ICONS, row, "mono", 12, theme.TEXT, "midleft", max_width=INNER - ICONS)
    p.hit(area, action)
