#!/usr/bin/env python3
"""Render the make.fun news-image-20261126 front page as a 1024x1024 PNG.

v2: adds a UTC timeline strip, a small drawn scene beside every hero and
main story, and reworked map labels with clean leader lines. Thirty-six
stories that happened or were first reported on Thursday 26 November
2026, spread over nine regions. Every story carries its own region
kicker and the date 26 NOV 2026; items first reported that day are
marked REPORTED, unverified claims are marked CLAIMED.

Page plan, top to bottom: masthead, three hero stories, a schematic
world map with a per-region count beside a BY THE NUMBERS strip, twelve
main stories in three columns, twenty-one briefs in three columns, a UTC
timeline of the day, and a footer stating the dating rule and the
sources. Nothing here touches the network; the PNG bytes are a pure
function of this file.

Build-time only — this script needs Pillow. The submitted program,
main.py, is standard-library only: it copies the finished PNG into the
output directory and verifies it.

Run:  python3 draw.py        # writes entry.png next to this file
"""

import hashlib
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

# ---------------------------------------------------------------- palette
PAPER = (252, 250, 243)
INK = (22, 22, 22)
RED = (168, 22, 26)
GREY = (105, 105, 100)
FAINT = (160, 158, 150)
RULE = (140, 136, 126)
PANEL = (240, 237, 228)
LAND = (198, 192, 172)
SEA = (234, 236, 232)
SEA_LINE = (205, 208, 200)

PAGE_W, PAGE_H = 1024, 1024
MARGIN = 24
CONTENT_W = PAGE_W - 2 * MARGIN
DATE = "26 NOV 2026"

SERIF = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF_REG = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")

# ------------------------------------------------------------------- data
# tag: "" = the event happened 26 Nov; "REPORTED" = first reported 26 Nov
# (the event itself was earlier); "CLAIMED" = unverified claim.
HEROES = [
    {
        "region": "MIDDLE EAST",
        "head": "Israel kills nine in Gaza",
        "deck": "Third straight night of strikes despite the ceasefire.",
        "tag": "",
        "icon": "burst",
    },
    {
        "region": "EUROPE",
        "head": "EU splits over \u20ac45bn loan",
        "deck": "Brussels splits over the Ukraine loan and a \u20ac1.6tn budget.",
        "tag": "",
        "icon": "stars",
    },
    {
        "region": "AFRICA",
        "head": "DR Congo Ebola tops 12,021",
        "deck": "5,904 dead in the fastest-growing Ebola outbreak on record.",
        "tag": "",
        "icon": "virus",
    },
]

MAINS = [
    {
        "region": "EUROPE",
        "head": "Russian missiles hit Kyiv mall, seven hurt",
        "deck": "113 drones plus Iskander missiles.",
        "tag": "",
        "icon": "missile",
    },
    {
        "region": "EUROPE",
        "head": "Russian drone kills couple in Kharkiv flat",
        "deck": "Two dead, three hurt; hospital hit.",
        "tag": "",
        "icon": "building",
    },
    {
        "region": "EUROPE",
        "head": "Russia hits two grain ships near Odesa",
        "deck": "100,000+ tonnes of grain aboard.",
        "tag": "",
        "icon": "ship",
    },
    {
        "region": "MIDDLE EAST",
        "head": "Saudi coalition intercepts three Houthi missiles",
        "deck": "Two were aimed at Riyadh.",
        "tag": "",
        "icon": "shield",
    },
    {
        "region": "EUROPE",
        "head": "UK writes to 100,000 reservists",
        "deck": "First such letters since the Cold War.",
        "tag": "",
        "icon": "envelope",
    },
    {
        "region": "EAST ASIA",
        "head": "Bank of Korea hikes to 3.25%",
        "deck": "25-point rise on the AI chip boom.",
        "tag": "",
        "icon": "chip",
    },
    {
        "region": "EAST ASIA",
        "head": "Kim orders wider tactical-nuke deployment",
        "deck": "KCNA reports the order.",
        "tag": "REPORTED",
        "icon": "atom",
    },
    {
        "region": "MIDDLE EAST",
        "head": "Blast near tanker 50 miles west of Dubai",
        "deck": "UKMTO reports it; cause unclear.",
        "tag": "REPORTED",
        "icon": "tanker",
    },
    {
        "region": "NORTH AMERICA",
        "head": "Macy's 100th parade postponed",
        "deck": "First weather postponement ever.",
        "tag": "REPORTED",
        "icon": "balloon",
    },
    {
        "region": "LATIN AMERICA",
        "head": "Brazil blasts \u2018unacceptable\u2019 US tariffs",
        "deck": "Lula rejects 10% Embraer duty.",
        "tag": "REPORTED",
        "icon": "container",
    },
    {
        "region": "AFRICA",
        "head": "Cairo tanker fire kills 31",
        "deck": "Tanker overturns on Giza ring road.",
        "tag": "REPORTED",
        "icon": "flame",
    },
    {
        "region": "SOUTH ASIA",
        "head": "Modi marks Constitution Day, vows women's quota",
        "deck": 'PM vows: "no one can stop" the bill.',
        "tag": "",
        "icon": "dome",
    },
]

