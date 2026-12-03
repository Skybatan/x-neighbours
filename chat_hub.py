#!/usr/bin/env python3
"""The chat report: a report-card image and a short menu of links.

The chat message is a visual menu. One picture carries a stat card on top,
four big function tiles, and a quick row of small icons. A chat picture is not
tappable, so the same order repeats under it as short links, one per tile.

`x_neighbours.py` writes `report_<window>_hub.json` (numbers and labels).
After the Pages exist, the bot runs this script with their links:

  python3 chat_hub.py --hub report_week_hub.json --out DIR \
      --period-url URL [--newsletter-url URL] --picture-url URL [--honor-url URL]

A tile with no link is drawn dimmed and its line says why. The script prints
JSON with `text` (the chat message) and `images` (the PNG).
"""
import argparse
import json
import os
import sys

import x_neighbours as xn

ROOT = os.path.dirname(os.path.abspath(__file__))
ICON_DIR = os.path.join(ROOT, "assets", "brand", "icons")
LOGO = os.path.join(ROOT, "assets", "brand", "logo-male.png")

BG = (13, 22, 44)
CARD = (20, 33, 61)
EDGE = (48, 66, 102)
CREAM = (245, 241, 232)
MUTED = (190, 198, 214)
AMBER = (255, 183, 3)
PILL = (176, 112, 32)

WIDTH = 1080
FOOTER = "Nothing was posted. This is just for you."
LOCKED_NEWSLETTER = "Say who to add to start"
LOCKED_HONOR = "Opt in to unlock"

TILES = (
    ("period", "period-report", xn.PERIOD_REPORT),
    ("newsletter", "good-neighbours-newsletter", xn.GOOD_NEIGHBOURS_NEWSLETTER),
    ("picture", "neighbours-picture-day", xn.NEIGHBOURS_PICTURE_DAY),
    ("honor", "community-honor-roll", xn.COMMUNITY_HONOR_ROLL),
)
QUICK = (
    ("replies", "small-replies", "Replies"),
    ("fans", "small-top-fans", "Top fans"),
    ("list", "small-edit-list", "Edit list"),
    ("post", "small-post", "Post it"),
)
EMOJI = {
    "period": "📊", "newsletter": "💌", "picture": "📸", "honor": "🏅",
    "replies": "💬", "fans": "🌟", "list": "✏️", "post": "📮",
}


# ---------- numbers ----------

def hub_stats(activity, data, since, now, neighbours):
    """Headline numbers for the card. Missing data stays None, never a guess."""
    originals = replies_by_me = 0
    for post in data.posts.values():
        if not data._in_window(post.get("created_at"), since, now):
            continue
        if xn.is_owner_original_post(post):
            originals += 1
        else:
            replies_by_me += 1
    people = activity["interactions"]
    good_total = len(neighbours or [])
    unanswered, _answered = xn.greeting_rows(activity["threads"])
    totals = activity["totals"]
    return {
        "posts": originals + replies_by_me,
        "originals": originals,
        "my_replies": replies_by_me,
        "replies_back": totals["replies"],
        "quotes": totals["quotes"],
        "likes": totals["likes"],
        "reposts": totals["reposts"],
        "people": len(people),
        "new_faces": (
            sum(1 for row in people if row.get("stranger"))
            if getattr(data, "following_known", False) else None
        ),
        "good_active": sum(1 for row in people if row.get("good")) if good_total else None,
        "good_total": good_total,
        "needs_reply": len(unanswered),
        "top_fans": [row["name"] for row in people[:3]],
    }


def period_title(window, since, now, label, zone):
    """`Nov 25 – Dec 2` for a stretch of days, the plain label for a short one."""
    plain = xn.period_line(window, since, now, label)
    if window == "day" or (now - since).total_seconds() < 36 * 3600:
        return plain
    first = since.astimezone(zone)
    last = now.astimezone(zone)

    def day(value):
        return f"{value.strftime('%b')} {value.day}"
    if (first.year, first.month, first.day) == (last.year, last.month, last.day):
        return plain
    return f"{day(first)} – {day(last)}"


def fallback_line(stats):
    bits = [
        xn.counted(stats["replies_back"], "reply back", "replies back"),
        xn.counted(stats["likes"], "like", "likes"),
        xn.counted(stats["reposts"], "repost", "reposts"),
    ]
    people = xn.counted(stats["people"], "person", "people")
    if stats.get("new_faces") is not None:
        people += f" ({stats['new_faces']} new)"
    bits.append(people)
    if stats.get("good_active") is not None:
        bits.append(f"{stats['good_active']}/{stats['good_total']} good neighbours")
    bits.append(xn.counted(stats["needs_reply"], "reply needs an answer", "replies need an answer")
                if stats["needs_reply"] else "no replies waiting")
    return " · ".join([xn.counted(stats["posts"], "post", "posts")] + bits)


