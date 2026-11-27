#!/usr/bin/env python3
"""Compose the news-image-20261126 entry poster (1024x1024 PNG).

Front-page broadsheet for Thursday 26 November 2026: 36 stories across
9 regions. One banner top story, five large lead cards and ten medium
cards — each with its own illustration (16 drawn scenes in total: three
AI-rendered hero scenes, the rest flat illustrations drawn in code) and
a certainty badge — plus a world map with 16 numbered pins, a
by-the-numbers panel, a UTC timeline, 20 more one-line stories with
certainty dots, a region strip, and a date-check box naming stories left
out because they happened on earlier days. Every story is dated
26 November 2026 (UTC) and sourced; data lives in stories.json. All
drawing is PIL: deterministic, no network. Run:
    python3 compose_poster.py   # writes entry.png next to this file
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
CREAM = (247, 243, 227)
PAPER = (252, 249, 238)
NAVY = (20, 38, 77)
NAVY2 = (12, 22, 48)
RED = (178, 44, 32)
GOLD = (232, 184, 74)
INK = (24, 28, 36)
GREY = (82, 88, 98)
CARD = (255, 255, 255)
LINE = (205, 198, 178)
SKY = (214, 230, 240)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, int(size))


BADGE = {
    "CONFIRMED": (30, 125, 50),
    "OFFICIAL": (23, 90, 160),
    "REPORTED": (178, 106, 0),
    "CLAIM": (178, 60, 23),
    "PENDING": (91, 107, 124),
    "FORECAST": (106, 76, 160),
}


def wrap(draw, text, fnt, width, max_lines=None):
    """Greedy word wrap; optionally cap lines (last line gets an ellipsis)."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and draw.textlength(lines[-1] + " …", font=fnt) > width:
            lines[-1] = lines[-1][:-1].rstrip()
        lines[-1] += " …"
    return lines


def badge(d, x, y, label, fnt):
    """Certainty badge; returns its width."""
    w = int(d.textlength(label, font=fnt)) + 12
    h = fnt.size + 8
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=BADGE[label])
    d.text((x + 6, y + 4), label, font=fnt, fill=(255, 255, 255))
    return w


# ---------------------------------------------------------------------------
# Hero scenes: AI-rendered illustrations stored as PNGs in this repo.
# Pasted with a centre crop to the box aspect ratio (deterministic).
# ---------------------------------------------------------------------------

HERO_IMAGES = {"storm": "hero_storm.png", "kuwait": "hero_kuwait.png",
               "kyiv": "hero_kyiv.png"}
_HERO_CACHE = {}


def paste_hero(img, name, x, y, w, h):
    if name not in _HERO_CACHE:
        _HERO_CACHE[name] = Image.open(
            os.path.join(HERE, HERO_IMAGES[name])).convert("RGB")
    src = _HERO_CACHE[name]
    sw, sh = src.size
    target = w / h
    if sw / sh > target:
        nw = int(sh * target)
        left = (sw - nw) // 2
        box = (left, 0, left + nw, sh)
    else:
        nh = int(sw / target)
        top = (sh - nh) // 2
        box = (0, top, sw, top + nh)
    img.paste(src.crop(box).resize((w, h), Image.LANCZOS), (x, y))


# ---------------------------------------------------------------------------
# Flat vector illustrations drawn in code. Each draws inside (x, y, w, h).
# ---------------------------------------------------------------------------

def ill_tariffs(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 236, 244))
    cx, cy, r = x + w * 0.24, y + h * 0.52, h * 0.36
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(70, 130, 180),
              outline=NAVY, width=2)
    d.ellipse([cx - r * 0.45, cy - r, cx + r * 0.45, cy + r],
              outline=(255, 255, 255), width=2)
    d.line([cx - r, cy, cx + r, cy], fill=(255, 255, 255), width=2)
    d.arc([cx - r, cy - r * 0.55, cx + r, cy + r * 0.55], 0, 360,
          fill=(255, 255, 255), width=2)
    bars = [(0.50, 0.30, "15%"), (0.64, 0.48, "25%"), (0.78, 0.68, "35%")]
    for bx, bh, lab in bars:
        d.rectangle([x + w * bx, y + h * (0.92 - bh), x + w * (bx + 0.10),
                     y + h * 0.92], fill=RED)
        if w > 150:
            d.text((x + w * bx, y + h * (0.88 - bh)), lab,
                   font=font(SANS_B, 11), fill=RED)
    if w > 150:
        d.text((x + w * 0.52, y + h * 0.06), "SECTION 301",
               font=font(SANS_B, 12), fill=NAVY)