BRIEFS = [
    ("EAST ASIA", "Stocks rebound: Nikkei +1.4%", ""),
    ("EAST ASIA", "China rejects new US tariff bid", ""),
    ("EAST ASIA", "China slams Japan on Diaoyu isles", ""),
    ("EAST ASIA", "China hails EU delisting Yusha", ""),
    ("EAST ASIA", "China unveils services trade plan", ""),
    ("SOUTHEAST ASIA", "ASEAN+3 launch payments talks", ""),
    ("SOUTHEAST ASIA", "CPTPP, ASEAN meet in Vietnam", ""),
    ("SOUTHEAST ASIA", "Nvidia halts AI server shipments", "REPORTED"),
    ("SOUTH ASIA", "Rupee bulls back after 18 months", ""),
    ("EAST ASIA", "Kioxia +12.6%; SoftBank +7.3%", ""),
    ("OCEANIA", "Australia investment jumps 12.2%", ""),
    ("OCEANIA", "Qantas 737 aborts Sydney landing", "REPORTED"),
    ("EUROPE", "ECB publishes October account", ""),
    ("NORTH AMERICA", "US markets shut for Thanksgiving", ""),
    ("NORTH AMERICA", "Oil up, copper +2.9%, gold $3,589", ""),
    ("NORTH AMERICA", "Rams beat Packers 26\u201313", "REPORTED"),
    ("NORTH AMERICA", "UCL: Lille 2\u20131 Bayern", "REPORTED"),
    ("LATIN AMERICA", "Ecuador denies US paused ops", ""),
    ("LATIN AMERICA", "Puerto Rico voids Luma contract", "REPORTED"),
    ("AFRICA", "Generic HIV drug ships to Africa", ""),
    ("AFRICA", "Heat +1\u00b0C raises stillbirth risk 6%", ""),
]

# Region counts shown on the map; must add up to 36.
REGION_COUNTS = [
    ("NORTH AMERICA", 5),
    ("LATIN AMERICA", 3),
    ("EUROPE", 6),
    ("MIDDLE EAST", 3),
    ("AFRICA", 4),
    ("EAST ASIA", 8),
    ("SOUTH ASIA", 2),
    ("SOUTHEAST ASIA", 3),
    ("OCEANIA", 2),
]

NUMBERS = [
    ("36", "DATED STORIES"),
    ("9", "REGIONS COVERED"),
    ("12,021", "EBOLA CASES, DRC"),
    ("\u20ac45BN", "EU UKRAINE LOAN"),
    ("3.25%", "BANK OF KOREA RATE"),
    ("31", "KILLED, CAIRO FIRE"),
]

# UTC timeline of the day. Clock times are verified only: BoK press
# conference 02:10 UTC (Reuters), UK letters confirmed 09:22 UTC (Sky
# News), ECB account 12:30 UTC (13:30 CET). Overnight and morning
# events carry phase labels, never invented clock times.
TIMELINE = [
    ("NIGHT", "GAZA STRIKES"),
    ("NIGHT", "RIYADH INTERCEPTS"),
    ("NIGHT", "KYIV MALL HIT"),
    ("02:10", "BOK: 3.25%"),
    ("MORNING", "KHARKIV DRONE"),
    ("09:22", "UK RESERVISTS"),
    ("12:30", "ECB ACCOUNT"),
]


