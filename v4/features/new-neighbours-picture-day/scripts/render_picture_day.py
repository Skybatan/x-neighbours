#!/usr/bin/env python3
"""Picture Day renderer for X Neighbours v4: the classic circle-and-house picture.

Dark deep-navy radial background, thin concentric periwinkle rings, the owner in the
centre, and every neighbour's round avatar tucked inside a peaked-roof house outline.
Under each house: display name (bold) and @handle (smaller, muted). No rank badges.
Bottom-right credit: "X Neighbours · by <owner name> (@<owner username>)".
Never draws the official X logo.

Needs only Python 3.8+ and Pillow (pip install pillow). No X calls: the caller passes
profile picture URLs (or local file paths) in the input file.

Input JSON (neighbours in rank order, closest to the owner first):
  {
    "owner": {"username": "SkyXFunNext", "name": "SkybatanX", "avatar": "https://.../x.jpg"},
    "subtitle": "Top neighbours, Dec 6 - Dec 13, 2026",
    "rings": 3,
    "neighbours": [{"username": "alice", "name": "Alice Chen", "avatar": "https://.../a.jpg"}]
  }
"avatar" is optional everywhere (URL or local path). A missing or failed avatar becomes a
clean initials circle. "name" is optional (the @handle then stands alone). "subtitle" and
"rings" are optional (rings is clamped to what the neighbour count needs, 1 to 3).

Usage:
  python3 render_picture_day.py --input picture.json --output picture.png [--width 1200]
  python3 render_picture_day.py --self-test
Exit code 0 only when a valid PNG was written.
"""
import argparse
import concurrent.futures
import json
import math
import os
import sys
import tempfile
import unicodedata
import urllib.request

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # pragma: no cover
    sys.stderr.write("Pillow is required: pip install pillow\n")
    sys.exit(2)

# Palette: classic Picture Day (dark navy + cool periwinkle).
BG_CENTER = (0x0D, 0x14, 0x38)      # #0d1438
BG_CORNER = (0x07, 0x0A, 0x1C)      # #070a1c
ORBIT = (130, 150, 230, 80)         # thin concentric rings
HOUSE_NEAR = (126, 160, 255, 255)   # owner and first ring
HOUSE_FAR = (96, 118, 205, 255)     # outer rings
PILL_BG = (5, 8, 25, 150)
NAME_FILL = (255, 255, 255, 255)    # bold white
HANDLE_FILL = (160, 175, 215, 255)  # muted grey-blue
TITLE_FILL = (255, 255, 255, 255)
SUBTITLE_FILL = (160, 175, 215, 255)
CREDIT_FILL = (125, 138, 180, 215)  # subtle watermark

FONTS = (
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
    ("/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf", "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"),
    ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf"),
    ("/Library/Fonts/Arial Bold.ttf", "/Library/Fonts/Arial.ttf"),
    ("C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf"),
)
CJK_FONTS = (
    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/AppleSDGothicNeo.ttc",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/malgun.ttf",
)
SUPERSAMPLE = 2


# ---------------------------------------------------------------- fonts and text
def _truetype(path, size):
    try:
        return ImageFont.truetype(path, size)
    except (OSError, ValueError):
        return None


def load_font(size, bold=True):
    for bold_path, regular_path in FONTS:
        for path in ((bold_path, regular_path) if bold else (regular_path, bold_path)):
            if os.path.exists(path):
                face = _truetype(path, size)
                if face is not None:
                    return face
    try:
        return ImageFont.load_default(size)
    except TypeError:  # old Pillow: fixed-size bitmap font
        return ImageFont.load_default()


def load_cjk_font(size):
    for path in CJK_FONTS:
        if os.path.exists(path):
            face = _truetype(path, size)
            if face is not None:
                return face
    return None


def _ink(face, char):
    size = max(8, int(getattr(face, "size", 16) or 16))
    image = Image.new("L", (size * 3, size * 2), 0)
    try:
        ImageDraw.Draw(image).text((1, 1), char, font=face, fill=255)
    except (OSError, ValueError):
        return b""
    return image.tobytes()


