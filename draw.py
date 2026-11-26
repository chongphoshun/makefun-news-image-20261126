#!/usr/bin/env python3
"""Render the news-image-20261126 front page: 1024x1024 PNG.

36 stories that happened or were first reported on Thursday,
26 November 2026, across 9 regions. Build-time only (Pillow);
the submitted main.py is stdlib-only and copies the PNG.

Run:  python3 draw.py   -> writes entry.png next to this script.
"""
import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

INK = (24, 24, 24)
PAPER = (253, 251, 244)
RED = (166, 24, 28)
GREY = (96, 96, 96)
RULE = (150, 148, 140)
BOX = (244, 242, 234)
DARK = (28, 28, 34)
LAND = (206, 202, 188)
SEA = (238, 240, 236)
BODY = (52, 52, 52)

SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")

W, H = 1024, 1024
MARGIN = 26
CW = W - 2 * MARGIN  # 972 content width

# kind: D = event dated 26 Nov, R = first REPORTED 26 Nov
HEROES = [
    ("MIDDLE EAST", "Nine killed in Gaza overnight",
     "Third straight night of strikes despite the ceasefire; a Hamas deputy "
     "education minister is among the dead.", "D"),
    ("EUROPE", "EU leaders clash over \u20ac45bn Ukraine loan",
     "A two-day Brussels summit splits over the loan and a \u20ac1.6tn budget; "
     "Germany presses all 27 states.", "D"),
    ("AFRICA", "Ebola passes 12,021 cases in DR Congo",
     "5,904 dead in the fastest-growing Ebola outbreak on record; fighting "
     "disrupts the response.", "D"),
]

MAINS = [
    ("EUROPE", "Russian missiles hit Kyiv mall, 7 hurt",
     "113 drones and ballistic missiles in a wider wave.", "D"),
    ("EUROPE", "Russian drone kills couple in Kharkiv",
     "A 15th-floor flat is hit in the morning; 2 dead, 3 hurt.", "D"),
    ("EUROPE", "Russia hits two grain ships off Odesa",
     "More than 100,000 tonnes of grain aboard the vessels.", "D"),
    ("EUROPE", "UK writes to 100,000 reservists",
     "Be ready for a war call-up, first such letter since the Cold War.", "D"),
    ("MIDDLE EAST", "Saudis intercept 3 Houthi missiles",
     "Two were aimed at Riyadh, the coalition says, overnight.", "D"),
    ("MIDDLE EAST", "Blast near tanker off Dubai reported",
     "Explosion 50 miles west of Dubai, reported early Thursday.", "R"),
    ("EAST ASIA", "Bank of Korea hikes rate to 3.25%",
     "25bps, 5\u20132 vote; growth forecast raised on the AI chip boom.", "D"),
    ("EAST ASIA", "Asian stocks rebound on Thursday",
     "Nikkei +1.4%, Hang Seng +1.6%, Taiex +2.5% as AI trade returns.", "D"),
    ("EAST ASIA", "China rejects new US tariff plan",
     "Commerce Ministry calls \u2018overcapacity\u2019 a protectionist pretext.", "D"),
    ("SOUTH ASIA", "Rupee bulls return after 18 months",
     "Reuters poll: investors turn bullish; rupee at an 8-month high.", "D"),
    ("SOUTHEAST ASIA", "Nvidia halts AI server shipments",
     "Reported: orders to four South-East Asian states stopped.", "R"),
    ("AFRICA", "Generic HIV shot ships to Africa",
     "Hetero begins sending lenacapavir; 300,000 vials are planned.", "D"),
]