def ill_chip(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 38, 77))
    cx, cy, s = x + w * 0.5, y + h * 0.5, h * 0.30
    d.rectangle([cx - s, cy - s, cx + s, cy + s], fill=(40, 60, 110),
                outline=GOLD, width=2)
    d.rectangle([cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2],
                fill=GOLD)
    for k in (-1, 0, 1):
        d.line([cx + k * s * 0.55, cy - s - 5, cx + k * s * 0.55, cy - s],
               fill=GOLD, width=2)
        d.line([cx + k * s * 0.55, cy + s, cx + k * s * 0.55, cy + s + 5],
               fill=GOLD, width=2)
        d.line([cx - s - 5, cy + k * s * 0.55, cx - s, cy + k * s * 0.55],
               fill=GOLD, width=2)
        d.line([cx + s, cy + k * s * 0.55, cx + s + 5, cy + k * s * 0.55],
               fill=GOLD, width=2)


def ill_football(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(46, 139, 67))
    d.line([x, y + h * 0.5, x + w, y + h * 0.5], fill=(255, 255, 255),
           width=2)
    d.ellipse([x + w * 0.42, y + h * 0.28, x + w * 0.58, y + h * 0.72],
              outline=(255, 255, 255), width=2)
    cx, cy, r = x + w * 0.72, y + h * 0.42, h * 0.26
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255),
              outline=INK, width=1)
    d.polygon([(cx, cy - r * 0.4), (cx + r * 0.38, cy - r * 0.12),
               (cx + r * 0.24, cy + r * 0.32), (cx - r * 0.24, cy + r * 0.32),
               (cx - r * 0.38, cy - r * 0.12)], fill=INK)
    d.rectangle([x + w * 0.06, y + h * 0.14, x + w * 0.24, y + h * 0.30],
                outline=(255, 255, 255), width=2)


def ill_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 228, 210))
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(140, 130, 110))
    for bx, bw, bh in [(0.06, 0.18, 0.34), (0.28, 0.15, 0.46),
                       (0.47, 0.20, 0.30), (0.70, 0.16, 0.40)]:
        d.rectangle([x + w * bx, y + h * (0.72 - bh), x + w * (bx + bw),
                     y + h * 0.72], fill=(100, 92, 84))
        for wy in (0.72 - bh + 0.08, 0.72 - bh + 0.20):
            d.rectangle([x + w * (bx + 0.03), y + h * wy,
                         x + w * (bx + 0.08), y + h * (wy + 0.06)],
                        fill=(255, 240, 150))
    for sx, sy, sr in [(0.55, 0.30, 0.06), (0.62, 0.20, 0.08),
                       (0.70, 0.12, 0.09)]:
        d.ellipse([x + w * (sx - sr), y + h * (sy - sr),
                   x + w * (sx + sr), y + h * (sy + sr)], fill=(110, 110, 110))


def ill_gdp(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 245, 233))
    bars = [(0.12, 0.24), (0.30, 0.34), (0.48, 0.30), (0.66, 0.52),
            (0.82, 0.66)]
    for bx, bh in bars:
        d.rectangle([x + w * bx, y + h * (0.88 - bh), x + w * (bx + 0.12),
                     y + h * 0.88], fill=(30, 125, 50))
    d.line([x + w * 0.10, y + h * 0.20, x + w * 0.90, y + h * 0.14],
           fill=(30, 125, 50), width=3)
    if w > 120:
        d.text((x + w * 0.60, y + h * 0.04), "4.3%",
               font=font(SANS_B, 13), fill=(30, 125, 50))