class Label:
    """One text size: primary font, CJK fallback, characters no font can draw are dropped."""

    def __init__(self, size, bold=True):
        self.size = max(8, int(size))
        self.primary = load_font(self.size, bold)
        self.cjk = load_cjk_font(self.size)
        self._notdef = {}
        self._cache = {}

    def _covers(self, face, char):
        key = (id(face), char)
        if key in self._cache:
            return self._cache[key]
        if char.isspace() or unicodedata.category(char) in ("Mn", "Me", "Mc", "Cf", "Cc"):
            ok = True
        else:
            if id(face) not in self._notdef:
                self._notdef[id(face)] = _ink(face, "\uffff")
            ok = _ink(face, char) != self._notdef[id(face)]
        self._cache[key] = ok
        return ok

    def _face_for(self, char):
        if self._covers(self.primary, char):
            return self.primary
        if self.cjk is not None and self._covers(self.cjk, char):
            return self.cjk
        return None

    def clean(self, text):
        text = "".join(ch for ch in str(text or "").replace("\n", " ").replace("\r", " ")
                       if self._face_for(ch) is not None)
        return " ".join(text.split())

    def width(self, text):
        total = 0.0
        for ch in text:
            face = self._face_for(ch)
            if face is not None:
                total += face.getlength(ch)
        return total

    def fit(self, text, limit):
        """Drop undrawable characters, then shorten with an ellipsis to fit limit pixels."""
        text = self.clean(text)
        if not text or limit <= 0:
            return ""
        if self.width(text) <= limit:
            return text
        ellipsis = "…" if self._face_for("…") is not None else "."
        while text:
            text = text[:-1].rstrip()
            if text and self.width(text + ellipsis) <= limit:
                return text + ellipsis
        return ""

    def draw(self, draw, x, y, text, fill):
        cursor = x
        for ch in text:
            face = self._face_for(ch)
            if face is None:
                continue
            draw.text((cursor, y), ch, font=face, fill=fill)
            cursor += face.getlength(ch)


# ---------------------------------------------------------------- avatars
def _initials(user):
    name = " ".join(str(user.get("name") or "").split())
    words = [w for w in name.replace("@", " ").split() if w[:1].isalnum()]
    if len(words) >= 2:
        return (words[0][0] + words[1][0]).upper()
    if words:
        return words[0][:1].upper() if ord(words[0][0]) > 0x2E80 else words[0][:2].upper()
    username = str(user.get("username") or "?").lstrip("@")
    return (username[:2] or "?").upper()


def initials_avatar(user, size):
    """Clean fallback: a soft blue circle with the initials."""
    seed = sum(ord(c) for c in str(user.get("username") or "?"))
    hue = [(58, 74, 140), (46, 96, 150), (72, 70, 150), (40, 110, 140), (88, 80, 160)][seed % 5]
    big = size * 2
    img = Image.new("RGBA", (big, big), hue + (255,))
    draw = ImageDraw.Draw(img)
    label = Label(int(big * 0.42), bold=True)
    text = label.clean(_initials(user))
    if not text:
        text = label.clean(str(user.get("username") or "?").lstrip("@")[:2].upper()) or "?"
    face = label._face_for(text[0]) or label.primary
    left, top, right, bottom = draw.textbbox((0, 0), text, font=face)
    label.draw(draw, (big - label.width(text)) / 2, (big - (bottom - top)) / 2 - top, text, (232, 238, 255, 255))
    return img


def download_avatar(user, cache_dir):
    """Download a remote avatar into the cache (once). Returns the cached path or None."""
    src = str(user.get("avatar") or "").strip()
    if not src.startswith(("http://", "https://")):
        return None
    try:
        remote = src.replace("_normal.", "_400x400.")
        name = "".join(c if c.isalnum() else "_" for c in remote)[-120:]
        cached = os.path.join(cache_dir, name)
        if not os.path.exists(cached):
            req = urllib.request.Request(remote, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                blob = resp.read(8 * 1024 * 1024)
            with open(cached + ".part", "wb") as fh:
                fh.write(blob)
            os.replace(cached + ".part", cached)
        return cached
    except Exception:
        return None


def prefetch_avatars(users, cache_dir):
    """Download every remote avatar in parallel (8 at a time); failures just fall back later."""
    remote = [u for u in users if str(u.get("avatar") or "").startswith(("http://", "https://"))]
    if remote:
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(lambda u: download_avatar(u, cache_dir), remote))