BRIEFS = [
    ("EAST ASIA", "China slams Japan over Diaoyu", "Protest lodged.", "D"),
    ("EAST ASIA", "China welcomes EU delisting", "Yusha Group off list.", "D"),
    ("EAST ASIA", "China's 15th services plan", "25 priority tasks.", "D"),
    ("EAST ASIA", "Kim orders wider nuke deployment", "reported 26 Nov", "R"),
    ("EAST ASIA", "Kioxia +12.6% on Nvidia tie-up", "SoftBank +7.3%.", "D"),
    ("EAST ASIA", "Korea Speaker seeks Japan talks", "Visit to Tokyo.", "D"),
    ("SOUTHEAST ASIA", "ASEAN+3 plan digital payments", "Kyoto talks.", "D"),
    ("SOUTHEAST ASIA", "CPTPP, ASEAN meet in Vietnam", "Tariff salvo lands.", "D"),
    ("SOUTH ASIA", "Modi marks Constitution Day", "Women's quota vow.", "D"),
    ("OCEANIA", "Australia investment jumps 12.2%", "Most since 2011.", "D"),
    ("OCEANIA", "Qantas 737 aborts Sydney landing", "reported 26 Nov", "R"),
    ("AFRICA", "Heat +1\u00b0C lifts stillbirth risk 6%", "UNFPA study.", "D"),
    ("NORTH AMERICA", "Rams beat Packers 26\u201313", "reported 26 Nov", "R"),
    ("AFRICA", "Cairo tanker fire kills 31", "reported 26 Nov", "R"),
    ("AFRICA", "South Africa court backs Ramaphosa", "Phala Phala set aside.", "D"),
    ("AFRICA", "Nigeria busts $227m meth lab", "reported 26 Nov", "R"),
    ("LATIN AMERICA", "Ecuador denies US ops pause", "Cooperation continues.", "D"),
    ("LATIN AMERICA", "Brazil blasts US tariffs", "reported 26 Nov", "R"),
    ("LATIN AMERICA", "Puerto Rico axes Luma contract", "reported 26 Nov", "R"),
    ("NORTH AMERICA", "US markets shut for Thanksgiving", "Closed Thursday.", "D"),
    ("NORTH AMERICA", "Macy's parade postponed to Sat", "reported 26 Nov", "R"),
]

NUMBERS = [
    ("3.25%", "BANK OF KOREA RATE"),
    ("12,021", "EBOLA CASES, DR CONGO"),
    ("9", "KILLED IN GAZA"),
    ("\u20ac45bn", "EU UKRAINE LOAN"),
    ("113", "DRONES AT KYIV"),
    ("31", "KILLED, CAIRO FIRE"),
]

REGIONS = ["NORTH AMERICA", "LATIN AMERICA", "EUROPE", "MIDDLE EAST",
           "AFRICA", "EAST ASIA", "SOUTH ASIA", "SOUTHEAST ASIA", "OCEANIA"]

# Schematic continent blobs, map-band coords (x 0..972, y 0..86).
LAND_POLYS = [
    [(30, 10), (140, 4), (205, 14), (195, 40), (145, 52), (75, 44), (32, 28)],
    [(195, 54), (240, 52), (256, 70), (228, 84), (198, 70)],
    [(410, 8), (465, 4), (486, 18), (458, 32), (420, 26)],
    [(424, 38), (486, 36), (506, 54), (482, 80), (440, 68), (418, 50)],
    [(512, 28), (540, 24), (548, 38), (530, 48), (514, 40)],
    [(498, 6), (690, 2), (752, 18), (712, 48), (632, 54), (548, 42), (496, 26)],
    [(700, 58), (716, 56), (730, 62), (712, 68)],
    [(748, 58), (808, 56), (828, 70), (780, 78), (748, 68)],
]
# (region, badge x, badge y) — count badges sit on the schematic map.
MAP_BADGES = [
    ("NORTH AMERICA", 115, 26),
    ("LATIN AMERICA", 226, 68),
    ("EUROPE", 452, 20),
    ("MIDDLE EAST", 530, 36),
    ("AFRICA", 464, 58),
    ("EAST ASIA", 640, 28),
    ("SOUTH ASIA", 608, 52),
    ("SOUTHEAST ASIA", 712, 62),
    ("OCEANIA", 790, 66),
]


def f(path, size):
    return ImageFont.truetype(path, size)


def text_w(d, s, font):
    return d.textlength(s, font=font)


def trunc(d, s, font, max_w):
    """Shorten s with an ellipsis until it fits max_w. Returns (text, cut)."""
    if text_w(d, s, font) <= max_w:
        return s, False
    ell = "\u2026"
    while s and text_w(d, s + ell, font) > max_w:
        s = s[:-1]
    return s + ell, True


