#!/usr/bin/env python3
"""News Image 6 Dec 2026 — renderer (FULL edition, 13 of 13 slots).

Draws a single 1024x1024 newspaper-style summary image of 6 December 2026
world news from stories.json (written by main.ts) or from the embedded
fallback data below. Deterministic: fixed fonts, fixed colours, no clock,
no randomness — two runs produce byte-identical PNG output.

Layout (thumbnail-first v4, full 13-slot edition):
  masthead / date 96pt / one-line lead dek / LEAD 58pt (<=3 lines in
  588px) + drawn globe / story-count chips / 3 cards in the 2x3 grid
  (headlines <=2 lines at 27pt in 442px) / 6 one-line briefs at 20pt
  in the briefs zone / UTC footer strip.
  The renderer asserts every count and text fit and exits non-zero
  rather than overflowing.
Only stories verified as first published on/after 2026-12-06T00:00:00Z
are drawn. Unfilled slots are never invented or back-filled.
"""

import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- constants
W, H = 1024, 1024
MARGIN = 36

NAVY = (10, 31, 68)
OCEAN = (13, 42, 84)
INK = (15, 23, 42)
SLATE = (71, 85, 105)
PAPER = (255, 255, 255)
CARD = (242, 244, 247)
RED = (198, 28, 44)
GOLD = (242, 183, 5)
GRAT = (122, 162, 205)
LAND = (198, 216, 232)
RULE = (203, 213, 225)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD_PATH = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
REG_PATH = os.path.join(FONT_DIR, "DejaVuSans.ttf")

