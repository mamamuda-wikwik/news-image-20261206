#!/usr/bin/env python3
"""Draw the 6 December 2026 world-news front page into entry.png.

A local dev tool only (needs Pillow). Run: python3 render.py
Writes entry.png, 1024x1024, under 1 MiB.

The page: a broadsheet masthead, six panels in a 2-by-3 grid — each one
a flat pictogram plus kicker, headline and body — and a dark ALSO TODAY
footer. Headlines and bodies are wrapped against the real font and
capped, so nothing is ever cut off.
"""

import math
import textwrap

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 28

PAPER = (246, 241, 227)
INK = (26, 26, 26)
RULE = (26, 26, 26)
RED = (176, 42, 30)
PANEL_BG = (255, 255, 255)
PANEL_LINE = (201, 194, 174)
MUTED = (90, 86, 76)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Break text into lines that fit, measuring with the real font.

    Greedy: keep adding words while the line still fits; when a word
    would overflow, start a new line with it.
    """
    words = text.split()
    lines = []
    i = 0
    while i < len(words):
        line = words[i]
        i += 1
        while i < len(words):
            candidate = line + " " + words[i]
            if draw.textlength(candidate, font=fnt) <= width:
                line = candidate
                i += 1
            else:
                break
        lines.append(line)
    return lines


def text_centered(draw, cx, y, text, fnt, fill=INK):
    """Draw text horizontally centred on cx."""
    half = draw.textlength(text, font=fnt) / 2
    draw.text((cx - half, y), text, font=fnt, fill=fill)


# ---------------------------------------------------------------- pictograms
def pic_ship(d, x, y, s, c):
    """Oil tanker on waves with flames rising from the deck."""
    # hull
    d.polygon([(x + 0.04 * s, y + 0.55 * s), (x + 0.96 * s, y + 0.55 * s),
               (x + 0.88 * s, y + 0.82 * s), (x + 0.12 * s, y + 0.82 * s)], fill=c)
    # deck structures
    d.rectangle([x + 0.14 * s, y + 0.38 * s, x + 0.30 * s, y + 0.55 * s], fill=c)
    d.rectangle([x + 0.66 * s, y + 0.42 * s, x + 0.80 * s, y + 0.55 * s], fill=c)
    # funnel
    d.rectangle([x + 0.44 * s, y + 0.34 * s, x + 0.56 * s, y + 0.55 * s], fill=RED)
    # flames above the deck
    for fx, fh, col in [(0.18, 0.30, (214, 116, 32)), (0.48, 0.40, (224, 84, 32)),
                        (0.72, 0.28, (242, 196, 90))]:
        d.polygon([(x + fx * s, y + (0.40 - fh) * s),
                   (x + (fx + 0.07) * s, y + (0.40 - fh - 0.12) * s),
                   (x + (fx + 0.14) * s, y + (0.40 - fh) * s),
                   (x + (fx + 0.07) * s, y + 0.40 * s)], fill=col)
    # waves
    for wy in (0.88, 0.95):
        d.line([(x, y + wy * s), (x + 0.25 * s, y + (wy - 0.03) * s),
                (x + 0.50 * s, y + wy * s), (x + 0.75 * s, y + (wy - 0.03) * s),
                (x + s, y + wy * s)], fill=(31, 58, 95), width=max(3, int(s * 0.05)))


def pic_mine(d, x, y, s, c):
    """Mountain ridge with a pickaxe."""
    d.polygon([(x, y + s), (x + 0.35 * s, y + 0.30 * s),
               (x + 0.55 * s, y + 0.62 * s), (x + 0.72 * s, y + 0.28 * s),
               (x + s, y + s)], fill=c)
    d.line([(x + 0.18 * s, y + 0.18 * s), (x + 0.62 * s, y + 0.62 * s)],
           fill=RED, width=max(3, int(s * 0.06)))
    d.arc([x + 0.05 * s, y + 0.02 * s, x + 0.42 * s, y + 0.30 * s],
          start=200, end=340, fill=RED, width=max(3, int(s * 0.06)))


def pic_parliament(d, x, y, s, c):
    """Government building: pediment roof, dome and four columns."""
    # pediment
    d.polygon([(x + 0.04 * s, y + 0.34 * s), (x + 0.50 * s, y + 0.10 * s),
               (x + 0.96 * s, y + 0.34 * s)], fill=c)
    # dome
    d.pieslice([x + 0.38 * s, y + 0.02 * s, x + 0.62 * s, y + 0.26 * s],
               start=180, end=360, fill=RED)
    # columns
    for cx in (0.12, 0.34, 0.56, 0.78):
        d.rectangle([x + cx * s, y + 0.40 * s, x + (cx + 0.08) * s, y + 0.86 * s],
                    fill=c)
    # base steps
    d.rectangle([x + 0.04 * s, y + 0.86 * s, x + 0.96 * s, y + 0.92 * s], fill=c)
    d.rectangle([x, y + 0.92 * s, x + s, y + 0.98 * s], fill=c)


def pic_crowd(d, x, y, s, c):
    """Protest crowd: three figures with raised arms and a placard."""
    # placard
    d.rectangle([x + 0.30 * s, y + 0.06 * s, x + 0.74 * s, y + 0.26 * s],
                fill=(255, 255, 255), outline=INK, width=max(2, int(s * 0.03)))
    d.line([(x + 0.52 * s, y + 0.26 * s), (x + 0.52 * s, y + 0.52 * s)],
           fill=INK, width=max(3, int(s * 0.04)))
    # figures: head + body + raised arm
    for fx, fh in [(0.16, 0.62), (0.46, 0.52), (0.74, 0.66)]:
        d.ellipse([x + (fx - 0.07) * s, y + (fh - 0.34) * s,
                   x + (fx + 0.07) * s, y + (fh - 0.20) * s], fill=c)
        d.polygon([(x + (fx - 0.11) * s, y + (fh + 0.28) * s),
                   (x + (fx - 0.11) * s, y + (fh - 0.18) * s),
                   (x + (fx + 0.11) * s, y + (fh - 0.18) * s),
                   (x + (fx + 0.11) * s, y + (fh + 0.28) * s)], fill=c)
        d.line([(x + (fx + 0.10) * s, y + (fh - 0.10) * s),
                (x + (fx + 0.22) * s, y + (fh - 0.34) * s)],
               fill=c, width=max(4, int(s * 0.06)))


def pic_gavel(d, x, y, s, c):
    """Judge's gavel over a sound block, with a star above."""
    # star
    cx, cy, r = x + 0.50 * s, y + 0.16 * s, 0.13 * s
    star = []
    for i in range(10):
        ang = math.pi * i / 5 - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.45
        star.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(star, fill=(214, 116, 32))
    # gavel head (rotated bar)
    d.polygon([(x + 0.18 * s, y + 0.30 * s), (x + 0.70 * s, y + 0.52 * s),
               (x + 0.62 * s, y + 0.68 * s), (x + 0.10 * s, y + 0.46 * s)], fill=c)
    # handle
    d.line([(x + 0.52 * s, y + 0.62 * s), (x + 0.82 * s, y + 0.88 * s)],
           fill=INK, width=max(4, int(s * 0.06)))
    # sound block
    d.rectangle([x + 0.12 * s, y + 0.84 * s, x + 0.88 * s, y + 0.96 * s], fill=RED)