def wrap(d, s, font, max_w):
    """Greedy word wrap. Returns list of lines."""
    lines, cur = [], ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if text_w(d, trial, font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def tag_text(kind):
    return "26 NOV 2026" if kind == "D" else "REPORTED 26 NOV 2026"


def tag_color(kind):
    return RED if kind == "D" else GREY


def region_counts():
    counts = {r: 0 for r in REGIONS}
    for group in (HEROES, MAINS, BRIEFS):
        for item in group:
            counts[item[0]] += 1
    return counts


def draw_masthead(d, y):
    d.text((MARGIN, y), "THE WORLD IN ONE DAY", font=f(SERIF_B, 40), fill=INK)
    d.text((MARGIN, y + 48),
           "THURSDAY, 26 NOVEMBER 2026  \u00b7  36 STORIES  \u00b7  9 REGIONS  \u00b7  "
           "EVERY STORY DATED 26 NOV 2026",
           font=f(SANS_B, 15), fill=RED)
    d.line([(MARGIN, y + 72), (W - MARGIN, y + 72)], fill=INK, width=3)
    return y + 78


def draw_heroes(d, y, cuts):
    gap = 14
    bw = (CW - 2 * gap) // 3
    bh = 140
    for i, (region, head, deck, kind) in enumerate(HEROES):
        x = MARGIN + i * (bw + gap)
        d.rectangle([x, y, x + bw, y + bh], fill=BOX, outline=RULE, width=1)
        d.rectangle([x, y, x + bw, y + 5], fill=RED)
        d.text((x + 12, y + 13), "LEAD  \u00b7  " + region, font=f(SANS_B, 11), fill=RED)
        lines = wrap(d, head, f(SERIF_B, 22), bw - 24)
        if len(lines) > 2:
            cuts.append(("hero-head-3lines", head))
        ly = y + 33
        for ln in lines[:2]:
            d.text((x + 12, ly), ln, font=f(SERIF_B, 22), fill=INK)
            ly += 26
        dlines = wrap(d, deck, f(SANS, 13), bw - 24)
        for ln in dlines[:2]:
            d.text((x + 12, ly), ln, font=f(SANS, 13), fill=BODY)
            ly += 17
        d.text((x + 12, y + bh - 18), tag_text(kind), font=f(SANS_B, 11),
               fill=tag_color(kind))
    return y + bh + 6


def draw_numbers(d, y):
    bh = 46
    d.rectangle([MARGIN, y, W - MARGIN, y + bh], fill=DARK)
    d.text((MARGIN + 12, y + 15), "BY THE NUMBERS", font=f(SANS_B, 12),
           fill=(255, 200, 60))
    x0 = MARGIN + 150
    seg = (CW - 150) // len(NUMBERS)
    for i, (num, label) in enumerate(NUMBERS):
        cx = x0 + i * seg + seg // 2
        nw = text_w(d, num, f(SANS_B, 22))
        d.text((cx - nw / 2, y + 4), num, font=f(SANS_B, 22), fill=(255, 255, 255))
        lw = text_w(d, label, f(SANS_B, 9))
        d.text((cx - lw / 2, y + 29), label, font=f(SANS_B, 9), fill=(190, 190, 190))
        if i:
            d.line([(x0 + i * seg, y + 7), (x0 + i * seg, y + bh - 7)],
                   fill=(90, 90, 96), width=1)
    return y + bh + 6


def draw_map(d, y, counts):
    bh = 112
    d.rectangle([MARGIN, y, W - MARGIN, y + bh], fill=SEA, outline=RULE, width=1)
    d.text((MARGIN + 10, y + 6), "AROUND THE WORLD \u2014 STORIES BY REGION",
           font=f(SANS_B, 11), fill=GREY)
    my = y + 20  # map area top
    for poly in LAND_POLYS:
        shifted = [(MARGIN + px, my + py) for px, py in poly]
        d.polygon(shifted, fill=LAND, outline=(170, 166, 150))
    for region, bx, by in MAP_BADGES:
        cx, cy = MARGIN + bx, my + by
        d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=RED)
        num = str(counts[region])
        nw = text_w(d, num, f(SANS_B, 13))
        d.text((cx - nw / 2, cy - 9), num, font=f(SANS_B, 13), fill=(255, 255, 255))
    # Legend row: region + count, centred.
    parts = []
    for region in REGIONS:
        short = {"NORTH AMERICA": "N. AMERICA", "LATIN AMERICA": "LATIN AMERICA",
                 "SOUTHEAST ASIA": "SE ASIA"}.get(region, region)
        parts.append((short, str(counts[region])))
    total_w = 0
    for label, num in parts:
        total_w += text_w(d, label + " ", f(SANS_B, 10))
        total_w += text_w(d, num + "   ", f(SANS_B, 10))
    total_w -= text_w(d, "   ", f(SANS_B, 10))
    lx = MARGIN + (CW - total_w) / 2
    ly = y + bh - 15
    for label, num in parts:
        d.text((lx, ly), label + " ", font=f(SANS_B, 10), fill=INK)
        lx += text_w(d, label + " ", f(SANS_B, 10))
        d.text((lx, ly), num, font=f(SANS_B, 10), fill=RED)
        lx += text_w(d, num, f(SANS_B, 10))
        d.text((lx, ly), "   ", font=f(SANS_B, 10), fill=INK)
        lx += text_w(d, "   ", f(SANS_B, 10))
    return y + bh + 6