def ill_ecb(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 38, 77))
    # ECB tower: tall glass block with lit windows
    tx = x + w * 0.58
    d.rectangle([tx, y + h * 0.10, tx + w * 0.30, y + h * 0.90],
                fill=(60, 90, 140), outline=(150, 180, 220), width=1)
    for r in range(5):
        for c in range(3):
            d.rectangle([tx + w * (0.03 + c * 0.09), y + h * (0.16 + r * 0.15),
                         tx + w * (0.09 + c * 0.09), y + h * (0.26 + r * 0.15)],
                        fill=(255, 220, 100))
    # gold euro coin
    cx, cy, r = x + w * 0.26, y + h * 0.52, h * 0.34
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD, outline=NAVY,
              width=2)
    d.text((cx - d.textlength("€", font=font(SANS_B, 20)) / 2, cy - 12),
           "€", font=font(SANS_B, 20), fill=NAVY)


def ill_ebola(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 235, 220))
    # clinic tent with red cross
    tx, ty = x + w * 0.08, y + h * 0.42
    d.polygon([(tx, ty), (tx + w * 0.30, ty - h * 0.28),
               (tx + w * 0.60, ty)], fill=(255, 255, 255),
              outline=NAVY, width=1)
    d.rectangle([tx + w * 0.02, ty, tx + w * 0.58, y + h * 0.88],
                fill=(255, 255, 255), outline=NAVY, width=1)
    cx, cy = tx + w * 0.30, ty + h * 0.20
    d.rectangle([cx - 3, cy - 10, cx + 3, cy + 10], fill=RED)
    d.rectangle([cx - 10, cy - 3, cx + 10, cy + 3], fill=RED)
    # spiky virus ball
    import math
    vx, vy, vr = x + w * 0.78, y + h * 0.32, h * 0.16
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        d.line([vx, vy, vx + (vr + 6) * math.cos(a),
                vy + (vr + 6) * math.sin(a)], fill=(178, 44, 32), width=2)
    d.ellipse([vx - vr, vy - vr, vx + vr, vy + vr], fill=(178, 44, 32))
    d.text((x + w * 0.62, y + h * 0.62), "12,021",
           font=font(SANS_B, 12 if w > 150 else 9), fill=RED)


def ill_chess(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 220, 190))
    # 8x8 board, left half
    bs = h * 0.11
    bx, by = x + w * 0.06, y + h * 0.12
    for r in range(8):
        for c in range(8):
            col = (250, 248, 240) if (r + c) % 2 == 0 else (60, 50, 40)
            d.rectangle([bx + c * bs, by + r * bs, bx + (c + 1) * bs,
                         by + (r + 1) * bs], fill=col)
    # white king on the board
    kx, ky = bx + 5.5 * bs, by + 1.5 * bs
    d.ellipse([kx - bs * 0.45, ky - bs * 0.45, kx + bs * 0.45,
               ky + bs * 0.45], fill=(255, 255, 255), outline=INK, width=1)
    d.rectangle([kx - 1, ky - bs * 0.8, kx + 1, ky - bs * 0.2],
                fill=INK)
    d.rectangle([kx - bs * 0.3, ky - bs * 0.55, kx + bs * 0.3,
                 ky - bs * 0.45], fill=INK)
    # black queen piece, right
    qx, qy = x + w * 0.82, y + h * 0.55
    d.polygon([(qx, qy - h * 0.30), (qx - w * 0.06, qy + h * 0.18),
               (qx + w * 0.06, qy + h * 0.18)], fill=INK)
    d.ellipse([qx - w * 0.035, qy - h * 0.36, qx + w * 0.035,
               qy - h * 0.28], fill=INK)
    d.rectangle([qx - w * 0.08, qy + h * 0.18, qx + w * 0.08,
                 qy + h * 0.26], fill=INK)
    if w > 150:
        d.text((x + w * 0.62, y + h * 0.06), "1.5–1.5",
               font=font(SANS_B, 12), fill=INK)


