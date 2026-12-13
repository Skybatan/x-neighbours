#!/usr/bin/env python3
"""Special Badge renderer for X Neighbours v4: Lawrence's "My Special X Neighbour" card.

Reproduces the reference badge (https://x.com/SkyXFunNext/status/2125417442251817207/photo/1),
a square 1080x1080 card:
  - warm parchment background, lighter cream glow in the centre, deeper tan at the edges,
    a thin warm-orange rounded frame near the edge, and a soft taupe panel behind the portrait;
  - title "MY SPECIAL X NEIGHBOUR" in dark-brown small caps (bigger first letter per word);
  - a gold divider: two thin lines with diamond ends and a small gold heart in the middle;
  - a gold peaked roof with a lighter left slope, a small cream heart, and a brown-capped
    chimney on the right, over a brown eave bar;
  - the neighbour's round profile picture in a gold medallion ring (gold, pale cream, beige);
  - a soft name band with a small gold house and heart on each side, the display name in a
    big bold dark-brown serif, and the @handle below in a muted brown sans;
  - the credit "from @<owner username>" centred near the bottom in muted brown.
Never draws the official X logo.

Needs only Python 3.8+ and Pillow (pip install pillow). No X calls: the caller passes the
profile picture URL (or a local file path). Fonts are bundled in fonts/ (SIL OFL 1.1).

Input JSON:
  {
    "owner": {"username": "SkyXFunNext", "name": "SkybatanX"},
    "neighbour": {"username": "ArthurHenryy", "name": "Arthur", "avatar": "https://.../a.jpg"},
    "title": "My Special X Neighbour"
  }
"avatar" and "name" are optional (a missing or failed avatar becomes a clean initials circle;
without a name the @handle stands alone as the big line). "title" is optional and defaults
to "My Special X Neighbour"; change it only when the owner asks.

Usage:
  python3 render_special_badge.py --input badge.json --output badge.png [--width 1080]
  python3 render_special_badge.py --self-test
Exit code 0 only when a valid PNG was written.
"""
import argparse
import json
import math
import os
import sys
import tempfile
import urllib.request

try:
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
except ImportError:  # pragma: no cover
    sys.stderr.write("Pillow is required: pip install pillow\n")
    sys.exit(2)

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts")
BASE = 1080          # the reference is 1080x1080; everything is laid out at 2x and scaled
SS = 2
DEFAULT_TITLE = "My Special X Neighbour"

# Palette sampled from the reference picture.
BG_GLOW = (243, 230, 206)        # centre glow
BG_MID = (236, 213, 185)
BG_EDGE = (226, 192, 152)        # corners and edges
FRAME = (223, 196, 155)          # thin rounded outer frame (soft tan)
PANEL = (222, 208, 181)          # soft panel behind the portrait
INK = (52, 28, 10)               # title and display name
HANDLE_INK = (92, 64, 36)        # @handle
CREDIT_INK = (116, 90, 60)       # "from @owner"
GOLD = (214, 162, 60)            # divider, roof, ring
GOLD_LIGHT = (246, 222, 150)     # highlight on the ring and left roof slope
GOLD_PALE = (236, 206, 128)
RING_DARK = (146, 96, 32)
RING_CREAM = (253, 244, 222)
RING_BEIGE = (194, 170, 130)
BROWN = (150, 100, 37)           # eave bar and chimney cap
HEART_CREAM = (252, 240, 214)
HOUSE_ICON = (226, 190, 122)
BAND = (240, 226, 200)
SPARK = (250, 226, 160)

SERIF_SC = [os.path.join(FONT_DIR, "CormorantSC-SemiBold.ttf"),
            "/usr/share/fonts/truetype/sand-box/google/Cormorant SC/CormorantSC-SemiBold.ttf"]
SERIF_DISPLAY = [os.path.join(FONT_DIR, "DMSerifDisplay-Regular.ttf"),
                 "/usr/share/fonts/truetype/sand-box/google/DM Serif Display/DMSerifDisplay-Regular.ttf",
                 "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
                 "C:/Windows/Fonts/georgiab.ttf"]
