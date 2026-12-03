#!/usr/bin/env python3
"""Mock of the chat report as it looks in a chat: the card, then the links.

Uses the sample numbers from docs/chat-report-example.md. Not part of the bot.

  python3 assets/brand/source/chat_report_mock.py OUT.png
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)

from PIL import Image, ImageDraw  # noqa: E402

import chat_hub  # noqa: E402
import x_neighbours as xn  # noqa: E402

SAMPLE = {
    "title": "Nov 25 – Dec 2",
    "stats": {
        "posts": 432, "originals": 53, "my_replies": 379, "replies_back": 327,
        "quotes": 7, "likes": 950, "reposts": 24, "people": 437, "new_faces": 213,
        "good_active": 41, "good_total": 42, "needs_reply": 72,
        "top_fans": ["Mike Kelley", "Zlatko Chulev-Zekir", "Zabet"],
    },
    "thank_intent": "https://x.com/intent/post?text=Thank%20you%2C%20neighbours",
    "footer": chat_hub.FOOTER,
}
SAMPLE["fallback_line"] = chat_hub.fallback_line(SAMPLE["stats"])
URLS = {
    "period": "https://x.ai/page/period-report",
    "newsletter": "https://x.ai/page/newsletter",
    "picture": "https://x.ai/page/picture-day",
    "honor": "https://x.ai/page/honor-roll",
}
LINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")
BLUE = (110, 168, 254)
INK = (236, 240, 248)
EMOJI_RE = re.compile("([\U0001F300-\U0001FAFF\u2600-\u27BF][\uFE0F]?)")


def emoji_image(char, size):
    from PIL import ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    tile = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(tile).text((0, 0), char, font=font, embedded_color=True)
    return tile.resize((int(size * 136 / 128), size), Image.LANCZOS)


def draw_line(img, d, x, y, line, size=30):
    regular, bold = xn.font(size, bold=False), xn.font(size)
    pos = 0
    segments = []
    for match in LINK.finditer(line):
        segments.append((line[pos:match.start()], False))
        segments.append((match.group(1), True))
        pos = match.end()
    segments.append((line[pos:], False))
    for text, is_link in segments:
        bold_run = text.startswith("**")
        text = text.replace("**", "")
        font = bold if bold_run else regular
        for part in EMOJI_RE.split(text):
            if not part:
                continue
            if EMOJI_RE.fullmatch(part):
                glyph = emoji_image(part, size)
                img.paste(glyph, (int(x), int(y)), glyph)
                x += glyph.width + 4
                continue
            fill = BLUE if is_link else INK
            d.text((x, y), part, font=font, fill=fill)
            width = d.textlength(part, font=font)
            if is_link:
                d.line((x, y + size + 4, x + width, y + size + 4), fill=BLUE, width=2)
            x += width
    return y + size + 22


def wrap(d, line, width, size=30):
    font = xn.font(size, bold=False)
    plain = LINK.sub(r"\1", line)
    if d.textlength(plain.replace("**", ""), font=font) <= width:
        return [line]
    out, cur = [], ""
    for word in line.split(" · "):
        trial = f"{cur} · {word}" if cur else word
        if cur and d.textlength(LINK.sub(r"\1", trial), font=font) > width:
            out.append(cur)
            cur = word
        else:
            cur = trial
    out.append(cur)
    return out


def main(out_path):
    folder = os.path.dirname(os.path.abspath(out_path))
    card_path = os.path.join(folder, "_mock_card.png")
    chat_hub.render_card(SAMPLE, card_path)
    card = Image.open(card_path)
    text = chat_hub.build_text(SAMPLE, URLS)
    width, pad = 1080, 40
    inner = 920
    card = card.resize((inner, int(card.height * inner / card.width)), Image.LANCZOS)
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    rows = []
    for line in text.split("\n"):
        if not line:
            rows.append(("", False))
            continue
        parts = wrap(probe, line, inner - 20)
        rows.extend((part, index > 0) for index, part in enumerate(parts))
    height = pad + 30 + card.height + 20 + 46 * len(rows) + 30 + pad
    img = Image.new("RGB", (width, height), (28, 32, 44))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((pad, pad, width - pad, height - pad), radius=40, fill=(40, 46, 62))
    img.paste(card, ((width - inner) // 2, pad + 30))
    y = pad + 30 + card.height + 24
    for row, cont in rows:
        if not row:
            y += 24
            continue
        y = draw_line(img, d, pad + 40, y, row) - 6
    img.save(out_path, optimize=True)
    os.remove(card_path)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "chat-report-mock.png")