# Fallback data — identical to main.ts STORIES. main.ts overwrites
# stories.json before invoking this script; the file below is only a
# safety net so `python3 generate.py` also works standalone.
FALLBACK = {
    "briefs": [
        "UTSA TAKES AMERICAN TITLE IN OT",
        "BONDI ANNIVERSARY 'VERY DIFFICULT'",
        "SHARK KILLS SURFER OFF NAROOMA",
        "TWO DIE IN VICTORIA BOAT CAPSIZE",
        "MENINGA IN DRINK-DRIVING CHARGE",
        "BARROW ON 49% IN GAMBIA COUNT"
    ],
    "cards": [
        {
            "headline": "BARROW LEADS EARLY IN GAMBIA COUNT",
            "kicker": "THE GAMBIA · ELECTION",
            "sources": [
                "GambianNews (Gambiaj.com) — Barrow 7,023 votes (38.1%) in first 4 of 53 constituencies; Darboe 4,889 (26.6%), Bensouda 4,512 (24.5%)",
                "Wikipedia live results — 'Reporting 18.87% as of 6 December 03:00 GMT'; Reuters/AP — vote 5 Dec, results expected Sunday"
            ]
        },
        {
            "headline": "CELTICS OUST PISTONS TO REACH NBA CUP SEMIS",
            "kicker": "UNITED STATES · BASKETBALL",
            "sources": [
                "Hoopshype (USA Today) — Tatum 27 pts; Celtics topped Pistons 117-103 on Saturday",
                "LaroScore recap — 'Sun 6 Dec · 11:15 AM PHT' (= 03:15 UTC): 'Tatum, Celtics rally from 10 down to oust Pistons'; CelticsBlog"
            ]
        },
        {
            "headline": "GEORGIA BEATS TEXAS FOR 3RD STRAIGHT SEC TITLE",
            "kicker": "UNITED STATES · COLLEGE FOOTBALL",
            "sources": [
                "AP via NBC Sports — 'No. 1 Georgia beats No. 5 Texas 34-17 ... 3rd straight championship'; game ended ~00:45 UTC 6 Dec",
                "USA TODAY live blog — Stockton named MVP 08:00 PM ET 5 Dec (= 01:00 UTC 6 Dec); georgiadogs.com (official)"
            ]
        },
        {
            "headline": "GRIZZLIES BEAT BLAZERS, REACH CUP SEMIS",
            "kicker": "UNITED STATES · BASKETBALL",
            "sources": [
                "Reuters — 'Cam Spencer produced 24 points and seven assists off the bench and the Memphis Grizzlies earned a spot in the NBA Cup semifinals with a 102-88 victory over the host Portland Trail Blazers on Saturday night'",
                "theScore — 'Grizzlies eliminate Blazers, book NBA Cup semis vs. Spurs'; Commercial Appeal — Spencer 24 pts, 5 threes; game tipped 03:00 UTC 6 Dec, final ~05:30 UTC"
            ]
        },
        {
            "headline": "WAKE FOREST STUNS MIAMI FOR ACC TITLE",
            "kicker": "UNITED STATES · COLLEGE FOOTBALL",
            "sources": [
                "AP via Herald Review — published 2026-12-06T04:27:53Z: 'Gio Lopez threw for 206 yards and two touchdowns and ran for 82 yards and another score, and No. 7 Wake Forest ... beat the No. 4 Hurricanes 34-31 and win the ACC championship'",
                "theacc.com (AP) — Lopez MVP; Calvert 45-yd FG with 1:49 left sealed 34-31; Wake Forest's first ACC title since 2006"
            ]
        },
        {
            "headline": "INDIANA TOPS UCLA FOR 2ND BIG TEN TITLE",
            "kicker": "UNITED STATES · COLLEGE FOOTBALL",
            "sources": [
                "AP via NBC Sports — 'No. 10 Indiana takes playoff spot with 31-21 win over No. 15 UCLA in Big Ten title game'; Hoosiers' back-to-back titles, first in school history",
                "knoxnews live — '11:43 PM ET, December 5' (= 04:43 UTC 6 Dec): 'Indiana clinches CFP spot with Big Ten title win'; theScore — Hoover's 43-yd TD pass sealed it"
            ]
        }
    ],
    "chips": [
        "13 VERIFIED STORIES",
        "3 REGIONS COVERED",
        "FULL EDITION · 06:05 UTC"
    ],
    "date": "6 DECEMBER 2026",
    "date_check": "DATE CHECK ✓ 6 DEC 2026",
    "date_line": "SUNDAY",
    "dek": "Mandala: Treaty worth $2.3bn over a decade; Wilson vows repeal anyway.",
    "dots": [
        [
            78,
            62
        ],
        [
            -72,
            8
        ],
        [
            -88,
            -50
        ],
        [
            -80,
            -34
        ],
        [
            -78,
            -40
        ],
        [
            -70,
            -28
        ],
        [
            -76,
            -36
        ],
        [
            82,
            52
        ],
        [
            66,
            52
        ]
    ],
    "footer_left": "UTC 00 · 06 · 12 · 18 · 24 — THE DAY MOVES WEST",
    "footer_right": "NEWS IMAGE · 6 DEC 2026",
    "honesty": "FULL EDITION — 13 OF 13 STORIES FIRST PUBLISHED ON/AFTER 00:00 UTC 6 DEC · DUAL-SOURCE VERIFIED",
    "lead": {
        "headline": "TREATY WORTH $2.3BN — REPEAL VOWED",
        "kicker": "AUSTRALIA · POLITICS — LEAD",
        "sources": [
            "AAP — 'Billion-dollar benefit touted for under-threat treaty'; report released Sunday 6 Dec",
            "ABC News — 'Victoria's Treaty could generate $2.3 billion over a decade if maintained'",
            "The Guardian — Mandala modelling for the Treaty Authority; $580m fiscal savings",
            "First Nations News daily digest Dec 6 — published 2026-12-06T02:47:50Z",
            "Victorian Aboriginal News — 'on Sunday the 6th of December ... the Treaty Authority released a report'"
        ]
    }
}


