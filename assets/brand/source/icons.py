#!/usr/bin/env python3
"""X Neighbours feature icons, drawn with Pillow so they are reproducible.

Four big icons, one per function, and four small glyphs for the chat report's
quick row. Transparent PNGs, 512 px. Palette matches the logo.

  cd assets/brand/source && python3 icons.py
"""
from __future__ import annotations

import math
import os

from PIL import Image, ImageDraw

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "icons")
SIZE = 512
S = 4  # supersample

NAVY = (20, 33, 61)
CREAM = (245, 241, 232)
AMBER = (255, 183, 3)
AMBER_LIGHT = (255, 215, 130)
AMBER_DEEP = (184, 115, 26)
BROWN = (140, 90, 40)


class Canvas:
    def __init__(self):
        self.img = Image.new("RGBA", (SIZE * S, SIZE * S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def p(self, *values):
        return [int(round(v * S)) for v in values]

    def rrect(self, box, radius, fill):
        self.d.rounded_rectangle(self.p(*box), radius=int(radius * S), fill=fill)

    def rect(self, box, fill):
        self.d.rectangle(self.p(*box), fill=fill)

    def circle(self, cx, cy, r, fill=None, outline=None, width=0):
        self.d.ellipse(self.p(cx - r, cy - r, cx + r, cy + r), fill=fill,
                       outline=outline, width=int(width * S))

    def poly(self, points, fill):
        self.d.polygon([(int(round(x * S)), int(round(y * S))) for x, y in points], fill=fill)

    def line(self, points, fill, width):
        self.d.line([(int(round(x * S)), int(round(y * S))) for x, y in points],
                    fill=fill, width=int(width * S), joint="curve")

    def done(self):
        return self.img.resize((SIZE, SIZE), Image.LANCZOS)


def person(c, cx, cy, scale, fill, hole=None):
    """Head and shoulders, centred on cx with the head top at cy."""
    r = 17 * scale
    c.circle(cx, cy + r, r, fill=fill)
    top = cy + 2 * r + 5 * scale
    c.d.pieslice(c.p(cx - 30 * scale, top, cx + 30 * scale, top + 60 * scale),
                 180, 360, fill=fill)


def heart(c, cx, cy, size, fill):
    r = size * 0.27
    c.circle(cx - r, cy - r * 0.35, r, fill=fill)
    c.circle(cx + r, cy - r * 0.35, r, fill=fill)
    c.poly([(cx - r * 1.93, cy + r * 0.05), (cx + r * 1.93, cy + r * 0.05), (cx, cy + size * 0.62)], fill)


def period_report():
    c = Canvas()
    c.rect((60, 60, 82, 440), CREAM)
    c.rect((60, 418, 452, 440), CREAM)
    c.rrect((120, 290, 190, 418), 8, AMBER_DEEP)
    c.rrect((225, 220, 295, 418), 8, AMBER_LIGHT)
    c.rrect((330, 110, 400, 418), 8, AMBER)
    return c.done()


def newsletter():
    c = Canvas()
    c.rrect((50, 120, 462, 400), 30, CREAM)
    c.poly([(50, 150), (256, 300), (462, 150), (462, 120), (50, 120)], AMBER)
    c.poly([(50, 120), (462, 120), (256, 300)], AMBER)
    c.line([(50, 400), (190, 270)], (220, 212, 196), 8)
    c.line([(462, 400), (322, 270)], (220, 212, 196), 8)
    heart(c, 256, 262, 118, AMBER_DEEP)
    return c.done()


def picture_day():
    c = Canvas()
    c.rrect((190, 70, 322, 150), 22, CREAM)
    c.rrect((45, 110, 467, 430), 50, CREAM)
    c.circle(256, 280, 128, fill=AMBER_DEEP)
    c.circle(256, 280, 128, outline=AMBER, width=12)
    c.circle(256, 280, 104, fill=BROWN)
    person(c, 190, 218, 0.95, CREAM)
    person(c, 322, 218, 0.95, CREAM)
    person(c, 256, 206, 1.15, CREAM)
    c.circle(396, 160, 12, fill=AMBER)
    return c.done()


def honor_roll():
    c = Canvas()
    c.poly([(150, 330), (230, 330), (190, 470), (160, 430), (110, 450)], AMBER_DEEP)
    c.poly([(282, 330), (362, 330), (402, 450), (352, 430), (322, 470)], AMBER_DEEP)
    for i in range(16):
        a = math.radians(i * 22.5)
        c.circle(256 + 150 * math.cos(a), 220 + 150 * math.sin(a), 34, fill=AMBER)
    c.circle(256, 220, 150, fill=AMBER)
    c.circle(256, 220, 105, fill=CREAM)
    pts = []
    for i in range(10):
        a = math.radians(-90 + i * 36)
        r = 72 if i % 2 == 0 else 30
        pts.append((256 + r * math.cos(a), 222 + r * math.sin(a)))
    c.poly(pts, NAVY)
    return c.done()


def glyph_replies():
    c = Canvas()
    c.rrect((50, 70, 462, 350), 70, CREAM)
    c.poly([(130, 330), (230, 330), (120, 450)], CREAM)
    for x in (160, 256, 352):
        c.circle(x, 210, 24, fill=NAVY)
    return c.done()


def glyph_fans():
    c = Canvas()
    person(c, 256, 40, 4.2, CREAM)
    return c.done()


def glyph_list():
    c = Canvas()
    for y in (120, 230, 340):
        c.circle(100, y, 22, fill=CREAM)
        c.rrect((160, y - 18, 440, y + 18), 18, CREAM)
    c.circle(420, 430, 36, fill=AMBER)
    c.line([(404, 430), (418, 446), (440, 414)], NAVY, 12)
    return c.done()


def glyph_post():
    c = Canvas()
    c.rrect((60, 130, 380, 450), 50, CREAM)
    c.rrect((120, 190, 320, 390), 20, NAVY)
    c.line([(250, 262), (440, 72)], AMBER, 40)
    c.poly([(330, 62), (450, 62), (450, 182)], AMBER)
    return c.done()


ICONS = {
    "period-report": period_report,
    "good-neighbours-newsletter": newsletter,
    "neighbours-picture-day": picture_day,
    "community-honor-roll": honor_roll,
    "small-replies": glyph_replies,
    "small-top-fans": glyph_fans,
    "small-edit-list": glyph_list,
    "small-post": glyph_post,
}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for name, draw in ICONS.items():
        draw().save(os.path.join(OUT_DIR, name + ".png"))
        print("wrote", name + ".png")
    sheet = Image.new("RGBA", (4 * 300, 2 * 300), NAVY + (255,))
    for index, name in enumerate(ICONS):
        icon = Image.open(os.path.join(OUT_DIR, name + ".png")).resize((260, 260), Image.LANCZOS)
        sheet.alpha_composite(icon, ((index % 4) * 300 + 20, (index // 4) * 300 + 20))
    sheet.convert("RGB").save(os.path.join(OUT_DIR, "contact-sheet.png"))


if __name__ == "__main__":
    main()
