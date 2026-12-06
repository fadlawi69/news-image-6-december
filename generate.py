#!/usr/bin/env python3
"""Render the News Image front page for Sunday 6 December 2026.

The page is a 1024x1024 "one picture" summary of the day's verified
world news: a masthead with a date-check pill, one lead story, six
story cards, six one-line briefs and a wireframe globe dotted with
the story locations.  All thirteen stories were first published on
6 December 2026 (UTC) and dual-source verified; see SOURCES.md.

Data comes from stories.json next to this script.  A byte-identical
fallback copy of that data is embedded below so the render also
works when the JSON file is moved away.  The render is fully
deterministic: repeated runs produce a byte-identical entry.png.

Layout discipline (asserted in code, mirroring the newsroom rules):
the lead headline wraps to at most 3 lines in a 588px measure, card
headlines to at most 2 lines in a 442px measure, and every brief
fits on a single 442px line.
"""

import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CANVAS = 1024

# --- palette -------------------------------------------------------------
WHITE = (255, 255, 255)
CARD_FILL = (242, 244, 247)
NAVY = (10, 31, 68)
OCEAN = (13, 42, 84)
LAND = (198, 216, 232)
RED = (198, 28, 44)
SLATE = (71, 85, 105)
HAIRLINE = (203, 213, 225)
GRATICULE = (122, 162, 205)
GOLD = (242, 183, 5)

# --- fonts ---------------------------------------------------------------
_FONT_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD_PATH = os.path.join(_FONT_DIR, "DejaVuSans-Bold.ttf")
REGULAR_PATH = os.path.join(_FONT_DIR, "DejaVuSans.ttf")


def load_font(bold, size):
    return ImageFont.truetype(BOLD_PATH if bold else REGULAR_PATH, size)


# --- story data ----------------------------------------------------------
FALLBACK_STORIES = {
    "edition": "news-image-20261206",
    "date_line": "6 DECEMBER 2026",
    "short_date": "6 DEC 2026",
    "weekday": "SUNDAY",
    "edition_time_utc": "06:05",
    "lead": {
        "region": "Australia",
        "kicker": "AUSTRALIA · POLITICS — LEAD",
        "headline": "TREATY WORTH $2.3BN — REPEAL VOWED",
        "dek": "Mandala: Treaty worth $2.3bn over a decade; Wilson vows repeal anyway.",
    },
    "cards": [
        {"region": "Africa", "kicker": "THE GAMBIA · ELECTION",
         "headline": "BARROW LEADS EARLY IN GAMBIA COUNT"},
        {"region": "North America", "kicker": "UNITED STATES · BASKETBALL",
         "headline": "CELTICS OUST PISTONS TO REACH NBA CUP SEMIS"},
        {"region": "North America", "kicker": "UNITED STATES · COLLEGE FOOTBALL",
         "headline": "GEORGIA BEATS TEXAS FOR 3RD STRAIGHT SEC TITLE"},
        {"region": "North America", "kicker": "UNITED STATES · BASKETBALL",
         "headline": "GRIZZLIES BEAT BLAZERS, REACH CUP SEMIS"},
        {"region": "North America", "kicker": "UNITED STATES · COLLEGE FOOTBALL",
         "headline": "WAKE FOREST STUNS MIAMI FOR ACC TITLE"},
        {"region": "North America", "kicker": "UNITED STATES · COLLEGE FOOTBALL",
         "headline": "INDIANA TOPS UCLA FOR 2ND BIG TEN TITLE"},
    ],
    "briefs": [
        {"region": "North America", "text": "UTSA TAKES AMERICAN TITLE IN OT"},
        {"region": "Australia", "text": "BONDI ANNIVERSARY 'VERY DIFFICULT'"},
        {"region": "Australia", "text": "SHARK KILLS SURFER OFF NAROOMA"},
        {"region": "Australia", "text": "TWO DIE IN VICTORIA BOAT CAPSIZE"},
        {"region": "Australia", "text": "MENINGA IN DRINK-DRIVING CHARGE"},
        {"region": "Africa", "text": "BARROW ON 49% IN GAMBIA COUNT"},
    ],
    "dots": [[724, 338], [732, 354], [734, 348], [742, 360], [736, 352],
             [890, 450], [740, 396], [878, 440], [894, 440]],
}