def ill_mumbai(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 232, 200))
    d.rectangle([x, y + h * 0.80, x + w, y + h], fill=(120, 100, 80))
    # Gateway of India arch
    ax = x + w * 0.30
    d.rectangle([ax, y + h * 0.30, ax + w * 0.40, y + h * 0.80],
                fill=(190, 160, 110), outline=NAVY, width=1)
    d.pieslice([ax + w * 0.10, y + h * 0.38, ax + w * 0.30,
                y + h * 0.80], 180, 360, fill=(250, 232, 200))
    d.rectangle([ax + w * 0.10, y + h * 0.58, ax + w * 0.30, y + h * 0.80],
                fill=(250, 232, 200))
    d.rectangle([ax - w * 0.03, y + h * 0.24, ax + w * 0.43, y + h * 0.30],
                fill=(170, 140, 95))
    for i in range(3):
        d.rectangle([ax + w * (0.02 + i * 0.14), y + h * 0.14,
                     ax + w * (0.08 + i * 0.14), y + h * 0.24],
                    fill=(190, 160, 110), outline=NAVY, width=1)
    # memorial flame
    fx, fy = x + w * 0.84, y + h * 0.62
    d.polygon([(fx, fy - h * 0.26), (fx - w * 0.05, fy),
               (fx + w * 0.05, fy)], fill=(255, 120, 20))
    d.polygon([(fx, fy - h * 0.14), (fx - w * 0.025, fy),
               (fx + w * 0.025, fy)], fill=(255, 220, 60))
    d.rectangle([fx - w * 0.05, fy, fx + w * 0.05, fy + h * 0.06],
                fill=(120, 100, 80))


def ill_venezuela(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 230, 240))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(60, 70, 85))
    # oil derrick
    dx = x + w * 0.22
    d.polygon([(dx, y + h * 0.14), (dx - w * 0.10, y + h * 0.78),
               (dx + w * 0.10, y + h * 0.78)], outline=INK, width=2)
    d.line([dx - w * 0.06, y + h * 0.40, dx + w * 0.06, y + h * 0.40],
           fill=INK, width=2)
    d.line([dx - w * 0.03, y + h * 0.60, dx + w * 0.03, y + h * 0.60],
           fill=INK, width=2)
    # power pylon
    px = x + w * 0.68
    d.polygon([(px, y + h * 0.20), (px - w * 0.08, y + h * 0.78),
               (px + w * 0.08, y + h * 0.78)], outline=NAVY, width=2)
    d.line([px - w * 0.13, y + h * 0.28, px + w * 0.13, y + h * 0.28],
           fill=NAVY, width=2)
    d.line([px - w * 0.10, y + h * 0.42, px + w * 0.10, y + h * 0.42],
           fill=NAVY, width=2)
    # lightning bolt
    bx, by = x + w * 0.88, y + h * 0.30
    d.polygon([(bx, by), (bx - w * 0.04, by + h * 0.18),
               (bx + w * 0.01, by + h * 0.18), (bx - w * 0.03, by + h * 0.36),
               (bx + w * 0.04, by + h * 0.14), (bx - w * 0.01, by + h * 0.14)],
              fill=GOLD)


def ill_migration(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 236, 242))
    # falling bars
    bars = [(0.10, 0.55), (0.26, 0.44), (0.42, 0.34), (0.58, 0.24)]
    for bx, bh in bars:
        d.rectangle([x + w * bx, y + h * (0.85 - bh), x + w * (bx + 0.12),
                     y + h * 0.85], fill=NAVY)
    # down arrow
    ax = x + w * 0.78
    d.line([ax, y + h * 0.16, ax, y + h * 0.66], fill=RED, width=4)
    d.polygon([(ax - w * 0.06, y + h * 0.56), (ax + w * 0.06, y + h * 0.56),
               (ax, y + h * 0.72)], fill=RED)
    if w > 120:
        d.text((x + w * 0.58, y + h * 0.06), "77,000",
               font=font(SANS_B, 12), fill=RED)