def build_hub_model(activity, data, since, now, label, window, neighbours, zone, thank_intent):
    stats = hub_stats(activity, data, since, now, neighbours)
    return {
        "title": period_title(window, since, now, label, zone),
        "stats": stats,
        "fallback_line": fallback_line(stats),
        "thank_intent": thank_intent,
        "has_good_neighbours": bool(neighbours),
        "footer": FOOTER,
    }


# ---------- picture ----------

def _text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def _center(draw, cx, y, text, fnt, fill):
    draw.text((cx - _text_w(draw, text, fnt) / 2, y), text, font=fnt, fill=fill)


def _wrap(draw, text, fnt, width):
    lines, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if line and _text_w(draw, trial, fnt) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    if line:
        lines.append(line)
    return lines


def _icon(name, size, dim=False):
    from PIL import Image
    icon = Image.open(os.path.join(ICON_DIR, name + ".png")).convert("RGBA").resize(
        (size, size), Image.LANCZOS)
    if dim:
        alpha = icon.getchannel("A").point(lambda v: int(v * 0.35))
        icon.putalpha(alpha)
    return icon


def render_card(model, out_path, links=None):
    """Draw the report card. `links` says which tiles have a Page."""
    from PIL import Image, ImageDraw
    links = links or {"period": True, "newsletter": True, "picture": True, "honor": True}
    stats = model["stats"]
    img = Image.new("RGB", (WIDTH, 2200), BG)
    d = ImageDraw.Draw(img)
    pad = 40

    # Header card with the stats.
    top, bottom = pad, 700
    d.rounded_rectangle((pad, top, WIDTH - pad, bottom), radius=36, fill=CARD, outline=EDGE, width=3)
    try:
        logo = Image.open(LOGO).convert("RGB").resize((150, 150), Image.LANCZOS)
        mask = Image.new("L", (150, 150), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, 150, 150), radius=30, fill=255)
        img.paste(logo, (pad + 36, top + 34), mask)
    except OSError:
        pass
    d.text((pad + 215, top + 50), "X Neighbours · Period Report", font=xn.font(40), fill=CREAM)
    d.text((pad + 215, top + 108), model["title"], font=xn.font(44), fill=AMBER)

    new_faces = stats.get("new_faces")
    people_label = "People" if new_faces is None else f"People ({new_faces} new)"
    good = (
        f"{stats['good_active']}/{stats['good_total']}"
        if stats.get("good_active") is not None else "–"
    )
    cells = [
        (f"{stats['posts']:,}", "Posts"),
        (f"{stats['replies_back']:,}", "Replies back"),
        (f"{stats['likes']:,}", "Likes"),
        (f"{stats['reposts']:,}", "Reposts"),
        (f"{stats['people']:,}", people_label),
        (good, "Good neighbours"),
    ]
    col_w = (WIDTH - 2 * pad - 60) // 3
    for index, (value, caption) in enumerate(cells):
        cx = pad + 30 + col_w * (index % 3) + col_w // 2
        y = top + 215 + (index // 3) * 150
        _center(d, cx, y, value, xn.font(84), AMBER)
        _center(d, cx, y + 98, caption, xn.font(30, bold=False), CREAM)
    waiting = stats["needs_reply"]
    text = (xn.counted(waiting, "reply needs an answer", "replies need an answer")
            if waiting else "No replies waiting on you")
    pill_font = xn.font(36)
    pill_w = _text_w(d, text, pill_font) + 100
    px0 = (WIDTH - pill_w) / 2
    d.rounded_rectangle((px0, bottom - 100, px0 + pill_w, bottom - 30), radius=35,
                        fill=PILL if waiting else EDGE)
    _center(d, WIDTH / 2, bottom - 100 + 15, text, pill_font, CREAM)

    # Four function tiles.
    tile_w, tile_h, gap = (WIDTH - 2 * pad - 24) // 2, 470, 24
    y0 = bottom + 28
    locked_text = {"newsletter": LOCKED_NEWSLETTER, "honor": LOCKED_HONOR, "picture": "Ask me to make one", "period": "Page not ready"}
    for index, (key, icon_name, title) in enumerate(TILES):
        x = pad + (index % 2) * (tile_w + gap)
        y = y0 + (index // 2) * (tile_h + gap)
        d.rounded_rectangle((x, y, x + tile_w, y + tile_h), radius=34, fill=CARD, outline=EDGE, width=3)
        open_ = links.get(key, True)
        icon = _icon(icon_name, 250, dim=not open_)
        img.paste(icon, (x + (tile_w - 250) // 2, y + 12), icon)
        fnt = xn.font(40)
        lines = _wrap(d, title, fnt, tile_w - 60)
        ty = y + 268
        for line in lines:
            _center(d, x + tile_w / 2, ty, line, fnt, CREAM if open_ else MUTED)
            ty += 50
        tail_y = y + tile_h - 76
        if open_:
            _center(d, x + tile_w / 2, tail_y, "Open ›", xn.font(34, bold=False), AMBER)
        else:
            _center(d, x + tile_w / 2, tail_y, locked_text[key], xn.font(28, bold=False), MUTED)

    # Quick row.
    row_y = y0 + 2 * tile_h + gap + 40
    slot = (WIDTH - 2 * pad) // len(QUICK)
    for index, (_key, icon_name, caption) in enumerate(QUICK):
        cx = pad + slot * index + slot // 2
        d.ellipse((cx - 62, row_y, cx + 62, row_y + 124), fill=CARD, outline=EDGE, width=3)
        glyph = _icon(icon_name, 84)
        img.paste(glyph, (cx - 42, row_y + 20), glyph)
        _center(d, cx, row_y + 142, caption, xn.font(28, bold=False), CREAM)
    _center(d, WIDTH / 2, row_y + 215, model.get("footer") or FOOTER, xn.font(28, bold=False), MUTED)
    img = img.crop((0, 0, WIDTH, row_y + 280))
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    img.save(out_path, optimize=True)
    return out_path


# ---------- chat text ----------

def link(label, url):
    return f"[{label}]({url})" if url else label


def build_text(model, urls):
    """The chat message. Same order as the picture: card, four tiles, quick row."""
    stats = model["stats"]
    period = urls.get("period")
    newsletter = urls.get("newsletter")
    lines = [
        f"**{xn.PERIOD_REPORT} · {model['title']}**",
        model["fallback_line"],
        "",
        f"{EMOJI['period']} {link(xn.PERIOD_REPORT, period)} · "
        + (f"{EMOJI['newsletter']} {link(xn.GOOD_NEIGHBOURS_NEWSLETTER, newsletter)}"
           if newsletter else f"{EMOJI['newsletter']} {xn.GOOD_NEIGHBOURS_NEWSLETTER} ({LOCKED_NEWSLETTER.lower()})"),
        f"{EMOJI['picture']} {link(xn.NEIGHBOURS_PICTURE_DAY, urls.get('picture'))} · "
        + (f"{EMOJI['honor']} {link(xn.COMMUNITY_HONOR_ROLL, urls.get('honor'))}"
           if urls.get("honor") else f"{EMOJI['honor']} {xn.COMMUNITY_HONOR_ROLL} ({LOCKED_HONOR.lower()})"),
        "",
    ]
    quick = []
    if period:
        quick.append(f"{EMOJI['replies']} {link('Replies', period)}")
        quick.append(f"{EMOJI['fans']} {link('Top fans', period)}")
    if newsletter:
        quick.append(f"{EMOJI['list']} {link('Edit list', newsletter)}")
    if model.get("thank_intent"):
        quick.append(f"{EMOJI['post']} {link('Post it', model['thank_intent'])}")
    if quick:
        lines.append(" · ".join(quick))
    lines.append(model.get("footer") or FOOTER)
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build the chat report message and its card.")
    parser.add_argument("--hub", required=True, help="report_<window>_hub.json")
    parser.add_argument("--out", required=True, help="folder for the card PNG")
    parser.add_argument("--period-url", required=True)
    parser.add_argument("--newsletter-url")
    parser.add_argument("--picture-url")
    parser.add_argument("--honor-url")
    parser.add_argument("--no-image", action="store_true")
    args = parser.parse_args(argv)
    with open(args.hub, encoding="utf-8") as fh:
        model = json.load(fh)
    urls = {
        "period": args.period_url,
        "newsletter": args.newsletter_url,
        "picture": args.picture_url,
        "honor": args.honor_url,
    }
    images = []
    if not args.no_image:
        name = os.path.basename(args.hub).replace("_hub.json", "") + "_card.png"
        path = os.path.join(args.out, name)
        render_card(model, path, links={key: bool(url) for key, url in urls.items()})
        images.append(path)
    print(json.dumps({
        "text": build_text(model, urls),
        "images": images,
        "fallback_line": model["fallback_line"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
