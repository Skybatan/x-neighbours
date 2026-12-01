#!/usr/bin/env python3
"""X Neighbours bot avatar: 360° turntable spin.

Front (male): dark square eyes.
Back (female): dark round eyes with small lashes.
The X sign is drawn on both faces in local (readable) coordinates so it
never appears mirrored.
"""
from __future__ import annotations

import math
import os

from PIL import Image, ImageDraw

OUT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 4  # supersample
W = 400 * S

BG = (20, 33, 61)
HOUSE = (245, 241, 232)
HOUSE_SIDE = (196, 184, 164)
HOUSE_SIDE_EDGE = (160, 148, 128)
ROOF_SIDE = (236, 228, 214)
EAVE = (176, 164, 144)
EYE = (20, 33, 61)
AMB = (255, 183, 3)
SIGN_COL = (140, 90, 40)
SMILE = (214, 140, 20)

CX = 200.0  # rotation axis, in 400-space
D = 110.0   # house depth, in 400-space
ROOF_OVERHANG = 16.0
ROOF_Z0 = -D / 2.0 - ROOF_OVERHANG
ROOF_Z1 = D / 2.0 + ROOF_OVERHANG


def rot_x(x: float, z: float, theta: float) -> float:
    return CX + (x - CX) * math.cos(theta) + z * math.sin(theta)


def rot_z(x: float, z: float, theta: float) -> float:
    return -(x - CX) * math.sin(theta) + z * math.cos(theta)


def px(x: float, z: float, theta: float) -> int:
    return int(round(rot_x(x, z, theta) * S))


def py(y: float) -> int:
    return int(round(y * S))


def poly(points_xyz: list[tuple[float, float, float]], theta: float) -> list[tuple[int, int]]:
    return [(px(x, z, theta), py(y)) for x, y, z in points_xyz]


def avg_z(points_xz: list[tuple[float, float]], theta: float) -> float:
    return sum(rot_z(x, z, theta) for x, z in points_xz) / len(points_xz)


def render_face(kind: str, blink: bool) -> Image.Image:
    """Front-view face in local coordinates. kind: 'male' or 'female'."""
    # House-colored 0-alpha so affine fringes stay warm, not dark.
    im = Image.new("RGBA", (W, W), HOUSE + (0,))
    d = ImageDraw.Draw(im)

    d.polygon(
        [(200 * S, 60 * S), (345 * S, 170 * S), (55 * S, 170 * S)],
        fill=HOUSE + (255,),
    )
    d.rounded_rectangle(
        [90 * S, 150 * S, 310 * S, 330 * S],
        radius=14 * S,
        fill=HOUSE + (255,),
    )
    d.rounded_rectangle(
        [250 * S, 250 * S, 290 * S, 330 * S],
        radius=8 * S,
        fill=BG + (255,),
    )

    left = (135, 175)
    right = (215, 175)
    if kind == "female":
        # Clearly round 48x48 circles, same centers as the square eyes.
        if blink:
            for x0, y0 in (left, right):
                d.rounded_rectangle(
                    [(x0 + 2) * S, (y0 + 20) * S, (x0 + 48) * S, (y0 + 28) * S],
                    radius=4 * S,
                    fill=EYE + (255,),
                )
        else:
            for x0, y0 in (left, right):
                d.ellipse(
                    [(x0 + 1) * S, (y0 - 1) * S, (x0 + 49) * S, (y0 + 47) * S],
                    fill=EYE + (255,),
                )
            # Minimal outer lashes: three short strokes per eye.
            lashes = [
                # left eye, outer (left) side
                (160, 198, 22, (-125, -150, -175), 13),
                # right eye, outer (right) side
                (240, 198, 22, (-55, -30, -5), 13),
            ]
            for ecx, ecy, er, angles, length in lashes:
                for ang in angles:
                    rad = math.radians(ang)
                    x0 = ecx + er * math.cos(rad)
                    y0 = ecy + er * math.sin(rad)
                    x1 = x0 + length * math.cos(rad)
                    y1 = y0 + length * math.sin(rad)
                    d.line(
                        [x0 * S, y0 * S, x1 * S, y1 * S],
                        fill=EYE + (255,),
                        width=max(int(3.5 * S), 1),
                    )
    else:
        if blink:
            for x0, y0 in (left, right):
                d.rounded_rectangle(
                    [x0 * S, (y0 + 19) * S, (x0 + 50) * S, (y0 + 27) * S],
                    radius=4 * S,
                    fill=EYE + (255,),
                )
        else:
            for x0, y0 in (left, right):
                d.rounded_rectangle(
                    [x0 * S, y0 * S, (x0 + 50) * S, (y0 + 46) * S],
                    radius=6 * S,
                    fill=EYE + (255,),
                )

    d.arc(
        [140 * S, 215 * S, 235 * S, 280 * S],
        start=20,
        end=160,
        fill=SMILE + (255,),
        width=10 * S,
    )
    return im