def load_data():
    path = os.path.join(HERE, "stories.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    return FALLBACK


def font(bold, size):
    return ImageFont.truetype(BOLD_PATH if bold else REG_PATH, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap by pixel width; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def pill(draw, box, fill, outline=None, width=2):
    draw.rounded_rectangle(box, radius=(box[3] - box[1]) // 2,
                           fill=fill, outline=outline, width=width)


def text(draw, xy, s, fnt, fill, anchor="la"):
    draw.text(xy, s, font=fnt, fill=fill, anchor=anchor)


def draw_globe(draw, cx, cy, r, dots):
    """Drawn globe: navy ocean, graticule, abstract land blobs, red story dots."""
    # ocean disc + gold rim
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=OCEAN)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD, width=4)
    # graticule: meridians as vertical ellipses, parallels as chords
    for k in (-0.55, -0.28, 0.0, 0.28, 0.55):
        w = int(r * 0.92 * math.sqrt(max(0.0, 1.0 - k * k)))
        draw.ellipse([cx - w, cy - r, cx + w, cy + r], outline=GRAT, width=2)
    for k in (-0.55, -0.28, 0.0, 0.28, 0.55):
        y = cy + int(r * k)
        half = int(r * math.sqrt(max(0.0, 1.0 - k * k)))
        draw.line([cx - half, y, cx + half, y], fill=GRAT, width=2)
    # abstract land blobs (stylised continents, not a real map); the
    # offsets were designed at r=145 and scale with the radius
    s = r / 145.0
    raw_blobs = [
        [(-118, -88), (-78, -108), (-48, -82), (-62, -48), (-96, -44),
         (-122, -62)],
        [(-30, -96), (8, -112), (42, -92), (30, -58), (-6, -56), (-34, -72)],
        [(52, -30), (96, -52), (122, -18), (104, 22), (66, 18), (48, -8)],
        [(-108, 34), (-72, 18), (-44, 44), (-70, 78), (-104, 72)],
        [(-8, 52), (26, 44), (44, 74), (18, 100), (-14, 88)],
    ]
    for raw in raw_blobs:
        blob = [(cx + int(dx * s), cy + int(dy * s)) for dx, dy in raw]
        draw.polygon(blob, fill=LAND)
    # highlight arc, top-left
    draw.arc([cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10],
             start=140, end=250, fill=GOLD, width=5)
    # red story dots, offsets supplied by the data (scaled to this radius)
    for dx, dy in dots:
        x, y = cx + dx, cy + dy
        draw.ellipse([x - 9, y - 9, x + 9, y + 9], fill=PAPER)
        draw.ellipse([x - 6, y - 6, x + 6, y + 6], fill=RED)