SANS = [os.path.join(FONT_DIR, "Poppins-Regular.ttf"),
        "/usr/share/fonts/truetype/sand-box/google/Poppins/Poppins-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "C:/Windows/Fonts/arial.ttf"]
SERIF_SC_FALLBACK = ["/System/Library/Fonts/Supplemental/Bodoni 72 Smallcaps Book.ttf"] + SERIF_DISPLAY
CJK_FONTS = (
    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "C:/Windows/Fonts/msyh.ttc",
)


# ---------------------------------------------------------------- fonts and text
def _truetype(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return None


def load_font(paths, size):
    for path in paths:
        face = _truetype(path, size)
        if face is not None:
            return face
    try:
        return ImageFont.load_default(size)
    except TypeError:  # old Pillow: fixed-size bitmap font
        return ImageFont.load_default()


class Label:
    """One text style: primary font plus a CJK fallback; unsupported characters are dropped."""

    def __init__(self, paths, size, fallback=None):
        self.size = max(6, int(size))
        self.primary = load_font(paths + (fallback or []), self.size)
        self.cjk = None
        for path in CJK_FONTS:
            self.cjk = _truetype(path, self.size)
            if self.cjk is not None:
                break
        self._cover = {}

    def _covers(self, face, char):
        key = (id(face), char)
        if key not in self._cover:
            try:
                a = Image.new("L", (self.size * 3, self.size * 3), 0)
                b = Image.new("L", (self.size * 3, self.size * 3), 0)
                ImageDraw.Draw(a).text((2, 2), char, font=face, fill=255)
                ImageDraw.Draw(b).text((2, 2), "\ue123", font=face, fill=255)
                ink_a = a.getbbox()
                self._cover[key] = bool(ink_a) and ImageChops.difference(a, b).getbbox() is not None
            except Exception:
                self._cover[key] = True
        return self._cover[key]

    def _face_for(self, char):
        if char.isspace() or self._covers(self.primary, char):
            return self.primary
        if self.cjk is not None and self._covers(self.cjk, char):
            return self.cjk
        return None

    def clean(self, text):
        return "".join(ch for ch in str(text) if self._face_for(ch) is not None)

    def width(self, text, tracking=0):
        total = 0
        for ch in text:
            face = self._face_for(ch) or self.primary
            total += face.getlength(ch) + tracking
        return max(0, total - tracking) if text else 0

    def fit(self, text, limit, tracking=0):
        if self.width(text, tracking) <= limit:
            return text
        ell = "\u2026"
        while text and self.width(text + ell, tracking) > limit:
            text = text[:-1]
        return (text.rstrip() + ell) if text else ell

    def draw(self, draw, x, y, text, fill, tracking=0):
        cursor = x
        for ch in text:
            face = self._face_for(ch) or self.primary
            draw.text((cursor, y), ch, font=face, fill=fill)
            cursor += face.getlength(ch) + tracking

    def draw_centered(self, draw, cx, top, text, fill, tracking=0):
        """Draw centred on cx with the ink top at 'top'."""
        face = self._face_for(text[0]) if text else self.primary
        try:
            bbox = (face or self.primary).getbbox(text)
        except Exception:
            bbox = (0, 0, 0, 0)
        self.draw(draw, cx - self.width(text, tracking) / 2, top - bbox[1], text, fill, tracking)
        return bbox[3] - bbox[1]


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
    """Clean fallback: a warm gold-brown circle with the initials."""
    img = Image.new("RGBA", (size, size), (176, 128, 70, 255))
    draw = ImageDraw.Draw(img)
    label = Label(SERIF_DISPLAY, int(size * 0.40))
    text = label.clean(_initials(user)) or "?"
    w = label.width(text)
    label.draw_centered(draw, size / 2, size * 0.30, text, (255, 246, 228, 255))
    return img


def download_avatar(src, cache_dir):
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


def load_avatar(user, size, cache_dir):
    """Square RGBA avatar size x size (not yet masked). Any failure gives initials."""
    src = str(user.get("avatar") or "").strip()
    img = None
    try:
        if src.startswith(("http://", "https://")):
            cached = download_avatar(src, cache_dir)
            if cached:
                img = Image.open(cached).convert("RGBA")
        elif src and os.path.isfile(src):
            img = Image.open(src).convert("RGBA")
    except Exception:
        img = None
    if img is None:
        img = initials_avatar(user, size)
    side = min(img.size)
    left = (img.width - side) // 2
    top = (img.height - side) // 2
    img = img.crop((left, top, left + side, top + side)).resize((size, size), Image.LANCZOS)
    base = Image.new("RGBA", img.size, (255, 255, 255, 255))
    base.alpha_composite(img)
    return base


# ---------------------------------------------------------------- shapes
def heart_points(cx, cy, w, h, steps=80):
    pts = []
    for i in range(steps):
        t = 2 * math.pi * i / steps
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * w / 32.0, cy - y * h / 30.0 + h * 0.05))
    return pts