def load_avatar(user, size, cache_dir):
    """A round RGBA avatar of size x size. Any failure gives the initials circle."""
    src = str(user.get("avatar") or "").strip()
    img = None
    try:
        if src.startswith(("http://", "https://")):
            cached = download_avatar(user, cache_dir)
            if cached:
                img = Image.open(cached).convert("RGBA")
        elif src and os.path.isfile(src):
            img = Image.open(src).convert("RGBA")
    except Exception:
        img = None
    if img is None:
        img = initials_avatar(user, size)
    side = min(img.size)
    img = img.crop(((img.width - side) // 2, (img.height - side) // 2,
                    (img.width + side) // 2, (img.height + side) // 2))
    img = img.resize((size * 2, size * 2), Image.LANCZOS)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, img.width - 1, img.height - 1), fill=255)
    img.putalpha(mask)
    return img.resize((size, size), Image.LANCZOS)


# ---------------------------------------------------------------- layout
def layout_for_count(count, rings):
    """Fewer, larger rings when only a few neighbours showed up (1 to 3 rings)."""
    rings = max(1, min(int(rings), 3))
    if count <= 0:
        return {"cy": 0.52, "centre": 0.30, "per_ring": [], "radius": [], "size": [], "name_width": []}
    if count <= 8 or rings == 1:
        return {"cy": 0.56, "centre": 0.26 if count <= 3 else 0.22, "per_ring": [8],
                "radius": [0.36 if count <= 4 else 0.34],
                "size": [0.16 if count <= 3 else 0.13 if count <= 5 else 0.11], "name_width": [1.8]}
    if count <= 22 or rings == 2:
        return {"cy": 0.55, "centre": 0.18, "per_ring": [8, 14], "radius": [0.24, 0.40],
                "size": [0.105, 0.078], "name_width": [1.55, 1.4]}
    return {"cy": 0.535, "centre": 0.165, "per_ring": [8, 14, 20], "radius": [0.19, 0.30, 0.395],
            "size": [0.085, 0.064, 0.05], "name_width": [1.45, 1.45, 1.45]}


def draw_house_frame(draw, x, y, size, color, width, gap, roof=0.32):
    """Thin house outline round an avatar: vertical walls, flat base, peaked roof with
    overhanging eaves. No chimney, no door."""
    half = size / 2 + gap
    eave = y - size * 0.18
    peak = y - half - size * roof
    overhang = half + size * 0.10
    walls = [(x - half, eave), (x - half, y + half), (x + half, y + half), (x + half, eave)]
    draw.line(walls, fill=color, width=int(width), joint="curve")
    draw.line([(x - overhang, eave + size * 0.06), (x, peak), (x + overhang, eave + size * 0.06)],
              fill=color, width=int(width), joint="curve")


def radial_background(n):
    """#0d1438 in the middle fading to #070a1c in the corners."""
    grad = Image.radial_gradient("L")  # 0 in the centre, 255 at the edge midpoints
    big = int(n * 1.4142)
    grad = grad.resize((big, big), Image.BILINEAR)
    off = (big - n) // 2
    grad = grad.crop((off, off, off + n, off + n))
    return Image.composite(Image.new("RGB", (n, n), BG_CORNER), Image.new("RGB", (n, n), BG_CENTER), grad)