def pic_satellite(d, x, y, s, c):
    """Satellite with solar panels on an orbit arc over Earth."""
    # orbit arc
    d.arc([x - 0.10 * s, y + 0.30 * s, x + 1.10 * s, y + 1.50 * s],
          start=200, end=340, fill=c, width=max(3, int(s * 0.04)))
    # earth arc at bottom
    d.pieslice([x + 0.05 * s, y + 0.72 * s, x + 0.95 * s, y + 1.30 * s],
               start=180, end=360, fill=(31, 58, 95))
    # solar panels
    d.rectangle([x + 0.04 * s, y + 0.30 * s, x + 0.34 * s, y + 0.44 * s], fill=c)
    d.rectangle([x + 0.66 * s, y + 0.30 * s, x + 0.96 * s, y + 0.44 * s], fill=c)
    # body
    d.rectangle([x + 0.38 * s, y + 0.26 * s, x + 0.62 * s, y + 0.48 * s], fill=RED)
    # dish
    d.polygon([(x + 0.44 * s, y + 0.48 * s), (x + 0.56 * s, y + 0.48 * s),
               (x + 0.62 * s, y + 0.62 * s), (x + 0.38 * s, y + 0.62 * s)], fill=c)
    # missile trail dot
    d.ellipse([x + 0.82 * s, y + 0.10 * s, x + 0.92 * s, y + 0.20 * s],
              fill=(224, 84, 32))