def draw_heart(draw, cx, cy, w, h, fill):
    draw.polygon(heart_points(cx, cy, w, h), fill=fill)


def diamond(draw, cx, cy, r, fill):
    draw.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=fill)


def sparkle(draw, cx, cy, r, fill):
    k = r * 0.28
    draw.polygon([(cx, cy - r), (cx + k, cy - k), (cx + r, cy), (cx + k, cy + k),
                  (cx, cy + r), (cx - k, cy + k), (cx - r, cy), (cx - k, cy - k)], fill=fill)


def background(n):
    """Warm parchment with a soft cream glow in the centre."""
    small = 180
    img = Image.new("RGB", (small, small))
    px = img.load()
    for y in range(small):
        for x in range(small):
            dx = (x + 0.5) / small - 0.5
            dy = (y + 0.5) / small - 0.47
            d = min(1.0, math.sqrt(dx * dx + dy * dy) / 0.70)
            if d < 0.45:
                t = d / 0.45
                col = tuple(BG_GLOW[i] + (BG_MID[i] - BG_GLOW[i]) * t for i in range(3))
            else:
                t = ((d - 0.45) / 0.55) ** 1.2
                col = tuple(BG_MID[i] + (BG_EDGE[i] - BG_MID[i]) * t for i in range(3))
            # slightly warmer toward the bottom corners
            warm = max(0.0, (y / small - 0.6)) * 0.25
            col = (col[0], col[1] - 10 * warm, col[2] - 18 * warm)
            px[x, y] = tuple(int(round(c)) for c in col)
    return img.resize((n, n), Image.BICUBIC)


def house_icon(draw, cx, top, w, h, fill, door):
    """Small solid house: peaked roof with slight eaves, straight walls, pale door."""
    roof_h = h * 0.34
    over = w * 0.06
    draw.polygon([(cx - w / 2 - over, top + roof_h), (cx, top), (cx + w / 2 + over, top + roof_h)], fill=fill)
    draw.rectangle((cx - w / 2, top + roof_h - 1, cx + w / 2, top + h), fill=fill)
    dw = w * 0.24
    draw.rectangle((cx - dw / 2, top + h - h * 0.36, cx + dw / 2, top + h), fill=door)


