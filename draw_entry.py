#!/usr/bin/env python3
"""Draw the Sum 27 Round 5 broadsheet: 42 stories from Friday 27 November 2026.

Build-time renderer only. It runs here, on the builder's machine, and saves
entry.png (exactly 1024 x 1024, valid PNG, at most 1 MiB). The grading entry
point is main.py, which only copies entry.png byte for byte; it never runs
this file. All artwork is flat vector-style drawing done with Pillow; the
scenes are illustrations, never photographs.

Layout (1024 x 1024, top to bottom): navy top band, date headline, red
italic subhead, region pills, UTC timeline strip, three hero cards beside a
numbers sidebar, ten medium cards in two rows of five, the ALSO ON list
beside the world map, a DATE CHECK strip, and a footer line.
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W = H = 1024
MARGIN = 10

# ---------------------------------------------------------------- palette
PAPER = (250, 246, 236)
NAVY = (16, 32, 64)
NAVY_SOFT = (28, 48, 88)
RED = (178, 34, 34)
RED_DARK = (150, 24, 24)
GOLD = (212, 175, 55)
GOLD_SOFT = (232, 196, 90)
INK = (24, 24, 24)
GREY = (96, 96, 96)
GREY_LINE = (190, 184, 172)
CARD = (255, 255, 255)
GREEN = (34, 139, 80)
GREEN_DARK = (22, 100, 56)
AMBER = (176, 124, 12)
PURPLE = (110, 68, 150)
TEAL = (14, 120, 120)
ORANGE = (198, 96, 20)

STATUS_FILL = {
    "OFFICIAL": GREEN_DARK,
    "REPORTED": PURPLE,
    "ON RECORD": (28, 78, 150),
    "CLAIM": AMBER,
    "ONGOING": RED_DARK,
}

REGION_FILL = {
    "EUROPE": NAVY_SOFT,
    "MIDDLE EAST": RED_DARK,
    "AFRICA": PURPLE,
    "ASIA": GREEN_DARK,
    "AMERICAS": TEAL,
    "OCEANIA": ORANGE,
    "WORLD": (90, 90, 90),
}

# ---------------------------------------------------------------- fonts
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_IT = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- text help
WARNINGS = []


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(draw, text, fnt, max_w, max_lines, tag):
    """Wrap text to max_lines; warn (and ellipsize) if it does not fit."""
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) > max_lines:
        WARNINGS.append("%s: %d lines, only %d fit: %r" % (tag, len(lines), max_lines, text))
        lines = lines[:max_lines]
        while lines and draw.textlength(lines[-1] + " ...", font=fnt) > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + " ..."
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


# ---------------------------------------------------------------- small parts
def pill(draw, x, y, text, fnt, fill, fg=(255, 255, 255), pad_x=7, height=None):
    """A rounded label; returns the x just past its right edge."""
    w = int(text_w(draw, text, fnt)) + 2 * pad_x
    h = height if height is not None else int(fnt.size * 1.55)
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=fill)
    draw.text((x + pad_x, y + (h - fnt.size) // 2 - 1), text, font=fnt, fill=fg)
    return x + w


def number_disc(draw, cx, cy, number, r=11, fill=NAVY, fg=(255, 255, 255), size=12):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=(255, 255, 255), width=1)
    fnt = font(SANS_B, size)
    tw = text_w(draw, str(number), fnt)
    draw.text((cx - tw / 2, cy - size / 2 - 1), str(number), font=fnt, fill=fg)


def flag(draw, x, y, code):
    """A tiny 15x10 simplified flag: horizontal stripes unless noted."""
    w, h = 15, 10
    stripes = {
        "US": ["#B22234", "#FFFFFF", "#B22234", "#FFFFFF", "#B22234"],
        "GB": ["#012169", "#FFFFFF", "#C8102E"],
        "DE": ["#000000", "#DD0000", "#FFCE00"],
        "NO": ["#BA0C2F", "#FFFFFF", "#00205B"],
        "LV": ["#9E3039", "#FFFFFF", "#9E3039"],
        "UA": ["#0057B7", "#FFD700"],
        "RS": ["#C6363C", "#0C4076", "#FFFFFF"],
        "ES": ["#AA151B", "#F1BF00", "#AA151B"],
        "BE": ["#000000", "#FDDA24", "#EF3340"],
        "BR": ["#009739", "#FEDF00", "#002776"],
        "IT": ["#009246", "#FFFFFF", "#CE2B37"],
        "CH": ["#DA291C", "#FFFFFF", "#DA291C"],
        "KE": ["#000000", "#922529", "#006341"],
        "HK": ["#DE2910", "#FFFFFF", "#DE2910"],
        "IN": ["#FF9933", "#FFFFFF", "#138808"],
        "AU": ["#00247D", "#FFFFFF", "#00247D"],
        "QA": ["#8A1538", "#FFFFFF", "#8A1538"],
        "JP": ["#FFFFFF", "#BC002D", "#FFFFFF"],
        "JM": ["#009B3A", "#FED100", "#000000"],
        "CR": ["#002B7F", "#FFFFFF", "#CE1126", "#FFFFFF", "#002B7F"],
        "PR": ["#ED0000", "#FFFFFF", "#ED0000", "#FFFFFF", "#0050A4"],
        "CD": ["#007FFF", "#F7D618", "#CE1026"],
        "CA": ["#FF0000", "#FFFFFF", "#FF0000"],
        "MX": ["#006847", "#FFFFFF", "#CE1126"],
        "NZ": ["#00247D", "#FFFFFF", "#CC142B"],
        "FR": ["#0055A4", "#FFFFFF", "#EF4135"],
        "KR": ["#FFFFFF", "#CD2E3A", "#0047A0"],
        "CN": ["#DE2910", "#FFDE00", "#DE2910"],
        "ZA": ["#007A4D", "#FFB81C", "#DE3831"],
    }
    cols = stripes.get(code, ["#888888", "#CCCCCC", "#888888"])
    n = len(cols)
    for i, c in enumerate(cols):
        y0 = y + i * h / n
        y1 = y + (i + 1) * h / n
        draw.rectangle([x, y0, x + w, y1], fill=c)
    draw.rectangle([x, y, x + w, y + h], outline=(120, 120, 120), width=1)


# ---------------------------------------------------------------- scenes
def scene_bg(draw, box, fill):
    draw.rectangle(box, fill=fill)


def hero_wellington(draw, box):
    """Parliament hemicycle: 130 seat dots split by party, legend below."""
    x0, y0, x1, y1 = box
    scene_bg(draw, box, (214, 230, 238))
    # Beehive + parliament block silhouettes at the back, low contrast.
    draw.rectangle([x0 + 8, y1 - 34, x0 + 46, y1 - 8], fill=(176, 188, 198))
    draw.polygon([(x0 + 8, y1 - 34), (x0 + 27, y1 - 46), (x0 + 46, y1 - 34)], fill=(150, 164, 178))
    draw.rectangle([x0 + 52, y1 - 26, x0 + 96, y1 - 8], fill=(188, 198, 206))
    # Hemicycle dots, centre near the bottom middle.
    cx, cy = (x0 + x1) // 2 + 38, y1 - 36
    parties = [
        ("#7A1F2B", 5),    # Te Pati Maori
        ("#2E7D32", 17),   # Greens
        ("#C62828", 36),   # Labour
        ("#26A69A", 7),    # Opportunity
        ("#1565C0", 40),   # National
        ("#F9A825", 13),   # ACT
        ("#263238", 12),   # NZ First
    ]
    dots = []
    for colour, count in parties:
        dots.extend([colour] * count)
    rows = 5
    per_row = [26, 26, 26, 26, 26]
    idx = 0
    for r in range(rows):
        radius = 56 - r * 10
        n = per_row[r]
        for i in range(n):
            ang = math.pi * (1 - (i + 0.5) / n)  # left to right over the top
            px = cx + radius * math.cos(ang)
            py = cy - radius * math.sin(ang) * 0.82
            if idx < len(dots):
                draw.ellipse([px - 2.6, py - 2.6, px + 2.6, py + 2.6], fill=dots[idx])
            idx += 1
    draw.text((x0 + 6, y0 + 4), "130 SEATS", font=font(SANS_B, 9), fill=NAVY)
    # Legend strip, two rows so every party fits.
    lx, ly = x0 + 6, y1 - 20
    legend = [("#1565C0", "NAT 40"), ("#C62828", "LAB 36"),
              ("#2E7D32", "GRN 17"), ("#F9A825", "ACT 13"),
              ("#263238", "NZF 12"), ("#7A1F2B", "TPM 5"),
              ("#26A69A", "OPP 7")]
    for row in (legend[:4], legend[4:]):
        lx = x0 + 6
        for colour, label in row:
            draw.rectangle([lx, ly + 2, lx + 8, ly + 10], fill=colour)
            lx += 11
            f = font(SANS_B, 8)
            draw.text((lx, ly), label, font=f, fill=NAVY)
            lx += int(text_w(draw, label, f)) + 7
        ly += 10


def hero_shanghai(draw, box):
    """Rising candlesticks over a city skyline at dusk."""
    x0, y0, x1, y1 = box
    scene_bg(draw, box, (18, 38, 66))
    # Stars / grid.
    for gx in range(x0 + 12, x1, 26):
        draw.line([gx, y0 + 6, gx, y1 - 30], fill=(38, 60, 92), width=1)
    # Skyline silhouettes.
    import random
    rnd = random.Random(7)
    bx = x0 + 4
    while bx < x1 - 10:
        bw = rnd.randint(10, 20)
        bh = rnd.randint(14, 34)
        draw.rectangle([bx, y1 - bh, bx + bw, y1], fill=(10, 24, 46))
        for wy in range(y1 - bh + 4, y1 - 4, 7):
            for wx in range(bx + 3, bx + bw - 2, 6):
                if rnd.random() < 0.4:
                    draw.rectangle([wx, wy, wx + 2, wy + 3], fill=(240, 200, 90))
        bx += bw + 3
    # Candlesticks rising left to right.
    candles = [(0.10, 0.62, 0.70), (0.20, 0.55, 0.66), (0.30, 0.58, 0.64),
               (0.40, 0.45, 0.58), (0.50, 0.48, 0.56), (0.60, 0.36, 0.50),
               (0.70, 0.38, 0.46), (0.80, 0.26, 0.40), (0.90, 0.28, 0.36)]
    wbox, hbox = x1 - x0, y1 - y0 - 30
    pts = []
    for fx, lo, hi in candles:
        cxp = x0 + fx * wbox
        top = y0 + hi * hbox * 0.55
        bot = y0 + lo * hbox * 0.75 + 8
        draw.rectangle([cxp - 4, top, cxp + 4, bot], fill=(46, 204, 113))
        draw.line([cxp, top - 5, cxp, bot + 5], fill=(46, 204, 113), width=1)
        pts.append((cxp, top))
    draw.line(pts, fill=GOLD, width=2)
    draw.polygon([(pts[-1][0], pts[-1][1]), (pts[-1][0] + 8, pts[-1][1] - 2),
                  (pts[-1][0] + 2, pts[-1][1] + 6)], fill=GOLD)
    draw.text((x0 + 6, y0 + 4), "CSI 300  +4.0%", font=font(SANS_B, 10), fill=GOLD_SOFT)


def hero_gulf(draw, box):
    """Bulk carrier at sea with smoke from the stern, Gulf map inset."""
    x0, y0, x1, y1 = box
    scene_bg(draw, box, (246, 214, 170))
    draw.rectangle([x0, y0, x1, y0 + 34], fill=(250, 228, 190))
    draw.ellipse([x1 - 52, y0 + 4, x1 - 22, y0 + 30], fill=(252, 236, 180))
    # Sea bands.
    draw.rectangle([x0, y0 + 34, x1, y1], fill=(58, 122, 158))
    draw.rectangle([x0, y0 + 52, x1, y1], fill=(44, 104, 142))
    for wy in (y0 + 44, y0 + 62, y0 + 76):
        for wx in range(x0 + 8, x1 - 8, 26):
            draw.line([wx, wy, wx + 12, wy], fill=(120, 178, 205), width=1)
    # Ship: hull, deck, superstructure, funnel.
    hx0, hy = x0 + 18, y0 + 52
    draw.polygon([(hx0, hy), (hx0 + 118, hy), (hx0 + 108, hy + 14), (hx0 + 6, hy + 14)],
                 fill=(38, 48, 60))
    draw.rectangle([hx0 + 78, hy - 16, hx0 + 104, hy], fill=(226, 226, 226))
    draw.rectangle([hx0 + 84, hy - 22, hx0 + 98, hy - 16], fill=(178, 34, 34))
    for cxp in range(hx0 + 12, hx0 + 74, 14):
        draw.rectangle([cxp, hy - 9, cxp + 10, hy], fill=(200, 120, 60))
    # Smoke plume from the stern.
    for i, (sx, sy, sr) in enumerate([(hx0 + 108, hy - 8, 5), (hx0 + 116, hy - 16, 7),
                                      (hx0 + 124, hy - 26, 9), (hx0 + 132, hy - 34, 7)]):
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(90, 90, 90))
    # Map inset: Gulf of Oman.
    ix0, iy0, ix1, iy1 = x1 - 78, y0 + 4, x1 - 6, y0 + 34
    draw.rounded_rectangle([ix0, iy0, ix1, iy1], radius=3, fill=(232, 240, 244),
                           outline=NAVY, width=1)
    draw.polygon([(ix0 + 8, iy1 - 8), (ix0 + 22, iy0 + 8), (ix0 + 44, iy0 + 10),
                  (ix0 + 62, iy0 + 16), (ix0 + 58, iy1 - 6), (ix0 + 30, iy1 - 10)],
                 fill=(196, 204, 190))
    draw.ellipse([ix0 + 44, iy0 + 12, ix0 + 50, iy0 + 18], fill=RED)
    draw.text((ix0 + 4, iy1 - 11), "GULF OF OMAN", font=font(SANS_B, 6), fill=NAVY)


# ---- medium-card scenes (each ~183 x 52) ---------------------------------
def sc_dwp(draw, box):
    x0, y0, x1, y1 = box
    scene_bg(draw, box, (226, 232, 238))
    draw.rounded_rectangle([x0 + 10, y0 + 8, x0 + 118, y1 - 8], radius=3,
                           fill=(255, 255, 255), outline=(120, 130, 140), width=1)
    draw.rectangle([x0 + 10, y0 + 8, x0 + 118, y0 + 18], fill=(178, 34, 34))
    for dx in (0, 8, 16):
        draw.ellipse([x0 + 16 + dx, y0 + 12, x0 + 20 + dx, y0 + 16], fill=(255, 255, 255))
    draw.ellipse([x0 + 44, y0 + 24, x0 + 62, y0 + 40], fill=(255, 255, 255),
                 outline=RED, width=2)
    draw.line([x0 + 60, y0 + 38, x0 + 72, y0 + 26], fill=RED, width=2)
    draw.line([x0 + 60, y0 + 38, x0 + 48, y0 + 26], fill=RED, width=2)
    f = font(SANS_B, 8)
    draw.text((x0 + 76, y0 + 26), "SERVICE", font=f, fill=RED)
    draw.text((x0 + 76, y0 + 35), "UNAVAILABLE", font=f, fill=RED)
    # Padlock.
    px, py = x1 - 46, y0 + 10
    draw.arc([px + 6, py, px + 26, py + 16], 180, 360, fill=NAVY, width=3)
    draw.rounded_rectangle([px, py + 12, px + 32, py + 34], radius=3, fill=NAVY)
    draw.ellipse([px + 13, py + 19, px + 19, py + 25], fill=GOLD)
    draw.rectangle([px + 15, py + 24, px + 17, py + 30], fill=GOLD)


def sc_reichstag(draw, box):
    x0, y0, x1, y1 = box
    scene_bg(draw, box, (210, 224, 232))
    draw.rectangle([x0 + 22, y1 - 26, x1 - 22, y1 - 6], fill=(176, 164, 148))
    for cxp in range(x0 + 30, x1 - 30, 14):
        draw.rectangle([cxp, y1 - 22, cxp + 6, y1 - 10], fill=(120, 108, 92))
    draw.polygon([(x0 + 62, y1 - 26), (x0 + 92, y1 - 26), (x0 + 84, y1 - 38),
                  (x0 + 70, y1 - 38)], fill=(150, 140, 124))
    draw.arc([x0 + 66, y1 - 48, x0 + 88, y1 - 26], 180, 360, fill=(96, 140, 170), width=3)
    draw.line([x0 + 77, y1 - 48, x0 + 77, y1 - 40], fill=(96, 140, 170), width=2)


def sc_court(draw, box, guilty=True):
    x0, y0, x1, y1 = box
    scene_bg(draw, box, (232, 220, 200))
    draw.rectangle([x0 + 30, y1 - 30, x1 - 30, y1 - 6], fill=(150, 118, 82))
    draw.rectangle([x0 + 30, y1 - 34, x1 - 30, y1 - 30], fill=(120, 94, 64))
    for cxp in (x0 + 40, x0 + 82, x0 + 124):
        draw.rectangle([cxp, y1 - 44, cxp + 8, y1 - 34], fill=(190, 170, 140))
    # Gavel.
    draw.line([x0 + 118, y0 + 12, x0 + 150, y0 + 30], fill=(90, 60, 30), width=4)
    draw.rectangle([x0 + 108, y0 + 8, x0 + 128, y0 + 18], fill=(120, 80, 40))
    draw.ellipse([x0 + 96, y0 + 26, x0 + 116, y0 + 34], fill=(90, 60, 30))


def sc_ottawa(draw, box):
    x0, y0, x1, y1 = box
    scene_bg(draw, box, (214, 226, 236))
    draw.rectangle([x0 + 26, y1 - 28, x1 - 26, y1 - 6], fill=(200, 200, 196))
    draw.polygon([(x0 + 26, y1 - 28), (x0 + 92, y1 - 28), (x0 + 59, y1 - 42)], fill=(170, 170, 166))
    for cxp in range(x0 + 34, x1 - 34, 16):
        draw.rectangle([cxp, y1 - 24, cxp + 6, y1 - 10], fill=(255, 255, 255))
    draw.rectangle([x0 + 120, y1 - 44, x0 + 126, y1 - 28], fill=(170, 170, 166))
    draw.polygon([(x0 + 116, y1 - 44), (x0 + 130, y1 - 44), (x0 + 123, y1 - 52)], fill=(150, 150, 146))


def sc_gaza(draw, box):
    x0, y0, x1, y1 = box
    scene_bg(draw, box, (240, 196, 140))
    draw.ellipse([x1 - 40, y0 + 4, x1 - 16, y0 + 24], fill=(250, 224, 170))
    for bx, bh, bw in [(x0 + 8, 30, 22), (x0 + 34, 38, 18), (x0 + 56, 26, 24),
                       (x0 + 84, 34, 20), (x0 + 108, 28, 22), (x0 + 134, 36, 20)]:
        draw.rectangle([bx, y1 - bh, bx + bw, y1 - 6], fill=(120, 96, 78))
        draw.rectangle([bx + 4, y1 - bh - 6, bx + bw - 4, y1 - bh], fill=(96, 76, 60))
    draw.rectangle([x0, y1 - 6, x1, y1], fill=(90, 74, 60))
    for sx, sy, sr in [(x0 + 44, y0 + 12, 5), (x0 + 52, y0 + 6, 7), (x0 + 120, y0 + 10, 6)]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(140, 130, 120))


def sc_sub(draw, box):
    x0, y0, x1, y1 = box
    scene_bg(draw, box, (196, 214, 226))
    draw.rectangle([x0, y0 + 30, x1, y1], fill=(52, 108, 148))
    for wy in (y0 + 38, y0 + 46):
        for wx in range(x0 + 6, x1 - 6, 24):
            draw.line([wx, wy, wx + 10, wy], fill=(140, 190, 215), width=1)
    draw.rounded_rectangle([x0 + 22, y0 + 16, x0 + 150, y0 + 32], radius=8, fill=(38, 48, 60))
    draw.rectangle([x0 + 70, y0 + 6, x0 + 96, y0 + 16], fill=(38, 48, 60))
    draw.rectangle([x0 + 150, y0 + 18, x0 + 160, y0 + 30], fill=(38, 48, 60))
    draw.line([x0 + 96, y0 + 8, x0 + 112, y0 + 2], fill=(200, 60, 60), width=2)
    draw.polygon([(x0 + 112, y0 + 2), (x0 + 118, y0 + 6), (x0 + 110, y0 + 8)], fill=(200, 60, 60))


def sc_grain(draw, box):
    x0, y0, x1, y1 = box
    scene_bg(draw, box, (238, 226, 190))
    draw.rectangle([x0, y0 + 32, x1, y1], fill=(86, 140, 170))
    for wx in range(x0 + 6, x1 - 6, 22):
        draw.line([wx, y0 + 40, wx + 10, y0 + 40], fill=(170, 210, 230), width=1)
    for sx in (x0 + 16, x0 + 78):
        draw.polygon([(sx, y0 + 30), (sx + 48, y0 + 30), (sx + 42, y0 + 38), (sx + 6, y0 + 38)],
                     fill=(60, 60, 60))
        draw.rectangle([sx + 32, y0 + 14, sx + 44, y0 + 30], fill=(200, 200, 200))
        draw.rectangle([sx + 8, y0 + 22, sx + 26, y0 + 30], fill=(214, 164, 60))
    # Wheat stalk.
    wx, wy = x1 - 26, y0 + 8
    draw.line([wx, wy + 22, wx, wy], fill=(160, 120, 40), width=2)
    for dy in range(0, 20, 5):
        draw.ellipse([wx - 5, wy + dy, wx - 1, wy + dy + 5], fill=(214, 164, 60))
        draw.ellipse([wx + 1, wy + dy, wx + 5, wy + dy + 5], fill=(214, 164, 60))


def sc_palace(draw, box):
    x0, y0, x1, y1 = box
    scene_bg(draw, box, (232, 214, 196))
    draw.rectangle([x0 + 14, y1 - 30, x1 - 14, y1 - 6], fill=(168, 92, 66))
    draw.rectangle([x0 + 14, y1 - 34, x1 - 14, y1 - 30], fill=(140, 72, 52))
    for cxp in range(x0 + 22, x1 - 22, 18):
        draw.rectangle([cxp, y1 - 26, cxp + 9, y1 - 14], fill=(240, 220, 190))
    draw.rectangle([x0 + 76, y1 - 44, x0 + 100, y1 - 34], fill=(140, 72, 52))
    draw.polygon([(x0 + 74, y1 - 44), (x0 + 102, y1 - 44), (x0 + 88, y1 - 52)], fill=(120, 60, 44))
    draw.rectangle([x0 + 84, y1 - 26, x0 + 92, y1 - 6], fill=(90, 50, 36))


def sc_vial(draw, box):
    x0, y0, x1, y1 = box
    scene_bg(draw, box, (220, 236, 224))
    # Vial.
    draw.rounded_rectangle([x0 + 26, y0 + 12, x0 + 52, y1 - 8], radius=4, fill=(255, 255, 255),
                           outline=(90, 130, 110), width=1)
    draw.rectangle([x0 + 30, y0 + 6, x0 + 48, y0 + 12], fill=(60, 110, 130))
    draw.rectangle([x0 + 30, y0 + 30, x0 + 48, y1 - 10], fill=(120, 190, 220))
    draw.line([x0 + 30, y0 + 30, x0 + 48, y0 + 30], fill=(60, 110, 130), width=1)
    # Syringe, diagonal.
    draw.line([x0 + 66, y1 - 12, x0 + 130, y0 + 10], fill=(70, 70, 70), width=3)
    draw.rectangle([x0 + 96, y0 + 12, x0 + 122, y0 + 24], fill=(200, 220, 230),
                   outline=(70, 70, 70), width=1)
    draw.line([x0 + 130, y0 + 10, x0 + 142, y0 + 4], fill=(70, 70, 70), width=1)
    draw.line([x0 + 66, y1 - 12, x0 + 58, y1 - 6], fill=(70, 70, 70), width=3)
    f = font(SANS_B, 8)
    draw.text((x0 + 130, y0 + 30), "mRNA", font=f, fill=GREEN_DARK)


def sc_moto(draw, box):
    x0, y0, x1, y1 = box
    scene_bg(draw, box, (238, 226, 214))
    draw.rectangle([x0, y1 - 10, x1, y1], fill=(120, 120, 116))
    for wx in range(x0 + 4, x1 - 4, 18):
        draw.line([wx, y1 - 5, wx + 9, y1 - 5], fill=(255, 255, 255), width=2)
    # Motorcycle: two wheels, body, rider hint.
    for cxp in (x0 + 40, x0 + 128):
        draw.ellipse([cxp - 15, y1 - 34, cxp + 15, y1 - 4], outline=(30, 30, 30), width=4)
        draw.ellipse([cxp - 5, y1 - 24, cxp + 5, y1 - 14], outline=(120, 120, 120), width=1)
    draw.polygon([(x0 + 40, y1 - 26), (x0 + 78, y1 - 30), (x0 + 96, y1 - 20),
                  (x0 + 128, y1 - 24), (x0 + 128, y1 - 18), (x0 + 60, y1 - 16)],
                 fill=(178, 34, 34))
    draw.line([x0 + 96, y1 - 30, x0 + 112, y1 - 38], fill=(30, 30, 30), width=3)
    draw.ellipse([x0 + 106, y1 - 48, x0 + 118, y1 - 36], fill=(30, 30, 30))
    f = font(SANS_B, 9)
    draw.text((x0 + 8, y0 + 4), "93", font=f, fill=RED_DARK)


# ---------------------------------------------------------------- map
# Coarse continent outlines in (lon, lat); equirectangular projection.
CONTINENTS = [
    # North America
    [(-168, 66), (-158, 71), (-140, 70), (-128, 71), (-115, 68), (-100, 69),
     (-88, 68), (-82, 66), (-76, 62), (-68, 58), (-60, 55), (-55, 47),
     (-60, 44), (-66, 44), (-70, 42), (-75, 39), (-76, 35), (-81, 31),
     (-84, 30), (-89, 29), (-91, 19), (-96, 19), (-97, 16), (-92, 15),
     (-87, 13), (-83, 9), (-79, 9), (-81, 13), (-84, 16), (-88, 15),
     (-90, 14), (-94, 16), (-97, 22), (-105, 20), (-110, 23), (-114, 29),
     (-120, 34), (-124, 40), (-124, 48), (-130, 55), (-140, 60), (-152, 58),
     (-162, 58), (-168, 66)],
    # South America
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -32), (-72, -40), (-74, -50), (-70, -54), (-66, -55),
     (-62, -50), (-58, -42), (-52, -33), (-48, -28), (-41, -23), (-39, -15),
     (-35, -8), (-35, -5), (-40, -3), (-44, -2), (-50, 0), (-52, 4),
     (-58, 6), (-62, 9), (-68, 11), (-72, 12), (-76, 10), (-79, 9)],
    # Africa
    [(-6, 35), (0, 36), (10, 37), (12, 34), (20, 32), (30, 31), (32, 31),
     (35, 28), (38, 22), (40, 15), (43, 11), (46, 11), (51, 12), (51, 5),
     (48, 0), (44, -5), (40, -10), (40, -16), (36, -20), (33, -26),
     (28, -33), (20, -35), (17, -32), (15, -27), (12, -18), (13, -12),
     (12, -6), (9, -1), (9, 4), (4, 6), (-3, 5), (-8, 5), (-13, 8),
     (-17, 12), (-17, 15), (-16, 20), (-15, 25), (-13, 28), (-10, 31),
     (-6, 35)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 44), (-2, 48), (-5, 48), (0, 50), (2, 52),
     (4, 53), (8, 57), (10, 59), (6, 62), (12, 64), (18, 69), (25, 71),
     (32, 70), (40, 68), (48, 68), (55, 69), (68, 73), (80, 73), (95, 76),
     (110, 74), (125, 72), (140, 72), (155, 70), (170, 67), (178, 65),
     (170, 60), (162, 56), (156, 51), (142, 50), (140, 40), (135, 35),
     (130, 33), (127, 35), (122, 31), (120, 24), (114, 22), (109, 18),
     (105, 9), (100, 7), (98, 10), (94, 17), (91, 22), (88, 22), (85, 19),
     (80, 15), (77, 8), (75, 12), (72, 20), (68, 23), (62, 25), (57, 26),
     (54, 26), (51, 29), (48, 30), (44, 29), (40, 31), (36, 36), (33, 36),
     (30, 36), (27, 37), (23, 36), (23, 40), (19, 42), (15, 44), (12, 44),
     (8, 44), (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 37), (-10, 36)],
    # Australia
    [(114, -22), (114, -30), (115, -35), (120, -34), (124, -33), (130, -32),
     (132, -32), (136, -35), (140, -38), (145, -38), (150, -37), (153, -32),
     (153, -27), (150, -23), (146, -19), (142, -15), (142, -11), (136, -12),
     (132, -11), (126, -14), (122, -17), (118, -20), (114, -22)],
]

# Story number -> (lon, lat) for the thirteen drawn stories.
PIN_LONLAT = {
    1: (174.8, -41.3),    # Wellington
    2: (124.0, 34.0),     # Shanghai / Seoul
    3: (58.0, 24.0),      # Gulf of Oman
    4: (-0.1, 51.5),      # London
    5: (13.4, 52.5),      # Berlin
    6: (39.7, -4.0),      # Mombasa
    7: (-75.7, 45.4),     # Ottawa
    8: (34.5, 31.5),      # Gaza
    9: (39.8, 64.6),      # Severodvinsk
    10: (30.5, 50.5),     # Kyiv
    11: (-99.1, 19.4),    # Mexico City
    12: (32.5, 0.0),      # Entebbe
    13: (-0.4, 39.5),     # Valencia
}

# Display nudges (dx, dy in px) so the crowded European pins stay readable.
PIN_NUDGE = {
    4: (-7, 6), 5: (7, -7), 9: (6, -2), 10: (8, 3), 13: (-6, 4), 8: (7, 4),
}


def draw_map(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rounded_rectangle(box, radius=4, fill=(214, 228, 234), outline=NAVY, width=1)
    f_title = font(SANS_B, 12)
    draw.text((x0 + 8, y0 + 5), "WHERE IT HAPPENED", font=f_title, fill=NAVY)
    f_note = font(SANS, 9)
    note = "pins = story numbers"
    draw.text((x1 - 8 - text_w(draw, note, f_note), y0 + 6), note, font=f_note, fill=GREY)

    mx0, my0, mx1, my1 = x0 + 6, y0 + 24, x1 - 6, y1 - 6
    mw, mh = mx1 - mx0, my1 - my0

    def proj(lon, lat):
        return (mx0 + (lon + 180) / 360.0 * mw,
                my0 + (85 - lat) / 150.0 * mh)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=(232, 224, 196), outline=(160, 150, 128))
    # New Zealand dot.
    nzx, nzy = proj(167.0, -42.0)
    draw.ellipse([nzx - 2, nzy - 2, nzx + 2, nzy + 2], fill=(232, 224, 196),
                 outline=(160, 150, 128))

    f_pin = font(SANS_B, 8)
    for num in range(1, 14):
        lon, lat = PIN_LONLAT[num]
        tx, ty = proj(lon, lat)
        dx, dy = PIN_NUDGE.get(num, (0, 0))
        px, py = tx + dx, ty + dy
        if (dx, dy) != (0, 0):
            draw.line([tx, ty, px, py], fill=(120, 120, 120), width=1)
            draw.ellipse([tx - 1.5, ty - 1.5, tx + 1.5, ty + 1.5], fill=NAVY)
        r = 7
        draw.ellipse([px - r, py - r, px + r, py + r], fill=RED, outline=(255, 255, 255), width=1)
        tw = text_w(draw, str(num), f_pin)
        draw.text((px - tw / 2, py - 4.5), str(num), font=f_pin, fill=(255, 255, 255))


# ---------------------------------------------------------------- cards
def hero_card(draw, box, num, place, badge, category, cat_fill, headline,
              deck, source, status, scene_fn):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=CARD, outline=NAVY, width=1)
    # Top strip: number + place, badge at right.
    draw.rectangle([x0, y0, x1, y0 + 20], fill=NAVY)
    f_place = font(SANS_B, 12)
    number_disc(draw, x0 + 13, y0 + 10, num, r=8, fill=GOLD, fg=NAVY, size=10)
    draw.text((x0 + 26, y0 + 4), place, font=f_place, fill=(255, 255, 255))
    f_badge = font(SANS_B, 9)
    bw = int(text_w(draw, badge, f_badge)) + 12
    draw.rounded_rectangle([x1 - 6 - bw, y0 + 4, x1 - 6, y0 + 16], radius=6, fill=GOLD)
    draw.text((x1 - 6 - bw + 6, y0 + 5), badge, font=f_badge, fill=NAVY)
    # Scene.
    scene_fn(draw, (x0 + 1, y0 + 21, x1 - 1, y0 + 107))
    ty = y0 + 112
    f_cat = font(SANS_B, 10)
    draw.text((x0 + 7, ty), category, font=f_cat, fill=cat_fill)
    ty += 14
    f_head = font(SERIF, 17)
    lines = fit(draw, headline, f_head, x1 - x0 - 14, 2, "hero %d headline" % num)
    ty = draw_lines(draw, lines, x0 + 7, ty, f_head, NAVY, 19)
    ty += 2
    f_deck = font(SANS, 11)
    lines = fit(draw, deck, f_deck, x1 - x0 - 14, 3, "hero %d deck" % num)
    ty = draw_lines(draw, lines, x0 + 7, ty, f_deck, INK, 13)
    # Source + status pill at the bottom.
    f_src = font(SANS, 9)
    draw.text((x0 + 7, y1 - 17), source, font=f_src, fill=GREY)
    f_st = font(SANS_B, 9)
    pill(draw, x1 - 7 - int(text_w(draw, status, f_st)) - 14, y1 - 19,
         status, f_st, STATUS_FILL[status], height=14)


def medium_card(draw, box, num, place, badge, category, cat_fill, headline,
                deck, source, status, scene_fn):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=CARD, outline=NAVY, width=1)
    draw.rectangle([x0, y0, x1, y0 + 16], fill=NAVY)
    f_place = font(SANS_B, 10)
    number_disc(draw, x0 + 11, y0 + 8, num, r=7, fill=GOLD, fg=NAVY, size=9)
    draw.text((x0 + 22, y0 + 3), place, font=f_place, fill=(255, 255, 255))
    if badge:
        f_badge = font(SANS_B, 8)
        bw = int(text_w(draw, badge, f_badge)) + 10
        draw.rounded_rectangle([x1 - 5 - bw, y0 + 3, x1 - 5, y0 + 13], radius=5, fill=GOLD)
        draw.text((x1 - 5 - bw + 5, y0 + 3.5), badge, font=f_badge, fill=NAVY)
    scene_fn(draw, (x0 + 1, y0 + 16, x1 - 1, y0 + 64))
    ty = y0 + 67
    f_cat = font(SANS_B, 9)
    draw.text((x0 + 6, ty), category, font=f_cat, fill=cat_fill)
    ty += 11
    f_head = font(SERIF, 13)
    lines = fit(draw, headline, f_head, x1 - x0 - 12, 2, "card %d headline" % num)
    ty = draw_lines(draw, lines, x0 + 6, ty, f_head, NAVY, 14)
    ty += 1
    f_deck = font(SANS, 11)
    lines = fit(draw, deck, f_deck, x1 - x0 - 12, 2, "card %d deck" % num)
    ty = draw_lines(draw, lines, x0 + 6, ty, f_deck, INK, 12)
    f_src = font(SANS, 9)
    draw.text((x0 + 6, y1 - 15), source, font=f_src, fill=GREY)
    f_st = font(SANS_B, 8)
    pill(draw, x1 - 6 - int(text_w(draw, status, f_st)) - 12, y1 - 17,
         status, f_st, STATUS_FILL[status], height=13)


# ---------------------------------------------------------------- data
HEROES = [
    dict(num=1, place="WELLINGTON", badge="66 NEEDED", category="OCEANIA · ELECTION",
         cat_fill=ORANGE,
         headline="NZ coalition falls one seat short in final count",
         deck="Final count: coalition 65 of 130 seats; 66 needed. Opportunity's 7 MPs hold the balance.",
         source="Electoral Commission · AP · Reuters", status="OFFICIAL",
         scene=hero_wellington),
    dict(num=2, place="SHANGHAI · SEOUL", badge="CSI 300 +4%", category="ASIA · MARKETS",
         cat_fill=GREEN_DARK,
         headline="Asian stocks surge as Beijing pledges support",
         deck="CSI 300 +4%, best day since Oct 2024; chip index +17.6%, a record. Kospi 4,915.68, +4.34%.",
         source="CNBC · Yonhap · Reuters", status="REPORTED",
         scene=hero_shanghai),
    dict(num=3, place="GULF OF OMAN", badge="158 REDIRECTED", category="MIDDLE EAST · IRAN WAR",
         cat_fill=RED_DARK,
         headline="US disables a ship running Iran's blockade",
         deck="CENTCOM: US aircraft disabled the Pacific Archer; crew unharmed. Iran says two tankers hit mines — CLAIM.",
         source="US Central Command · Reuters", status="OFFICIAL",
         scene=hero_gulf),
]

MEDIUMS = [
    dict(num=4, place="LONDON", badge="DWP PRECAUTION", category="EUROPE · CYBER",
         cat_fill=NAVY_SOFT,
         headline="Cyber incident takes UK benefit sites offline",
         deck="Benefit sites offline as a precaution; payments unaffected.",
         source="DWP · NCSC", status="OFFICIAL", scene=sc_dwp),
    dict(num=5, place="BERLIN", badge="VOTE 317–260", category="EUROPE · BUDGET",
         cat_fill=NAVY_SOFT,
         headline="Bundestag passes €556bn budget",
         deck="2027 budget passes 317–260; borrowing about €210bn.",
         source="Bundestag", status="OFFICIAL", scene=sc_reichstag),
    dict(num=6, place="MOMBASA", badge="GUILTY — 123", category="AFRICA · JUSTICE",
         cat_fill=PURPLE,
         headline="Cult leader guilty over 123 deaths",
         deck="Court convicts Paul Mackenzie of manslaughter; 123 deaths.",
         source="Kenyan court · BBC", status="OFFICIAL", scene=sc_court),
    dict(num=7, place="OTTAWA", badge="BILL 21 UPHELD", category="AMERICAS · LAW",
         cat_fill=TEAL,
         headline="Top court upholds Quebec's Bill 21",
         deck="Ban on religious symbols for public servants largely valid.",
         source="Supreme Court · BBC", status="OFFICIAL", scene=sc_ottawa),
    dict(num=8, place="GAZA", badge="CLAIM", category="MIDDLE EAST · CONFLICT",
         cat_fill=RED_DARK,
         headline="Hamas chief's son survives strike",
         deck="Dawn raid hits al-Hayya family; four killed elsewhere.",
         source="Hamas · Al Jazeera · Reuters", status="CLAIM", scene=sc_gaza),
    dict(num=9, place="SEVERODVINSK", badge="ZIRCON MISSILES", category="EUROPE · DEFENCE",
         cat_fill=NAVY_SOFT,
         headline="Putin unveils Zircon-armed submarine",
         deck="Submarine Perm joins the navy; five more promised by 2030.",
         source="Kremlin · Al Jazeera", status="OFFICIAL", scene=sc_sub),
    dict(num=10, place="KYIV", badge="GRAIN SHIPS", category="EUROPE · WAR",
         cat_fill=NAVY_SOFT,
         headline="Ukraine offers Black Sea ceasefire",
         deck="Ceasefire to protect grain exports; awaits Moscow's reply.",
         source="FM Sybiha · Al Jazeera", status="ON RECORD", scene=sc_grain),
    dict(num=11, place="MEXICO CITY", badge="FORMAL COMPLAINT", category="AMERICAS · DIPLOMACY",
         cat_fill=TEAL,
         headline="Mexico protests US DEA tip line",
         deck="Protests DEA tip line: coordination, not subordination.",
         source="Sheinbaum · Al Jazeera", status="ON RECORD", scene=sc_palace),
    dict(num=12, place="ENTEBBE", badge="FIRST IN AFRICA", category="AFRICA · HEALTH",
         cat_fill=PURPLE,
         headline="Uganda opens mRNA Ebola trial",
         deck="First mRNA Ebola trial in Africa; DR Congo toll 5,700+ (WHO).",
         source="UVRI · Euronews", status="OFFICIAL", scene=sc_vial),
    dict(num=13, place="VALENCIA", badge="8 TITLES", category="EUROPE · SPORT",
         cat_fill=NAVY_SOFT,
         headline="Marc Márquez to retire from MotoGP",
         deck="Eight-time champion says Valencia will be his last race.",
         source="Márquez · BBC Sport", status="ON RECORD", scene=sc_moto),
]

# (number, flag code, city, one line) — 29 items, 14 to 42.
ALSO_ON = [
    (14, "US", "Washington", "Air Force Cloud One breached (Reuters)"),
    (15, "US", "New York", "Black Friday web sales top $9.7bn (Adobe)"),
    (16, "US", "New York", "SpaceX shares jump 4.8% on Musk gift (CNBC)"),
    (17, "DE", "Walldorf", "SAP weighs 10,000+ job cuts in AI shift (reports)"),
    (18, "NO", "Oslo", "Norse Atlantic files for bankruptcy (company)"),
    (19, "LV", "Riga", "NATO jets scrambled over Russian drone (Euronews)"),
    (20, "UA", "Kyiv", "Laser weapon downs Russian drone, a first (Brave1)"),
    (21, "RS", "Belgrade", "Students pick chemist Saic for president (DW)"),
    (22, "ES", "Madrid", "Last campaign day before Sunday vote (BBC)"),
    (23, "BE", "Brussels", "Kanal-Centre Pompidou museum opens (DW)"),
    (24, "BR", "Brasilia", "Brazil rebukes Macron's “doped” meat jibe (BBC)"),
    (25, "ES", "El Hierro", "8+ dead as migrant boat sinks (rescuers)"),
    (26, "IT", "Rome", "Sudan, S. Sudan top hunger hotspots (FAO)"),
    (27, "CH", "Geneva", "WHO: measles fight stalls, “it is back” (WHO)"),
    (28, "KE", "Nairobi", "Ex-governor Obado jailed 25 years (court)"),
    (29, "HK", "Hong Kong", "Octopus hack hits ~30,000 users (SCMP)"),
    (30, "IN", "New Delhi", "Police free 164 from foreign scam ring (SCMP)"),
    (31, "AU", "Melbourne", "North Melbourne win AFLW flag 44–18 (ABC)"),
    (32, "AU", "Brisbane", "England bowl Australia out for 108 in T20 (ABC)"),
    (33, "GB", "Nottingham", "Forest beat Chelsea 3–2 (BBC)"),
    (34, "QA", "Lusail", "Antonelli fastest in Qatar GP practice (BBC)"),
    (35, "JP", "Tokyo", "Malinin breaks Chen's short-program record (JT)"),
    (36, "JM", "Texas", "Jamaica into World Cup after 3–0 win (CNA)"),
    (37, "US", "New York", "Gold climbs to $3,625 an ounce (Reuters)"),
    (38, "US", "New York", "US 10-year yield sits near 4.91% (CNBC)"),
    (39, "GB", "London", "FTSE 100 closes up 0.77% (Investing.com)"),
    (40, "CR", "San José", "Costa Rica bars UN envoy Albanese (AJ)"),
    (41, "PR", "San Juan", "Thousands join “outrage” protest (AP)"),
    (42, "CD", "Lubero", "Uganda to pull troops from Congo town (UPDF)"),
]

NUMBERS = [
    ("65/130", "NZ coalition seats; 66 needed"),
    ("+17.6%", "China chip index: a record day"),
    ("4,915.68", "Kospi close, up 4.34%"),
    ("123", "deaths in the Kenyan cult verdict"),
    ("€556bn", "German 2027 budget, 317–260"),
    ("158", "ships redirected by CENTCOM"),
]

TIMELINE = [
    ("01:00", "NZ final count"),
    ("06:30", "Nikkei +2.11%"),
    ("08:11", "DWP cyber statement"),
    ("11:15", "AFLW three-peat"),
    ("16:30", "FTSE +0.77%"),
    ("18:00", "S&P 500 +1.60%"),
]

REGIONS = [("EUROPE", 16), ("MIDDLE EAST", 3), ("AFRICA", 4), ("ASIA", 4),
           ("AMERICAS", 11), ("OCEANIA", 3), ("WORLD", 1)]

LEFT_OUT = [
    ("Kuwait drone strike kills 2 Italians", "Thu 26 Nov"),
    ("US Thanksgiving storm blackouts", "Thu 26 Nov"),
    ("EU budget summit ends with no deal", "Thu 26 Nov"),
    ("Diesel tanker capsizes off Ibiza", "Thu 26 Nov"),
    ("Guinea-Bissau vote delayed to 2028", "Thu 26 Nov"),
    ("Cairo tanker fire, 31 dead", "Wed 25 Nov"),
    ("Depardieu sent to trial", "Thu 26 Nov"),
    ("Estonia shuts Russia crossings", "15 Nov"),
]


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Top band.
    draw.rectangle([0, 0, W, 20], fill=NAVY)
    f_band = font(SANS_B, 12)
    draw.text((MARGIN, 3), "THE WORLD IN ONE DAY", font=f_band, fill=GOLD)
    right = "42 STORIES · 7 REGIONS · ALL FROM THIS ONE DAY"
    draw.text((W - MARGIN - text_w(draw, right, f_band), 3), right, font=f_band, fill=GOLD)

    # Date headline.
    f_head = font(SERIF, 52)
    title = "Friday 27 November 2026"
    tw = text_w(draw, title, f_head)
    draw.text(((W - tw) / 2, 22), title, font=f_head, fill=NAVY)

    # Red italic subhead naming the three heroes.
    f_sub = font(SERIF_IT, 17)
    sub = ("Wellington's coalition falls one seat short, Asian stocks surge on "
           "Beijing's pledge, and the US disables a ship running Iran's blockade.")
    while text_w(draw, sub, f_sub) > W - 2 * MARGIN and f_sub.size > 13:
        f_sub = font(SERIF_IT, f_sub.size - 1)
    tw = text_w(draw, sub, f_sub)
    draw.text(((W - tw) / 2, 80), sub, font=f_sub, fill=RED)

    # Region pills, centred.
    f_pill = font(SANS_B, 11)
    pill_widths = []
    for name, count in REGIONS:
        label = "%s %d" % (name, count)
        pill_widths.append(int(text_w(draw, label, f_pill)) + 16)
    gap = 6
    total = sum(pill_widths) + gap * (len(REGIONS) - 1)
    x = (W - total) / 2
    y_pills = 102
    for (name, count), pw in zip(REGIONS, pill_widths):
        label = "%s %d" % (name, count)
        draw.rounded_rectangle([x, y_pills, x + pw, y_pills + 20], radius=10,
                               fill=REGION_FILL[name])
        draw.text((x + 8, y_pills + 3), label, font=f_pill, fill=(255, 255, 255))
        x += pw + gap

    # Timeline strip.
    y_tl = 128
    draw.rectangle([MARGIN, y_tl, W - MARGIN, y_tl + 20], fill=NAVY)
    f_tl_t = font(SANS_B, 11)
    f_tl_l = font(SANS, 11)
    tx = MARGIN + 8
    draw.text((tx, y_tl + 3), "UTC", font=f_tl_t, fill=GOLD)
    tx += int(text_w(draw, "UTC", f_tl_t)) + 14
    seg_w = (W - MARGIN - tx - 6) / len(TIMELINE)
    for time, label in TIMELINE:
        draw.text((tx, y_tl + 3), time, font=f_tl_t, fill=GOLD)
        tx += int(text_w(draw, time, f_tl_t)) + 5
        draw.text((tx, y_tl + 3), label, font=f_tl_l, fill=(255, 255, 255))
        tx += seg_w - int(text_w(draw, time, f_tl_t)) - 5

    # Heroes + numbers sidebar.
    y_hero = 154
    hero_h = 236
    side_x = W - MARGIN - 224
    hero_w = (side_x - MARGIN - MARGIN - 2 * 8) // 3
    hx = MARGIN
    for hero in HEROES:
        hero_card(draw, (hx, y_hero, hx + hero_w, y_hero + hero_h), scene_fn=hero["scene"], **{k: v for k, v in hero.items() if k != "scene"})
        hx += hero_w + 8
    # Sidebar.
    sx0, sy0, sx1, sy1 = side_x, y_hero, W - MARGIN, y_hero + hero_h
    draw.rectangle([sx0, sy0, sx1, sy1], fill=NAVY)
    f_side_t = font(SANS_B, 12)
    draw.text((sx0 + 10, sy0 + 8), "THE DAY IN NUMBERS", font=f_side_t, fill=GOLD)
    draw.line([sx0 + 10, sy0 + 28, sx1 - 10, sy0 + 28], fill=(90, 110, 150), width=1)
    f_num = font(SANS_B, 18)
    f_lab = font(SANS, 10)
    ny = sy0 + 32
    for value, label in NUMBERS:
        draw.text((sx0 + 10, ny), value, font=f_num, fill=GOLD)
        ny += 21
        lines = fit(draw, label, f_lab, sx1 - sx0 - 20, 1, "number label %s" % value)
        draw.text((sx0 + 10, ny), lines[0], font=f_lab, fill=(255, 255, 255))
        ny += 11

    # Medium cards, two rows of five.
    y_med = y_hero + hero_h + 6
    med_h = 146
    med_w = (W - 2 * MARGIN - 4 * 7) // 5
    for row in range(2):
        mx = MARGIN
        for card in MEDIUMS[row * 5:(row + 1) * 5]:
            medium_card(draw, (mx, y_med + row * (med_h + 6), mx + med_w,
                               y_med + row * (med_h + 6) + med_h),
                        scene_fn=card["scene"],
                        **{k: v for k, v in card.items() if k != "scene"})
            mx += med_w + 7

    # ALSO ON list + map.
    y_list = y_med + 2 * med_h + 6 + 6
    f_list_t = font(SANS_B, 13)
    draw.text((MARGIN, y_list), "ALSO ON FRIDAY 27 NOVEMBER", font=f_list_t, fill=NAVY)
    draw.line([MARGIN, y_list + 18, W - MARGIN, y_list + 18], fill=NAVY, width=1)
    list_y0 = y_list + 24
    list_h = 188
    map_x = W - MARGIN - 316
    draw_map(draw, (map_x, list_y0 - 4, W - MARGIN, list_y0 + list_h))
    # Two columns of list items.
    col_w = (map_x - MARGIN - 12) // 2
    f_item = font(SANS, 11)
    f_item_b = font(SANS_B, 11)
    half = 15
    for col, items in enumerate([ALSO_ON[:half], ALSO_ON[half:]]):
        cx = MARGIN + col * (col_w + 12)
        iy = list_y0
        for num, code, city, line in items:
            flag(draw, cx, iy + 1, code)
            num_s = "%d" % num
            draw.text((cx + 19, iy), num_s, font=f_item_b, fill=NAVY)
            tx = cx + 19 + int(text_w(draw, num_s, f_item_b)) + 4
            city_s = city + " — "
            draw.text((tx, iy), city_s, font=f_item_b, fill=INK)
            tx += int(text_w(draw, city_s, f_item_b))
            avail = cx + col_w - tx
            lines = fit(draw, line, f_item, avail, 1, "also-on %d" % num)
            draw.text((tx, iy), lines[0], font=f_item, fill=INK)
            iy += 12
    list_bottom = list_y0 + list_h

    # DATE CHECK strip.
    y_dc = list_bottom + 8
    draw.rounded_rectangle([MARGIN, y_dc, W - MARGIN, y_dc + 52], radius=4,
                           fill=(255, 240, 240), outline=RED, width=2)
    f_dc_t = font(SANS_B, 12)
    draw.text((MARGIN + 8, y_dc + 5), "DATE CHECK", font=f_dc_t, fill=RED)
    f_dc = font(SANS, 11)
    rule = ("Every story on this page happened or was first reported on "
            "Friday 27 November 2026 (UTC). Left out because they broke earlier:")
    draw.text((MARGIN + 8, y_dc + 22), rule, font=f_dc, fill=INK)
    left = "  ·  ".join("%s (%s)" % (name, when) for name, when in LEFT_OUT)
    lines = fit(draw, left, f_dc, W - 2 * MARGIN - 16, 2, "date-check left-out")
    draw_lines(draw, lines, MARGIN + 8, y_dc + 36, f_dc, INK, 13)
    # Footer line.
    y_ft = y_dc + 52 + 6
    f_ft = font(SANS, 10)
    foot = ("OFFICIAL an authority's own count, ruling or statement · REPORTED carried by "
            "named outlets · ON RECORD a named person said it · CLAIM one side's account · "
            "ONGOING still unfolding. Scenes are drawn illustrations, not photographs.")
    lines = fit(draw, foot, f_ft, W - 2 * MARGIN, 2, "footer")
    draw_lines(draw, lines, MARGIN, y_ft, f_ft, GREY, 12)

    img.save(OUT, optimize=True)
    size = os.path.getsize(OUT)
    print("saved %s  %dx%d  %d bytes" % (OUT, W, H, size))
    if WARNINGS:
        print("WARNINGS (%d):" % len(WARNINGS))
        for wmsg in WARNINGS:
            print("  -", wmsg)
    if size > 1024 * 1024:
        print("ERROR: over 1 MiB")
        sys.exit(1)


if __name__ == "__main__":
    main()