def render_sign() -> Image.Image:
    """X sign in the same local coordinates as the face, transparent backdrop."""
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sg = Image.new("RGBA", (120 * S, 140 * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sg)
    cx = 60 * S
    sd.line([cx, 8 * S, cx - 28 * S, 40 * S], fill=AMB + (255,), width=4 * S)
    sd.line([cx, 8 * S, cx + 28 * S, 40 * S], fill=AMB + (255,), width=4 * S)
    sd.ellipse([cx - 7 * S, 2 * S, cx + 7 * S, 16 * S], fill=AMB + (255,))
    sd.rounded_rectangle(
        [cx - 42 * S, 40 * S, cx + 42 * S, 124 * S],
        radius=10 * S,
        fill=SIGN_COL + (255,),
        outline=AMB + (255,),
        width=5 * S,
    )
    sd.line(
        [cx - 22 * S, 60 * S, cx + 22 * S, 104 * S],
        fill=AMB + (255,),
        width=12 * S,
    )
    sd.line(
        [cx + 22 * S, 60 * S, cx - 22 * S, 104 * S],
        fill=AMB + (255,),
        width=12 * S,
    )
    im.alpha_composite(sg, (270 * S, 150 * S))
    return im


SIGN_Z = 18.0  # hang the sign slightly in front of the facade


def face_affine_params(which: str, theta: float, z: float | None = None) -> tuple[float, float]:
    """Return (sx, offset) in 400-space: x_out = local_x * sx + offset."""
    if which == "front":
        if z is None:
            z = D / 2.0
        sx = math.cos(theta)
        offset = CX * (1.0 - math.cos(theta)) + z * math.sin(theta)
    else:
        if z is None:
            z = -D / 2.0
        sx = -math.cos(theta)
        offset = CX * (1.0 + math.cos(theta)) + z * math.sin(theta)
    return sx, offset


def warp_face(
    face: Image.Image,
    sx: float,
    offset: float,
    fillcolor: tuple[int, int, int, int] = HOUSE + (0,),
) -> Image.Image:
    # Inverse of x_out = x_in * sx + offset, all in supersampled pixels.
    off_s = offset * S
    a = 1.0 / sx
    c = -off_s / sx
    return face.transform(
        face.size,
        Image.Transform.AFFINE,
        (a, 0, c, 0, 1, 0),
        resample=Image.Resampling.BICUBIC,
        fillcolor=fillcolor,
    )


def draw_poly(d: ImageDraw.ImageDraw, pts: list[tuple[int, int]], fill: tuple[int, int, int]) -> None:
    if len(pts) < 3:
        return
    # Skip near-degenerate polygons (edge-on planes).
    xs = [p[0] for p in pts]
    if max(xs) - min(xs) < max(S, 2):
        return
    d.polygon(pts, fill=fill + (255,))


def render_frame(theta: float, blink: bool, faces: dict) -> Image.Image:
    canvas = Image.new("RGBA", (W, W), BG + (255,))
    d = ImageDraw.Draw(canvas)
    c, s_ = math.cos(theta), math.sin(theta)

    layers: list[tuple[float, int, str, object]] = []
    # last sort key is a tie breaker so faces draw in a stable order

    # Left wall (x = 90)
    n_z_left = s_  # outward normal (-1,0,0) -> n_z' = sin θ
    if n_z_left > 0.02:
        pts = poly(
            [
                (90, 170, D / 2),
                (90, 330, D / 2),
                (90, 330, -D / 2),
                (90, 170, -D / 2),
            ],
            theta,
        )
        z = avg_z([(90, D / 2), (90, -D / 2)], theta)
        layers.append((z, 0, "wall", (pts, HOUSE_SIDE)))
        # Side window, mid-wall, so the edge-on view still reads as a house.
        wpts = poly(
            [
                (90, 208, 20),
                (90, 258, 20),
                (90, 258, -20),
                (90, 208, -20),
            ],
            theta,
        )
        layers.append((z + 0.5, 0, "wall", (wpts, BG)))

    # Right wall (x = 310)
    n_z_right = -s_
    if n_z_right > 0.02:
        pts = poly(
            [
                (310, 170, D / 2),
                (310, 330, D / 2),
                (310, 330, -D / 2),
                (310, 170, -D / 2),
            ],
            theta,
        )
        z = avg_z([(310, D / 2), (310, -D / 2)], theta)
        layers.append((z, 0, "wall", (pts, HOUSE_SIDE)))
        wpts = poly(
            [
                (310, 208, 20),
                (310, 258, 20),
                (310, 258, -20),
                (310, 208, -20),
            ],
            theta,
        )
        layers.append((z + 0.5, 0, "wall", (wpts, BG)))

    # Left roof plane. Outward/up normal ~ (-110, 145, 0); n_z' = 110 sin θ
    if s_ > 0.02:
        pts = poly(
            [
                (55, 170, ROOF_Z1),
                (200, 60, ROOF_Z1),
                (200, 60, ROOF_Z0),
                (55, 170, ROOF_Z0),
            ],
            theta,
        )
        z = avg_z([(55, ROOF_Z1), (200, ROOF_Z1), (200, ROOF_Z0), (55, ROOF_Z0)], theta)
        layers.append((z, 0, "roof", (pts, ROOF_SIDE)))
        # Darker eave lip so the overhang reads in the side view.
        epts = poly(
            [
                (55, 164, ROOF_Z1),
                (55, 170, ROOF_Z1),
                (55, 170, ROOF_Z0),
                (55, 164, ROOF_Z0),
            ],
            theta,
        )
        layers.append((z + 0.3, 0, "roof", (epts, EAVE)))

    # Right roof plane. Outward/up normal ~ (110, 145, 0); n_z' = -110 sin θ
    if s_ < -0.02:
        pts = poly(
            [
                (345, 170, ROOF_Z1),
                (200, 60, ROOF_Z1),
                (200, 60, ROOF_Z0),
                (345, 170, ROOF_Z0),
            ],
            theta,
        )
        z = avg_z([(345, ROOF_Z1), (200, ROOF_Z1), (200, ROOF_Z0), (345, ROOF_Z0)], theta)
        layers.append((z, 0, "roof", (pts, ROOF_SIDE)))
        epts = poly(
            [
                (345, 164, ROOF_Z1),
                (345, 170, ROOF_Z1),
                (345, 170, ROOF_Z0),
                (345, 164, ROOF_Z0),
            ],
            theta,
        )
        layers.append((z + 0.3, 0, "roof", (epts, EAVE)))

    # Front and back faces
    # Front visible when cos θ > 0; back when cos θ < 0
    MIN_SX = 0.12
    if c > 0.02:
        sx, offset = face_affine_params("front", theta)
        z = rot_z(CX, D / 2, theta)
        if abs(sx) >= MIN_SX:
            kind = "male"
            layers.append((z, 1, "face", (kind, blink, sx, offset)))
            # Sign hangs on the local right. Hide it when that side has
            # turned into the visible side wall, or it would cut through.
            # sin θ >= -0.40 keeps it for ~0–90° plus a short approach to 0°.
            if s_ >= -0.40:
                zs = D / 2.0 + SIGN_Z
                ssx, soff = face_affine_params("front", theta, zs)
                sign_z = rot_z(330, zs, theta)
                layers.append((sign_z, 3, "sign", (ssx, soff)))
    if c < -0.02:
        sx, offset = face_affine_params("back", theta)
        z = rot_z(CX, -D / 2, theta)
        if abs(sx) >= MIN_SX:
            kind = "female"
            layers.append((z, 1, "face", (kind, blink, sx, offset)))
            if s_ <= 0.40:
                zs = -D / 2.0 - SIGN_Z
                ssx, soff = face_affine_params("back", theta, zs)
                # Back-face local x=330 maps to world x=70
                sign_z = rot_z(70, zs, theta)
                layers.append((sign_z, 3, "sign", (ssx, soff)))

    # Chimney: a 3D box on the right roof slope, mid-depth so it orbits.
    # x 262-292, y 80-148, z -18..18. Drawn as visible box faces.
    ch = dict(x0=262, x1=292, y0=80, y1=148, z0=-18, z1=18)
    chimney_faces = [
        # +z (front of chimney)
        (
            [(ch["x0"], ch["y0"], ch["z1"]), (ch["x1"], ch["y0"], ch["z1"]),
             (ch["x1"], ch["y1"], ch["z1"]), (ch["x0"], ch["y1"], ch["z1"])],
            (0, 0, 1),
            HOUSE,
        ),
        # -z
        (
            [(ch["x0"], ch["y0"], ch["z0"]), (ch["x1"], ch["y0"], ch["z0"]),
             (ch["x1"], ch["y1"], ch["z0"]), (ch["x0"], ch["y1"], ch["z0"])],
            (0, 0, -1),
            HOUSE_SIDE,
        ),
        # +x
        (
            [(ch["x1"], ch["y0"], ch["z1"]), (ch["x1"], ch["y0"], ch["z0"]),
             (ch["x1"], ch["y1"], ch["z0"]), (ch["x1"], ch["y1"], ch["z1"])],
            (1, 0, 0),
            HOUSE_SIDE_EDGE,
        ),
        # -x
        (
            [(ch["x0"], ch["y0"], ch["z1"]), (ch["x0"], ch["y0"], ch["z0"]),
             (ch["x0"], ch["y1"], ch["z0"]), (ch["x0"], ch["y1"], ch["z1"])],
            (-1, 0, 0),
            HOUSE_SIDE,
        ),
        # +y is downward in our coords; skip top? Top is -y (smaller y)
        (
            [(ch["x0"], ch["y0"], ch["z0"]), (ch["x1"], ch["y0"], ch["z0"]),
             (ch["x1"], ch["y0"], ch["z1"]), (ch["x0"], ch["y0"], ch["z1"])],
            (0, -1, 0),
            HOUSE,
        ),
    ]
    for pts_xyz, normal, color in chimney_faces:
        nx, ny, nz = normal
        n_z = -nx * s_ + nz * c
        # Top face (ny=-1) is always "up"; show it when not edge-on in z,
        # i.e. whenever it has area (always, it's horizontal — visible as a
        # thin top if we had perspective; in ortho it has area from z extent).
        if normal == (0, -1, 0):
            visible = True
        else:
            visible = n_z > 0.02
        if not visible:
            continue
        pts = poly(pts_xyz, theta)
        z = avg_z([(x, z) for x, y, z in pts_xyz], theta)
        # Draw chimney slightly in front of a co-planar roof so it sits on top
        # in the stylized front view (matches the original 2D icon).
        layers.append((z + 8, 2, "wall", (pts, color)))

    # Painter's algorithm: far (small z) first. z is "toward camera" larger.
    layers.sort(key=lambda t: (t[0], t[1]))

    for z, _prio, typ, data in layers:
        if typ in ("wall", "roof"):
            pts, color = data
            draw_poly(d, pts, color)
        elif typ == "face":
            kind, blink_f, sx, offset = data
            key = (kind, bool(blink_f))
            warped = warp_face(faces[key], sx, offset)
            canvas.alpha_composite(warped)
        elif typ == "sign":
            sx, offset = data
            warped = warp_face(faces["sign"], sx, offset, fillcolor=(0, 0, 0, 0))
            canvas.alpha_composite(warped)

    rgb = Image.new("RGB", (W, W), BG)
    rgb.paste(canvas, mask=canvas.split()[3])
    return rgb.resize((400, 400), Image.Resampling.LANCZOS)


def build_specs() -> list[tuple[float, bool, int]]:
    """(theta_deg, blink, duration_ms). Full turn ~3.6–4.0 s with holds."""
    specs: list[tuple[float, bool, int]] = []

    def hold(deg: float) -> None:
        specs.append((deg, False, 260))
        specs.append((deg, True, 70))
        specs.append((deg, True, 70))
        specs.append((deg, False, 180))

    hold(0)
    # GIF stores delay in centiseconds; keep every duration a multiple of 10 ms.
    for deg in range(5, 180, 5):
        specs.append((float(deg), False, 40))
    hold(180)
    for deg in range(185, 360, 5):
        specs.append((float(deg), False, 40))
    return specs


def make_contact(frames_by_deg: dict[int, Image.Image], path: str) -> None:
    degs = [0, 45, 90, 135, 180, 225, 270, 315]
    labels = {
        0: "0° male",
        45: "45°",
        90: "90° side",
        135: "135°",
        180: "180° female",
        225: "225°",
        270: "270° side",
        315: "315°",
    }
    cell, gap, bar = 400, 16, 36
    cols, rows = 4, 2
    w = cols * cell + (cols + 1) * gap
    h = rows * (cell + bar) + (rows + 1) * gap
    sheet = Image.new("RGB", (w, h), (12, 20, 38))
    d = ImageDraw.Draw(sheet)
    for i, deg in enumerate(degs):
        r, c = divmod(i, cols)
        x = gap + c * (cell + gap)
        y = gap + r * (cell + bar + gap)
        sheet.paste(frames_by_deg[deg], (x, y))
        # circle-crop guide
        d.ellipse([x, y, x + cell - 1, y + cell - 1], outline=(80, 100, 140), width=2)
        label = labels[deg]
        tw = d.textlength(label)
        d.text((x + (cell - tw) / 2, y + cell + 8), label, fill=(230, 224, 210))
    sheet.save(path)


def quantize_frames(rgb_frames: list[Image.Image]) -> list[Image.Image]:
    # Shared palette from a strip of key frames, no dither (flat colors).
    keys = rgb_frames[:: max(1, len(rgb_frames) // 12)][:12]
    strip = Image.new("RGB", (400 * len(keys), 400))
    for i, im in enumerate(keys):
        strip.paste(im, (400 * i, 0))
    pal = strip.quantize(colors=64, method=Image.Quantize.MEDIANCUT)
    out = []
    for im in rgb_frames:
        out.append(im.quantize(palette=pal, dither=Image.Dither.NONE))
    return out


def main() -> None:
    os.chdir(OUT_DIR)
    faces = {
        ("male", False): render_face("male", False),
        ("male", True): render_face("male", True),
        ("female", False): render_face("female", False),
        ("female", True): render_face("female", True),
        "sign": render_sign(),
    }

    specs = build_specs()
    rgb_frames: list[Image.Image] = []
    durations: list[int] = []
    by_deg: dict[int, Image.Image] = {}

    for deg, blink, dur in specs:
        theta = math.radians(deg)
        im = render_frame(theta, blink, faces)
        rgb_frames.append(im)
        durations.append(dur)
        ideg = int(deg) % 360
        if ideg in (0, 45, 90, 135, 180, 225, 270, 315) and not blink and ideg not in by_deg:
            by_deg[ideg] = im.copy()

    # Stills: front-on open-eye frames
    by_deg[0].save(os.path.join(OUT_DIR, "logo-male.png"))
    by_deg[180].save(os.path.join(OUT_DIR, "logo-female.png"))
    make_contact(by_deg, os.path.join(OUT_DIR, "logo-contact.png"))

    q = quantize_frames(rgb_frames)
    gif_path = os.path.join(OUT_DIR, "logo.gif")
    q[0].save(
        gif_path,
        save_all=True,
        append_images=q[1:],
        duration=durations,
        loop=0,
        disposal=2,
        optimize=True,
    )
    size = os.path.getsize(gif_path)
    total_ms = sum(durations)
    print(f"frames={len(q)}")
    print(f"duration_ms={total_ms}")
    print(f"gif_bytes={size}")
    print(f"gif_path={gif_path}")


if __name__ == "__main__":
    main()
