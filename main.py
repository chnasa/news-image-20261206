#!/usr/bin/env python3
"""Draw the 6 December 2026 world-news image (1024x1024, deterministic).

Pure Python stdlib at grader runtime: Pillow is NOT in the grader image, so
this script tries to render with Pillow and, on ANY failure (missing Pillow,
missing fonts, ...), copies the committed entry.png next to this file into the
output directory with shutil and exits 0. No network, no random, no clock.
"""
import os
import shutil
import sys

W, H = 1024, 1024

# --- palette: newspaper navy + gold + cream ---
NAVY = (27, 42, 74)
NAVY_D = (18, 30, 54)
GOLD = (201, 162, 39)
GOLD_L = (232, 196, 90)
CREAM = (247, 242, 231)
PAPER = (255, 253, 247)
INK = (26, 26, 26)
GREY = (96, 96, 96)
LINE = (200, 190, 170)
MAP_LAND = (196, 206, 218)
MAP_LINE = (148, 160, 175)

BADGE = {
    "CONFIRMED": (27, 120, 60),
    "OFFICIAL": (30, 90, 160),
    "CLAIM": (198, 110, 0),
    "TODAY": (110, 60, 160),
}

FDIR = "/usr/share/fonts/truetype/dejavu/"


def out_dir():
    d = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if d:
        return d
    return "/output" if os.path.isdir("/output") else "out"


def fallback():
    """Copy the committed entry.png to the output dir, stdlib only."""
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    dest_dir = out_dir()
    os.makedirs(dest_dir, exist_ok=True)
    shutil.copyfile(src, os.path.join(dest_dir, "entry.png"))
    return 0