# ---------------------------------------------------------------- render
def render(data, output, width=1080, cache_dir=None):
    owner = data.get("owner") or {}
    neighbour = data.get("neighbour") or (data.get("neighbours") or [{}])[0] or {}
    owner_username = str(owner.get("username") or "").lstrip("@")
    username = str(neighbour.get("username") or "").lstrip("@")
    name = " ".join(str(neighbour.get("name") or "").split())
    title = " ".join(str(data.get("title") or DEFAULT_TITLE).split()) or DEFAULT_TITLE
    cache_dir = cache_dir or tempfile.mkdtemp(prefix="special-badge-")
    os.makedirs(cache_dir, exist_ok=True)

    n = BASE * SS

    def s(v):
        return v * SS

    canvas = background(n).convert("RGBA")
    draw = ImageDraw.Draw(canvas, "RGBA")

    # Soft taupe panel behind the portrait (x 180..900, y 168..~990, fades at the bottom).
    panel = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel)
    pd.rectangle((s(180), s(168), s(900), s(900)), fill=PANEL + (150,))
    fade = Image.new("L", (n, n), 255)
    fd = ImageDraw.Draw(fade)
    for y in range(int(s(880)), int(s(995))):
        a = int(255 * max(0.0, 1 - (y - s(880)) / (s(995) - s(880))))
        fd.line((0, y, n, y), fill=a)
    fd.rectangle((0, int(s(995)), n, n), fill=0)
    panel.putalpha(ImageChops.multiply(panel.getchannel("A"), fade))
    canvas.alpha_composite(panel)

    # Thin rounded outer frame.
    draw.rounded_rectangle((s(29), s(29), s(1051), s(1051)), radius=s(34), outline=FRAME + (255,), width=int(s(3)))

    # Small sparkles.
    for x, y, r in ((212, 176, 7), (868, 176, 7), (160, 806, 6), (922, 806, 6),
                    (163, 975, 6), (915, 975, 6), (212, 812, 4), (872, 812, 4)):
        sparkle(draw, s(x), s(y), s(r), SPARK + (200,))

    # Title (small caps).
    t_label = Label(SERIF_SC, s(50), fallback=SERIF_SC_FALLBACK)
    t_text = t_label.clean(title)
    tracking = s(4)
    t_text = t_label.fit(t_text, s(860), tracking)
    t_label.draw_centered(draw, s(540), s(63), t_text, INK + (255,), tracking)

    # Gold divider with diamond ends and a heart in the middle.
    dy = s(122)
    lw = max(1, int(s(2.5)))
    draw.line((s(347), dy, s(512), dy), fill=GOLD + (255,), width=lw)
    draw.line((s(568), dy, s(733), dy), fill=GOLD + (255,), width=lw)
    diamond(draw, s(340), dy, s(6.5), GOLD + (255,))
    diamond(draw, s(740), dy, s(6.5), GOLD + (255,))
    draw_heart(draw, s(540), dy + s(1), s(24), s(21), GOLD + (255,))

    # Roof: chimney first (behind), then the gold roof, lighter left slope, heart, eave bar.
    draw.rectangle((s(657), s(204), s(717), s(262)), fill=GOLD + (255,))
    draw.rounded_rectangle((s(653), s(198), s(720), s(212)), radius=s(4), fill=BROWN + (255,))
    peak = (s(540), s(186))
    draw.polygon([(s(292), s(267)), peak, (s(788), s(267))], fill=GOLD + (255,))
    draw.polygon([(s(318), s(262)), (s(540), s(193)), (s(540), s(206)), (s(330), s(262))], fill=GOLD_PALE + (230,))
    draw_heart(draw, s(540), s(226), s(30), s(27), HEART_CREAM + (255,))
    draw.rounded_rectangle((s(264), s(267), s(816), s(284)), radius=s(7), fill=BROWN + (255,))

    # Gold medallion ring.
    cx, cy = s(540), s(528)
    def circle(r, fill=None, outline=None, w=1):
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill, outline=outline, width=int(w))
    circle(s(262), fill=RING_DARK + (255,))
    circle(s(260), fill=GOLD + (255,))
    circle(s(253), fill=GOLD_LIGHT + (255,))
    circle(s(249), fill=GOLD + (255,))
    circle(s(246), fill=RING_CREAM + (255,))
    circle(s(242), fill=RING_BEIGE + (255,))
    avatar_r = int(s(230))

    avatar = load_avatar(neighbour, avatar_r * 2, cache_dir)
    mask = Image.new("L", avatar.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, avatar.size[0] - 1, avatar.size[1] - 1), fill=255)
    canvas.paste(avatar, (int(cx - avatar_r), int(cy - avatar_r)), mask)
    draw = ImageDraw.Draw(canvas, "RGBA")

    # Name band with a small house and heart on each side.
    band = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    bd.rounded_rectangle((s(92), s(822), s(988), s(888)), radius=s(6), fill=BAND + (255,))
    alpha = band.getchannel("A").filter(ImageFilter.GaussianBlur(s(4))).point(lambda v: int(v * 0.55))
    band = Image.new("RGBA", (n, n), BAND + (255,))
    band.putalpha(alpha)
    canvas.alpha_composite(band)
    draw = ImageDraw.Draw(canvas, "RGBA")
    for hx in (119, 960):
        house_icon(draw, s(hx), s(834), s(52), s(53), HOUSE_ICON + (235,), BAND + (255,))
    for hx in (168, 912):
        draw_heart(draw, s(hx), s(836), s(13), s(12), HOUSE_ICON + (200,))

    # Display name and @handle.
    handle = "@" + username if username else ""
    if name:
        n_label = Label(SERIF_DISPLAY, s(92))
        n_text = n_label.fit(n_label.clean(name), s(720))
        n_label.draw_centered(draw, s(540), s(826), n_text, INK + (255,))
        if handle:
            h_label = Label(SANS, s(32))
            h_text = h_label.fit(h_label.clean(handle), s(720))
            h_label.draw_centered(draw, s(540), s(914), h_text, HANDLE_INK + (255,))
    elif handle:
        n_label = Label(SERIF_DISPLAY, s(80))
        n_text = n_label.fit(n_label.clean(handle), s(720))
        n_label.draw_centered(draw, s(540), s(850), n_text, INK + (255,))

    # Credit.
    if owner_username:
        c_label = Label(SANS, s(23))
        c_text = c_label.clean("from @" + owner_username)
        c_label.draw_centered(draw, s(540), s(1009), c_text, CREDIT_INK + (255,))

    out = canvas.convert("RGB").resize((int(width), int(width)), Image.LANCZOS)
    out.save(output, format="PNG", optimize=True)
    return out.size