def draw_mains(d, y, cuts):
    d.text((MARGIN, y), "THE DAY'S NEWS", font=f(SANS_B, 13), fill=RED)
    y += 18
    gap = 16
    bw = (CW - gap) // 2
    rh = 47
    for i, (region, head, brief, kind) in enumerate(MAINS):
        col, row = i % 2, i // 2
        x = MARGIN + col * (bw + gap)
        yy = y + row * rh
        d.text((x, yy), region, font=f(SANS_B, 11), fill=RED)
        tag = tag_text(kind)
        tw = text_w(d, tag, f(SANS_B, 11))
        d.text((x + bw - tw, yy), tag, font=f(SANS_B, 11), fill=tag_color(kind))
        h, cut = trunc(d, head, f(SANS_B, 16), bw)
        if cut:
            cuts.append(("main-head", head))
        d.text((x, yy + 15), h, font=f(SANS_B, 16), fill=INK)
        b, cut = trunc(d, brief, f(SANS, 13), bw)
        if cut:
            cuts.append(("main-brief", brief))
        d.text((x, yy + 33), b, font=f(SANS, 13), fill=BODY)
    return y + 6 * rh + 6


def draw_briefs(d, y, cuts):
    d.text((MARGIN, y), "IN BRIEF \u2014 EVERY ITEM DATED 26 NOVEMBER 2026",
           font=f(SANS_B, 13), fill=RED)
    y += 18
    gap = 14
    bw = (CW - gap) // 2
    rh = 20
    for i, (region, head, brief, kind) in enumerate(BRIEFS):
        col, row = i % 2, i // 2
        x = MARGIN + col * (bw + gap)
        yy = y + row * rh
        d.text((x, yy), "\u2022", font=f(SANS_B, 13), fill=RED)
        hx = x + 12
        tail = " \u2014 " + (brief if kind == "D" else "reported 26 Nov")
        # Headline width budget leaves room for the tail.
        tail_w = text_w(d, tail, f(SANS, 13))
        h, cut = trunc(d, head, f(SANS_B, 13), bw - 12 - tail_w)
        if cut:
            cuts.append(("brief-head", head))
        d.text((hx, yy), h, font=f(SANS_B, 13), fill=INK)
        d.text((hx + text_w(d, h, f(SANS_B, 13)), yy), tail,
               font=f(SANS, 13), fill=(80, 80, 80))
    return y + 11 * rh + 4


def draw_footer(d, y):
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=2)
    d.text((MARGIN, y + 7),
           "Every story happened or was first reported on Thursday, 26 November 2026. "
           "REPORTED = first reported that day.",
           font=f(SANS, 12), fill=GREY)
    d.text((MARGIN, y + 24),
           "Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 Al Jazeera \u00b7 Xinhua \u00b7 "
           "Newsquawk \u00b7 Bloomberg \u00b7 UN News.",
           font=f(SANS, 12), fill=GREY)
    return y + 42


def render():
    counts = region_counts()
    total = len(HEROES) + len(MAINS) + len(BRIEFS)
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    cuts = []
    y = 16
    y = draw_masthead(d, y)
    y = draw_heroes(d, y, cuts)
    y = draw_numbers(d, y)
    y = draw_map(d, y, counts)
    y = draw_mains(d, y, cuts)
    y = draw_briefs(d, y, cuts)
    y = draw_footer(d, y)
    return img, total, counts, y, cuts


def main():
    img, total, counts, bottom, cuts = render()
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    size = os.path.getsize(out)
    with open(out, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    print(f"stories={total} counts={counts}")
    print(f"bottom_y={bottom} (canvas {H})")
    print(f"wrote {out}: {size} bytes, sha256 {digest}")
    print(f"truncated_lines={len(cuts)}")
    for kind, text in cuts:
        print(f"  CUT {kind}: {text}")
    if bottom > H:
        raise SystemExit(f"OVERFLOW: content ends at y={bottom}, canvas is {H}")
    if size > 1048576:
        raise SystemExit(f"TOO BIG: {size} bytes > 1 MiB")
    if total != 36:
        raise SystemExit(f"WRONG COUNT: {total} stories, want 36")
    if cuts:
        raise SystemExit(f"TRUNCATED: {len(cuts)} lines cut")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