# ---------------------------------------------------------------- render
def render(data, output, width=1200, cache_dir=None):
    owner = dict(data.get("owner") or {})
    owner_username = str(owner.get("username") or "").lstrip("@")
    if not owner_username:
        raise ValueError("owner.username is required")
    neighbours = [dict(n) for n in (data.get("neighbours") or []) if str((n or {}).get("username") or "").strip()]
    rings = data.get("rings") or 3
    cache_dir = cache_dir or tempfile.mkdtemp(prefix="picture-day-avatars-")
    os.makedirs(cache_dir, exist_ok=True)
    prefetch_avatars([owner] + neighbours, cache_dir)

    scale = SUPERSAMPLE
    n = int(width) * scale
    canvas = radial_background(n).convert("RGBA")
    layout = layout_for_count(len(neighbours), rings)
    cx, cy = n // 2, int(n * layout["cy"])
    radius = [n * r for r in layout["radius"]]
    avatar_size = [int(n * s) for s in layout["size"]]

    # Thin concentric rings (blended, under everything else).
    orbit_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    odraw = ImageDraw.Draw(orbit_layer)
    for orbit in radius:
        odraw.ellipse((cx - orbit, cy - orbit, cx + orbit, cy + orbit), outline=ORBIT, width=2 * scale)
    canvas = Image.alpha_composite(canvas, orbit_layer)
    draw = ImageDraw.Draw(canvas)

    name_labels, handle_labels = [], []
    for size in avatar_size:
        px = max(12, int(size * 0.17))
        name_labels.append(Label(px, bold=True))
        handle_labels.append(Label(max(11, int(px * 0.72)), bold=False))

    captions = []
    index = 0
    rings_used = 0
    for ring_index, per in enumerate(layout["per_ring"]):
        count = min(per, max(0, len(neighbours) - index))
        if count == 0:
            break
        rings_used += 1
        size = avatar_size[ring_index]
        for slot in range(count):
            user = neighbours[index]
            index += 1
            angle = -math.pi / 2 + 2 * math.pi * slot / count + (ring_index % 2) * math.pi / count
            x = cx + radius[ring_index] * math.cos(angle)
            y = cy + radius[ring_index] * math.sin(angle)
            pad = 3 * scale
            color = HOUSE_NEAR if ring_index == 0 else HOUSE_FAR
            draw_house_frame(draw, x, y, size, color, 2 * scale, pad)
            canvas.alpha_composite(load_avatar(user, size, cache_dir), (int(x - size / 2), int(y - size / 2)))
            wedge = 2 * radius[ring_index] * math.sin(math.pi / max(count, 1))
            limit = min(size * layout["name_width"][ring_index], wedge * 0.92)
            handle = "@" + str(user["username"]).lstrip("@")
            lines = []
            shown = name_labels[ring_index].fit(user.get("name") or "", limit)
            if shown:
                lines.append((shown, name_labels[ring_index], NAME_FILL))
            tag = handle_labels[ring_index].fit(handle, limit)
            if tag:
                lines.append((tag, handle_labels[ring_index], HANDLE_FILL))
            captions.append((x, y + size / 2 + pad + 4 * scale, lines, scale))

    # Owner in the centre, slightly thicker house outline.
    centre = int(n * layout["centre"])
    draw_house_frame(draw, cx, cy, centre, HOUSE_NEAR, 5 * scale, 4 * scale, roof=0.2)
    canvas.alpha_composite(load_avatar(owner, centre, cache_dir), (cx - centre // 2, cy - centre // 2))

    # Captions: translucent pills first (blended), then the text on top.
    pill_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    pdraw = ImageDraw.Draw(pill_layer)
    boxes = []
    for x, top, lines, sc in captions:
        if not lines:
            boxes.append(None)
            continue
        gap = 2 * sc
        block = sum(l.size for _t, l, _f in lines) + gap * (len(lines) - 1)
        text_w = max(l.width(t) for t, l, _f in lines)
        box = (x - text_w / 2 - 6 * sc, top - 2 * sc, x + text_w / 2 + 6 * sc, top + block + 4 * sc)
        pdraw.rounded_rectangle(box, radius=max(1, (box[3] - box[1]) / 2), fill=PILL_BG)
        boxes.append(box)
    canvas = Image.alpha_composite(canvas, pill_layer)
    draw = ImageDraw.Draw(canvas)
    for (x, top, lines, sc), box in zip(captions, boxes):
        if box is None:
            continue
        cursor = top
        for text, label, fill in lines:
            label.draw(draw, x - label.width(text) / 2, cursor, text, fill)
            cursor += label.size + 2 * sc

    # Title and subtitle.
    title = Label(int(n * 0.032), bold=True)
    sub = Label(int(n * 0.016), bold=False)
    title_text = "@" + owner_username + "'s X Neighbours"
    while title.size > 16 and title.width(title_text) > n * 0.9:
        title = Label(title.size - 2, bold=True)
    title.draw(draw, (n - title.width(title_text)) / 2, n * 0.018, title_text, TITLE_FILL)
    subtitle = str(data.get("subtitle") or "Top neighbours").strip()
    while sub.size > 12 and sub.width(subtitle) > n * 0.9:
        sub = Label(sub.size - 1, bold=False)
    sub.draw(draw, (n - sub.width(subtitle)) / 2, n * 0.018 + title.size + 10 * scale, subtitle, SUBTITLE_FILL)

    # Bottom-right creator credit (muted watermark).
    owner_name = " ".join(str(owner.get("name") or "").split())
    credit_text = ("X Neighbours · by %s (@%s)" % (owner_name, owner_username)) if owner_name \
        else ("X Neighbours · by @%s" % owner_username)
    credit = Label(int(n * 0.0125), bold=False)
    credit_text = credit.clean(credit_text)
    credit.draw(draw, n - credit.width(credit_text) - 24 * scale, n - credit.size - 20 * scale,
                credit_text, CREDIT_FILL)

    out = canvas.convert("RGB").resize((int(width), int(width)), Image.LANCZOS)
    out.save(output, format="PNG", optimize=True)
    return rings_used, len(neighbours)


def verify_png(path, width):
    with Image.open(path) as img:
        img.verify()
    with Image.open(path) as img:
        if img.format != "PNG" or img.size != (width, width):
            raise AssertionError("unexpected picture %s %s" % (img.format, img.size))
        low, high = img.convert("L").getextrema()
        if high - low < 60:
            raise AssertionError("picture looks blank")
        corner = img.convert("RGB").getpixel((3, width // 2))
        if sum(corner) > 150:
            raise AssertionError("background is not dark navy: %r" % (corner,))


def self_test():
    """Synthetic data, no network. Several sizes, one broken avatar, long and CJK names."""
    import random
    random.seed(7)
    tmp = tempfile.mkdtemp(prefix="picture-day-selftest-")
    avatars = []
    for i in range(6):
        img = Image.new("RGB", (200, 200), (random.randint(40, 220), random.randint(40, 220), random.randint(40, 220)))
        ImageDraw.Draw(img).ellipse((50, 40, 150, 160), fill=(240, 220, 200))
        path = os.path.join(tmp, "a%d.png" % i)
        img.save(path)
        avatars.append(path)
    names = ["Alice Chen", "Bob", "A very long display name that must be truncated cleanly", "杨文强",
             "Émile Zola", "", "Maria 🎉 Lopez", "Sam"]
    ok = 0
    for count in (0, 1, 3, 5, 9, 14, 23, 40):
        neighbours = []
        for i in range(count):
            neighbours.append({"username": "user%d" % i, "name": names[i % len(names)],
                               "avatar": avatars[i % len(avatars)] if i % 5 != 4 else "/nonexistent/avatar.png"})
        data = {"owner": {"username": "SkyXFunNext", "name": "SkybatanX", "avatar": avatars[0]},
                "subtitle": "Top neighbours, Dec 6 - Dec 13, 2026", "neighbours": neighbours}
        out = os.path.join(tmp, "picture-%d.png" % count)
        rings_used, shown = render(data, out, width=1200, cache_dir=tmp)
        verify_png(out, 1200)
        if shown != count or rings_used != (0 if count == 0 else 1 if count <= 8 else 2 if count <= 22 else 3):
            raise AssertionError("count %d gave %d neighbours on %d rings" % (count, shown, rings_used))
        ok += 1
    # Owner without a display name and with no avatar at all.
    out = os.path.join(tmp, "picture-min.png")
    render({"owner": {"username": "solo"}, "neighbours": [{"username": "x"}]}, out, width=600, cache_dir=tmp)
    verify_png(out, 600)
    print("self-test OK: %d sizes + minimal input rendered; sample %s" % (ok, os.path.join(tmp, "picture-23.png")))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Render the classic X Neighbours Picture Day picture.")
    parser.add_argument("--input", help="JSON file (see the module docstring)")
    parser.add_argument("--output", help="PNG path to write")
    parser.add_argument("--width", type=int, default=1200, help="picture width and height in px (default 1200)")
    parser.add_argument("--cache-dir", help="folder for downloaded avatars (default: a temp folder)")
    parser.add_argument("--self-test", action="store_true", help="render synthetic data and check the PNG")
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.input or not args.output:
        parser.error("--input and --output are required (or use --self-test)")
    with open(args.input, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    rings_used, shown = render(data, args.output, width=args.width, cache_dir=args.cache_dir)
    verify_png(args.output, args.width)
    print("wrote %s (rings=%d, neighbours=%d)" % (args.output, rings_used, shown))
    return 0


if __name__ == "__main__":
    sys.exit(main())