def render(data):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- masthead ------------------------------------------------------
    text(d, (MARGIN, 16), "THE WORLD IN ONE PICTURE", font(True, 22), NAVY)
    right = "ONE DAY \u00b7 EVERY CONTINENT \u00b7 ONE PAGE"
    text(d, (W - MARGIN, 20), right, font(True, 16), SLATE, anchor="ra")
    d.line([(MARGIN, 52), (W - MARGIN, 52)], fill=RULE, width=2)

    # --- date row: FRIDAY + navy DATE CHECK chip on the same row -------
    text(d, (MARGIN, 64), data["date_line"], font(True, 24), SLATE)
    chip_txt = data["date_check"]
    chip_fnt = font(True, 22)
    chip_w = int(d.textlength(chip_txt, font=chip_fnt)) + 44
    chip_box = [W - MARGIN - chip_w, 60, W - MARGIN, 108]
    pill(d, chip_box, NAVY)
    text(d, (chip_box[0] + chip_w // 2, 74), chip_txt, chip_fnt, PAPER,
         anchor="ma")

    # --- date, 96pt ------------------------------------------------------
    date_fnt = font(True, 96)
    text(d, (MARGIN, 116), data["date"], date_fnt, NAVY)

    # --- one-line lead dek (zero body paragraphs) ----------------------
    dek_fnt = font(False, 22)
    dek = data["dek"]
    while d.textlength(dek, font=dek_fnt) > W - 2 * MARGIN and len(dek) > 10:
        dek = dek[:-4].rstrip(" \u2014") + "\u2026"
    text(d, (MARGIN, 222), dek, dek_fnt, SLATE)
    d.line([(MARGIN, 254), (W - MARGIN, 254)], fill=RULE, width=2)

    # --- LEAD (58pt, <=3 lines in 588px) + drawn globe ------------------
    lead = data["lead"]
    text(d, (MARGIN, 266), lead["kicker"], font(True, 20), RED)
    lead_fnt = font(True, 58)
    lines = wrap(d, lead["headline"], lead_fnt, 588)
    if len(lines) > 3:
        raise SystemExit("lead headline exceeds 3 lines: %d" % len(lines))
    y = 298
    for ln in lines:
        text(d, (MARGIN, y), ln, lead_fnt, NAVY)
        y += 66
    draw_globe(d, 812, 388, 104, data.get("dots", []))

    # --- story-count chips ----------------------------------------------
    chip_fnt = font(True, 20)
    x = MARGIN
    cy0, cy1 = 524, 568
    for c in data["chips"]:
        w = int(d.textlength(c, font=chip_fnt)) + 32
        if x + w > W - MARGIN:
            break
        fill = NAVY if c == data["chips"][0] else PAPER
        fg = PAPER if c == data["chips"][0] else NAVY
        pill(d, [x, cy0, x + w, cy1], fill,
             outline=None if c == data["chips"][0] else NAVY)
        text(d, (x + w // 2, cy0 + 12), c, chip_fnt, fg, anchor="ma")
        x += w + 14

    # --- cards: up to 6 cards in a 2x3 grid, headlines <=2 lines at 27pt --
    # A partial edition renders only its verified cards, in grid order;
    # the remaining grid cells stay blank — never filled with old news.
    cards = data["cards"]
    if not 1 <= len(cards) <= 6:
        raise SystemExit("expected 1-6 cards, got %d" % len(cards))
    cw, chh = 470, 94
    for i, card in enumerate(cards):
        x0 = MARGIN + (i % 2) * (cw + 12)
        y0 = 582 + (i // 2) * (chh + 8)
        x1 = x0 + cw
        d.rounded_rectangle([x0, y0, x1, y0 + chh], radius=12, fill=CARD)
        text(d, (x0 + 14, y0 + 10), card["kicker"], font(True, 15), RED)
        head_fnt = font(True, 27)
        clines = wrap(d, card["headline"], head_fnt, cw - 28)
        if len(clines) > 2:
            raise SystemExit("card headline exceeds 2 lines: "
                             + card["headline"])
        yy = y0 + 34
        for ln in clines:
            text(d, (x0 + 14, yy), ln, head_fnt, NAVY)
            yy += 31

    # --- briefs: 6 one-liners at 20pt in a 2x3 grid ----------------------
    # A partial edition has no briefs yet: instead of the briefs zone,
    # draw an honest navy panel naming the open slots (never invented).
    briefs = data["briefs"]
    if len(briefs) == 0:
        panel = [MARGIN, 886, W - MARGIN, 952]
        d.rounded_rectangle(panel, radius=12, fill=NAVY)
        p1 = "PARTIAL EDITION — 4 OF 13 STORIES VERIFIED SO FAR"
        p2 = "9 SLOTS OPEN · MORE 6 DEC NEWS LANDS TODAY · REFILL BEFORE 8 DEC"
        pf = font(True, 20)
        for i, line in enumerate((p1, p2)):
            if d.textlength(line, font=pf) > W - 2 * MARGIN - 24:
                raise SystemExit("partial panel line too wide: " + line)
            text(d, (W // 2, 894 + i * 28), line, pf, PAPER, anchor="ma")
    else:
        if len(briefs) != 6:
            raise SystemExit("expected 6 briefs, got %d" % len(briefs))
        d.line([(MARGIN, 890), (W - MARGIN, 890)], fill=RULE, width=2)
        br_fnt = font(True, 20)
        for i, b in enumerate(briefs):
            x0 = MARGIN + (i % 2) * (470 + 12)
            y0 = 896 + (i // 2) * 20
            if d.textlength(b, font=br_fnt) > 442:
                raise SystemExit("brief exceeds one line: " + b)
            text(d, (x0, y0), b, br_fnt, NAVY)

    # --- UTC footer strip (navy) -----------------------------------------
    d.rectangle([0, 958, W, H], fill=NAVY)
    text(d, (MARGIN, 978), data["footer_left"], font(True, 20), PAPER)
    text(d, (W - MARGIN, 978), data["footer_right"], font(True, 20), PAPER,
         anchor="ra")

    return img


def main():
    data = load_data()
    img = render(data)
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    print("wrote", out, img.size)


if __name__ == "__main__":
    main()