def ill_germany(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    d.rectangle([x, y + h * 0.80, x + w, y + h], fill=(150, 140, 120))
    # synagogue with dome
    sx = x + w * 0.28
    d.rectangle([sx, y + h * 0.42, sx + w * 0.44, y + h * 0.80],
                fill=(250, 248, 240), outline=NAVY, width=1)
    d.pieslice([sx + w * 0.08, y + h * 0.14, sx + w * 0.36, y + h * 0.52],
               180, 360, fill=(120, 110, 95))
    d.rectangle([sx + w * 0.20, y + h * 0.06, sx + w * 0.24, y + h * 0.16],
                fill=GOLD)
    # star of david on the facade
    cx, cy, r = sx + w * 0.22, y + h * 0.60, h * 0.11
    import math
    for sgn in (1, -1):
        pts = []
        for k in range(3):
            a = math.radians(90 * sgn + k * 120)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        d.polygon(pts, outline=NAVY, width=1)
    # police tape
    d.rectangle([x + w * 0.62, y + h * 0.60, x + w * 0.96, y + h * 0.68],
                fill=GOLD)
    if w > 120:
        d.text((x + w * 0.64, y + h * 0.61), "POLICE",
               font=font(SANS_B, 8), fill=INK)


def ill_warning(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 38, 77))
    # radar screen
    cx, cy, r = x + w * 0.30, y + h * 0.52, h * 0.36
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(80, 200, 120),
              width=2)
    d.ellipse([cx - r * 0.55, cy - r * 0.55, cx + r * 0.55, cy + r * 0.55],
              outline=(80, 200, 120), width=1)
    d.line([cx, cy, cx + r * 0.8, cy - r * 0.6], fill=(80, 200, 120),
           width=2)
    d.ellipse([cx + r * 0.45 - 3, cy - r * 0.35 - 3, cx + r * 0.45 + 3,
               cy - r * 0.35 + 3], fill=(255, 80, 60))
    # siren light
    sx, sy = x + w * 0.78, y + h * 0.30
    d.pieslice([sx - h * 0.16, sy - h * 0.16, sx + h * 0.16, sy + h * 0.16],
               180, 360, fill=RED)
    d.rectangle([sx - h * 0.16, sy, sx + h * 0.16, sy + h * 0.10],
                fill=(60, 70, 85))
    # lightning bolt
    bx, by = x + w * 0.78, y + h * 0.55
    d.polygon([(bx, by), (bx - w * 0.05, by + h * 0.16),
               (bx + w * 0.01, by + h * 0.16), (bx - w * 0.03, by + h * 0.32),
               (bx + w * 0.05, by + h * 0.13), (bx - w * 0.01, by + h * 0.13)],
              fill=GOLD)


SCENES = {
    "tariffs": ill_tariffs, "chip": ill_chip, "football": ill_football,
    "gaza": ill_gaza, "gdp": ill_gdp, "ecb": ill_ecb,
    "ebola": ill_ebola, "chess": ill_chess, "mumbai": ill_mumbai,
    "venezuela": ill_venezuela, "migration": ill_migration,
    "germany": ill_germany, "warning": ill_warning,
}


def draw_scene(img, d, scene, x, y, w, h):
    """Draw one card's scene: AI hero image or code-drawn illustration."""
    if scene in HERO_IMAGES:
        paste_hero(img, scene, x, y, w, h)
    else:
        SCENES[scene](d, x, y, w, h)

# Coarse equirectangular continents (lon, lat) — recognisable, not exact.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-80, 73), (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-75, 35),
     (-80, 26), (-85, 20), (-90, 15), (-95, 16), (-100, 20), (-105, 23),
     (-110, 28), (-115, 32), (-120, 38), (-125, 45), (-130, 55),
     (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 5), (-70, 10), (-60, 5), (-50, 0), (-45, -5),
     (-35, -8), (-40, -20), (-48, -28), (-55, -35), (-65, -40),
     (-70, -50), (-73, -40), (-72, -25), (-70, -18), (-78, -5)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31),
     (35, 28), (40, 20), (43, 12), (48, 10), (51, 12), (45, 0),
     (40, -10), (35, -20), (32, -28), (25, -33), (18, -35), (15, -25),
     (12, -15), (9, 0), (8, 4), (-8, 5), (-13, 8), (-17, 12)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (-5, 58), (5, 60), (10, 62),
     (18, 68), (25, 71), (35, 68), (45, 68), (55, 70), (65, 72), (75, 73),
     (90, 75), (110, 76), (130, 72), (150, 70), (170, 67), (178, 65),
     (170, 60), (160, 55), (155, 50), (142, 45), (140, 40), (135, 35),
     (130, 32), (122, 30), (120, 25), (110, 20), (105, 10), (100, 8),
     (95, 15), (90, 22), (85, 20), (80, 10), (77, 8), (75, 15), (72, 20),
     (65, 25), (60, 25), (55, 26), (50, 28), (48, 30), (45, 28), (40, 30),
     (35, 36), (30, 36), (25, 38), (20, 40), (15, 44), (10, 44),
     (5, 43), (0, 40), (-5, 36), (-10, 37)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32),
     (130, -32), (135, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (150, -25), (146, -20), (142, -15), (140, -12),
     (136, -12), (132, -12), (128, -14), (124, -15), (120, -18),
     (116, -20)],
    [(-55, 60), (-45, 60), (-40, 65), (-30, 68), (-22, 70), (-25, 75),
     (-35, 78), (-50, 76), (-58, 70), (-60, 65)],
    [(43, -12), (47, -15), (50, -16), (49, -20), (45, -25), (43, -22),
     (43, -16)],
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 52)],
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 38), (141, 41),
     (143, 43), (141, 40), (138, 35), (134, 33)],
]