def verify_png(path, width):
    with Image.open(path) as img:
        img.verify()
    with Image.open(path) as img:
        if img.format != "PNG" or img.size != (width, width):
            raise AssertionError("unexpected picture %s %s" % (img.format, img.size))
        corner = img.convert("RGB").getpixel((60 * width // 1080, 500 * width // 1080))
        if corner[0] < 180 or corner[2] > corner[0]:
            raise AssertionError("background is not warm parchment: %r" % (corner,))
        title_ink = img.convert("L").crop((int(width * .2), int(width * .05), int(width * .8), int(width * .095)))
        if title_ink.getextrema()[0] > 90:
            raise AssertionError("title is missing")


def self_test():
    """Synthetic data, no network: normal, missing avatar, long name, CJK name, no name."""
    tmp = tempfile.mkdtemp(prefix="special-badge-selftest-")
    av = Image.new("RGB", (300, 300), (70, 50, 130))
    ImageDraw.Draw(av).ellipse((90, 60, 210, 200), fill=(240, 220, 200))
    av_path = os.path.join(tmp, "avatar.png")
    av.save(av_path)
    cases = [
        {"owner": {"username": "SkyXFunNext"}, "neighbour": {"username": "ArthurHenryy", "name": "Arthur", "avatar": av_path}},
        {"owner": {"username": "SkyXFunNext"}, "neighbour": {"username": "broken", "name": "Broken Pic", "avatar": "/nonexistent.png"}},
        {"owner": {"username": "owner"}, "neighbour": {"username": "long", "name": "A very long display name that must fit"}},
        {"owner": {"username": "owner"}, "neighbour": {"username": "cjk", "name": "\u6768\u6587\u5f3a", "avatar": av_path}},
        {"owner": {"username": "owner"}, "neighbour": {"username": "noname"}},
        {"owner": {"username": "owner"}, "neighbour": {"username": "titled", "name": "Titled"}, "title": "Best Neighbour"},
    ]
    for i, data in enumerate(cases):
        out = os.path.join(tmp, "badge-%d.png" % i)
        render(data, out, width=1080, cache_dir=tmp)
        verify_png(out, 1080)
    render(cases[0], os.path.join(tmp, "badge-small.png"), width=600, cache_dir=tmp)
    verify_png(os.path.join(tmp, "badge-small.png"), 600)
    print("self-test OK: %d badges + small size rendered; sample %s" % (len(cases), os.path.join(tmp, "badge-0.png")))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Render the X Neighbours Special Badge card.")
    parser.add_argument("--input", help="JSON file (see the module docstring)")
    parser.add_argument("--output", help="PNG path to write")
    parser.add_argument("--width", type=int, default=1080, help="picture width and height in px (default 1080)")
    parser.add_argument("--cache-dir", help="folder for the downloaded avatar (default: a temp folder)")
    parser.add_argument("--self-test", action="store_true", help="render synthetic data and check the PNG")
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.input or not args.output:
        parser.error("--input and --output are required (or use --self-test)")
    with open(args.input, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    render(data, args.output, width=args.width, cache_dir=args.cache_dir)
    verify_png(args.output, args.width)
    print("wrote %s" % args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