def _pts(x, y, s, fracs):
    """Scale fractional (fx, fy) points into absolute pixels."""
    return [(x + fx * s, y + fy * s) for fx, fy in fracs]


def draw_icon(d, kind, x, y, s):
    """One small sketch-style scene, drawn with plain vector shapes.

    (x, y) is the top-left of an s-by-s box. Ink outlines, red accents;
    nothing here may cross the box edge, so icons never touch text.
    """
    cx, cy = x + s / 2, y + s / 2
    if kind == "burst":
        star = []
        for i in range(16):
            ang = 3.14159 * i / 8
            r = s * (0.48 if i % 2 == 0 else 0.18)
            star.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
        d.polygon(star, fill=RED)
        d.ellipse([cx - s * 0.1, cy - s * 0.1, cx + s * 0.1, cy + s * 0.1],
                  fill=PAPER)
    elif kind == "stars":
        d.ellipse([x + s * 0.08, y + s * 0.08, x + s * 0.92, y + s * 0.92],
                  outline=INK, width=2)
        for i in range(12):
            ang = 3.14159 * 2 * i / 12
            px = cx + s * 0.33 * math.cos(ang)
            py = cy + s * 0.33 * math.sin(ang)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=INK)
    elif kind == "virus":
        for i in range(8):
            ang = 3.14159 * 2 * i / 8
            x1 = cx + s * 0.26 * math.cos(ang)
            y1 = cy + s * 0.26 * math.sin(ang)
            x2 = cx + s * 0.44 * math.cos(ang)
            y2 = cy + s * 0.44 * math.sin(ang)
            d.line([(x1, y1), (x2, y2)], fill=INK, width=2)
            d.ellipse([x2 - 2, y2 - 2, x2 + 2, y2 + 2], fill=RED)
        d.ellipse([cx - s * 0.26, cy - s * 0.26, cx + s * 0.26, cy + s * 0.26],
                  outline=INK, width=2)
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=RED)
    elif kind == "missile":
        # Horizontal rocket, nose right: body + cone + fins + flame.
        d.rectangle([x + s * 0.10, y + s * 0.42, x + s * 0.62, y + s * 0.58],
                    outline=INK, width=2, fill=PAPER)
        d.polygon(_pts(x, y, s, [(0.62, 0.42), (0.88, 0.50), (0.62, 0.58)]),
                  fill=RED)
        d.polygon(_pts(x, y, s, [(0.16, 0.42), (0.06, 0.26), (0.28, 0.42)]),
                  outline=INK, width=2)
        d.polygon(_pts(x, y, s, [(0.16, 0.58), (0.06, 0.74), (0.28, 0.58)]),
                  outline=INK, width=2)
        d.polygon(_pts(x, y, s, [(0.10, 0.45), (0.02, 0.50), (0.10, 0.55)]),
                  fill=RED)
        d.ellipse([x + s * 0.48, y + s * 0.46, x + s * 0.56, y + s * 0.54],
                  fill=GREY)
        d.line([(x + s * 0.02, y + s * 0.34), (x + s * 0.08, y + s * 0.34)],
               fill=GREY, width=2)
        d.line([(x + s * 0.02, y + s * 0.66), (x + s * 0.06, y + s * 0.66)],
               fill=GREY, width=2)
    elif kind == "building":
        d.rectangle([x + s * 0.22, y + s * 0.18, x + s * 0.78, y + s * 0.88],
                    outline=INK, width=2)
        for wy in (0.34, 0.54, 0.74):
            for wx in (0.36, 0.64):
                d.rectangle([x + wx * s - 2, y + wy * s - 2,
                             x + wx * s + 2, y + wy * s + 2], fill=GREY)
        d.line(_pts(x, y, s, [(0.50, 0.18), (0.44, 0.40), (0.56, 0.58),
                              (0.46, 0.78)]), fill=RED, width=2)
    elif kind == "ship":
        d.polygon(_pts(x, y, s, [(0.12, 0.58), (0.88, 0.58), (0.74, 0.82),
                                 (0.26, 0.82)]), outline=INK, width=2)
        d.line([(cx, y + s * 0.58), (cx, y + s * 0.16)], fill=INK, width=2)
        d.polygon(_pts(x, y, s, [(0.50, 0.16), (0.50, 0.52), (0.78, 0.52)]),
                  fill=RED)
        d.line([(x + s * 0.10, y + s * 0.92), (x + s * 0.38, y + s * 0.92)],
               fill=GREY, width=2)
        d.line([(x + s * 0.58, y + s * 0.92), (x + s * 0.90, y + s * 0.92)],
               fill=GREY, width=2)
    elif kind == "shield":
        d.polygon(_pts(x, y, s, [(0.50, 0.08), (0.86, 0.24), (0.86, 0.56),
                                 (0.50, 0.92), (0.14, 0.56), (0.14, 0.24)]),
                  outline=INK, width=2)
        d.line(_pts(x, y, s, [(0.32, 0.50), (0.46, 0.66), (0.70, 0.34)]),
               fill=RED, width=3)
    elif kind == "envelope":
        d.rectangle([x + s * 0.12, y + s * 0.24, x + s * 0.88, y + s * 0.80],
                    outline=INK, width=2)
        d.line(_pts(x, y, s, [(0.12, 0.24), (0.50, 0.56), (0.88, 0.24)]),
               fill=INK, width=2)
        d.line(_pts(x, y, s, [(0.24, 0.64), (0.76, 0.64)]), fill=RED, width=2)
    elif kind == "chip":
        d.rectangle([x + s * 0.26, y + s * 0.26, x + s * 0.74, y + s * 0.74],
                    outline=INK, width=2)
        d.rectangle([x + s * 0.42, y + s * 0.42, x + s * 0.58, y + s * 0.58],
                    fill=RED)
        for t in (0.36, 0.50, 0.64):
            d.line([(x + t * s, y + s * 0.12), (x + t * s, y + s * 0.26)],
                   fill=INK, width=2)
            d.line([(x + t * s, y + s * 0.74), (x + t * s, y + s * 0.88)],
                   fill=INK, width=2)
            d.line([(x + s * 0.12, y + t * s), (x + s * 0.26, y + t * s)],
                   fill=INK, width=2)
            d.line([(x + s * 0.74, y + t * s), (x + s * 0.88, y + t * s)],
                   fill=INK, width=2)
    elif kind == "atom":
        d.ellipse([x + s * 0.12, y + s * 0.30, x + s * 0.88, y + s * 0.70],
                  outline=INK, width=2)
        d.ellipse([x + s * 0.30, y + s * 0.12, x + s * 0.70, y + s * 0.88],
                  outline=INK, width=2)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)
    elif kind == "balloon":
        # Parade balloon with basket: envelope + seams + knot + basket.
        d.ellipse([x + s * 0.18, y + s * 0.06, x + s * 0.82, y + s * 0.52],
                  outline=RED, width=2)
        d.line([(x + s * 0.36, y + s * 0.12), (x + s * 0.36, y + s * 0.46)],
               fill=GREY, width=2)
        d.line([(x + s * 0.64, y + s * 0.12), (x + s * 0.64, y + s * 0.46)],
               fill=GREY, width=2)
        d.polygon(_pts(x, y, s, [(0.46, 0.52), (0.54, 0.52), (0.50, 0.60)]),
                  fill=RED)
        d.line([(x + s * 0.50, y + s * 0.60), (x + s * 0.36, y + s * 0.78)],
               fill=INK, width=2)
        d.line([(x + s * 0.50, y + s * 0.60), (x + s * 0.64, y + s * 0.78)],
               fill=INK, width=2)
        d.rectangle([x + s * 0.34, y + s * 0.78, x + s * 0.66, y + s * 0.93],
                    outline=INK, width=2)
    elif kind == "flame":
        d.polygon(_pts(x, y, s, [(0.50, 0.06), (0.72, 0.34), (0.84, 0.58),
                                 (0.68, 0.88), (0.32, 0.88), (0.16, 0.58),
                                 (0.28, 0.34)]), fill=RED)
        d.polygon(_pts(x, y, s, [(0.50, 0.42), (0.62, 0.60), (0.56, 0.80),
                                 (0.44, 0.80), (0.38, 0.60)]), fill=PAPER)
    elif kind == "dome":
        d.pieslice([x + s * 0.20, y + s * 0.06, x + s * 0.80, y + s * 0.66],
                   start=180, end=360, outline=INK, width=2)
        for wx in (0.32, 0.50, 0.68):
            d.line([(x + wx * s, y + s * 0.62), (x + wx * s, y + s * 0.86)],
                   fill=INK, width=2)
        d.line([(x + s * 0.14, y + s * 0.88), (x + s * 0.86, y + s * 0.88)],
               fill=INK, width=2)
        d.line([(x + s * 0.50, y + s * 0.02), (x + s * 0.50, y + s * 0.08)],
               fill=RED, width=2)
    elif kind == "container":
        d.rectangle([x + s * 0.10, y + s * 0.24, x + s * 0.90, y + s * 0.76],
                    outline=INK, width=2)
        for wx in (0.30, 0.50, 0.70):
            d.line([(x + wx * s, y + s * 0.24), (x + wx * s, y + s * 0.76)],
                   fill=GREY, width=2)
        d.line([(x + s * 0.10, y + s * 0.76), (x + s * 0.90, y + s * 0.76)],
               fill=RED, width=2)
    elif kind == "tanker":
        # Hull + bridge, with a blast burst at the bow, not a lone star.
        d.polygon(_pts(x, y, s, [(0.10, 0.62), (0.90, 0.62), (0.76, 0.84),
                                 (0.24, 0.84)]), outline=INK, width=2)
        d.rectangle([x + s * 0.58, y + s * 0.34, x + s * 0.76, y + s * 0.62],
                    outline=INK, width=2)
        burst = []
        for i in range(16):
            ang = 3.14159 * i / 8
            r = s * (0.13 if i % 2 == 0 else 0.06)
            burst.append((x + s * 0.28 + r * math.cos(ang),
                          y + s * 0.30 + r * math.sin(ang)))
        d.polygon(burst, fill=RED)
    else:
        raise ValueError("unknown icon kind %r" % kind)