# ------------------------------------------------------------------- content
PANELS = [
    ("HORMUZ", "FIVE TANKERS ABLAZE IN HORMUZ",
     "Iran's Guard navy says five tankers caught fire in the strait as the "
     "U.S.-Iran standoff deepens.", pic_ship, (31, 58, 95)),
    ("PAKISTAN", "GUNMEN STORM REKO DIQ MINE",
     "Eight killed, including three foreigners, in an armed attack on the "
     "copper-gold mine in Balochistan; hostages taken.", pic_mine, (46, 107, 94)),
    ("ISRAEL", "EISENKOT TO FORM GOVERNMENT",
     "The ex-army chief is set to announce a new coalition as Netanyahu's "
     "government crumbles; defectors join his camp.", pic_parliament, (163, 74, 40)),
    ("LEBANON", "HEZBOLLAH PROTESTS DAY 5",
     "Supporters block Beirut roads for a fifth day as leader Qassem vows "
     "to keep up the pressure.", pic_crowd, (96, 96, 96)),
    ("USA", "FORT HOOD EXECUTION",
     "Nidal Hasan is executed by firing squad — the first U.S. military "
     "execution in 65 years.", pic_gavel, (31, 58, 95)),
    ("CHINA", "SATELLITE INTERCEPT TEST",
     "Reuters: China used a satellite in orbit to try to intercept a "
     "ground-fired missile in late October.", pic_satellite, (46, 107, 94)),
]

ALSO_TODAY = [
    "Nvidia delays SEC filing over control lapses",
    "Trump: 300% tariffs for firms not building in the US",
    "Bitcoin slides below $42,000, first time in three years",
    "Gaza: IDF says two Hamas operatives killed",
    "ESA's Gaia maps 2 billion stars",
    "F1: Hadjar takes maiden pole at Abu Dhabi",
]


def draw_panel(d, x, y, w, h, kicker, headline, body, pic, colour):
    """One news panel: pictogram tile on the left, text on the right."""
    d.rectangle([x, y, x + w, y + h], fill=PANEL_BG, outline=PANEL_LINE, width=2)
    pad = 16
    icon = 128
    tile = (x + pad, y + pad, x + pad + icon, y + pad + icon)
    d.rectangle(tile, fill=(238, 233, 219))
    pic(d, x + pad + 8, y + pad + 8, icon - 16, colour)
    text_x = x + pad + icon + 14
    text_w = x + w - pad - text_x
    d.text((text_x, y + pad + 2), kicker, font=font(SANS_B, 19), fill=RED)
    head_font = font(SERIF_B, 25)
    head_lines = wrap(d, headline, head_font, text_w)
    line_y = y + pad + 30
    for ln in head_lines[:2]:
        d.text((text_x, line_y), ln, font=head_font, fill=INK)
        line_y += 30
    body_font = font(SANS, 17)
    body_lines = wrap(d, body, body_font, text_w)
    body_y = line_y + 6
    for ln in body_lines[:4]:
        d.text((text_x, body_y), ln, font=body_font, fill=(52, 50, 46))
        body_y += 22


def draw_masthead(d):
    """Broadsheet title, dateline and the rules around them."""
    text_centered(d, W // 2, 30, "THE WORLD IN ONE DAY",
                  font(SERIF_B, 58))
    d.line([MARGIN, 108, W - MARGIN, 108], fill=RULE, width=3)
    text_centered(d, W // 2, 122, "SUNDAY, 6 DECEMBER 2026",
                  font(SANS_B, 26), fill=RED)
    d.line([MARGIN, 162, W - MARGIN, 162], fill=RULE, width=3)


def draw_footer(d, fy):
    """Dark ALSO TODAY strip with the six short items in two columns."""
    d.rectangle([MARGIN, fy, W - MARGIN, H - MARGIN], fill=(26, 26, 26))
    d.text((MARGIN + 16, fy + 12), "ALSO TODAY",
           font=font(SANS_B, 22), fill=(242, 196, 90))
    item_font = font(SANS, 16)
    col_w = (W - 2 * MARGIN - 32) // 2
    for i, item in enumerate(ALSO_TODAY):
        col, row = i % 2, i // 2
        ix = MARGIN + 16 + col * col_w
        iy = fy + 46 + row * 22
        d.text((ix, iy), "•  " + item, font=item_font, fill=(240, 236, 224))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    draw_masthead(d)

    # Six panels in a 2-by-3 grid.
    gap = 14
    pw = (W - 2 * MARGIN - gap) // 2
    ph = 222
    top = 178
    for i, (kicker, headline, body, pic, colour) in enumerate(PANELS):
        col, row = i % 2, i // 2
        x = MARGIN + col * (pw + gap)
        y = top + row * (ph + gap)
        draw_panel(d, x, y, pw, ph, kicker, headline, body, pic, colour)

    fy = top + 3 * ph + 2 * gap + 12
    draw_footer(d, fy)

    img.save("entry.png", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
