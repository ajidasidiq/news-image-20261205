#!/usr/bin/env python3
"""Draw the 5 December 2026 world-news image (1024x1024 PNG).

Stories (all reported on 5 Dec 2026):
  1. US F-16 down near the Strait of Hormuz; pilot rescued by a drone boat
     (WSJ / CNN / Reuters, first reported late 4 Dec US, 5 Dec in Gulf & Asia)
  2. Iran's president: Iran ready for dialogue with the US (Reuters, 4-5 Dec)
  3. Grenade blast wounds 3 Lebanese soldiers amid Hezbollah protests
     (Al Jazeera, 5 Dec)
  4. Bitcoin falls below $50,000 on encryption-security fears (WSJ, 5 Dec)
  5. World Chess Championship, Game 9: Gukesh-Sindarov drawn;
     Sindarov leads by 2 (The Hindu, 5 Dec)
Everything is drawn from scratch with PIL: no photos, no copied art.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 243, 234)
NAVY = (20, 33, 61)
NAVY2 = (27, 45, 82)
GOLD = (201, 162, 39)
INK = (24, 24, 28)
MUTED = (90, 88, 84)
WHITE = (255, 255, 255)
RED = (178, 34, 34)
TEAL = (14, 116, 110)
ORANGE = (242, 135, 8)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, color, leading=None):
    lh = leading or int(fnt.size * 1.22)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=color)
        y += lh
    return y


def rrect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


# ---------------------------------------------------------------- icons
def icon_jet(d, cx, cy, s, body=(30, 44, 66), accent=RED):
    """Side-profile fighter jet, nose pointing right, drawn from polygons."""
    u = s / 100.0
    # fuselage
    d.polygon([(cx - 46 * u, cy + 2 * u), (cx - 30 * u, cy - 8 * u),
               (cx + 28 * u, cy - 10 * u), (cx + 48 * u, cy - 2 * u),
               (cx + 30 * u, cy + 6 * u), (cx - 28 * u, cy + 10 * u)],
              fill=body)
    # canopy
    d.polygon([(cx - 6 * u, cy - 9 * u), (cx + 12 * u, cy - 10 * u),
               (cx + 20 * u, cy - 4 * u), (cx - 2 * u, cy - 4 * u)],
              fill=(120, 180, 210))
    # main wing (swept back, below)
    d.polygon([(cx - 8 * u, cy + 4 * u), (cx + 6 * u, cy + 3 * u),
               (cx - 16 * u, cy + 26 * u), (cx - 26 * u, cy + 24 * u)],
              fill=body)
    # tail fin
    d.polygon([(cx - 34 * u, cy - 6 * u), (cx - 26 * u, cy - 7 * u),
               (cx - 20 * u, cy - 24 * u), (cx - 30 * u, cy - 24 * u)],
              fill=body)
    # tailplane
    d.polygon([(cx - 40 * u, cy + 4 * u), (cx - 28 * u, cy + 3 * u),
               (cx - 38 * u, cy + 16 * u), (cx - 46 * u, cy + 15 * u)],
              fill=body)
    # exhaust flame behind the jet
    d.polygon([(cx - 46 * u, cy - 4 * u), (cx - 70 * u, cy - 1 * u),
               (cx - 46 * u, cy + 8 * u)], fill=(242, 135, 8))
    d.polygon([(cx - 46 * u, cy - 1 * u), (cx - 60 * u, cy + 2 * u),
               (cx - 46 * u, cy + 5 * u)], fill=(255, 200, 60))
    # sea line under it
    d.line([(cx - 64 * u, cy + 34 * u), (cx + 52 * u, cy + 34 * u)],
           fill=(70, 120, 160), width=max(2, int(3 * u)))
    for k, xx in enumerate((-52, -30, -8, 14, 36)):
        d.arc([cx + xx * u, cy + 30 * u, cx + (xx + 14) * u, cy + 42 * u],
              180, 360, fill=(70, 120, 160), width=max(2, int(2 * u)))


def icon_talk(d, cx, cy, s, c1=(27, 45, 82), c2=(14, 116, 110)):
    """Two overlapping speech bubbles = talks / dialogue."""
    u = s / 100.0
    d.rounded_rectangle([cx - 46 * u, cy - 30 * u, cx + 6 * u, cy + 8 * u],
                        radius=12 * u, fill=c1)
    d.polygon([(cx - 34 * u, cy + 6 * u), (cx - 40 * u, cy + 24 * u),
               (cx - 18 * u, cy + 6 * u)], fill=c1)
    d.rounded_rectangle([cx - 6 * u, cy - 8 * u, cx + 46 * u, cy + 30 * u],
                        radius=12 * u, fill=c2)
    d.polygon([(cx + 18 * u, cy + 28 * u), (cx + 40 * u, cy + 28 * u),
               (cx + 34 * u, cy + 10 * u)], fill=c2)
    for (bx, by) in ((-38, -18), (-38, -4), (2, 4), (2, 18)):
        d.line([(cx + bx * u, cy + by * u), (cx + (bx + 22) * u, cy + by * u)],
               fill=WHITE, width=max(3, int(5 * u)))


def icon_blast(d, cx, cy, s, core=(242, 135, 8), mid=(230, 60, 30)):
    """Explosion starburst."""
    u = s / 100.0
    pts = []
    for i in range(24):
        ang = math.pi * 2 * i / 24
        r = (46 if i % 2 == 0 else 24) * u
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=mid)
    pts2 = []
    for i in range(16):
        ang = math.pi * 2 * i / 16 + 0.2
        r = (30 if i % 2 == 0 else 16) * u
        pts2.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts2, fill=core)
    d.ellipse([cx - 9 * u, cy - 9 * u, cx + 9 * u, cy + 9 * u],
              fill=(255, 220, 120))


def icon_bitcoin(d, cx, cy, s):
    """Bitcoin coin: orange disc, white B with two strokes."""
    u = s / 100.0
    d.ellipse([cx - 44 * u, cy - 44 * u, cx + 44 * u, cy + 44 * u],
              fill=ORANGE)
    d.ellipse([cx - 44 * u, cy - 44 * u, cx + 44 * u, cy + 44 * u],
              outline=(200, 100, 0), width=max(2, int(3 * u)))
    f = font(SANSB, int(62 * u))
    d.text((cx, cy - 2 * u), "B", font=f, fill=WHITE, anchor="mm")
    d.line([(cx - 16 * u, cy - 34 * u), (cx - 16 * u, cy + 34 * u)],
           fill=WHITE, width=max(3, int(5 * u)))
    d.line([(cx - 8 * u, cy - 34 * u), (cx - 8 * u, cy + 34 * u)],
           fill=WHITE, width=max(3, int(5 * u)))


def icon_chess(d, cx, cy, s):
    """Chessboard with a rook and a pawn."""
    u = s / 100.0
    board = 84 * u
    x0, y0 = cx - board / 2, cy - board / 2
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                d.rectangle([x0 + c * board / 4, y0 + r * board / 4,
                             x0 + (c + 1) * board / 4, y0 + (r + 1) * board / 4],
                            fill=(30, 44, 66))
    d.rectangle([x0, y0, x0 + board, y0 + board], outline=(30, 44, 66),
                width=max(2, int(3 * u)))
    # rook (white) on a dark square
    rx, ry = cx - 22 * u, cy - 18 * u
    d.polygon([(rx, ry), (rx + 20 * u, ry), (rx + 20 * u, ry + 6 * u),
               (rx + 16 * u, ry + 6 * u), (rx + 16 * u, ry + 12 * u),
               (rx + 20 * u, ry + 12 * u), (rx + 20 * u, ry + 30 * u),
               (rx, ry + 30 * u)], fill=WHITE,
              outline=(30, 44, 66))
    d.rectangle([rx - 2 * u, ry + 28 * u, rx + 22 * u, ry + 34 * u],
                fill=WHITE, outline=(30, 44, 66))
    # pawn (dark) on a light square
    px, py = cx + 8 * u, cy + 6 * u
    d.ellipse([px + 2 * u, py, px + 14 * u, py + 12 * u], fill=(30, 44, 66))
    d.polygon([(px + 8 * u, py + 10 * u), (px + 2 * u, py + 28 * u),
               (px + 14 * u, py + 28 * u)], fill=(30, 44, 66))
    d.rectangle([px - 1 * u, py + 26 * u, px + 17 * u, py + 32 * u],
                fill=(30, 44, 66))


# ---------------------------------------------------------------- build
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# header
d.rectangle([0, 0, W, 148], fill=NAVY)
d.rectangle([0, 148, W, 154], fill=GOLD)
f_kick = font(SANSB, 30)
d.text((512, 26), "THE WORLD IN ONE DAY", font=f_kick,
       fill=(212, 175, 55), anchor="ma")
f_date = font(SERIF, 48)
d.text((512, 62), "SATURDAY, 5 DECEMBER 2026", font=f_date,
       fill=WHITE, anchor="ma")

# ---- lead story: F-16 -------------------------------------------------
LX, LY, LW, LH = 28, 172, 968, 292
rrect(d, [LX, LY, LX + LW, LY + LH], 14, fill=(226, 235, 242),
      outline=(180, 196, 210), width=2)
d.text((LX + 330, LY + 22), "MIDDLE EAST  •  WAR IN THE GULF",
       font=font(SANSB, 24), fill=RED)
f_h1 = font(SERIF, 46)
text_block(d, LX + 330, LY + 56,
           wrap(d, "F-16 down near the Strait of Hormuz",
                f_h1, LW - 360), f_h1, INK)
f_b1 = font(SANS, 27)
text_block(d, LX + 330, LY + 168,
           wrap(d, "US jet crashes on a mission over the strait; "
                     "pilot rescued from the sea by a drone boat.",
                f_b1, LW - 360), f_b1, (52, 52, 58))
# jet art on a pale sky disc
d.ellipse([LX + 30, LY + 26, LX + 290, LY + 266], fill=(255, 255, 255),
          outline=(180, 196, 210), width=2)
icon_jet(d, LX + 160, LY + 140, 150)

# ---- shared story-panel helper ---------------------------------------
def story_panel(x, y, w, h, tag, tag_color, headline, body, icon_fn,
                icon_bg):
    rrect(d, [x, y, x + w, y + h], 14, fill=WHITE,
          outline=(200, 196, 188), width=2)
    tx = x + 150
    d.text((tx, y + 20), tag, font=font(SANSB, 22), fill=tag_color)
    f_h = font(SERIF, 32)
    lines = wrap(d, headline, f_h, w - 170)
    by = text_block(d, tx, y + 50, lines, f_h, INK) + 10
    f_b = font(SANS, 23)
    text_block(d, tx, by, wrap(d, body, f_b, w - 170), f_b, (52, 52, 58))
    d.ellipse([x + 18, y + 66, x + 128, y + 176], fill=icon_bg)
    icon_fn(d, x + 73, y + 121, 92)


# ---- row 2: Iran talks | Lebanon blast --------------------------------
RY, RH = 482, 248
AX, AW = 28, 476
BX, BW = 520, 476
story_panel(AX, RY, AW, RH, "DIPLOMACY", TEAL,
            "Iran offers talks with the US",
            "Pezeshkian: ready for dialogue, and a peaceful end to the war.",
            icon_talk, (232, 240, 238))
story_panel(BX, RY, BW, RH, "LEBANON", RED,
            "Blast wounds 3 soldiers",
            "Grenade attack in Beirut amid Hezbollah protests on the streets.",
            icon_blast, (252, 238, 226))

# ---- row 3: Bitcoin | Chess -------------------------------------------
RY3, RH3 = 748, 208
story_panel(AX, RY3, AW, RH3, "MARKETS", (180, 100, 0),
            "Bitcoin falls below $50,000",
            "Slide deepens on fears over encryption security.",
            icon_bitcoin, (253, 243, 226))
story_panel(BX, RY3, BW, RH3, "SPORT", NAVY2,
            "Chess: Gukesh holds Sindarov",
            "41-move draw in Game 9; Sindarov leads by 2.",
            icon_chess, (235, 238, 244))

# footer
d.rectangle([0, 972, W, H], fill=NAVY)
d.text((512, 988), "Sources: WSJ · Reuters · Al Jazeera · The Hindu · BBC  —  5 December 2026",
       font=font(SANS, 22), fill=(200, 205, 215), anchor="ma")

img.save("/home/hatch/workspace/makefun/news-image-20261205/entry.png",
         optimize=True)
print("saved", img.size)
