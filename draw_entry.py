#!/usr/bin/env python3
"""Draw the Sum 27 Round 5 fixed broadsheet: 43 stories from Friday 27 Nov 2026.

Build-time program only. Renders the square 1024x1024 page and saves it as
entry.png next to this file. Run:  python3 draw_entry.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

# ---------------------------------------------------------------- palette
PAPER = (247, 241, 227)
NAVY = (20, 38, 76)
NAVY2 = (28, 52, 96)
INK = (26, 26, 26)
RED = (179, 39, 30)
GOLD = (201, 162, 39)
GOLD_LT = (232, 197, 92)
CREAM_LINE = (210, 198, 168)
GRAY = (90, 90, 90)
WHITE = (255, 255, 255)
GREEN = (46, 107, 52)
BLUE = (37, 99, 235)
TEAL = (15, 118, 110)
MAROON = (124, 58, 45)
PURPLE = (107, 114, 128)
ORANGE = (194, 94, 10)

# ---------------------------------------------------------------- fonts
FD = "/usr/share/fonts/truetype/dejavu/"
FL = "/usr/share/fonts/truetype/liberation/"

def serif(size, bold=False, italic=False):
    if bold and italic:
        return ImageFont.truetype(FL + "LiberationSerif-BoldItalic.ttf", size)
    if bold:
        return ImageFont.truetype(FL + "LiberationSerif-Bold.ttf", size)
    if italic:
        return ImageFont.truetype(FL + "LiberationSerif-Italic.ttf", size)
    return ImageFont.truetype(FL + "LiberationSerif-Regular.ttf", size)

def sans(size, bold=False, italic=False):
    if bold and italic:
        return ImageFont.truetype(FL + "LiberationSans-BoldItalic.ttf", size)
    if bold:
        return ImageFont.truetype(FL + "LiberationSans-Bold.ttf", size)
    if italic:
        return ImageFont.truetype(FL + "LiberationSans-Italic.ttf", size)
    return ImageFont.truetype(FL + "LiberationSans-Regular.ttf", size)

# ---------------------------------------------------------------- helpers
def wrap(d, text, font, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if d.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def text_h(font):
    a, b = font.getbbox("Ag")[1], font.getbbox("Ag")[3]
    return b - a

def draw_wrapped(d, x, y, text, font, color, max_w, leading=None):
    lines = wrap(d, text, font, max_w)
    lh = leading if leading else int(text_h(font) * 1.28)
    for i, ln in enumerate(lines):
        d.text((x, y + i * lh), ln, font=font, fill=color)
    return y + len(lines) * lh

def pill(d, x, y, text, font, fg, bg, pad_x=8, h=None):
    w = int(d.textlength(text, font=font)) + 2 * pad_x
    h = h if h else int(text_h(font) + 10)
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg)
    d.text((x + pad_x, y + (h - text_h(font)) // 2 - 1), text, font=font, fill=fg)
    return w

STATUS_COLORS = {
    "OFFICIAL": (46, 107, 52),
    "REPORTED": (37, 99, 235),
    "ON RECORD": (124, 58, 180),
    "CLAIM": (194, 94, 10),
    "ONGOING": (160, 120, 10),
}

def status_pill(d, x_right, y, label, font):
    bg = STATUS_COLORS[label]
    w = int(d.textlength(label, font=font)) + 14
    d.rounded_rectangle([x_right - w, y, x_right, y + 15], radius=7, fill=bg)
    d.text((x_right - w + 7, y + 2), label, font=font, fill=WHITE)
    return w

def num_circle(d, cx, cy, n, r=10):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY, outline=WHITE, width=1)
    f = sans(11 if n < 10 else 10, bold=True)
    t = str(n)
    d.text((cx - d.textlength(t, font=f) / 2, cy - text_h(f) // 2 - 1), t,
           font=f, fill=WHITE)

# ---------------------------------------------------------------- scenes
def scene_wellington(d, x, y, w, h):
    """Parliament hemicycle: seat dots split by party."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 228, 240))
    d.rectangle([x, y, x + w, y + 26], fill=(186, 205, 224))
    # hemicycle arcs of dots — supersampled smooth round dots, placed at
    # equal arc-length steps (no diamonds, no overlap, no side bunching)
    parties = [("National", 40, (43, 94, 167)), ("ACT", 13, (242, 197, 0)),
               ("NZ First", 12, (31, 31, 31)), ("Labour", 36, (216, 42, 32)),
               ("Greens", 17, (58, 158, 77)), ("TPM", 5, (122, 31, 31)),
               ("Opportunity", 7, (42, 165, 160))]
    cx, cy = x + w // 2, y + h - 28
    import math
    flat = []
    for name, n, col in parties:
        flat += [col] * n
    d.line([cx - 64, cy, cx + 64, cy], fill=NAVY, width=2)
    # counts per arc proportional to arc length -> uniform ~3.8 px spacing
    rows = [11, 18, 26, 34, 41]  # 130 seats
    SS, R_DOT = 4, 1.6
    tile = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    idx = 0
    for ri, count in enumerate(rows):
        R = 16 + ri * 11
        b = R * 0.64
        # sample the half-ellipse densely, then walk equal arc-length steps
        N = 720
        pts = [(R * math.cos(math.pi * (1 - i / N)),
                b * math.sin(math.pi * (1 - i / N))) for i in range(N + 1)]
        cum = [0.0]
        for i in range(1, N + 1):
            cum.append(cum[-1] + math.hypot(pts[i][0] - pts[i - 1][0],
                                            pts[i][1] - pts[i - 1][1]))
        total = cum[-1]
        j = 0
        for k in range(count):
            s = total * (k + 0.5) / count
            while j < N and cum[j + 1] < s:
                j += 1
            seg = cum[j + 1] - cum[j] or 1.0
            f = (s - cum[j]) / seg
            ox = pts[j][0] + f * (pts[j + 1][0] - pts[j][0])
            oy = pts[j][1] + f * (pts[j + 1][1] - pts[j][1])
            col = flat[idx % len(flat)]
            idx += 1
            px = (cx - x + ox) * SS
            py = (cy - y - oy) * SS
            r = R_DOT * SS
            td.ellipse([px - r, py - r, px + r, py + r], fill=col + (255,))
    tile = tile.resize((w, h), Image.LANCZOS)
    d._image.paste(tile, (x, y), tile)
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(247, 241, 227))
    d.text((x + 8, y + h - 20), "LEFT 58    TOP 7    GOV 65",
           font=sans(9, bold=True), fill=NAVY)