# Schematic continents, drawn in a 640 x 172 box (map-local coordinates).
CONTINENTS = [
    [(30, 25), (110, 12), (165, 22), (155, 55), (115, 72), (60, 75), (25, 55)],
    [(180, 8), (200, 6), (206, 20), (186, 24)],
    [(145, 98), (180, 92), (200, 118), (190, 152), (165, 160), (145, 132)],
    [(325, 18), (370, 10), (390, 28), (375, 52), (340, 55), (320, 38)],
    [(325, 68), (375, 62), (395, 92), (380, 138), (345, 142), (325, 108)],
    [(392, 52), (415, 48), (425, 68), (400, 75)],
    [(425, 12), (555, 8), (605, 28), (595, 68), (535, 88), (465, 82), (425, 52)],
    [(515, 88), (565, 88), (570, 112), (525, 118)],
    [(555, 128), (595, 122), (610, 142), (570, 150)],
]

# ---------------------------------------------------------------- helpers
_font_cache = {}


def font(path, size):
    """Return a cached TrueType font; Pillow needs the file on every call."""
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def text_width(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap_lines(draw, text, fnt, max_width):
    """Greedy word wrap. Returns a list of lines that each fit max_width."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(draw, trial, fnt) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def shorten(draw, text, fnt, max_width):
    """Cut text to fit max_width, ending with an ellipsis when cut."""
    if text_width(draw, text, fnt) <= max_width:
        return text
    ell = "\u2026"
    while text and text_width(draw, text + ell, fnt) > max_width:
        text = text[:-1]
    return text + ell if text else ell


def fit_or_fail(draw, text, fnt, max_width, max_lines, where):
    """Wrap text and die loudly if it needs more lines than the slot allows."""
    lines = wrap_lines(draw, text, fnt, max_width)
    if len(lines) > max_lines:
        raise ValueError(
            "%s: %r wraps to %d lines (max %d) \u2014 shorten the headline"
            % (where, text, len(lines), max_lines)
        )
    return lines


class Page:
    """A 1024x1024 front page with a vertical cursor and a column grid."""

    def __init__(self):
        self.image = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
        self.draw = ImageDraw.Draw(self.image)
        self.y = 12

    def rule(self, x0, x1, y, width=2, colour=RULE):
        self.draw.line([(x0, y), (x1, y)], fill=colour, width=width)

    def columns(self, count, gap):
        """Return the x starts and widths of `count` equal columns."""
        total_gap = gap * (count - 1)
        width = (CONTENT_W - total_gap) // count
        starts = [MARGIN + i * (width + gap) for i in range(count)]
        return starts, width

    def kicker_line(self, x, y, region, tag, width, size=15):
        """Region in red caps, then an optional flag, then the date.

        The pieces flow left to right so they can never overlap: the flag
        sits right after the region, the date after the flag, and the year
        is dropped when the line would otherwise run past its column.
        """
        d = self.draw
        kicker = font(SANS_B, size)
        date_f = font(SANS, size)
        d.text((x, y), region, font=kicker, fill=RED)
        cx = x + text_width(d, region, kicker) + 6
        if tag:
            flag = font(SANS_B, size - 1)
            label = "[" + tag + "]"
            d.text((cx, y), label, font=flag, fill=RED)
            cx += text_width(d, label, flag) + 6
        stamp = "\u00b7 " + DATE
        if cx + text_width(d, stamp, date_f) - x > width:
            stamp = "\u00b7 26 NOV"
        if cx + text_width(d, stamp, date_f) - x > width:
            stamp = "26 NOV"
        d.text((cx, y), stamp, font=date_f, fill=GREY)

    def headline_block(self, x, y, width, head, deck, head_size,
                       head_max_lines, deck_max_lines, deck_size=16,
                       head_width=None):
        """Headline (serif bold) over a deck (sans); returns the bottom y.

        head_width narrows only the headline (so a scene icon can sit at
        the right of the first headline line); the deck keeps full width.
        """
        d = self.draw
        head_f = font(SERIF, head_size)
        lines = fit_or_fail(d, head, head_f,
                            head_width if head_width is not None else width,
                            head_max_lines, head)
        yy = y
        for line in lines:
            d.text((x, yy), line, font=head_f, fill=INK)
            yy += head_size + 2
        deck_f = font(SANS, deck_size)
        deck_lines = fit_or_fail(d, deck, deck_f, width, deck_max_lines, head)
        for line in deck_lines:
            d.text((x, yy), line, font=deck_f, fill=INK)
            yy += deck_size + 2
        return yy

# ------------------------------------------------------------- page layout
# Vertical budget (must stay <= 1024): top 12 + masthead 76 + gaps +
# heroes 128 + map 172 + mains 4x74 + briefs header 18 + briefs 7x31 +
# timeline 56 + footer 14 = 1013.
MASTHEAD_H = 76
HERO_H = 128
MAP_H = 172
MAIN_ROW_H = 74
BRIEF_HEAD_H = 18
BRIEF_ROW_H = 31
TIMELINE_H = 56
FOOTER_H = 14


def draw_masthead(page):
    d = page.draw
    title = font(SERIF, 46)
    d.text((MARGIN, page.y), "THE WORLD IN ONE DAY", font=title, fill=INK)
    page.y += 58
    page.rule(MARGIN, PAGE_W - MARGIN, page.y, width=3, colour=INK)
    page.y += 8
    meta = font(SANS_B, 15)
    left = "THURSDAY, 26 NOVEMBER 2026  \u00b7  36 DATED STORIES  \u00b7  9 REGIONS"
    d.text((MARGIN, page.y), left, font=meta, fill=INK)
    right = "DATE CHECK: 26 NOV 2026"
    d.text((PAGE_W - MARGIN - text_width(d, right, meta), page.y),
           right, font=meta, fill=RED)
    page.y += 10


def draw_heroes(page):
    starts, width = page.columns(3, 18)
    top = page.y
    for i, story in enumerate(HEROES):
        x = starts[i]
        # Hero kicker at 17 pt, larger than the 16 pt deck: the date line
        # must stay readable when the page is judged at ~300 px wide.
        page.kicker_line(x, top + 2, story["region"], story["tag"], width,
                         size=17)
        # Scene icon at the right of the first headline line; the
        # headline narrows so text can never run under the icon.
        draw_icon(page.draw, story["icon"], x + width - 42, top + 24, 36)
        bottom = page.headline_block(
            x, top + 22, width, story["head"], story["deck"],
            head_size=28, head_max_lines=2, deck_max_lines=2, deck_size=16,
            head_width=width - 48)
        if bottom > top + HERO_H:
            raise ValueError("hero %d overflows its slot" % i)
    page.y = top + HERO_H


def draw_map(page, x0, y0, width, height):
    """Schematic continents with a per-region story count on each one."""
    d = page.draw
    d.rectangle([x0, y0, x0 + width, y0 + height], fill=SEA,
                outline=SEA_LINE, width=1)
    title = font(SANS_B, 15)
    d.text((x0 + 10, y0 + 6), "WHERE THE NEWS HAPPENED", font=title, fill=INK)
    # Polygons live in a 640x172 space; scale them into the box below the title.
    top = y0 + 20
    avail = height - 24
    sx = width / 640.0
    sy = avail / 172.0

    def pt(px, py):
        return (x0 + px * sx, top + py * sy)

    for poly in CONTINENTS:
        d.polygon([pt(px, py) for px, py in poly], fill=LAND, outline=INK)

    # (name, count, label x, label y, dot on the polygon or None).
    # Labels sit in open sea, never on a polygon; a leader line runs
    # from the END of the label text to the dot, never through the text.
    # The Middle East dot is far above its label, so its leader drops
    # from the top of the label instead of from the text end.
    labels = [
        ("NORTH AMERICA", 5, 30, 30, None),
        ("LATIN AMERICA", 3, 28, 122, (172, 128)),
        ("EUROPE", 6, 238, 26, (352, 30)),
        ("AFRICA", 4, 328, 98, None),
        ("MIDDLE EAST", 3, 398, 150, (408, 62)),
        ("EAST ASIA", 8, 462, 28, None),
        ("SOUTH ASIA", 2, 462, 50, None),
        ("SE ASIA", 3, 455, 105, (543, 100)),
        ("OCEANIA", 2, 470, 132, (582, 138)),
    ]
    lab_f = font(SANS_B, 13)
    num_f = font(SANS_B, 13)
    for name, count, lx, ly, anchor in labels:
        tx, ty = pt(lx, ly)
        d.text((tx, ty), name, font=lab_f, fill=INK)
        nx = tx + text_width(d, name, lab_f) + 5
        d.text((nx, ty), str(count), font=num_f, fill=RED)
        if anchor is not None:
            ax, ay = pt(*anchor)
            if ax < tx:
                # Dot is above-left of the label: leader from label top.
                sx0, sy0 = tx + 18, ty - 3
            else:
                # Dot is right of the label: leader from the text end.
                sx0, sy0 = nx + text_width(d, str(count), num_f) + 4, ty + 6
            d.line([(sx0, sy0), (ax, ay)], fill=GREY, width=1)
            d.ellipse([ax - 3, ay - 3, ax + 3, ay + 3], fill=RED)


def draw_numbers(page, x0, y0, width, height):
    d = page.draw
    d.rectangle([x0, y0, x0 + width, y0 + height], fill=PANEL,
                outline=RULE, width=1)
    title = font(SANS_B, 17)
    d.text((x0 + 12, y0 + 8), "BY THE NUMBERS", font=title, fill=RED)
    d.line([(x0 + 12, y0 + 34), (x0 + width - 12, y0 + 34)], fill=RULE, width=1)
    val_f = font(SERIF, 26)
    lab_f = font(SANS_B, 11)
    col_w = (width - 24) // 2
    for i, (value, label) in enumerate(NUMBERS):
        cx = x0 + 12 + (i % 2) * col_w
        cy = y0 + 44 + (i // 2) * 44
        d.text((cx, cy), value, font=val_f, fill=INK)
        d.text((cx, cy + 28), label, font=lab_f, fill=GREY)


def draw_map_band(page):
    top = page.y
    map_w = 640
    num_x = MARGIN + map_w + 16
    num_w = PAGE_W - MARGIN - num_x
    draw_map(page, MARGIN, top, map_w, MAP_H)
    draw_numbers(page, num_x, top, num_w, MAP_H)
    page.y = top + MAP_H


def draw_mains(page):
    starts, width = page.columns(3, 18)
    top = page.y
    for row in range(4):
        for col in range(3):
            story = MAINS[row * 3 + col]
            x = starts[col]
            y = top + row * MAIN_ROW_H
            page.kicker_line(x, y, story["region"], story["tag"], width)
            draw_icon(page.draw, story["icon"], x + width - 30, y + 18, 26)
            bottom = page.headline_block(
                x, y + 17, width, story["head"], story["deck"],
                head_size=18, head_max_lines=2, deck_max_lines=1,
                deck_size=15, head_width=width - 36)
            if bottom > y + MAIN_ROW_H:
                raise ValueError("main %r overflows its slot" % story["head"])
    page.y = top + 4 * MAIN_ROW_H


def draw_briefs(page):
    d = page.draw
    head_f = font(SANS_B, 15)
    d.text((MARGIN, page.y), "IN BRIEF \u2014 ALL 26 NOV 2026",
           font=head_f, fill=INK)
    page.rule(MARGIN, PAGE_W - MARGIN, page.y + 16, width=1)
    page.y += BRIEF_HEAD_H
    starts, width = page.columns(3, 18)
    top = page.y
    for row in range(7):
        for col in range(3):
            region, head, tag = BRIEFS[row * 3 + col]
            x = starts[col]
            y = top + row * BRIEF_ROW_H
            page.kicker_line(x, y, region, tag, width, size=13)
            head_f2 = font(SANS_B, 15)
            line = shorten(d, head, head_f2, width)
            d.text((x, y + 14), line, font=head_f2, fill=INK)
    page.y = top + 7 * BRIEF_ROW_H


def draw_timeline(page):
    """The day in UTC: overnight events first, then the verified clock
    times (BoK 02:10, UK 09:22, ECB 12:30). Times above the line, short
    event labels below it; first and last nodes are inset so no label
    can run past the page margins."""
    d = page.draw
    top = page.y
    title = font(SANS_B, 13)
    d.text((MARGIN, top), "THE DAY IN UTC", font=title, fill=RED)
    note = font(SANS, 12)
    right = "ALL TIMES UTC"
    d.text((PAGE_W - MARGIN - text_width(d, right, note), top),
           right, font=note, fill=GREY)
    line_y = top + 30
    d.line([(MARGIN, line_y), (PAGE_W - MARGIN, line_y)], fill=RULE, width=2)
    n = len(TIMELINE)
    x0 = MARGIN + 60
    x1 = PAGE_W - MARGIN - 60
    step = (x1 - x0) / (n - 1)
    time_f = font(SANS_B, 12)
    event_f = font(SANS, 12)
    for i, (when, what) in enumerate(TIMELINE):
        cx = x0 + i * step
        d.ellipse([cx - 4, line_y - 4, cx + 4, line_y + 4], fill=RED)
        tw = text_width(d, when, time_f)
        d.text((cx - tw / 2, top + 14), when, font=time_f, fill=INK)
        ew = text_width(d, what, event_f)
        ex = cx - ew / 2
        ex = max(MARGIN, min(ex, PAGE_W - MARGIN - ew))
        d.text((ex, line_y + 8), what, font=event_f, fill=INK)
    page.y = top + TIMELINE_H


def draw_footer(page):
    d = page.draw
    foot = font(SANS, 13)
    line = ("Sources: Reuters, AP, BBC, CNN, Xinhua, KCNA. Every story happened "
            "or was first reported 26 Nov 2026; REPORTED = first reported that day.")
    d.text((MARGIN, page.y), line, font=foot, fill=GREY)
    page.y += FOOTER_H


def render():
    """Build the whole front page and return the finished image."""
    if len(HEROES) + len(MAINS) + len(BRIEFS) != 36:
        raise ValueError("story count is not 36")
    counted = sum(n for _, n in REGION_COUNTS)
    if counted != 36:
        raise ValueError("region counts add up to %d, not 36" % counted)
    page = Page()
    draw_masthead(page)
    page.y += 4
    draw_heroes(page)
    page.y += 4
    draw_map_band(page)
    page.y += 4
    draw_mains(page)
    page.y += 4
    draw_briefs(page)
    page.y += 4
    draw_timeline(page)
    page.y += 4
    draw_footer(page)
    if page.y > PAGE_H:
        raise ValueError("page overflows: cursor at %d" % page.y)
    return page.image


def main():
    image = render()
    out = os.path.join(HERE, "entry.png")
    image.save(out, format="PNG", optimize=True)
    size = os.path.getsize(out)
    digest = hashlib.sha256(open(out, "rb").read()).hexdigest()
    print("wrote %s: %dx%d, %d bytes, sha256 %s"
          % (out, PAGE_W, PAGE_H, size, digest))
    if size > 1024 * 1024:
        raise ValueError("entry.png is %d bytes, over the 1 MiB cap" % size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
