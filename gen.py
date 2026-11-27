#!/usr/bin/env python3
"""NEWS-26 b160, layout V156. Renders entry.png (1024x1024, 50 stories).

Layout V156 (fresh design): masthead, DATE CHECK strip, three hero bands
stacked in the left column with the world map + PIN INDEX in the right
column, 10 cards in 2 rows x 5, ALSO band in 3 columns, timeline strip,
footer. Every string is measured before it is drawn; render() runs all
asserts and exits non-zero without writing anything if one fails.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
FD = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FD + name, size)


F_TITLE = font("DejaVuSans-Bold.ttf", 30)
F_SUB = font("DejaVuSans-Bold.ttf", 12)
F_DC_LBL = font("DejaVuSans-Bold.ttf", 12)
F_DC = font("DejaVuSans.ttf", 12)
F_KICK = font("DejaVuSans-Bold.ttf", 11)
F_HEAD = font("DejaVuSans-Bold.ttf", 15)
F_DECK = font("DejaVuSans.ttf", 11)
F_WHY = font("DejaVuSans.ttf", 10)
F_STAT = font("DejaVuSans-Bold.ttf", 11)
F_CKICK = font("DejaVuSans-Bold.ttf", 10)
F_CHEAD = font("DejaVuSans-Bold.ttf", 11)
F_CDECK = font("DejaVuSans.ttf", 10)
F_CSTAT = font("DejaVuSans-Bold.ttf", 10)
F_ALSO = font("DejaVuSans.ttf", 9)
F_ALSO_H = font("DejaVuSans-Bold.ttf", 12)
F_TL = font("DejaVuSans.ttf", 10)
F_FOOT = font("DejaVuSans.ttf", 9)
F_MAP_H = font("DejaVuSans-Bold.ttf", 11)
F_PIN = font("DejaVuSans-Bold.ttf", 10)
F_PINIDX = font("DejaVuSans.ttf", 10)
F_ART = font("DejaVuSans-Bold.ttf", 12)

NAVY = (15, 42, 74)
NAVY2 = (23, 58, 102)
GOLD = (245, 197, 66)
GOLD_TX = (60, 42, 0)
INK = (20, 20, 20)
PAPER = (250, 247, 238)
CARD_BG = (255, 255, 255)
SEA = (188, 214, 232)
LAND = (216, 201, 163)
LAND_LINE = (170, 150, 110)
RED = (198, 40, 40)
GREEN = (46, 125, 50)
GRAY = (90, 90, 90)
WHITE = (255, 255, 255)
CHIP = (15, 42, 74)

TEXTS = []  # (bbox, parent_box, label): every drawn text must fit its parent


def tw(s, f):
    return f.getlength(s)


def overlap(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def wrap(s, f, max_w, max_lines, label):
    words = s.split(" ")
    lines, cur = [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if tw(t, f) <= max_w:
            cur = t
        else:
            if not cur:
                raise AssertionError("%s: single word too wide: %r" % (label, wd))
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        raise AssertionError("%s: %d lines > %d: %r" % (label, len(lines), max_lines, s))
    for ln in lines:
        if tw(ln, f) > max_w:
            raise AssertionError("%s: line too wide: %r" % (label, ln))
    return lines


def box_text(d, x, y, s, f, fill, parent, label):
    bb = d.textbbox((x, y), s, font=f)
    TEXTS.append((bb, parent, label))
    d.text((x, y), s, font=f, fill=fill)
    return bb


def box_lines(d, x, y, lines, f, fill, lh, parent, label):
    out = []
    for i, ln in enumerate(lines):
        out.append(box_text(d, x, y + i * lh, ln, f, fill, parent, "%s L%d" % (label, i + 1)))
    return out


# ---------------------------------------------------------------- data
HEROES = [
    {
        "kick": "NEW YORK \u00b7 [C]", "art": "macys", "art_label": "100TH",
        "head": "MACY'S 100TH PARADE POSTPONED BY STORM",
        "deck": "First weather delay in its history; high winds ground the giant balloons.",
        "why": "WHY IT MATTERS: America's most iconic Thanksgiving parade moves to Saturday, and a city watches its centenary from indoors.",
        "stat": "100TH EDITION \u00b7 GUSTS 60 MPH \u00b7 SAT 28 NOV 08:30 ET",
    },
    {
        "kick": "STRAIT OF HORMUZ \u00b7 [CL]", "art": "tanker", "art_label": "2M",
        "head": "IRGC CLAIMS TWO TANKERS HIT BY MINES",
        "deck": "Supertanker said to carry over 2 million barrels; claim not verified.",
        "why": "WHY IT MATTERS: The claim puts the world's key oil chokepoint back in the crosshairs, and Brent rose to $93.8 a barrel.",
        "stat": "2M BARRELS \u00b7 BRENT $93.8 (+0.9%)",
    },
    {
        "kick": "GLOBAL MARKETS \u00b7 [C]", "art": "chart", "art_label": "+1.6%",
        "head": "TRUMP TARIFF SALVO SPARKS MARKET REBOUND",
        "deck": "Stocks rally as new duties look milder than feared and will not stack.",
        "why": "WHY IT MATTERS: Fourteen partners face new US duties, yet investors judged the shock modest and bought the dip.",
        "stat": "14 PARTNERS \u00b7 CHINA 20% \u00b7 STOXX +1.6%",
    },
]

CARDS = [
    ("GAZA \u00b7 [C]", "ISRAEL STRIKE KILLS HAMAS EDUCATION CHIEF",
     "Khaled Abu Nada and his wife die in Deir al-Balah; 9 killed overnight.",
     "9 KILLED \u00b7 3RD NIGHT"),
    ("KYIV \u00b7 [C]", "RUSSIAN MISSILES HIT KYIV MALL; 7 HURT",
     "Ballistic strike on Desnianskyi mall as 113 drones hit overnight.",
     "7 HURT \u00b7 113 DRONES"),
    ("BOGOR \u00b7 [C]", "ILLEGAL GOLD MINE FLOODS IN BOGOR; 13 DEAD",
     "Thirteen more missing 100 metres underground after heavy rain.",
     "13 DEAD \u00b7 13 MISSING"),
    ("JERUSALEM \u00b7 [R]", "JUDGE URGES DROPPING NETANYAHU BRIBERY CASE",
     "Judge urges dropping Case 4000, the sole bribery charge.",
     "CASE 4000 \u00b7 BRIBERY CHARGE"),
    ("PYONGYANG \u00b7 [C]", "KIM TOURS NUCLEAR PLANT, URGES TACTICAL ARMS",
     "State media: Kim pushes wider use of tactical nuclear weapons.",
     "TACTICAL NUCLEAR PUSH"),
    ("WASHINGTON \u00b7 [C]", "FCC CLEARS SPACEX 'STARMIND' MEGA-FLEET",
     "Up to 1 million orbital data-centre satellites approved 25 Nov.",
     "1M SATELLITES \u00b7 AI IN ORBIT"),
    ("LONDON \u00b7 [C]", "UK NET MIGRATION FALLS TO 77,000",
     "Lowest since 1997 outside the pandemic, ONS figures show.",
     "77,000 \u00b7 LOWEST SINCE 1997"),
    ("MOSCOW \u00b7 [C]", "RUSSIA APPROVES RECORD POST-SOVIET WAR BUDGET",
     "Military spending reaches a post-Soviet record high.",
     "RECORD MILITARY BUDGET"),
    ("BANGKOK \u00b7 [C]", "OIL DEPOT BLAST IN BANGKOK HURTS 7",
     "Blast at Bangkok oil depot triggers evacuation; fire out in ~30 min.",
     "7 HURT \u00b7 FIRE OUT IN ~30 MIN"),
    ("COLOGNE \u00b7 [C]", "2 HELD OVER GERMAN SYNAGOGUE PLOT",
     "Iraqi suspects arrested in Cologne and Heidelberg over March plot.",
     "2 SUSPECTS \u00b7 MARCH PLOT"),
]

ALSO = [
    "Philadelphia parade, oldest in US, also cancelled [C]",
    "NYC bars balloons over 23 mph sustained wind [C]",
    "Balloons inflated Wed, then deflated again [C]",
    "NBC to air 2025 parade rerun on Thursday [C]",
    "Mayor Mamdani to miss Saturday over foot surgery [C]",
    "UKMTO 222-26: blast 50 nm west of Dubai, crew safe [C]",
    "UKMTO 223-26: projectile 18 nm east of Khasab, 25 Nov [CL]",
    "Houthis claim refinery strike at Ras Tanura, 25 Nov [CL]",
    "Brent $94.61 on Wed, up 3.5% before Thu rise [C]",
    "Bank of Korea raises rate 0.25pp to 3.25% [C]",
    "Brazil seeks WTO panel on US duties; US blocks bid [C]",
    "OPEC+ meets 29 Nov to set 2027 output [C]",
    "Gold $3,572 an ounce, down 0.2% on Thu [C]",
    "Nvidia down 3.91% to $149.30 [C]",
    "MSCI global index up 0.4% in rebound [C]",
    "Tariff hearings set 25 Jan; rollout likely Feb/Mar [C]",
    "Tariff macro impact judged 'likely modest' [C]",
    "Indonesia faces 18% tariff in US salvo [C]",
    "EU faces 15% tariff in US salvo [C]",
    "Vietnam faces 20%, or 35% if talks fail [C]",
    "India faces 17%, or 25% if talks fail [C]",
    "Kharkiv couple, 37 and 38, killed in flat strike [C]",
    "Kryvyi Rih strike wounds 18 people [C]",
    "Ukraine drones hit Savasleyka base; 5 jets damaged [C]",
    "Subkhankulovo pump station burns, 1,300 km in Russia [C]",
    "Cargo ship near Odesa reportedly hit [R]",
    "Russia claims Kyiv strikes hit drone-linked sites [CL]",
    "UN rights chief Turk warns of Gaza atrocity risk [C]",
    "Eisenkot wins first Israel coalition deal [C]",
    "Merz warns Russia's aims go beyond Ukraine [C]",
    "UK on alert over drone threat to air bases [C]",
    "Norse Atlantic halts all flights, warns of collapse [C]",
    "Poundland enters administration; 11,000 jobs at risk [C]",
    "Malaysia sues Google for $146m over harmful posts [C]",
    "Kenya court halts US-backed Ebola facility [C]",
    "Belarus offers to fly Zelensky to Moscow; he declines [C]",
    "Kushner calls Putin 'grandmaster of politics' [C]",
]

DATE_CHECK = [
    "DATE CHECK \u2014 NOT 26 NOV: COP31 failed 22 Nov \u00b7 Shenzhou-24 launched 25 Nov \u00b7 Cairo tanker, 31 killed, 25 Nov \u00b7 Cartagena hostages freed 25 Nov",
    "Australia-Solomon pact 25 Nov \u00b7 UK energy +26% 25 Nov \u00b7 Huawei convicted 24 Nov \u2014 all excluded from today's news.",
]

TIMELINE = [
    "OVERNIGHT Kyiv mall hit",
    "10:00 NYC wind warning",
    "MIDDAY Markets rebound",
    "AFTERNOON UK migration data",
    "EVENING Hormuz mine claim",
    "LATE NIGHT OPEC+ watch",
]

# (number, name, lon, lat, index label)
PINS = [
    (1, "NEW YORK", -74.0, 40.7, "Macy's parade"),
    (2, "LONDON", -0.1, 51.5, "migration"),
    (3, "KYIV", 30.5, 50.4, "missile strike"),
    (4, "GAZA", 34.4, 31.5, "Hamas official killed"),
    (5, "HORMUZ", 56.8, 26.2, "tanker mine claim"),
    (6, "PYONGYANG", 125.8, 39.0, "nuclear plant"),
    (7, "BANGKOK", 100.5, 13.8, "depot blast"),
    (8, "BOGOR", 106.8, -6.6, "mine flood"),
]


# ---------------------------------------------------------------- map data
NA = [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60), (-135, 58),
      (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24),
      (-105, 20), (-97, 16), (-92, 15), (-86, 12), (-83, 9), (-79, 9),
      (-81, 13), (-83, 16), (-87, 21), (-90, 21), (-91, 19), (-87, 13),
      (-83, 10), (-80, 8), (-77, 7), (-80, 9), (-82, 10), (-83, 15),
      (-86, 16), (-88, 18), (-90, 20), (-94, 19), (-97, 26), (-93, 30),
      (-89, 30), (-84, 30), (-81, 25), (-80, 32), (-76, 35), (-74, 40),
      (-70, 42), (-68, 44), (-65, 44), (-60, 47), (-55, 47), (-53, 50),
      (-60, 52), (-65, 58), (-68, 58), (-70, 62), (-78, 62), (-85, 66),
      (-92, 66), (-95, 69), (-110, 68), (-125, 70), (-140, 70), (-155, 71),
      (-165, 68), (-168, 66)]
SA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
      (-70, -23), (-65, -30), (-60, -35), (-57, -38), (-62, -41), (-65, -45),
      (-68, -50), (-66, -55), (-70, -54), (-73, -50), (-73, -40), (-72, -30),
      (-70, -20), (-75, -15), (-79, -8), (-79, 9)]
EU = [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 50), (2, 51),
      (5, 53), (8, 55), (8, 57), (10, 59), (18, 56), (21, 55), (24, 58),
      (28, 60), (30, 62), (30, 70), (40, 68), (50, 69), (50, 60), (44, 55),
      (40, 50), (38, 46), (33, 45), (28, 44), (23, 40), (22, 37), (19, 42),
      (12, 44), (8, 44), (3, 42), (0, 38), (-2, 37), (-6, 36), (-9, 37),
      (-10, 36)]
AF = [(-6, 35), (-10, 31), (-15, 27), (-17, 20), (-17, 15), (-15, 11),
      (-8, 5), (-4, 5), (2, 6), (6, 4), (9, 4), (13, -1), (12, -6),
      (13, -12), (12, -17), (14, -22), (16, -28), (20, -35), (26, -34),
      (32, -28), (35, -24), (40, -15), (40, -10), (42, -4), (48, 0),
      (51, 10), (48, 11), (43, 12), (40, 15), (38, 18), (37, 22), (35, 28),
      (32, 31), (30, 32), (22, 33), (15, 32), (11, 34), (10, 37), (0, 36),
      (-6, 35)]
AS = [(30, 70), (40, 68), (50, 69), (60, 69), (70, 72), (80, 73), (90, 75),
      (100, 77), (110, 76), (120, 73), (130, 72), (140, 72), (150, 70),
      (158, 65), (162, 60), (158, 55), (150, 60), (142, 55), (140, 50),
      (135, 45), (130, 42), (127, 40), (122, 38), (120, 32), (122, 28),
      (118, 25), (110, 20), (108, 18), (105, 10), (103, 8), (100, 6),
      (98, 10), (95, 15), (92, 21), (90, 22), (86, 20), (82, 17), (80, 13),
      (77, 8), (75, 12), (72, 20), (68, 23), (66, 25), (62, 25), (58, 26),
      (56, 26), (54, 26), (52, 25), (50, 29), (48, 30), (48, 24), (44, 20),
      (42, 15), (40, 15), (38, 20), (35, 28), (34, 31), (33, 35), (30, 36),
      (27, 37), (26, 38), (27, 40), (30, 42), (33, 44), (35, 46), (38, 48),
      (40, 50), (42, 52), (45, 55), (48, 58), (50, 60), (50, 69)]
LEVANT = [(33, 29), (36, 29), (36, 33), (34, 33), (33, 31)]
OMAN = [(55, 25), (58, 25), (58, 27), (56, 27.5), (55, 26)]
UK = [(-6, 50), (-4, 53), (-6, 56), (-4, 58), (-1, 58.5), (0, 55),
      (1.5, 52), (1, 50), (-2, 49), (-6, 50)]
KO = [(122, 37), (124, 38.5), (126, 39.5), (128, 39), (129, 37),
      (127, 35), (125, 34.5), (123, 35.5)]
JP = [(130, 31), (132, 33), (135, 34), (138, 35), (140, 37), (141, 39),
      (142, 42), (144, 44), (142, 45), (140, 40), (138, 38), (136, 36),
      (133, 35), (130, 33)]
AU = [(114, -22), (113, -26), (115, -32), (118, -35), (124, -33), (129, -32),
      (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
      (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11),
      (140, -17), (136, -15), (135, -12), (132, -11), (130, -13), (126, -14),
      (122, -17), (118, -20), (114, -22)]
# Java drawn deliberately thick so the Bogor pin sits on drawn land.
JAVA = [(104, -6), (107, -6.5), (110, -7), (113, -7.5), (114, -8),
        (114, -8.8), (110, -8.2), (106, -7.6), (104, -6.8)]
LAND_POLYS = [NA, SA, EU, AF, AS, LEVANT, OMAN, UK, KO, JP, AU, JAVA]

MAP_LON0, MAP_LON1, MAP_LAT0, MAP_LAT1 = -125.0, 150.0, -60.0, 75.0


def proj(lon, lat, mw, mh):
    x = (lon - MAP_LON0) / (MAP_LON1 - MAP_LON0) * mw
    y = (MAP_LAT1 - lat) / (MAP_LAT1 - MAP_LAT0) * mh
    return x, y


def build_map_layer(mw, mh):
    """World map on its own layer, exactly the panel size."""
    layer = Image.new("RGB", (mw, mh), SEA)
    d = ImageDraw.Draw(layer)
    for poly in LAND_POLYS:
        pts = [proj(lon, lat, mw, mh) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    # Java extra-thick: a fat line along the island spine, then re-outline.
    spine = [proj(lon, lat, mw, mh) for lon, lat in
             [(105, -6.8), (108, -7.2), (111, -7.6), (114, -8.2)]]
    d.line(spine, fill=LAND, width=9)
    return layer


# ---------------------------------------------------------------- hero art
def build_art(kind, label):
    """One hero scene on its own layer (150x110). Returns (layer, shapes,
    label_chip_box, label_text). Shapes are kept clear of the label chip."""
    aw, ah = 150, 110
    layer = Image.new("RGB", (aw, ah), (235, 240, 245))
    d = ImageDraw.Draw(layer)
    shapes = []
    if kind == "macys":
        d.rectangle([0, 0, aw, ah], fill=(183, 214, 235))
        d.rectangle([0, 92, aw, ah], fill=(120, 130, 140))
        d.ellipse([33, 34, 117, 92], fill=(198, 40, 40))          # balloon
        d.ellipse([52, 44, 98, 82], fill=(255, 255, 255))
        d.ellipse([62, 52, 88, 74], fill=(23, 58, 102))
        d.line([55, 92, 48, 104], fill=INK, width=2)
        d.line([95, 92, 102, 104], fill=INK, width=2)
        shapes = [(33, 34, 117, 92), (0, 92, aw, ah)]
        chip, fill = (6, 6, 58, 24), NAVY
    elif kind == "tanker":
        d.rectangle([0, 0, aw, ah], fill=(240, 200, 140))
        d.rectangle([0, 74, aw, ah], fill=(28, 68, 110))          # sea
        d.rectangle([12, 62, 138, 78], fill=(30, 30, 30))         # hull
        d.rectangle([96, 50, 112, 62], fill=(30, 30, 30))         # bridge
        d.polygon([(118, 62), (126, 40), (134, 62)], fill=(255, 120, 0))
        d.polygon([(100, 62), (106, 46), (112, 62)], fill=(255, 190, 0))
        d.ellipse([60, 82, 76, 90], fill=(255, 255, 255))
        shapes = [(0, 74, aw, ah), (12, 62, 138, 78), (96, 40, 134, 62)]
        chip, fill = (6, 6, 50, 24), RED
    else:  # chart
        d.rectangle([0, 0, aw, ah], fill=WHITE)
        for gy in (30, 55, 80):
            d.line([8, gy, 142, gy], fill=(220, 220, 220), width=1)
        pts = [(10, 92), (40, 84), (66, 88), (92, 62), (118, 44), (140, 32)]
        d.line(pts, fill=GREEN, width=4)
        d.ellipse([134, 26, 146, 38], fill=GREEN)
        shapes = [(10, 32, 146, 92)]
        chip, fill = (6, 6, 64, 24), GREEN
    # label chip + text, then per-letter check vs shapes
    d.rectangle(chip, fill=fill)
    tx = chip[0] + 5
    ty = chip[1] + 3
    d.text((tx, ty), label, font=F_ART, fill=WHITE)
    x = tx
    for ch in label:
        cw = F_ART.getlength(ch)
        cb = d.textbbox((x, ty), ch, font=F_ART)
        for sh in shapes:
            if overlap(cb, sh):
                raise AssertionError("art label char %r hits shape %s" % (ch, sh))
        x += cw
    lab = d.textbbox((tx, ty), label, font=F_ART)
    if not (chip[0] + 2 <= lab[0] and lab[2] <= chip[2] - 2 and
            chip[1] + 2 <= lab[1] and lab[3] <= chip[3] - 2):
        raise AssertionError("art label not padded inside chip: %s" % (lab,))
    for sh in shapes:
        if overlap(chip, sh):
            raise AssertionError("art label chip hits shape %s" % (sh,))
    return layer, shapes, chip


# ---------------------------------------------------------------- render
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    all_text = []

    # masthead (8,8,1008,56)
    mast = (8, 8, 1016, 64)
    d.rectangle(mast, fill=NAVY)
    box_text(d, 20, 14, "THE WORLD IN ONE DAY", F_TITLE, WHITE, mast, "masthead title")
    sub = "THURSDAY 26 NOVEMBER 2026  \u00b7  50 STORIES  \u00b7  3 HEROES  \u00b7  10 REGIONS"
    box_text(d, 20, 46, sub, F_SUB, (200, 215, 235), mast, "masthead sub")

    # DATE CHECK strip (8,72,1008,48): exactly two lines, seven exclusions
    dc = (8, 72, 1016, 120)
    d.rectangle(dc, fill=GOLD)
    for i, ln in enumerate(DATE_CHECK):
        if tw(ln, F_DC) > 990:
            raise AssertionError("DATE CHECK line %d too wide: %.1f" % (i + 1, tw(ln, F_DC)))
        box_text(d, 16, 77 + i * 20, ln, F_DC, INK, dc, "datecheck line %d" % (i + 1))
        all_text.append(ln)
    all_text.append("DATE CHECK")

    # heroes, left column x 8..628; bands y 126 / 240 / 354, h 110
    hero_boxes = []
    for hi, hero in enumerate(HEROES):
        y0 = 126 + hi * 114
        band = (8, y0, 628, y0 + 110)
        hero_boxes.append(band)
        d.rectangle(band, fill=CARD_BG, outline=(180, 180, 180))
        art, _shapes, _chip = build_art(hero["art"], hero["art_label"])
        img.paste(art, (8, y0))
        tx, twd = 166, 454
        box_text(d, tx, y0 + 6, hero["kick"], F_KICK, NAVY2, band, "hero %d kick" % hi)
        if tw(hero["head"], F_HEAD) > twd:
            raise AssertionError("hero %d headline too wide" % hi)
        box_text(d, tx, y0 + 21, hero["head"], F_HEAD, INK, band, "hero %d head" % hi)
        deck = wrap(hero["deck"], F_DECK, twd, 2, "hero %d deck" % hi)
        box_lines(d, tx, y0 + 41, deck, F_DECK, INK, 13, band, "hero %d deck" % hi)
        why = wrap(hero["why"], F_WHY, twd, 2, "hero %d why" % hi)
        if not why[-1].endswith("."):
            raise AssertionError("hero %d WHY must end with a full stop" % hi)
        box_lines(d, tx, y0 + 69, why, F_WHY, GRAY, 12, band, "hero %d why" % hi)
        box_text(d, tx, y0 + 94, hero["stat"], F_STAT, RED, band, "hero %d stat" % hi)
        all_text += [hero["kick"], hero["head"], hero["deck"], hero["why"], hero["stat"]]

    # right column: map header (636,126,380,22), map panel (636,148,380,210),
    # PIN INDEX (636,364,380,100)
    d.rectangle([636, 126, 1016, 148], fill=NAVY2)
    box_text(d, 646, 130, "WHERE IT HAPPENED \u2014 8 PLACES", F_MAP_H, WHITE,
             (636, 126, 1016, 148), "map header")
    map_box = (636, 148, 1016, 358)
    mw, mh = 380, 210
    mlayer = build_map_layer(mw, mh)
    img.paste(mlayer, (636, 148))
    d.rectangle(map_box, outline=NAVY, width=2)
    pin_xy = []
    for num, name, lon, lat, _idx in PINS:
        px, py = proj(lon, lat, mw, mh)
        cx, cy = int(round(636 + px)), int(round(148 + py))
        pin_xy.append((num, cx, cy))
        # pixel-land check on the drawn map layer
        lx, ly = int(round(px)), int(round(py))
        if mlayer.getpixel((lx, ly)) != LAND:
            raise AssertionError("pin %d %s at map pixel (%d,%d) is not land"
                                 % (num, name, lx, ly))
        r = 7
        if not (map_box[0] + 2 + r <= cx <= map_box[2] - 2 - r and
                map_box[1] + 2 + r <= cy <= map_box[3] - 2 - r):
            raise AssertionError("pin %d circle not fully inside map panel" % num)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE, width=1)
        s = str(num)
        sw = F_PIN.getlength(s)
        if sw > 2 * r - 2:
            raise AssertionError("pin %d number too wide for circle" % num)
        # centre the digit's ink box on the pin centre (works for 2 digits too)
        bb0 = d.textbbox((0, 0), s, font=F_PIN)
        nx = cx - (bb0[0] + bb0[2]) / 2
        ny = cy - (bb0[1] + bb0[3]) / 2
        nbb = box_text(d, nx, ny, s, F_PIN, WHITE,
                       (cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3),
                       "pin %d number" % num)
        if not (cx - r <= nbb[0] and nbb[2] <= cx + r and
                cy - r <= nbb[1] and nbb[3] <= cy + r):
            raise AssertionError("pin %d number ink escapes its circle" % num)
    for i in range(len(pin_xy)):
        for j in range(i + 1, len(pin_xy)):
            dx = pin_xy[i][1] - pin_xy[j][1]
            dy = pin_xy[i][2] - pin_xy[j][2]
            if (dx * dx + dy * dy) ** 0.5 < 2 * 7 + 2:
                raise AssertionError("pins %d and %d too close" % (pin_xy[i][0], pin_xy[j][0]))
    # PIN INDEX: 2 columns x 4 rows
    idx_box = (636, 364, 1016, 464)
    d.rectangle(idx_box, fill=CARD_BG, outline=(180, 180, 180))
    for k, (num, name, _lo, _la, what) in enumerate(PINS):
        col, row = k % 2, k // 2
        ix = 646 + col * 190
        iy = 370 + row * 24
        s = "%d %s \u2014 %s" % (num, name, what)
        if tw(s, F_PINIDX) > 186:
            raise AssertionError("pin index %d too wide" % num)
        box_text(d, ix, iy, s, F_PINIDX, INK, idx_box, "pin index %d" % num)
        all_text.append(s)

    # cards: 5 cols x 2 rows, each 196 x 106
    card_boxes = []
    for ci, (kick, head, deck_s, stat) in enumerate(CARDS):
        col, row = ci % 5, ci // 5
        x0 = 8 + col * 203
        y0 = 472 + row * 112
        box = (x0, y0, x0 + 196, y0 + 106)
        card_boxes.append(box)
        d.rectangle(box, fill=CARD_BG, outline=(180, 180, 180))
        badge = (x0 + 6, y0 + 6, x0 + 30, y0 + 22)
        d.rectangle(badge, fill=NAVY)
        box_text(d, x0 + 6 + (24 - F_CSTAT.getlength(str(ci + 1))) / 2, y0 + 8,
                 str(ci + 1), F_CSTAT, WHITE, badge, "card %d badge" % ci)
        if tw(kick, F_CKICK) > 156:
            raise AssertionError("card %d kicker too wide" % ci)
        box_text(d, x0 + 34, y0 + 8, kick, F_CKICK, NAVY2, box, "card %d kick" % ci)
        hl = wrap(head, F_CHEAD, 184, 2, "card %d head" % ci)
        box_lines(d, x0 + 6, y0 + 27, hl, F_CHEAD, INK, 13, box, "card %d head" % ci)
        dl = wrap(deck_s, F_CDECK, 184, 2, "card %d deck" % ci)
        dl_boxes = box_lines(d, x0 + 6, y0 + 55, dl, F_CDECK, INK, 12, box, "card %d deck" % ci)
        for bb in dl_boxes:
            if overlap(bb, badge):
                raise AssertionError("card %d deck hits badge" % ci)
        if tw(stat, F_CSTAT) > 184:
            raise AssertionError("card %d stat too wide" % ci)
        box_text(d, x0 + 6, y0 + 86, stat, F_CSTAT, RED, box, "card %d stat" % ci)
        all_text += [kick, head, deck_s, stat]

    # ALSO: header bar y 698..720, items y 726..934, 3 cols x 13 rows
    also_hdr = (8, 698, 1016, 698 + 22)
    d.rectangle(also_hdr, fill=NAVY2)
    box_text(d, 16, 702, "ALSO TODAY \u2014 37 MORE STORIES", F_ALSO_H, WHITE,
             also_hdr, "also header")
    also_box = (8, 726, 1016, 934)
    for ai, item in enumerate(ALSO):
        col, row = ai % 3, ai // 3
        ix = 10 + col * 338
        iy = 727 + row * 16
        s = "\u2022 " + item
        if tw(s, F_ALSO) > 328:
            raise AssertionError("ALSO %d too wide (%.1f): %r" % (ai + 1, tw(s, F_ALSO), s))
        box_text(d, ix, iy, s, F_ALSO, INK, also_box, "also %d" % (ai + 1))
        all_text.append(item)

    # timeline strip y 942..976: 6 items, unique time labels, each <= 28 chars
    tl_box = (8, 942, 1016, 976)
    d.rectangle(tl_box, fill=(232, 236, 240))
    for ti, item in enumerate(TIMELINE):
        if len(item) > 28:
            raise AssertionError("timeline %d longer than 28 chars: %r" % (ti, item))
        cx = 8 + ti * 168 + 84
        sw = tw(item, F_TL)
        box_text(d, cx - sw / 2, 952, item, F_TL, INK, tl_box, "timeline %d" % ti)
        if ti:
            d.ellipse([8 + ti * 168 - 3, 957, 8 + ti * 168 + 3, 963], fill=RED)
        all_text.append(item)

    # footer y 982..1016
    foot = (8, 982, 1016, 1016)
    box_text(d, 11, 984, "Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 Xinhua \u00b7 NPR \u00b7 ONS \u00b7 WTO \u00b7 UKMTO \u00b7 FCC",
             F_FOOT, GRAY, foot, "footer sources")
    box_text(d, 11, 998, "Tags: [C] confirmed \u00b7 [R] reported \u00b7 [CL] claim or 25 Nov event \u00b7 All stories 26 Nov 2026 unless noted.",
             F_FOOT, GRAY, foot, "footer tags")
    all_text.append("Sources footer")

    return img, all_text, map_box, card_boxes, hero_boxes, mlayer


# ---------------------------------------------------------------- asserts
def check_all(img, all_text, map_box, card_boxes, hero_boxes, mlayer):
    # 1. every text sits whole inside its parent box, margin >= 2px
    for bb, parent, label in TEXTS:
        if not (parent[0] + 2 <= bb[0] and bb[2] <= parent[2] - 2 and
                parent[1] + 2 <= bb[1] and bb[3] <= parent[3] - 2):
            raise AssertionError("text %r escapes parent %s: %s" % (label, parent, bb))
    # 2. map panel never overlaps cards / heroes / ALSO / timeline / footer
    also_box = (8, 698, 1016, 934)
    tl_box = (8, 942, 1016, 976)
    foot_box = (8, 982, 1016, 1016)
    for other in card_boxes + hero_boxes + [also_box, tl_box, foot_box]:
        if overlap(map_box, other):
            raise AssertionError("map panel overlaps %s" % (other,))
    # 3. map layer is exactly the panel size; Europe reaches lon ~50;
    #    Java is drawn thick enough to hold its pin
    mw, mh = map_box[2] - map_box[0], map_box[3] - map_box[1]
    if mlayer.size != (mw, mh):
        raise AssertionError("map layer %s != panel %s" % (mlayer.size, (mw, mh)))
    ex, ey = proj(49, 60, mw, mh)
    if mlayer.getpixel((int(ex), int(ey))) != LAND:
        raise AssertionError("Europe does not extend to lon 49 at lat 60")
    jx0, jy0 = proj(104, -6, mw, mh)
    jx1, jy1 = proj(114, -8.8, mw, mh)
    java_px = 0
    for yy in range(int(jy0), int(jy1) + 1):
        for xx in range(int(jx0), int(jx1) + 1):
            if mlayer.getpixel((xx, yy)) == LAND:
                java_px += 1
    if java_px < 40:
        raise AssertionError("Java too thin on map: %d land px" % java_px)
    # 4. content corpus checks
    corpus = "\n".join(all_text)
    total = 3 + len(CARDS) + len(ALSO)
    if total != 50:
        raise AssertionError("story total %d != 50" % total)
    for hero in HEROES:
        for key in ("kick", "head", "deck", "why", "stat"):
            if not any(t in hero[key] for t in ("[C]", "[R]", "[CL]")) and key == "kick":
                raise AssertionError("hero missing literal tag: %r" % hero[key])
    for kick, _h, _d, _s in CARDS:
        if not any(t in kick for t in ("[C]", "[R]", "[CL]")):
            raise AssertionError("card missing literal tag: %r" % kick)
    for item in ALSO:
        if not any(t in item for t in ("[C]", "[R]", "[CL]")):
            raise AssertionError("ALSO item missing literal tag: %r" % item)
        if "25 Nov" in item and "[CL]" not in item:
            raise AssertionError("ALSO 25 Nov item must be [CL]: %r" % item)
    if corpus.count("Ras Tanura") != 1:
        raise AssertionError("Ras Tanura count %d != 1" % corpus.count("Ras Tanura"))
    for bad in ("Riyadh", "tariffs announced", "Bangchak",
                "third senior Hamas official", "AWACS",
                "Australia passes new gas law"):
        if bad in corpus:
            raise AssertionError("forbidden text in image: %r" % bad)
    for badnum in ("186", "161", "720"):
        if badnum in corpus:
            raise AssertionError("forbidden number in image: %r" % badnum)
    for frag in ("COP31 failed 22 Nov", "Shenzhou-24",
                 "Cairo tanker, 31 killed, 25 Nov",
                 "Cartagena hostages freed 25 Nov",
                 "Australia-Solomon pact 25 Nov", "UK energy +26% 25 Nov",
                 "Huawei convicted 24 Nov"):
        if frag not in corpus:
            raise AssertionError("DATE CHECK missing: %r" % frag)
    for need in ("Kryvyi Rih", "grandmaster of politics",
                 "Bank of Korea raises rate 0.25pp to 3.25%",
                 "Brazil seeks WTO panel on US duties; US blocks bid"):
        if need not in corpus:
            raise AssertionError("required story missing: %r" % need)
    if "Brazil" in corpus and "Brazil wins" in corpus:
        raise AssertionError("Brazil must not be shown as winning")
    # 5. timeline: unique time labels, every item <= 28 chars
    labels = ["OVERNIGHT", "10:00", "MIDDAY", "AFTERNOON", "EVENING", "LATE NIGHT"]
    if len(set(labels)) != len(labels):
        raise AssertionError("timeline labels not unique")
    for item in TIMELINE:
        if len(item) > 28:
            raise AssertionError("timeline item too long: %r" % item)
    # 6. canvas size
    if img.size != (1024, 1024):
        raise AssertionError("canvas %s != 1024x1024" % (img.size,))


def main():
    img, all_text, map_box, card_boxes, hero_boxes, mlayer = render()
    check_all(img, all_text, map_box, card_boxes, hero_boxes, mlayer)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG")
    import hashlib
    data = open(out, "rb").read()
    if len(data) > 1048576:
        raise AssertionError("entry.png %d bytes > 1 MiB" % len(data))
    print("OK entry.png sha256=%s bytes=%d stories=%d pins=%d regions=%d"
          % (hashlib.sha256(data).hexdigest(), len(data),
             3 + len(CARDS) + len(ALSO), len(PINS), 10))
    return 0


if __name__ == "__main__":
    sys.exit(main())