# Pin offsets (px) where pinned stories share a city or crowd together.
PIN_DX = {3: (-8, 6), 16: (10, -8), 4: (-10, -6), 14: (10, 6),
          8: (-10, 8), 15: (12, -4), 7: (8, 8), 11: (-8, 4)}


def main():
    data = json.load(open(os.path.join(HERE, "stories.json")))
    stories = sorted(data["stories"], key=lambda s: s["n"])
    leads = [s for s in stories if s["kind"] == "lead"]
    mediums = [s for s in stories if s["kind"] == "medium"]
    alsos = [s for s in stories if s["kind"] == "also"]

    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=PAPER)
    d.rectangle([6, 6, W - 7, H - 7], outline=NAVY, width=2)

    # --- masthead ---------------------------------------------------------
    title = "THE WORLD IN ONE DAY"
    tf = font(SERIF_B, 34)
    d.text(((W - d.textlength(title, font=tf)) / 2, 10), title,
           font=tf, fill=NAVY2)
    sub = ("A Thanksgiving nor'easter, a drone attack in Kuwait and "
           "hypersonic missiles over Kyiv")
    sf = font(SERIF, 13)
    d.text(((W - d.textlength(sub, font=sf)) / 2, 48), sub, font=sf,
           fill=RED)
    d.line([14, 66, W - 14, 66], fill=NAVY, width=2)
    d.text((14, 70), "THURSDAY, 26 NOVEMBER 2026",
           font=font(SANS_B, 11), fill=NAVY)
    right = "36 STORIES  ·  9 REGIONS  ·  16 DRAWN SCENES"
    d.text((W - 14 - d.textlength(right, font=font(SANS_B, 11)), 70),
           right, font=font(SANS_B, 11), fill=RED)

    # --- banner top story (lead 1) ----------------------------------------
    bx, by, bw, bh = 14, 86, 996, 112
    d.rectangle([bx, by, bx + bw, by + bh], fill=NAVY)
    s = leads[0]
    scene_w = 300
    draw_scene(img, d, s["scene"], bx + bw - scene_w, by, scene_w, bh)
    d.rectangle([bx + bw - scene_w, by, bx + bw - scene_w + 2, by + bh],
                fill=GOLD)
    tx = bx + 12
    d.text((tx, by + 7), "TOP STORY — THANKSGIVING STORM",
           font=font(SANS_B, 10), fill=GOLD)
    badge(d, bx + bw - scene_w - 92, by + 6, s["certainty"],
          font(SANS_B, 8))
    hl = wrap(d, s["headline"], font(SERIF_B, 21), bw - scene_w - 24,
              max_lines=2)
    yy = by + 20
    for line in hl:
        d.text((tx, yy), line, font=font(SERIF_B, 21), fill=(255, 255, 255))
        yy += 24
    bl = wrap(d, s["body"], font(SANS, 11), bw - scene_w - 24, max_lines=2)
    for line in bl:
        d.text((tx, yy), line, font=font(SANS, 11), fill=(225, 230, 240))
        yy += 14
    d.text((tx, by + bh - 14), f"1 · {s['place']}  —  {s['source']}",
           font=font(SANS, 9), fill=(200, 205, 220))

    # --- lead cards -------------------------------------------------------
    def lead_card(s, cx, cy, cw, ch):
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=CARD,
                    outline=LINE, width=1)
        sh = 64
        draw_scene(img, d, s["scene"], cx, cy, cw, sh)
        d.rectangle([cx, cy + sh, cx + cw, cy + sh + 2], fill=RED)
        d.text((cx + 8, cy + 66), f"{s['n']} · {s['place']}",
               font=font(SANS_B, 8), fill=RED)
        hl = wrap(d, s["headline"], font(SERIF_B, 12.5), cw - 16,
                  max_lines=2)
        yy = cy + 76
        for line in hl:
            d.text((cx + 8, yy), line, font=font(SERIF_B, 12.5), fill=INK)
            yy += 14
        bl = wrap(d, s["body"], font(SANS, 9), cw - 16, max_lines=2)
        yy = cy + 104
        for line in bl:
            d.text((cx + 8, yy), line, font=font(SANS, 9), fill=GREY)
            yy += 11
        d.text((cx + 8, cy + ch - 11), s["source"],
               font=font(SANS, 8), fill=GREY)
        badge(d, cx + cw - 62, cy + ch - 15, s["certainty"],
              font(SANS_B, 7))

    col_w, gap = 326, 9
    xs = [14, 14 + col_w + gap, 14 + 2 * (col_w + gap)]
    lead_card(leads[1], xs[0], 204, col_w, 140)
    lead_card(leads[2], xs[1], 204, col_w, 140)
    lead_card(leads[3], xs[2], 204, col_w, 140)
    lead_card(leads[4], xs[0], 350, col_w, 140)
    lead_card(leads[5], xs[1], 350, col_w, 140)

    # --- by-the-numbers panel (third slot, row 2) -------------------------
    nx, ny, nw, nh = xs[2], 350, col_w, 140
    d.rectangle([nx, ny, nx + nw, ny + nh], fill=NAVY)
    d.text((nx + 10, ny + 7), "BY THE NUMBERS",
           font=font(SANS_B, 10), fill=GOLD)
    nums = data["numbers"]
    for i, (big, label) in enumerate(nums):
        cx = nx + 10 + (i % 2) * (nw // 2)
        cy = ny + 25 + (i // 2) * 38
        d.text((cx, cy), big, font=font(SANS_B, 14), fill=(255, 255, 255))
        ll = wrap(d, label, font(SANS, 8), nw // 2 - 14, max_lines=2)
        yy = cy + 16
        for line in ll:
            d.text((cx, yy), line, font=font(SANS, 8),
                   fill=(200, 205, 220))
            yy += 9

    # --- world map with numbered pins -------------------------------------
    mx, my, mw, mh = 14, 496, 996, 88
    d.rectangle([mx, my, mx + mw, my + mh], fill=SKY, outline=LINE, width=1)
    d.text((mx + 8, my + 4), "THE WORLD AT A GLANCE — 16 PINNED STORIES",
           font=font(SANS_B, 9), fill=NAVY)

    def proj(lon, lat):
        return (mx + (lon + 170) / 360 * mw,
                my + 14 + (75 - lat) / 130 * (mh - 18))

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly],
                  fill=(196, 204, 186), outline=(150, 160, 140))
    pinned = [s for s in stories if s["kind"] in ("lead", "medium")]
    for s in pinned:
        px, py = proj(s["lon"], s["lat"])
        dx, dy = PIN_DX.get(s["n"], (0, 0))
        px, py = px + dx, py + dy
        r = 7
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=(255, 255, 255), width=1)
        num = str(s["n"])
        fnt = font(SANS_B, 8 if len(num) < 2 else 7)
        d.text((px - d.textlength(num, font=fnt) / 2, py - 5), num,
               font=fnt, fill=(255, 255, 255))

    # --- medium cards (10, two columns x five rows) -----------------------
    d.text((14, 590), "MORE OF THE DAY — TEN STORIES WITH A SCENE EACH",
           font=font(SANS_B, 10), fill=NAVY)
    d.line([14, 604, W - 14, 604], fill=NAVY, width=1)
    mcol_w = 494
    mxs = [14, 14 + mcol_w + 8]
    for i, s in enumerate(mediums):
        col, row = i % 2, i // 2
        cx = mxs[col]
        cy = 608 + row * 30
        chip_w = 44
        draw_scene(img, d, s["scene"], cx, cy, chip_w, 28)
        d.rectangle([cx, cy, cx + chip_w, cy + 28], outline=LINE, width=1)
        tx = cx + chip_w + 6
        tw = mcol_w - chip_w - 6
        hl = wrap(d, f"{s['n']}. {s['headline']}", font(SANS_B, 10.5),
                  tw - 72, max_lines=1)
        d.text((tx, cy), hl[0], font=font(SANS_B, 10.5), fill=INK)
        hw = d.textlength(hl[0], font=font(SANS_B, 10.5))
        badge(d, tx + hw + 8, cy, s["certainty"], font(SANS_B, 7))
        bl = wrap(d, f"{s['body']} — {s['source']}", font(SANS, 9), tw,
                  max_lines=1)
        d.text((tx, cy + 14), bl[0], font=font(SANS, 9), fill=GREY)

    # --- also-today list (20 one-liners, three columns) -------------------
    ay = 764
    d.text((14, ay), "ALSO TODAY — 20 MORE STORIES",
           font=font(SANS_B, 10), fill=NAVY)
    d.line([14, ay + 14, W - 14, ay + 14], fill=NAVY, width=1)
    acol_w = 326
    axs = [14, 14 + acol_w + gap, 14 + 2 * (acol_w + gap)]
    per_col = 7
    for i, s in enumerate(alsos):
        col, row = i // per_col, i % per_col
        cx = axs[col]
        cy = ay + 20 + row * 12
        dot = BADGE[s["certainty"]]
        d.ellipse([cx, cy + 2, cx + 6, cy + 8], fill=dot)
        fnt = font(SANS, 9.5)
        txt = f"{s['n']}. {s['headline']}"
        if d.textlength(txt, font=fnt) > acol_w - 10:
            fnt = font(SANS, 9)
        d.text((cx + 9, cy), txt, font=fnt, fill=INK)

    # --- region strip ------------------------------------------------------
    ry = 874
    counts = {}
    order = []
    for s in stories:
        if s["region"] not in counts:
            counts[s["region"]] = 0
            order.append(s["region"])
        counts[s["region"]] += 1
    chip_w = (996 - 8 * 6) // 9
    for i, region in enumerate(order):
        cx = 14 + i * (chip_w + 6)
        d.rounded_rectangle([cx, ry, cx + chip_w, ry + 28], radius=4,
                            fill=(232, 236, 242), outline=LINE, width=1)
        label = f"{region.upper()} · {counts[region]}"
        fnt = font(SANS_B, 8)
        while d.textlength(label, font=fnt) > chip_w - 8 and fnt.size > 6:
            fnt = font(SANS_B, fnt.size - 1)
        d.text((cx + (chip_w - d.textlength(label, font=fnt)) / 2, ry + 9),
               label, font=fnt, fill=NAVY)

    # --- UTC timeline ------------------------------------------------------
    ty = 908
    d.rectangle([14, ty, W - 14, ty + 34], fill=(232, 236, 242))
    d.text((22, ty + 4), "UTC TIMELINE", font=font(SANS_B, 9), fill=NAVY)
    d.text((22, ty + 18), "26 NOV 2026", font=font(SANS, 8), fill=GREY)
    tl = data["timeline"]
    slot = (W - 28 - 110) / len(tl)
    for i, (t, ev) in enumerate(tl):
        cx = 14 + 110 + i * slot + 4
        d.text((cx, ty + 3), t, font=font(SANS_B, 9.5), fill=RED)
        el = wrap(d, ev, font(SANS, 8), slot - 8, max_lines=2)
        yy = ty + 15
        for line in el:
            d.text((cx, yy), line, font=font(SANS, 8), fill=INK)
            yy += 9

    # --- date check --------------------------------------------------------
    dy = 948
    d.rectangle([14, dy, W - 14, dy + 40], outline=LINE, width=1)
    d.text((22, dy + 3), "DATE CHECK", font=font(SANS_B, 9), fill=RED)
    dl = wrap(d, data["date_check"], font(SANS, 8.5), W - 28 - 16,
              max_lines=2)
    yy = dy + 15
    for line in dl:
        d.text((22, yy), line, font=font(SANS, 8.5), fill=GREY)
        yy += 11

    # --- footer ------------------------------------------------------------
    d.text((14, 993), "All stories dated Thursday 26 November 2026 (UTC) · "
           "Sources as credited · Three hero scenes rendered by AI, the "
           "rest drawn in code — no photographs",
           font=font(SANS, 8.5), fill=GREY)
    d.text((14, 1006), "Certainty:  CONFIRMED = multiple major outlets  ·  "
           "REPORTED = single source or claim reported today",
           font=font(SANS, 8.5), fill=GREY)

    img.save(os.path.join(HERE, "entry.png"), format="PNG")
    print("wrote entry.png")


if __name__ == "__main__":
    main()