def scene_markets(d, x, y, w, h):
    """Rising candlesticks over a city skyline at dusk."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 42, 74))
    import random
    rnd = random.Random(7)
    # skyline
    bx = x
    while bx < x + w - 8:
        bw = rnd.randint(12, 22)
        bh = rnd.randint(18, 46)
        d.rectangle([bx, y + h - bh, bx + bw, y + h], fill=(16, 30, 56))
        for wy in range(y + h - bh + 4, y + h - 4, 8):
            for wx in range(bx + 3, bx + bw - 3, 7):
                if rnd.random() < 0.45:
                    d.rectangle([wx, wy, wx + 2, wy + 3], fill=(232, 197, 92))
        bx += bw + 2
    # candlesticks rising left to right
    base = y + h - 12
    n = 9
    for i in range(n):
        cx0 = x + 14 + i * ((w - 28) // n)
        top = base - (14 + i * 6)
        bot = top + 16
        col = (58, 190, 110) if i % 3 else (90, 220, 140)
        d.rectangle([cx0, top, cx0 + 7, bot], fill=col)
        d.line([cx0 + 3, top - 5, cx0 + 3, bot + 5], fill=col, width=2)
    d.line([x + 8, base - 78, x + w - 8, base - 14], fill=(232, 197, 92), width=2)

def scene_ship(d, x, y, w, h):
    """Bulk carrier at sea, smoke, small Gulf inset."""
    d.rectangle([x, y, x + w, y + h], fill=(246, 214, 150))
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(52, 110, 150))
    d.rectangle([x, y + h - 34, x + w, y + h - 28], fill=(90, 150, 185))
    # ship
    d.polygon([(x + 30, y + h - 34), (x + 150, y + h - 34), (x + 138, y + h - 16),
               (x + 44, y + h - 16)], fill=(140, 40, 32))
    d.rectangle([x + 46, y + h - 62, x + 128, y + h - 34], fill=(90, 60, 50))
    for i in range(4):
        d.rectangle([x + 50 + i * 20, y + h - 58, x + 66 + i * 20, y + h - 40],
                    fill=[(43, 94, 167), (242, 197, 0), (58, 158, 77), (216, 42, 32)][i])
    d.rectangle([x + 132, y + h - 70, x + 140, y + h - 34], fill=(60, 60, 60))
    # smoke puffs rising from the funnel, kept left of the badge
    for i, (sx, sy, r) in enumerate([(x + 130, y + 28, 8), (x + 140, y + 20, 9),
                                     (x + 152, y + 14, 8)]):
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(120, 120, 120))
    # blast star at stern
    import math
    sx, sy = x + 146, y + h - 44
    for k in range(8):
        a = math.pi * k / 4
        d.line([sx, sy, sx + 12 * math.cos(a), sy + 12 * math.sin(a)],
               fill=(242, 197, 0), width=2)
    # inset map, below the badge so nothing overlaps it
    ix, iy, iw, ih = x + w - 66, y + 28, 60, 38
    d.rectangle([ix, iy, ix + iw, iy + ih], fill=(235, 230, 210),
                outline=NAVY, width=1)
    d.text((ix + 4, iy + 2), "GULF", font=sans(7, bold=True), fill=NAVY)
    d.text((ix + 4, iy + 12), "OF OMAN", font=sans(7, bold=True), fill=NAVY)
    d.ellipse([ix + 38, iy + 22, ix + 46, iy + 30], fill=RED, outline=WHITE, width=1)

def scene_dwp(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 240))
    d.rectangle([x + 8, y + 4, x + w - 46, y + h - 4], fill=WHITE, outline=(150, 160, 175))
    d.rectangle([x + 8, y + 4, x + w - 46, y + 12], fill=(200, 210, 222))
    d.ellipse([x + 12, y + 16, x + 30, y + 34], fill=RED)
    d.line([x + 16, y + 20, x + 26, y + 30], fill=WHITE, width=3)
    d.line([x + 26, y + 20, x + 16, y + 30], fill=WHITE, width=3)
    d.text((x + 36, y + 16), "SERVICE", font=sans(9, bold=True), fill=INK)
    d.text((x + 36, y + 26), "UNAVAILABLE", font=sans(9, bold=True), fill=INK)
    # padlock
    px, py = x + w - 38, y + 8
    d.arc([px + 4, py, px + 20, py + 14], 180, 360, fill=(60, 60, 60), width=3)
    d.rectangle([px, py + 12, px + 24, py + 28], fill=(60, 60, 60))
    d.ellipse([px + 9, py + 18, px + 15, py + 24], fill=(242, 197, 0))

def scene_reichstag(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(205, 220, 235))
    d.rectangle([x + 14, y + h - 26, x + w - 14, y + h - 8], fill=(120, 130, 145))
    for cx0 in range(x + 20, x + w - 20, 14):
        d.rectangle([cx0, y + h - 40, cx0 + 6, y + h - 26], fill=(240, 240, 240))
    d.rectangle([x + 18, y + h - 44, x + w - 18, y + h - 40], fill=(90, 100, 115))
    # glass dome
    d.pieslice([x + w // 2 - 20, y + 2, x + w // 2 + 20, y + 42], 180, 360,
               fill=(140, 180, 210), outline=(70, 90, 110))
    d.rectangle([x + w // 2 - 2, y + 2, x + w // 2 + 2, y + 16], fill=(70, 90, 110))
    # flag, lower left so it never meets the top-right badge
    d.line([x + 12, y + 16, x + 12, y + 36], fill=INK, width=2)
    d.rectangle([x + 12, y + 16, x + 28, y + 21], fill=(0, 0, 0))
    d.rectangle([x + 12, y + 21, x + 28, y + 26], fill=(216, 42, 32))
    d.rectangle([x + 12, y + 26, x + 28, y + 31], fill=(242, 197, 0))

def scene_court(d, x, y, w, h, leaf=False):
    d.rectangle([x, y, x + w, y + h], fill=(232, 222, 200))
    d.rectangle([x + 10, y + h - 12, x + w - 10, y + h - 4], fill=(90, 80, 70))
    for cx0 in range(x + 22, x + w - 22, 24):
        d.rectangle([cx0, y + 14, cx0 + 8, y + h - 12], fill=(250, 246, 236),
                    outline=(150, 140, 120))
    d.polygon([(x + 8, y + 16), (x + w - 8, y + 16), (x + w // 2, y + 2)],
              fill=(150, 130, 110))
    if leaf:
        # maple leaf dot, bottom right corner, clear of the badge
        d.ellipse([x + w - 24, y + h - 16, x + w - 12, y + h - 4], fill=(216, 42, 32))
    # gavel
    d.line([x + w // 2 - 14, y + h - 26, x + w // 2 + 14, y + h - 34],
           fill=(90, 60, 30), width=4)
    d.rectangle([x + w // 2 - 18, y + h - 30, x + w // 2 - 6, y + h - 22],
                fill=(120, 80, 40))

def scene_gaza(d, x, y, w, h):
    # layered dusk sky: deep orange up top fading to pale gold at the horizon
    top_c = (228, 112, 34)
    bot_c = (252, 216, 140)
    for yy in range(h):
        f = yy / max(h - 1, 1)
        col = tuple(int(top_c[i] + (bot_c[i] - top_c[i]) * f) for i in range(3))
        d.line([x, y + yy, x + w, y + yy], fill=col)
    # low sun with a soft halo, bottom-right corner, well clear of the badge
    sx, sy = x + w - 14, y + h - 10
    d.ellipse([sx - 11, sy - 11, sx + 11, sy + 11], fill=(252, 228, 164))
    d.ellipse([sx - 7, sy - 7, sx + 7, sy + 7], fill=(250, 198, 108))
    # skyline: (left, width, height, roof) — flat, pitched, or broken top
    towers = [
        (2, 18, 16, "flat"), (22, 20, 22, "pitched"), (44, 18, 14, "broken"),
        (64, 20, 26, "flat"), (86, 20, 30, "flat"), (108, 18, 20, "pitched"),
        (128, 20, 17, "flat"), (150, 18, 12, "flat"),
    ]
    shades = [(96, 74, 58), (78, 60, 48), (110, 84, 62), (70, 55, 45)]
    for i, (bx, bw, bh, roof) in enumerate(towers):
        col = shades[i % len(shades)]
        base = y + h
        top_y = base - bh
        if roof == "broken":
            # jagged broken top edge on the damaged building
            d.polygon([(x + bx, base), (x + bx, top_y + 4), (x + bx + 5, top_y),
                       (x + bx + 9, top_y + 5), (x + bx + 13, top_y + 1),
                       (x + bx + bw, top_y + 6), (x + bx + bw, base)], fill=col)
        else:
            d.rectangle([x + bx, top_y, x + bx + bw, base], fill=col)
            if roof == "pitched":
                d.polygon([(x + bx, top_y), (x + bx + bw // 2, top_y - 6),
                           (x + bx + bw, top_y)], fill=(58, 46, 38))
        # windows in rows, a few of them lit
        start = top_y + (8 if roof == "broken" else 5)
        for wy in range(start, base - 4, 6):
            for wx in range(bx + 4, bx + bw - 3, 6):
                lit = (wx * 7 + wy * 3 + i) % 5 == 0
                d.rectangle([x + wx, wy, x + wx + 2, wy + 3],
                            fill=(240, 200, 100) if lit else (52, 42, 34))
    # thin antenna on the tallest tower
    d.line([x + 96, y + h - 30, x + 96, y + h - 36], fill=(60, 48, 40), width=1)
    # rubble mounds and scattered debris blocks along the base
    for rx, rw, rh in [(30, 16, 4), (70, 12, 3), (118, 14, 4), (156, 10, 3)]:
        d.polygon([(x + rx, y + h), (x + rx + rw // 2, y + h - rh),
                   (x + rx + rw, y + h)], fill=(88, 72, 58))
    for dx0, dy0 in [(24, 36), (58, 37), (104, 36), (140, 37)]:
        d.rectangle([x + dx0, y + dy0, x + dx0 + 4, y + dy0 + 3], fill=(70, 58, 46))
    # two thin wispy smoke columns rising from central rooftops only —
    # kept clear of the place name (top-left) and the badge (top-right)
    for cx0, y0, y1 in [(74, 14, 2), (117, 20, 8)]:
        for k in range(4):
            yy = y0 - (y0 - y1) * k / 3
            xx = cx0 + (k % 2) * 2 - 1
            r = 2 + (k % 2)
            d.ellipse([x + xx - r, y + yy - r, x + xx + r, y + yy + r],
                      fill=(168, 158, 148))

def scene_sub(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(70, 120, 160))
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(40, 85, 120))
    # hull
    d.rounded_rectangle([x + 18, y + 20, x + w - 18, y + 36], radius=8, fill=(40, 45, 55))
    d.rectangle([x + w // 2 - 16, y + 10, x + w // 2 + 16, y + 22], fill=(40, 45, 55))
    d.polygon([(x + w - 18, y + 24), (x + w - 6, y + 28), (x + w - 18, y + 32)],
              fill=(40, 45, 55))
    for i in range(3):
        d.ellipse([x + 34 + i * 16, y + 26, x + 38 + i * 16, y + 30], fill=(120, 180, 220))
    # missile streak, low and clear of the top-right badge
    d.line([x + w - 44, y + 28, x + w - 20, y + 24], fill=(242, 197, 0), width=2)
    d.ellipse([x + w - 20, y + 21, x + w - 14, y + 27], fill=(242, 197, 0))

def scene_grain(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(160, 200, 225))
    d.rectangle([x, y + h - 20, x + w, y + h], fill=(52, 110, 150))
    for sx0 in (14, 62, 110):
        d.polygon([(x + sx0, y + h - 20), (x + sx0 + 44, y + h - 20),
                   (x + sx0 + 38, y + h - 10), (x + sx0 + 6, y + h - 10)],
                  fill=(90, 60, 40))
        d.rectangle([x + sx0 + 8, y + h - 34, x + sx0 + 20, y + h - 20], fill=(240, 230, 210))
    # wheat stalk in the gap between place name and badge
    d.line([x + 88, y + 6, x + 88, y + 30], fill=(180, 140, 40), width=2)
    for k in range(4):
        d.ellipse([x + 82, y + 6 + k * 6, x + 88, y + 11 + k * 6], fill=(220, 180, 60))
        d.ellipse([x + 88, y + 6 + k * 6, x + 94, y + 11 + k * 6], fill=(220, 180, 60))

def scene_palace(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(210, 190, 170))
    d.rectangle([x + 8, y + 18, x + w - 8, y + h - 6], fill=(150, 60, 50))
    for cx0 in range(x + 14, x + w - 14, 18):
        d.rectangle([cx0, y + 26, cx0 + 8, y + h - 10], fill=(240, 230, 215))
    d.rectangle([x + w // 2 - 14, y + 6, x + w // 2 + 14, y + 20], fill=(120, 50, 45))
    d.polygon([(x + w // 2 - 16, y + 8), (x + w // 2 + 16, y + 8),
               (x + w // 2, y - 2)], fill=(120, 50, 45))
    # flag, lower right so it never meets the top-right badge
    d.line([x + w - 26, y + h - 26, x + w - 26, y + h - 8], fill=INK, width=2)
    d.rectangle([x + w - 26, y + h - 26, x + w - 10, y + h - 21], fill=(0, 104, 71))
    d.rectangle([x + w - 26, y + h - 21, x + w - 10, y + h - 16], fill=(255, 255, 255))
    d.rectangle([x + w - 26, y + h - 16, x + w - 10, y + h - 11], fill=(206, 17, 38))

def scene_vial(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 235, 225))
    # vial, shifted down so it never meets the place name at the top
    d.rectangle([x + 30, y + 18, x + 58, y + h - 6], fill=(255, 255, 255),
                outline=(90, 120, 100), width=2)
    d.rectangle([x + 34, y + 12, x + 54, y + 18], fill=(60, 90, 100))
    d.rectangle([x + 34, y + h - 16, x + 54, y + h - 6], fill=(90, 180, 140))
    d.text((x + 36, y + 22), "mRNA", font=sans(8, bold=True), fill=(40, 90, 60))
    # syringe diagonal, low so it never meets the top-right badge
    d.line([x + 70, y + h - 8, x + w - 20, y + h - 24], fill=(120, 120, 120), width=4)
    d.line([x + w - 20, y + h - 24, x + w - 8, y + h - 28], fill=(120, 120, 120), width=2)
    d.rectangle([x + 64, y + h - 12, x + 74, y + h - 2], fill=(200, 60, 60))

def scene_bike(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 225, 210))
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(120, 120, 120))
    # wheels
    for wx0 in (x + 34, x + w - 56):
        d.ellipse([wx0, y + h - 28, wx0 + 22, y + h - 6], outline=INK, width=3)
    # body
    d.polygon([(x + 46, y + h - 26), (x + w - 46, y + h - 26), (x + w // 2 + 6, y + h - 38),
               (x + w // 2 - 10, y + h - 38)], fill=(216, 42, 32))
    d.line([x + w // 2 + 6, y + h - 38, x + w // 2 + 20, y + h - 46], fill=INK, width=3)
    # race number, bottom left, clear of wheels and text
    d.text((x + 6, y + h - 24), "93", font=serif(13, bold=True), fill=RED)

# ---------------------------------------------------------------- map
# rough continent outlines in (lon, lat)
N_AMERICA = [(-168, 66), (-158, 58), (-152, 60), (-140, 60), (-135, 57), (-130, 54),
             (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24), (-105, 20),
             (-97, 16), (-94, 17), (-90, 14), (-86, 12), (-83, 9), (-79, 9), (-81, 13),
             (-84, 16), (-87, 21), (-90, 21), (-91, 19), (-97, 26), (-93, 30), (-89, 30),
             (-84, 30), (-81, 26), (-80, 32), (-76, 35), (-74, 40), (-70, 42), (-68, 45),
             (-65, 44), (-60, 47), (-55, 47), (-60, 50), (-65, 52), (-68, 55), (-72, 58),
             (-78, 62), (-85, 66), (-92, 66), (-95, 69), (-110, 68), (-125, 70),
             (-140, 70), (-155, 71), (-165, 68), (-168, 66)]
GREENLAND = [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68), (-22, 70),
             (-20, 74), (-25, 78), (-35, 80), (-55, 80), (-58, 76), (-60, 70), (-58, 64)]
S_AMERICA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
             (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50), (-70, -54),
             (-66, -55), (-68, -50), (-65, -45), (-62, -41), (-58, -38), (-52, -33),
             (-48, -28), (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3),
             (-44, -2), (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11), (-72, 12),
             (-77, 8), (-79, 9)]
AFRICA = [(-17, 15), (-17, 21), (-15, 27), (-10, 31), (-5, 35), (0, 36), (10, 37),
          (11, 34), (20, 32), (30, 31), (32, 31), (34, 28), (37, 22), (39, 18),
          (43, 12), (48, 11), (51, 12), (46, 5), (41, 0), (40, -5), (40, -10),
          (37, -15), (35, -20), (32, -26), (28, -33), (20, -35), (17, -32),
          (15, -27), (13, -18), (12, -12), (13, -6), (9, -1), (9, 4), (4, 6),
          (-3, 5), (-8, 5), (-13, 8), (-17, 12), (-17, 15)]
EURASIA = [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-1, 50), (2, 51),
           (5, 53), (8, 55), (8, 57), (10, 59), (5, 60), (5, 62), (10, 64), (13, 66),
           (18, 69), (25, 71), (30, 70), (35, 68), (40, 68), (45, 68), (50, 69),
           (55, 68), (60, 69), (65, 68), (70, 72), (75, 72), (80, 73), (85, 74),
           (90, 75), (95, 76), (100, 77), (105, 77), (110, 74), (115, 73), (120, 73),
           (125, 72), (130, 72), (135, 72), (140, 72), (145, 72), (150, 70),
           (155, 70), (160, 70), (165, 66), (170, 66), (178, 65), (178, 62),
           (170, 60), (162, 56), (158, 52), (156, 51), (142, 50), (140, 45),
           (135, 43), (130, 42), (127, 40), (122, 38), (120, 32), (122, 28),
           (118, 25), (110, 20), (108, 18), (105, 10), (103, 8), (100, 8),
           (98, 12), (97, 16), (94, 17), (92, 21), (89, 22), (86, 20), (82, 17),
           (80, 15), (77, 8), (75, 12), (72, 20), (68, 22), (66, 25), (62, 25),
           (58, 26), (56, 27), (52, 28), (50, 30), (48, 30), (44, 29), (40, 28),
           (38, 24), (35, 20), (34, 17), (36, 14), (39, 12), (43, 12), (48, 14),
           (52, 16), (55, 17), (58, 20), (59, 23), (57, 26), (54, 27), (52, 28),
           (50, 29), (48, 30), (42, 36), (40, 37), (36, 36), (33, 36), (30, 36),
           (27, 37), (26, 38), (23, 36), (22, 37), (19, 40), (19, 42), (15, 44),
           (12, 44), (8, 44), (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 37),
           (-10, 36)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51), (-5, 50)]
JAPAN = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (140, 39),
         (141, 41), (143, 42), (145, 44), (142, 45), (140, 44), (139, 40),
         (137, 37), (135, 35), (133, 34), (130, 31)]
INDONESIA = [(95, 5), (98, 3), (100, 0), (103, -2), (106, -6), (110, -7),
             (114, -8), (118, -9), (122, -10), (126, -9), (130, -8), (131, -4),
             (128, -2), (124, 0), (120, 1), (117, 2), (114, 1), (110, 2),
             (106, 3), (102, 4), (95, 5)]
AUSTRALIA = [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (150, -22),
             (146, -19), (142, -15), (142, -11), (137, -12), (135, -12),
             (132, -12), (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)]
NZ = [(167, -45), (170, -42), (173, -41), (175, -38), (177, -38), (176, -40),
      (174, -42), (172, -43), (169, -46), (167, -45)]
MADAGASCAR = [(44, -16), (47, -15), (50, -16), (50, -20), (48, -24), (45, -25),
              (43, -22), (43, -18), (44, -16)]

# story number -> (lat, lon) of its place
PIN_LATLON = {
    1: (-41.3, 174.8), 2: (31.2, 121.5), 3: (24.5, 58.5), 4: (51.5, -0.1),
    5: (52.5, 13.4), 6: (-4.05, 39.7), 7: (45.4, -75.7), 8: (31.5, 34.45),
    9: (64.6, 39.8), 10: (50.45, 30.5), 11: (19.4, -99.1), 12: (0.05, 32.5),
    13: (39.5, -0.4),
}
# FIX 2: offsets (dx, dy in map px) so no two pins cover each other.
# 12 Entebbe is moved away from 6 Mombasa and joined by a leader line;
# 13 Valencia is nudged away from 4 London; 10 Kyiv is nudged from 5 Berlin.
PIN_OFFSET = {5: (4, -13), 12: (-20, -16), 13: (-15, 9), 10: (14, 1)}

def draw_map(d, mx, my, mw, mh):
    d.rectangle([mx, my, mx + mw, my + mh], fill=(222, 232, 238))
    def proj(lon, lat):
        px = mx + (lon + 168) / 360.0 * mw
        py = my + (84 - lat) / 142.0 * mh
        return (px, py)
    for poly in (N_AMERICA, GREENLAND, S_AMERICA, AFRICA, EURASIA, UK, JAPAN,
                 INDONESIA, AUSTRALIA, NZ, MADAGASCAR):
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=(232, 224, 196),
                  outline=(150, 140, 115))
    d.text((mx + 8, my + mh - 16), "ATLANTIC", font=sans(8), fill=(120, 130, 140))
    d.text((mx + mw - 52, my + mh - 16), "PACIFIC", font=sans(8), fill=(120, 130, 140))
    # pins
    positions = {}
    for n, (lat, lon) in sorted(PIN_LATLON.items()):
        tx, ty = proj(lon, lat)
        dx, dy = PIN_OFFSET.get(n, (0, 0))
        px, py = tx + dx, ty + dy
        positions[n] = (px, py)
        if (dx, dy) != (0, 0):
            d.line([tx, ty, px, py], fill=(120, 120, 120), width=1)
            d.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=RED)
        r = 8
        d.ellipse([px - r, py - r, px + r, py + r], fill=(193, 39, 31),
                  outline=WHITE, width=1)
        f = sans(9, bold=True)
        t = str(n)
        d.text((px - d.textlength(t, font=f) / 2, py - text_h(f) // 2 - 1), t,
               font=f, fill=WHITE)
    return positions

# ---------------------------------------------------------------- content
HEROES = [
    dict(n=1, place="WELLINGTON", badge="66 NEEDED", cat="OCEANIA · ELECTION",
         cat_col=(37, 99, 235),
         head="NZ coalition falls one seat short in final count",
         deck="Final count: coalition 65 of 130 seats; Opportunity's 7 MPs hold the balance.",
         src="Electoral Commission · AP · Reuters", status="OFFICIAL",
         scene=scene_wellington),
    dict(n=2, place="SHANGHAI · SEOUL", badge="CSI 300 +4%", cat="ASIA · MARKETS",
         cat_col=(15, 118, 110),
         head="Asian stocks surge as Beijing pledges support",
         deck="CSI 300 +4%, best day since Oct 2024; chip index +17.6%, a record. Kospi 4,915.68.",
         src="CNBC · Yonhap · Reuters", status="REPORTED",
         scene=scene_markets),
    dict(n=3, place="GULF OF OMAN", badge="6 DISABLED",
         cat="MIDDLE EAST · IRAN WAR", cat_col=(179, 39, 30),
         head="US disables a ship running Iran's blockade",
         deck="CENTCOM: precision munitions hit the stern; crew unharmed. Iran claims two tankers hit mines.",
         src="US Central Command · Reuters", status="OFFICIAL",
         scene=scene_ship),
]

MEDIUMS = [
    dict(n=4, place="LONDON", badge="DWP PRECAUTION", cat="EUROPE · CYBER",
         head="Cyber incident takes UK benefit sites offline",
         deck="DWP takes services offline; payments unaffected.",
         src="DWP · NCSC", status="OFFICIAL", scene=scene_dwp),
    dict(n=5, place="BERLIN", badge="VOTE 317–260", cat="EUROPE · BUDGET",
         head="Bundestag passes €556bn budget",
         deck="Budget passes 317–260; borrowing about €210bn.",
         src="Bundestag · Reuters", status="OFFICIAL", scene=scene_reichstag),
    dict(n=6, place="MOMBASA", badge="GUILTY — 123", cat="AFRICA · JUSTICE",
         head="Cult leader guilty over 123 deaths",
         deck="Mackenzie convicted of manslaughter of 123 followers.",
         src="Kenya court · BBC", status="OFFICIAL",
         scene=lambda d, x, y, w, h: scene_court(d, x, y, w, h)),
    dict(n=7, place="OTTAWA", badge="BILL 21 UPHELD", cat="N. AMERICA · LAW",
         head="Top court upholds Quebec's Bill 21",
         deck="Ban on religious symbols for public servants valid.",
         src="Supreme Court · BBC", status="OFFICIAL",
         scene=lambda d, x, y, w, h: scene_court(d, x, y, w, h, leaf=True)),
    dict(n=8, place="GAZA", badge="4 KILLED", cat="MIDDLE EAST · CONFLICT",
         head="Hamas chief's son survives strike",
         deck="Dawn raid hits al-Hayya family; four killed elsewhere.",
         src="Hamas · Al Jazeera · Reuters", status="CLAIM", scene=scene_gaza),
    dict(n=9, place="SEVERODVINSK", badge="ZIRCON MISSILES", cat="EUROPE · DEFENCE",
         head="Putin unveils Zircon-armed sub",
         deck="Nuclear sub Perm joins navy; five more by 2030.",
         src="Kremlin · Al Jazeera", status="OFFICIAL", scene=scene_sub),
    dict(n=10, place="KYIV", badge="GRAIN SHIPS", cat="EUROPE · WAR",
         head="Ukraine offers Black Sea ceasefire",
         deck="Ceasefire offer to protect grain exports; awaits reply.",
         src="FM Sybiha · Al Jazeera", status="ON RECORD", scene=scene_grain),
    dict(n=11, place="MEXICO CITY", badge="FORMAL COMPLAINT", cat="LATIN AMERICA · DIPLOMACY",
         head="Mexico protests US DEA tip line",
         deck="Sheinbaum: coordination, not subordination.",
         src="Sheinbaum · Al Jazeera", status="ON RECORD", scene=scene_palace),
    dict(n=12, place="ENTEBBE", badge="FIRST IN AFRICA", cat="AFRICA · HEALTH",
         head="Uganda opens mRNA Ebola trial",
         deck="Africa's first mRNA Ebola trial; DR Congo toll 5,700+ (WHO).",
         src="UVRI · Euronews", status="OFFICIAL", scene=scene_vial),
    dict(n=13, place="VALENCIA", badge="8 TITLES", cat="EUROPE · SPORT",
         head="Marc Márquez to retire from MotoGP",
         deck="Eight-time champion says Valencia is his last race.",
         src="Márquez · BBC Sport", status="ON RECORD", scene=scene_bike),
]

ALSO_ON = [
    (14, "US", "Washington", "Hackers breach USAF Cloud One (Reuters)"),
    (15, "US", "New York", "Black Friday web sales top $9.7bn (Adobe)"),
    (16, "US", "New York", "SpaceX +4.8% after Musk share gift (CNBC)"),
    (17, "DE", "Walldorf", "SAP weighs 10,000+ job cuts in AI shift (reports)"),
    (18, "NO", "Oslo", "Norse Atlantic files for bankruptcy (company)"),
    (19, "LV", "Riga", "NATO jets scrambled over Russian drone (Euronews)"),
    (20, "UA", "Kyiv", "Laser weapon downs Russian drone, a first (Brave1)"),
    (21, "RS", "Belgrade", "Students pick chemist Saic for president (DW)"),
    (22, "ES", "Madrid", "Last campaign day before Sunday vote (BBC)"),
    (23, "BE", "Brussels", "Kanal-Centre Pompidou museum opens (DW)"),
    (24, "BR", "Brasilia", "Brazil rebukes Macron's “doped” meat jibe (BBC)"),
    (25, "ES", "El Hierro", "8+ dead as migrant boat sinks (rescuers)"),
    (26, "IT", "Rome", "Sudan, South Sudan top hunger hotspots (FAO)"),
    (27, "CH", "Geneva", "WHO: measles fight stalls — “it is back” (WHO)"),
    (28, "KE", "Nairobi", "Ex-governor Obado jailed 25 years (court)"),
    (29, "HK", "Hong Kong", "Octopus hack hits ~30,000 users (SCMP)"),
    (30, "IN", "New Delhi", "Police free 164 from foreign scam ring (SCMP)"),
    (31, "AU", "Melbourne", "North Melbourne win 3rd flag 44–18 (ABC)"),
    (32, "AU", "Brisbane", "England bowl Australia out for 108 in T20 (ABC)"),
    (33, "GB", "Nottingham", "Forest beat Chelsea 3–2 (BBC)"),
    (34, "QA", "Lusail", "Antonelli fastest in Qatar GP practice (BBC)"),
    (35, "JP", "Tokyo", "Malinin breaks Chen's short-program record (JT)"),
    (36, "JM", "Texas", "Jamaica beat Costa Rica 3–0, qualify (CNA)"),
    (37, "US", "New York", "Gold climbs to $3,625 an ounce (Reuters)"),
    (38, "US", "New York", "US 10-year yield sits near 4.91% (CNBC)"),
    (39, "GB", "London", "FTSE 100 closes up 0.77% (Investing.com)"),
    (40, "CR", "San José", "Costa Rica bars UN envoy Albanese (AJ)"),
    (41, "PR", "San Juan", "Thousands join “outrage” protest (AP)"),
    (42, "CD", "Lubero", "Uganda to pull troops from DR Congo town (UPDF)"),
    (43, "PK", "Karachi", "Collapse toll rises to 8, 10 missing (AFP)"),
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
    ("01:00", "NZ final count"), ("06:30", "Nikkei +2.11%"),
    ("08:11", "DWP cyber statement"), ("11:15", "AFLW three-peat"),
    ("16:30", "FTSE +0.77%"), ("18:00", "S&P 500 +1.60%"),
]

REGIONS = [("EUROPE", 17, NAVY), ("MIDDLE EAST", 3, (140, 43, 43)),
           ("AFRICA", 4, GREEN), ("ASIA", 5, TEAL), ("AMERICAS", 9, MAROON),
           ("OCEANIA", 3, BLUE), ("WORLD", 2, PURPLE)]

DATE_TITLE = ("DATE CHECK — Every story on this page happened or was first "
              "reported on Friday 27 November 2026 (UTC).")
DATE_BODY = ("Left out because they broke earlier: Kuwait drone strike kills 2 Italians, "
             "Thu 26 Nov · US Thanksgiving storm blackouts, Thu 26 Nov · EU budget summit "
             "ends with no deal, Thu 26 Nov · Diesel tanker capsizes off Ibiza, Thu 26 Nov · "
             "Guinea-Bissau delays vote to 2028, Thu 26 Nov · Cairo tanker fire, 31 dead, "
             "Wed 25 Nov · Depardieu sent to trial, Thu 26 Nov · Estonia shuts Russia "
             "crossings, 15 Nov.")

FOOTER = ("HOW SURE: OFFICIAL = an authority's own count, ruling or statement · "
          "REPORTED = carried by named outlets · ON RECORD = a named person said it · "
          "CLAIM = one side's account · ONGOING = still unfolding. "
          "Scenes are drawn illustrations, not photographs.")

# ---------------------------------------------------------------- build
def main():
    img = Image.new("RGB", (1024, 1024), PAPER)
    d = ImageDraw.Draw(img)
    M = 12
    CW = 1024 - 2 * M

    # FIX 1: measure the DATE CHECK text first, then size its box.
    dc_font = sans(12)
    dc_title_font = sans(12, bold=True)
    dc_lines = wrap(d, DATE_BODY, dc_font, CW - 24)
    dc_box_h = 10 + 16 + 4 + len(dc_lines) * 15 + 10
    footer_font = sans(10)
    footer_lines = wrap(d, FOOTER, footer_font, CW)
    footer_h = len(footer_lines) * 13 + 6
    dc_y = 1024 - 8 - footer_h - 6 - dc_box_h

    # ---- top strip
    d.rectangle([0, 0, 1024, 26], fill=NAVY)
    d.text((M, 6), "THE WORLD IN ONE DAY", font=sans(13, bold=True), fill=GOLD_LT)
    rt = "43 STORIES · 7 REGIONS · ALL FROM THIS ONE DAY"
    d.text((1024 - M - d.textlength(rt, font=sans(11, bold=True)), 7), rt,
           font=sans(11, bold=True), fill=WHITE)

    # ---- headline
    hf = serif(52, bold=True)
    ht = "Friday 27 November 2026"
    d.text(((1024 - d.textlength(ht, font=hf)) / 2, 30), ht, font=hf, fill=NAVY)
    sf = serif(15, italic=True)
    st = ("NZ coalition one seat short · Asian stocks surge on Beijing's pledge · "
          "US disables a ship running Iran's blockade")
    d.text(((1024 - d.textlength(st, font=sf)) / 2, 88), st, font=sf, fill=RED)

    # ---- region pills
    px = M
    py = 108
    for name, n, col in REGIONS:
        w = pill(d, px, py, "%s %d" % (name, n), sans(11, bold=True), WHITE, col, h=20)
        px += w + 6

    # ---- timeline bar
    ty = 132
    d.rectangle([M, ty, M + CW, ty + 22], fill=NAVY)
    d.text((M + 8, ty + 4), "UTC", font=sans(11, bold=True), fill=GOLD_LT)
    tx = M + 48
    slot = (CW - 48) // len(TIMELINE)
    for t, label in TIMELINE:
        d.text((tx, ty + 4), t, font=sans(11, bold=True), fill=GOLD_LT)
        tw = d.textlength(t, font=sans(11, bold=True))
        d.text((tx + tw + 5, ty + 4), label, font=sans(11), fill=WHITE)
        tx += slot

    # ---- hero cards + numbers sidebar
    hy, hh = 160, 218
    hw = 244
    for i, hero in enumerate(HEROES):
        x = M + i * (hw + 6)
        d.rectangle([x, hy, x + hw, hy + hh], fill=WHITE, outline=NAVY, width=1)
        hero["scene"](d, x + 1, hy + 1, hw - 2, 88)
        num_circle(d, x + 16, hy + 16, hero["n"], r=11)
        # place name + badge on scene
        d.text((x + 32, hy + 8), hero["place"], font=sans(11, bold=True), fill=NAVY)
        bf = sans(9, bold=True)
        bw = int(d.textlength(hero["badge"], font=bf)) + 12
        d.rounded_rectangle([x + hw - bw - 6, hy + 6, x + hw - 6, hy + 22],
                            radius=8, fill=RED)
        d.text((x + hw - bw, hy + 8), hero["badge"], font=bf, fill=WHITE)
        cy = hy + 96
        d.text((x + 8, cy), hero["cat"], font=sans(10, bold=True), fill=hero["cat_col"])
        cy += 15
        cy = draw_wrapped(d, x + 8, cy, hero["head"], serif(16, bold=True),
                          NAVY, hw - 16, leading=18)
        cy += 2
        cy = draw_wrapped(d, x + 8, cy, hero["deck"], sans(11), INK, hw - 16, leading=13)
        d.text((x + 8, hy + hh - 18), hero["src"], font=sans(9), fill=GRAY)
        status_pill(d, x + hw - 8, hy + hh - 19, hero["status"], sans(9, bold=True))

    # numbers sidebar
    sx = M + 3 * (hw + 6)
    d.rectangle([sx, hy, sx + hw, hy + hh], fill=NAVY)
    d.text((sx + 10, hy + 8), "THE DAY IN NUMBERS", font=sans(12, bold=True),
           fill=GOLD_LT)
    ny = hy + 24
    for num, label in NUMBERS:
        d.text((sx + 10, ny), num, font=serif(21, bold=True), fill=GOLD_LT)
        draw_wrapped(d, sx + 10, ny + 21, label, sans(10), WHITE, hw - 20, leading=12)
        ny += 31
        if num != NUMBERS[-1][0]:
            d.line([sx + 10, ny - 2, sx + hw - 10, ny - 2], fill=(60, 75, 110))

    # ---- medium cards, two rows of five
    mw, mh = 195, 122
    for row in range(2):
        for col in range(5):
            m = MEDIUMS[row * 5 + col]
            x = M + col * (mw + 6)
            y = 384 + row * (mh + 6)
            d.rectangle([x, y, x + mw, y + mh], fill=WHITE, outline=NAVY, width=1)
            m["scene"](d, x + 1, y + 1, mw - 2, 40)
            num_circle(d, x + 13, y + 13, m["n"], r=9)
            d.text((x + 26, y + 5), m["place"], font=sans(9, bold=True), fill=NAVY)
            bf = sans(8, bold=True)
            bw = int(d.textlength(m["badge"], font=bf)) + 10
            d.rounded_rectangle([x + mw - bw - 4, y + 4, x + mw - 4, y + 18],
                                radius=7, fill=RED)
            d.text((x + mw - bw + 1, y + 6), m["badge"], font=bf, fill=WHITE)
            cy = y + 44
            d.text((x + 6, cy), m["cat"], font=sans(8, bold=True), fill=NAVY)
            cy += 11
            cy = draw_wrapped(d, x + 6, cy, m["head"], serif(13, bold=True),
                              NAVY, mw - 12, leading=13)
            cy = draw_wrapped(d, x + 6, cy + 1, m["deck"], sans(10), INK,
                              mw - 12, leading=11)
            d.text((x + 6, y + mh - 13), m["src"], font=sans(8), fill=GRAY)
            status_pill(d, x + mw - 6, y + mh - 14, m["status"], sans(8, bold=True))

    # ---- bottom: ALSO ON list (left) + map (right)
    by = 640
    bh = dc_y - 8 - by
    # also-on panel
    ax, aw = M, 672
    d.rectangle([ax, by, ax + aw, by + bh], fill=WHITE, outline=NAVY, width=1)
    d.text((ax + 10, by + 6), "ALSO ON FRIDAY 27 NOVEMBER",
           font=sans(13, bold=True), fill=NAVY)
    d.line([ax + 10, by + 26, ax + aw - 10, by + 26], fill=RED, width=2)
    col_w = (aw - 20) // 2
    rows = (len(ALSO_ON) + 1) // 2
    row_h = (bh - 32) / rows
    item_font = sans(10)
    city_font = sans(10, bold=True)
    for i, (n, code, city, line) in enumerate(ALSO_ON):
        col = 0 if i < rows else 1
        r = i if col == 0 else i - rows
        ix = ax + 10 + col * col_w
        iy = by + 30 + r * row_h
        # flag chip
        cf = sans(8, bold=True)
        d.rounded_rectangle([ix, iy, ix + 20, iy + 12], radius=2, fill=NAVY)
        d.text((ix + 10 - d.textlength(code, font=cf) / 2, iy + 1), code,
               font=cf, fill=WHITE)
        nf = sans(10, bold=True)
        d.text((ix + 24, iy), "%d" % n, font=nf, fill=RED)
        nw = d.textlength("%d " % n, font=nf)
        cx0 = ix + 24 + nw
        d.text((cx0, iy), city, font=city_font, fill=NAVY)
        cw2 = d.textlength(city + " ", font=city_font)
        rest = "— " + line
        avail = col_w - (cx0 - ix) - cw2 - 8
        lines = wrap(d, rest, item_font, avail)
        if len(lines) > 1:
            print("WARNING also-on item overflows one line:", n, city, lines)
        d.text((cx0 + cw2, iy), lines[0] if lines else "", font=item_font, fill=INK)

    # map panel
    mx = ax + aw + 8
    mw2 = 1024 - M - mx
    d.rectangle([mx, by, mx + mw2, by + bh], fill=WHITE, outline=NAVY, width=1)
    d.text((mx + 10, by + 6), "WHERE IT HAPPENED",
           font=sans(13, bold=True), fill=NAVY)
    note = "pins = story numbers"
    d.text((mx + mw2 - 10 - d.textlength(note, font=sans(9)), by + 8), note,
           font=sans(9), fill=GRAY)
    d.line([mx + 10, by + 26, mx + mw2 - 10, by + 26], fill=RED, width=2)
    positions = draw_map(d, mx + 8, by + 32, mw2 - 16, bh - 40)

    # ---- DATE CHECK strip (FIX 1: box sized from measured wrapped text)
    d.rectangle([M, dc_y, M + CW, dc_y + dc_box_h], fill=(255, 244, 240),
                outline=RED, width=2)
    d.text((M + 12, dc_y + 10), DATE_TITLE, font=dc_title_font, fill=RED)
    y = dc_y + 10 + 16 + 4
    for ln in dc_lines:
        d.text((M + 12, y), ln, font=dc_font, fill=INK)
        y += 15

    # ---- footer
    y = dc_y + dc_box_h + 6
    for ln in footer_lines:
        d.text((M, y), ln, font=footer_font, fill=GRAY)
        y += 13

    img.save(OUT, optimize=True)
    size = os.path.getsize(OUT)
    print("saved", OUT, img.size, "bytes:", size)
    print("date-check lines:", len(dc_lines), "box_h:", dc_box_h, "dc_y:", dc_y)
    # pin separation check (FIX 2 verification)
    worst = []
    keys = sorted(positions)
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            a, b = positions[keys[i]], positions[keys[j]]
            dist = ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
            worst.append((dist, keys[i], keys[j]))
    worst.sort()
    print("closest pin pairs:", [(round(dd, 1), a, b) for dd, a, b in worst[:5]])
    print("pin 6:", positions[6], "pin 12:", positions[12])

if __name__ == "__main__":
    main()