def load_stories():
    """Read stories.json when present; fall back to the embedded copy."""
    path = os.path.join(HERE, "stories.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    return FALLBACK_STORIES


def wrap_headline(text, font, measure):
    """Greedy word wrap: lines of at most `measure` px advance width."""
    lines = []
    current = ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if font.getlength(trial) <= measure or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


# --- globe geometry ------------------------------------------------------
# The globe is centred on (812, 388) with an outer rim at r=104 and an
# ocean disc at r=100.  Landmasses are polygons in page coordinates,
# traced from the reference geography of the wireframe.  One fragment
# on the north-west rim is a thin crescent, so it is stored as a set of
# horizontal runs (x0, y, x1) instead of a polygon outline.
GLOBE_CENTRE = (812, 388)

LAND_POLYGONS = [
    [(817, 308), (842, 323), (833, 347), (808, 348), (788, 337), (791, 320)],
    [(759, 310), (760, 311), (757, 314), (756, 313), (757, 311)],
    [(758, 311), (755, 315), (755, 312)],
    [(761, 312), (762, 313), (763, 313), (762, 313), (761, 314), (761, 315),
     (762, 316), (763, 316), (773, 326), (774, 326), (778, 330), (778, 331),
     (777, 332), (777, 333), (776, 334), (776, 335), (775, 336), (775, 338),
     (774, 339), (774, 340), (773, 341), (773, 343), (772, 344), (772, 345),
     (771, 346), (771, 347), (770, 348), (770, 350), (769, 351), (769, 352),
     (768, 353), (768, 354), (761, 354), (760, 355), (753, 355), (752, 356),
     (751, 356), (750, 357), (751, 358), (751, 359), (743, 351), (743, 350),
     (742, 349), (742, 348), (741, 347), (741, 346), (740, 345), (740, 344),
     (735, 339), (735, 338), (737, 336), (737, 335), (740, 332), (740, 331),
     (755, 316), (756, 316), (759, 313), (760, 313)],
    [(880, 351), (882, 353), (882, 354), (885, 357), (885, 358), (888, 361),
     (888, 362), (891, 365), (891, 366), (894, 369), (894, 370), (897, 373),
     (897, 374), (899, 376), (899, 377), (898, 378), (898, 379), (897, 380),
     (897, 381), (896, 382), (896, 383), (895, 384), (895, 385), (894, 386),
     (894, 387), (893, 388), (893, 389), (892, 390), (892, 391), (891, 392),
     (891, 393), (890, 394), (890, 395), (889, 396), (889, 397), (888, 398),
     (888, 399), (887, 400), (887, 401), (886, 402), (886, 403), (885, 402),
     (877, 402), (876, 401), (868, 401), (867, 400), (859, 400), (857, 398),
     (857, 397), (854, 394), (854, 393), (851, 390), (851, 389), (848, 386),
     (848, 385), (846, 383), (846, 381), (847, 380), (847, 376), (848, 375),
     (848, 370), (849, 369), (849, 367), (850, 367), (851, 366), (852, 366),
     (853, 365), (854, 365), (855, 364), (856, 364), (857, 363), (858, 363),
     (859, 362), (860, 362), (861, 361), (862, 361), (863, 360), (864, 360),
     (866, 358), (867, 358), (868, 357), (869, 357), (870, 356), (871, 356),
     (872, 355), (873, 355), (874, 354), (875, 354), (876, 353), (877, 353),
     (878, 352), (879, 352)],
    [(761, 400), (771, 410), (772, 410), (781, 419), (779, 421), (779, 422),
     (775, 426), (775, 427), (771, 431), (771, 432), (768, 435), (768, 436),
     (764, 440), (764, 441), (762, 443), (761, 442), (756, 442), (755, 441),
     (750, 441), (749, 440), (744, 440), (743, 439), (740, 439), (739, 440),
     (739, 441), (740, 442), (739, 442), (735, 438), (735, 435), (734, 434),
     (734, 433), (735, 434), (735, 435), (737, 437), (738, 436), (738, 435),
     (737, 434), (737, 426), (736, 425), (736, 417), (735, 416), (735, 412),
     (736, 412), (737, 411), (738, 411), (739, 410), (741, 410), (742, 409),
     (743, 409), (744, 408), (745, 408), (746, 407), (747, 407), (748, 406),
     (749, 406), (750, 405), (751, 405), (752, 404), (754, 404), (755, 403),
     (756, 403), (757, 402), (758, 402), (759, 401), (760, 401)],
    [(830, 419), (843, 441), (824, 459), (802, 451), (807, 425)],
]

LAND_RUNS = [
    (753, 313, 757), (751, 314, 756), (749, 315, 755), (747, 316, 754),
    (745, 317, 753), (743, 318, 752), (740, 319, 750), (738, 320, 749),
    (736, 321, 748), (734, 322, 747), (732, 323, 746), (730, 324, 745),
    (728, 325, 744), (728, 326, 743), (728, 327, 742), (728, 328, 742),
    (724, 329, 741), (725, 330, 740), (726, 331, 739), (727, 332, 739),
    (729, 333, 738), (730, 334, 737), (730, 335, 736), (731, 336, 735),
    (732, 337, 734), (733, 338, 733),
]


def draw_globe(dr, dots):
    """Draw the wireframe globe: ocean, rim, orbit ring, graticule,
    landmasses, the gold swoosh arc and finally the story dots."""
    cx, cy = GLOBE_CENTRE
    dr.ellipse([712, 287, 912, 489], fill=OCEAN)
    dr.ellipse([708, 284, 916, 492], outline=GRATICULE, width=2)
    dr.ellipse([708, 284, 916, 492], outline=GOLD, width=4)
    for lat_y in (331, 359, 388, 417, 445):
        reach = int(math.sqrt(104 * 104 - (lat_y - cy) ** 2))
        dr.line([cx - reach, lat_y, cx + reach, lat_y], fill=GRATICULE, width=2)
    for meridian_rx in (79, 91, 95):
        dr.ellipse([cx - meridian_rx, 284, cx + meridian_rx, 492],
                   outline=GRATICULE, width=2)
    for polygon in LAND_POLYGONS:
        dr.polygon(polygon, fill=LAND)
    for x0, y, x1 in LAND_RUNS:
        dr.rectangle([x0, y, x1, y], fill=LAND)
    dr.arc([718, 294, 906, 482], 140, 250, fill=GOLD, width=5)
    for dot_x, dot_y in dots:
        assert (dot_x - cx) ** 2 + (dot_y - cy) ** 2 <= 104 * 104
        dr.ellipse([dot_x - 9, dot_y - 9, dot_x + 9, dot_y + 9], fill=WHITE)
        dr.ellipse([dot_x - 6, dot_y - 6, dot_x + 6, dot_y + 6], fill=RED)


# --- page layout ---------------------------------------------------------
MASTHEAD_LEFT = "THE WORLD IN ONE PICTURE"
MASTHEAD_RIGHT = "ONE DAY · EVERY CONTINENT · ONE PAGE"
FOOTER_LEFT = "UTC 00 · 06 · 12 · 18 · 24 — THE DAY MOVES WEST"
CARD_CELLS = [(36, 582), (518, 582), (36, 684), (518, 684), (36, 786), (518, 786)]


def render(stories):
    img = Image.new("RGB", (CANVAS, CANVAS), WHITE)
    dr = ImageDraw.Draw(img)

    for hairline_y in (52, 254, 890):
        dr.rectangle([36, hairline_y, 988, hairline_y + 1], fill=HAIRLINE)

    # Masthead: title left, promise right, weekday under the title.
    dr.text((36, 16), MASTHEAD_LEFT, font=load_font(True, 22), fill=NAVY)
    dr.text((617, 20), MASTHEAD_RIGHT, font=load_font(True, 16), fill=SLATE)
    dr.text((36, 64), stories["weekday"], font=load_font(True, 24), fill=SLATE)

    # Date-check pill, the big date line and the lead dek.
    dr.rounded_rectangle([615, 60, 988, 108], radius=24, fill=NAVY)
    dr.text((636, 74), "DATE CHECK ✓ " + stories["short_date"],
            font=load_font(True, 22), fill=WHITE)
    dr.text((36, 116), stories["date_line"], font=load_font(True, 96), fill=NAVY)
    dr.text((36, 222), stories["lead"]["dek"], font=load_font(False, 22), fill=SLATE)

    # Lead story: red kicker, then the headline wrapped into the
    # 588px measure beside the globe (at most three lines).
    dr.text((36, 266), stories["lead"]["kicker"], font=load_font(True, 20), fill=RED)
    lead_font = load_font(True, 58)
    lead_lines = wrap_headline(stories["lead"]["headline"], lead_font, 588)
    assert len(lead_lines) <= 3, "lead headline wraps past 3 lines"
    for i, line in enumerate(lead_lines):
        dr.text((36, 298 + 66 * i), line, font=lead_font, fill=NAVY)

    draw_globe(dr, stories["dots"])

    # Chips row: the edition's verification counts, stated outright.
    total = 1 + len(stories["cards"]) + len(stories["briefs"])
    regions = {stories["lead"]["region"]}
    regions.update(card["region"] for card in stories["cards"])
    regions.update(brief["region"] for brief in stories["briefs"])
    dr.rounded_rectangle([36, 524, 309, 568], radius=22, fill=NAVY)
    dr.rounded_rectangle([323, 524, 589, 568], radius=22, outline=NAVY, width=2)
    dr.rounded_rectangle([603, 524, 926, 568], radius=22, outline=NAVY, width=2)
    chip_font = load_font(True, 20)
    dr.text((51, 536), f"{total} VERIFIED STORIES", font=chip_font, fill=WHITE)
    dr.text((339, 536), f"{len(regions)} REGIONS COVERED", font=chip_font, fill=NAVY)
    dr.text((618, 536), f"FULL EDITION · {stories['edition_time_utc']} UTC",
            font=chip_font, fill=NAVY)

    # Six story cards in two columns of three.
    kicker_font = load_font(True, 15)
    headline_font = load_font(True, 27)
    for card, (cell_x, cell_y) in zip(stories["cards"], CARD_CELLS):
        dr.rounded_rectangle([cell_x, cell_y, cell_x + 470, cell_y + 94],
                             radius=12, fill=CARD_FILL)
        dr.text((cell_x + 14, cell_y + 10), card["kicker"],
                font=kicker_font, fill=RED)
        lines = wrap_headline(card["headline"], headline_font, 442)
        assert len(lines) <= 2, "card headline wraps past 2 lines"
        for i, line in enumerate(lines):
            dr.text((cell_x + 14, cell_y + 34 + 31 * i), line,
                    font=headline_font, fill=NAVY)

    # Six one-line briefs under the lower hairline, two columns.
    brief_font = load_font(True, 20)
    for column, x in ((0, 36), (1, 518)):
        column_briefs = stories["briefs"][column::2]
        for i, brief in enumerate(column_briefs):
            assert brief_font.getlength(brief["text"]) <= 442, "brief too wide"
            dr.text((x, 896 + 20 * i), brief["text"], font=brief_font, fill=NAVY)

    # Footer band.
    dr.rectangle([0, 958, 1023, 1023], fill=NAVY)
    dr.text((36, 978), FOOTER_LEFT, font=load_font(True, 20), fill=WHITE)
    dr.text((691, 978), "NEWS IMAGE · " + stories["short_date"],
            font=load_font(True, 20), fill=WHITE)
    return img


def main():
    stories = load_stories()
    img = render(stories)
    out_path = os.path.join(HERE, "entry.png")
    img.save(out_path)
    print(f"wrote {out_path} ({os.path.getsize(out_path)} bytes)")


if __name__ == "__main__":
    main()