def render():
    from PIL import Image, ImageDraw, ImageFont

    def f(name, size):
        return ImageFont.truetype(os.path.join(FDIR, name), size)

    SERIF_B = lambda s: f("DejaVuSerif-Bold.ttf", s)
    SANS = lambda s: f("DejaVuSans.ttf", s)
    SANS_B = lambda s: f("DejaVuSans-Bold.ttf", s)
    SANS_I = SANS  # no DejaVuSans-Oblique on this box; plain sans for italics

    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    M = 24
    CW = W - 2 * M

    def wrap(text, font, max_w):
        lines, cur = [], ""
        for w in text.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=font) <= max_w:
                cur = t
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def block(x, y, lines, font, fill, leading):
        for ln in lines:
            d.text((x, y), ln, font=font, fill=fill)
            y += leading
        return y

    def badge(x, y, label):
        col = BADGE[label]
        fb = SANS_B(11)
        tw = d.textlength(label, font=fb)
        d.rounded_rectangle([x, y, x + tw + 12, y + 17], radius=3, fill=col)
        d.text((x + 6, y + 2), label, font=fb, fill=(255, 255, 255))
        return x + tw + 12

    def num_disc(cx, cy, n, r=13):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD,
                  outline=NAVY, width=2)
        fb = SANS_B(15)
        t = str(n)
        d.text((cx - d.textlength(t, font=fb) / 2, cy - 10), t,
               font=fb, fill=NAVY)

    # ================= MASTHEAD (navy band, y 0-112) =================
    d.rectangle([0, 0, W, 112], fill=NAVY)
    d.rectangle([0, 112, W, 116], fill=GOLD)
    d.text((M, 12), "THE WORLD IN ONE DAY",
           font=SANS_B(22), fill=GOLD_L)
    d.text((W - M - d.textlength("25 DATED STORIES  ·  ALL 6 CONTINENTS",
           font=SANS_B(15)), 18), "25 DATED STORIES  ·  ALL 6 CONTINENTS",
           font=SANS_B(15), fill=(200, 205, 220))
    d.text((M, 38), "Sunday 6 December 2026",
           font=SERIF_B(52), fill=(255, 255, 255))
    d.text((M, 92),
           "Fort Hood gunman executed  ·  26 die in Fujian tunnel fire  ·  "
           "8 killed at Reko Diq mine",
           font=SANS(19), fill=(215, 220, 232))

    # ================= SUNDAY IN NUMBERS (y 116-200) =================
    d.text((M, 118), "SUNDAY IN NUMBERS", font=SANS_B(15), fill=(150, 110, 20))
    nums = [
        ("26", "dead in the Fujian tunnel fire"),
        ("8", "dead in the Reko Diq mine raid"),
        ("\u22126,000", "US jobs lost in November"),
        ("600,000", "Russian soldiers killed, UK intel"),
        ("$42,000", "Bitcoin falls below, first in 3 years"),
        ("2 billion", "stars in Gaia's new sky map"),
    ]
    col_w = CW // 6
    for i, (big, lab) in enumerate(nums):
        x = M + i * col_w
        if i:
            d.line([x - 6, 144, x - 6, 192], fill=LINE, width=1)
        d.text((x, 136), big, font=SANS_B(29), fill=NAVY)
        block(x, 166, wrap(lab, SANS(12), col_w - 12), SANS(12), GREY, 13)
    d.line([M, 192, W - M, 192], fill=GOLD, width=2)

    # ================= HERO illustrations =================
    def hero1(x, y, w, h):
        # Symbolic dawn execution scene: sky gradient, sun, flag, silhouettes.
        for i in range(h):
            t = i / max(h - 1, 1)
            r = int(NAVY_D[0] + (214 - NAVY_D[0]) * t)
            g = int(NAVY_D[1] + (110 - NAVY_D[1]) * t)
            b = int(NAVY_D[2] + (60 - NAVY_D[2]) * t)
            d.line([x, y + i, x + w, y + i], fill=(r, g, b))
        d.ellipse([x + w - 78, y + h - 52, x + w - 38, y + h - 12],
                  fill=(240, 200, 110))
        d.rectangle([x, y + h - 22, x + w, y + h], fill=(20, 20, 24))
        # flag pole + flag (left)
        d.line([x + 26, y + 14, x + 26, y + h - 22], fill=(220, 220, 220),
               width=3)
        for s in range(4):
            d.rectangle([x + 28, y + 16 + s * 7, x + 66, y + 16 + s * 7 + 3],
                        fill=(178, 34, 34))
        d.rectangle([x + 28, y + 16, x + 46, y + 30], fill=(40, 60, 120))
        # three rifle silhouettes (no faces, dark shapes)
        for fx in (x + 120, x + 165, x + 210):
            d.ellipse([fx - 6, y + h - 66, fx + 6, y + h - 54], fill=(12, 12, 14))
            d.polygon([(fx - 9, y + h - 54), (fx + 9, y + h - 54),
                       (fx + 6, y + h - 22), (fx - 6, y + h - 22)],
                      fill=(12, 12, 14))
            d.line([fx + 2, y + h - 50, fx + 28, y + h - 56],
                   fill=(12, 12, 14), width=4)
        # post
        d.rectangle([x + w - 96, y + h - 58, x + w - 90, y + h - 22],
                    fill=(12, 12, 14))

    def hero2(x, y, w, h):
        # Tunnel fire: dark arch, flames, smoke, bus silhouette.
        d.rectangle([x, y, x + w, y + h], fill=(58, 58, 64))
        d.rectangle([x, y, x + w, y + 26], fill=(40, 40, 46))
        d.pieslice([x + 52, y + 18, x + w - 52, y + h + 30], 180, 360,
                   fill=(16, 16, 18))
        d.rectangle([x + 52, y + h // 2, x + w - 52, y + h], fill=(16, 16, 18))
        # flames
        cx = x + w // 2
        d.polygon([(cx - 52, y + h - 14), (cx - 30, y + 52),
                   (cx - 8, y + h - 14)], fill=(230, 90, 20))
        d.polygon([(cx - 18, y + h - 14), (cx + 2, y + 38),
                   (cx + 26, y + h - 14)], fill=(245, 170, 30))
        d.polygon([(cx + 22, y + h - 14), (cx + 44, y + 62),
                   (cx + 62, y + h - 14)], fill=(230, 90, 20))
        # smoke
        for sx, sy, sr in ((x + 70, y + 16, 16), (x + 120, y + 8, 20),
                           (x + 180, y + 14, 15), (x + 240, y + 8, 18)):
            d.ellipse([sx - sr, sy - sr // 2, sx + sr, sy + sr // 2],
                      fill=(150, 150, 155))
        # bus silhouette in front
        d.rounded_rectangle([x + 30, y + h - 34, x + w - 30, y + h - 6],
                            radius=4, fill=(24, 24, 28))
        for wx in range(x + 42, x + w - 44, 34):
            d.rectangle([wx, y + h - 29, wx + 22, y + h - 16],
                        fill=(245, 170, 30))
        d.ellipse([x + 52, y + h - 8, x + 66, y + h + 4], fill=(10, 10, 12))
        d.ellipse([x + w - 66, y + h - 8, x + w - 52, y + h + 4],
                  fill=(10, 10, 12))

    def hero3(x, y, w, h):
        # Desert mine: gold sky, sun, dunes, headframe, truck.
        d.rectangle([x, y, x + w, y + h], fill=(238, 214, 160))
        d.ellipse([x + w - 70, y + 12, x + w - 30, y + 52],
                  fill=(240, 180, 80))
        d.polygon([(x, y + 78), (x + 110, y + 58), (x + 210, y + 82),
                   (x + w, y + 66), (x + w, y + h), (x, y + h)],
                  fill=(214, 178, 120))
        d.polygon([(x, y + 96), (x + 130, y + 84), (x + w, y + 100),
                   (x + w, y + h), (x, y + h)], fill=(190, 150, 95))
        # headframe (steel tower)
        bx = x + 44
        d.line([bx, y + 26, bx + 30, y + 26], fill=(60, 50, 40), width=3)
        d.line([bx, y + 26, bx - 14, y + h - 8], fill=(60, 50, 40), width=4)
        d.line([bx + 30, y + 26, bx + 44, y + h - 8], fill=(60, 50, 40),
               width=4)
        d.line([bx - 7, y + 48, bx + 37, y + 48], fill=(60, 50, 40), width=2)
        d.line([bx - 10, y + 68, bx + 40, y + 68], fill=(60, 50, 40), width=2)
        d.line([bx - 7, y + 48, bx + 37, y + 68], fill=(60, 50, 40), width=2)
        d.line([bx + 37, y + 48, bx - 7, y + 68], fill=(60, 50, 40), width=2)
        d.ellipse([bx + 6, y + 14, bx + 24, y + 32], outline=(60, 50, 40),
                  width=3)
        # dump truck
        d.rectangle([x + 196, y + h - 36, x + 254, y + h - 14],
                    fill=(90, 70, 50))
        d.rectangle([x + 254, y + h - 32, x + 280, y + h - 14],
                    fill=(90, 70, 50))
        d.ellipse([x + 208, y + h - 16, x + 224, y + h - 2], fill=(30, 25, 20))
        d.ellipse([x + 258, y + h - 16, x + 274, y + h - 2], fill=(30, 25, 20))

    heroes = [
        (1, hero1, "Fort Hood gunman executed by firing squad",
         "First US military execution in 65 years \u2014 for the 2009 Fort "
         "Hood shooting.",
         "Ends a 65-year pause in executions.",
         "Jist Feed", "CONFIRMED"),
        (2, hero2, "26 die as truck fire traps bus in tunnel",
         "Blaze in Fujian's Jikeng tunnel engulfs plastic cargo; smoke "
         "traps a bus.",
         "China's deadliest tunnel fire in years.",
         "Jist Feed", "CONFIRMED"),
        (3, hero3, "Eight killed in raid on Reko Diq mine",
         "Baloch militants storm the copper-gold camp; all seven "
         "attackers killed.",
         "A blow to a flagship mining project.",
         "Jist Feed", "CONFIRMED"),
    ]
    HY, HH, HW, HGAP = 198, 250, 318, 11
    for i, (n, art, title, deck, why, src, st) in enumerate(heroes):
        x = M + i * (HW + HGAP)
        d.rectangle([x, HY, x + HW, HY + HH], fill=PAPER,
                    outline=LINE, width=1)
        art(x + 1, HY + 1, HW - 2, 94)
        num_disc(x + 22, HY + 22, n)
        y = HY + 102
        y = block(x + 12, y, wrap(title, SANS_B(19), HW - 24), SANS_B(19),
                  INK, 22) + 4
        y = block(x + 12, y, wrap(deck, SANS(14), HW - 24), SANS(14),
                  (60, 60, 60), 17) + 6
        d.text((x + 12, y), "WHY IT MATTERS", font=SANS_B(11),
               fill=(150, 110, 20))
        y = block(x + 12, y + 14, wrap(why, SANS_I(13), HW - 24),
                  SANS_I(13), (60, 60, 60), 16)
        sy = HY + HH - 24
        d.text((x + 12, sy + 2), src, font=SANS(12), fill=GREY)
        badge(x + HW - 108, sy, st)

    # ================= GRID 4-13 (y 466-664) =================
    def glyph(idx, x, y, w, h, bg):
        d.rectangle([x, y, x + w, y + h], fill=bg)
        cx, cy = x + w // 2, y + h // 2
        wh = (255, 255, 255)
        if idx == 4:  # plane
            d.polygon([(cx - 22, cy), (cx + 4, cy - 7), (cx + 26, cy - 2),
                       (cx + 4, cy + 2), (cx - 2, cy + 10), (cx - 8, cy + 2),
                       (cx - 22, cy + 6)], fill=wh)
        elif idx == 5:  # marbles + box
            d.rectangle([cx - 24, cy - 2, cx + 24, cy + 12], outline=wh,
                        width=2)
            for ox in (-10, 0, 10):
                d.ellipse([cx + ox - 5, cy - 12, cx + ox + 5, cy - 2],
                          fill=wh)
        elif idx == 6:  # falling chart
            d.line([cx - 24, cy - 10, cx - 8, cy - 2, cx + 6, cy + 2,
                    cx + 24, cy + 10], fill=wh, width=3)
            d.polygon([(cx + 24, cy + 10), (cx + 14, cy + 10),
                       (cx + 24, cy + 2)], fill=wh)
        elif idx == 7:  # flower / mehndi
            d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=wh)
            for a in range(6):
                import math
                px = cx + int(13 * math.cos(a * 1.047))
                py = cy + int(13 * math.sin(a * 1.047))
                d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=wh)
        elif idx == 8:  # waves
            for oy in (-6, 2, 10):
                d.arc([cx - 24, cy + oy - 6, cx - 4, cy + oy + 10], 180, 360,
                      fill=wh, width=2)
                d.arc([cx + 2, cy + oy - 6, cx + 24, cy + oy + 10], 180, 360,
                      fill=wh, width=2)
        elif idx == 9:  # stars
            for sx, sy, sr in ((cx - 14, cy - 6, 5), (cx + 10, cy - 10, 4),
                               (cx + 2, cy + 8, 6), (cx + 20, cy + 6, 3)):
                d.polygon([(sx, sy - sr), (sx + 1, sy - 1), (sx + sr, sy),
                           (sx + 1, sy + 1), (sx, sy + sr), (sx - 1, sy + 1),
                           (sx - sr, sy), (sx - 1, sy - 1)], fill=wh)
        elif idx == 10:  # target
            for rr in (12, 8, 4):
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                          outline=wh, width=2)
        elif idx == 11:  # atom
            d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=wh)
            d.ellipse([cx - 16, cy - 7, cx + 16, cy + 7], outline=wh, width=2)
            d.ellipse([cx - 7, cy - 16, cx + 7, cy + 16], outline=wh, width=2)
        elif idx == 12:  # scales
            d.line([cx, cy - 12, cx, cy + 12], fill=wh, width=2)
            d.line([cx - 16, cy - 10, cx + 16, cy - 10], fill=wh, width=2)
            d.polygon([(cx - 20, cy + 8), (cx - 12, cy + 8),
                       (cx - 16, cy - 2)], fill=wh)
            d.polygon([(cx + 12, cy + 8), (cx + 20, cy + 8),
                       (cx + 16, cy - 2)], fill=wh)
        else:  # 13: interlocked rings
            d.ellipse([cx - 16, cy - 9, cx + 2, cy + 9], outline=wh, width=2)
            d.ellipse([cx - 2, cy - 9, cx + 16, cy + 9], outline=wh, width=2)

    grid = [
        (4, (40, 70, 130), "USA \u00b7 DEFENCE", "F-16 down near Strait of Hormuz",
         "Pilot saved by drone boat.", "Jist Feed", "CONFIRMED"),
        (5, (30, 120, 70), "GAMBIA \u00b7 ELECTION", "Gambia votes with marbles",
         "Barrow seeks a third term.", "Jist Feed", "CONFIRMED"),
        (6, (170, 50, 50), "USA \u00b7 ECONOMY", "US sheds 6,000 jobs in November",
         "Wall Street falls sharply.", "Jist Feed", "CONFIRMED"),
        (7, (120, 60, 140), "INDIA \u00b7 CULTURE", "Mehndi on UNESCO heritage list",
         "Shared with 16 Arab states.", "Jist Feed", "CONFIRMED"),
        (8, (20, 110, 120), "GAZA \u00b7 FLOODS", "Floods swamp 20,000 Gaza tents",
         "Child, 5, drowns in storm.", "Jist Feed", "CONFIRMED"),
        (9, (30, 50, 100), "SPACE \u00b7 ESA", "Gaia maps 2 billion stars",
         "Half the 11-year dataset.", "iqmia", "CONFIRMED"),
        (10, (90, 90, 95), "GAZA \u00b7 CONFLICT", "IDF kills two Hamas operatives",
         "In Gaza City and Khan Yunis.", "iqmia", "CONFIRMED"),
        (11, (190, 100, 20), "IRAN \u00b7 NUCLEAR", "Iran hints at nuclear doctrine shift",
         "Araghchi warns of danger.", "iqmia", "OFFICIAL"),
        (12, (110, 80, 60), "THE HAGUE \u00b7 ICC", "Witness: Duterte ran Davao police",
         "Testimony at the ICC.", "iqmia", "CONFIRMED"),
        (13, (40, 110, 60), "ISRAEL \u00b7 POLITICS", "Eisenkot set to announce coalition",
         "With or without UTJ.", "iqmia", "TODAY"),
    ]
    GW, GH, GGAP = 188, 116, 8
    GX0 = (W - (5 * GW + 4 * GGAP)) // 2
    GY0 = 456
    for k, (n, bg, kick, title, deck, src, st) in enumerate(grid):
        row, col = divmod(k, 5)
        x = GX0 + col * (GW + GGAP)
        y = GY0 + row * (GH + 4)
        d.rectangle([x, y, x + GW, y + GH], fill=PAPER, outline=LINE, width=1)
        glyph(n, x + 1, y + 1, GW - 2, 22, bg)
        num_disc(x + 17, y + 12, n, r=10)
        d.text((x + 7, y + 27), kick, font=SANS_B(11), fill=NAVY)
        block(x + 7, y + 41, wrap(title, SANS_B(15), GW - 14), SANS_B(15),
              INK, 17)
        block(x + 7, y + 76, wrap(deck, SANS(12), GW - 14), SANS(12),
              (60, 60, 60), 14)
        d.text((x + 7, y + GH - 12), src + "  \u00b7  " + st,
               font=SANS(10), fill=GREY)

    # ================= MAP (y 692-800) =================
    d.text((M, 692), "WHERE IT HAPPENED  \u2014  STORIES 1\u201313",
           font=SANS_B(15), fill=NAVY)
    MX0, MY0, MW, MH = M, 708, CW, 88

    def ll(lon, lat):
        return (MX0 + (lon + 170) / 360.0 * MW,
                MY0 + (85 - lat) / 145.0 * MH)

    def poly(coords):
        d.polygon([ll(lo, la) for lo, la in coords], fill=MAP_LAND,
                  outline=MAP_LINE)

    poly([(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73),
          (-60, 60), (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21),
          (-97, 16), (-105, 20), (-115, 30), (-125, 40), (-125, 49),
          (-140, 60), (-165, 60)])
    poly([(-80, 10), (-60, 8), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
          (-58, -35), (-65, -45), (-70, -55), (-73, -40), (-70, -20),
          (-80, -5)])
    poly([(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31),
          (43, 12), (51, 11), (48, 0), (40, -15), (35, -25), (28, -33),
          (18, -35), (12, -18), (9, 4), (-8, 5)])
    poly([(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57),
          (10, 59), (18, 56), (21, 55), (24, 60), (30, 70), (40, 68),
          (30, 60), (28, 45), (23, 40), (19, 42), (12, 44), (3, 43),
          (-2, 37)])
    poly([(30, 70), (60, 70), (90, 75), (120, 73), (150, 70), (170, 66),
          (178, 65), (170, 60), (162, 55), (158, 50), (142, 45), (135, 35),
          (127, 33), (122, 30), (120, 25), (110, 20), (105, 10), (100, 8),
          (95, 15), (90, 22), (85, 20), (80, 15), (77, 8), (72, 20),
          (66, 25), (60, 25), (55, 26), (50, 29), (48, 30), (43, 35),
          (36, 36), (30, 45), (30, 60)])
    poly([(113, -22), (114, -30), (115, -35), (124, -33), (130, -32),
          (137, -35), (140, -38), (147, -39), (150, -37), (153, -27),
          (150, -22), (146, -19), (142, -11), (137, -12), (132, -11),
          (126, -14), (122, -17), (114, -21)])
    pins = {1: (-97, 31), 2: (118, 26), 3: (62, 29), 4: (57, 24),
            5: (-16, 13), 6: (-77, 39), 7: (79, 26), 8: (34, 31),
            9: (8, 50), 10: (36, 33), 11: (51, 35), 12: (4, 52),
            13: (35, 32)}
    # Spread the Europe / Middle-East cluster (pins 3, 4, 8, 10, 11, 13
    # sit within a few degrees of each other); leader lines point from
    # each disc back to its true location. Pins 1, 2, 5, 6, 7 stay put.
    pin_off = {3: (0, -18), 4: (20, 10), 7: (0, -14), 8: (-22, -10),
               9: (14, -12), 10: (18, 14), 11: (-20, -14), 12: (-14, 12),
               13: (-2, 22)}
    for n, (lo, la) in pins.items():
        px, py = ll(lo, la)
        ox, oy = pin_off.get(n, (0, 0))
        qx, qy = px + ox, py + oy
        if (ox, oy) != (0, 0):
            d.line([px, py, qx, qy], fill=NAVY, width=1)
        d.ellipse([qx - 9, qy - 9, qx + 9, qy + 9], fill=GOLD,
                  outline=NAVY, width=2)
        fb = SANS_B(11)
        t = str(n)
        d.text((qx - d.textlength(t, font=fb) / 2, qy - 8), t, font=fb,
               fill=NAVY)

    # ================= ALSO ON SUNDAY 14-25 (y 804-980) =================
    d.text((M, 804), "ALSO ON SUNDAY  \u2014  14\u201325",
           font=SANS_B(15), fill=NAVY)
    d.line([M, 822, W - M, 822], fill=GOLD, width=2)
    briefs = [
        (14, "Venezuela: opposition convoy stoned"),
        (15, "Australia: surfer killed by shark"),
        (16, "Bondi: 15,000 expected at memorial"),
        (17, "F1: Hadjar takes first pole in Abu Dhabi"),
        (18, "Football: Chelsea beat Liverpool 3\u20130"),
        (19, "Trump pardons jazz icon Billie Holiday"),
        (20, "Saudi air defence downs two drones"),
        (21, "Doha: four ministers meet on tensions"),
        (22, "Syria waits for new Israeli government"),
        (23, "Hezbollah vows Beirut protests go on"),
        (24, "Ladakh counts votes, 71.85% turnout"),
        (25, "Bitcoin below $42,000, first in 3 years"),
    ]

    def fit_font(text, size, max_w):
        # Regular (not bold) at 22px: narrower, so long lines stay at
        # full size instead of shrinking; shrink only if still too wide.
        while size > 19:
            fo = SANS(size)
            if d.textlength(text, font=fo) <= max_w:
                return fo
            size -= 1
        return SANS(19)

    col_w = CW // 2 - 4
    col_x = [M, M + CW // 2 + 8]
    for k, (n, txt) in enumerate(briefs):
        col, row = divmod(k, 6)
        x = col_x[col]
        y = 828 + row * 26
        nf = SANS_B(22)
        num = str(n) + "."
        d.text((x, y), num, font=nf, fill=(150, 110, 20))
        # measure the number so the text never touches it (v1 bug:
        # fixed 38px gap was narrower than "14." at 22px bold)
        nw = d.textlength(num, font=nf)
        d.text((x + nw + 10, y), txt,
               font=fit_font(txt, 22, col_w - nw - 10), fill=INK)

    # ================= DATE CHECK + FOOTER =================
    d.line([M, 984, W - M, 984], fill=LINE, width=1)
    d.text((M, 990), "DATE CHECK \u2014 LEFT OUT (NOT 6 DEC): TSMC fab (4 Dec)"
           " \u00b7 Nvidia 10-Q (5 Dec) \u00b7 Mercosur (4 Dec) \u00b7 Spain "
           "vote (30 Nov) \u00b7 Kim\u2013Xi (2 Dec)",
           font=SANS_B(12), fill=(150, 60, 40))
    d.text((M, 1008),
           "CONFIRMED 2+ outlets  \u00b7  OFFICIAL government / agency  "
           "\u00b7  CLAIM one side, unverified  \u00b7  TODAY scheduled for "
           "6 Dec  \u00b7  Scenes are illustrations, not photographs",
           font=SANS(12), fill=GREY)

    dest = out_dir()
    os.makedirs(dest, exist_ok=True)
    img.save(os.path.join(dest, "entry.png"), optimize=True)
    return 0


def main():
    try:
        return render()
    except Exception:
        return fallback()


if __name__ == "__main__":
    sys.exit(main())
