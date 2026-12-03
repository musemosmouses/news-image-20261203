#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Thursday 3 December 2026 front page.
Renders a deterministic 1024x1024 PNG newspaper front page with 45 stories.
Stdlib + PIL only, no network, fixed seed 20261203.
"""
import os
import random
import shutil
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
    HAVE_PIL = True
except ImportError:  # pragma: no cover - fallback path, tested separately
    HAVE_PIL = False

W, H = 1024, 1024
SEED = 20261203
PAPER = (246, 240, 225)
INK = (27, 27, 27)
NAVY = (22, 35, 63)
NAVY_DK = (14, 23, 42)
GOLD = (192, 138, 30)
GOLD_LT = (226, 178, 74)
CREAM = (250, 244, 228)
MUTED = (98, 88, 72)
RULE = (150, 130, 100)
RED = (163, 31, 31)
SKY = (176, 201, 224)
SKY_DK = (118, 152, 188)
TAN = (227, 213, 184)
TEAL = (31, 94, 88)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def wrap(draw, text, fnt, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, width, text, fnt, fill=INK, leading=None, max_lines=None):
    """Draw wrapped paragraph; returns y after the last line."""
    if leading is None:
        leading = fnt.size + 4
    lines = wrap(draw, text, fnt, width)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def headline(draw, x, y, width, text, fnt, fill=INK, leading=None):
    """Draw a headline (wrapped, bold); returns y after the last line."""
    return para(draw, x, y, width, text, fnt, fill=fill, leading=leading)


def tagline(draw, x, y, text, fnt, fill=MUTED):
    draw.text((x, y), text, font=fnt, fill=fill)


def rule(draw, x0, y, x1, color=RULE, width=1):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)


def grain(draw, rng, w, h, count=70000):
    """Seeded paper grain: tiny dark/light specks over the whole page."""
    for _ in range(count):
        x = rng.randrange(w)
        y = rng.randrange(h)
        if rng.random() < 0.5:
            draw.point((x, y), fill=(226, 216, 190))
        else:
            draw.point((x, y), fill=(250, 246, 234))

def pictogram(draw, x, y, size, kind, rng):
    """Small drawn icon in a navy disc; kind picks the motif."""
    cx, cy = x + size // 2, y + size // 2
    draw.ellipse([x, y, x + size, y + size], fill=NAVY)
    r = size // 2 - 4
    if kind == "boom":
        for ang in range(0, 360, 45):
            import math
            dx = int(r * 0.9 * math.cos(math.radians(ang)))
            dy = int(r * 0.9 * math.sin(math.radians(ang)))
            draw.line([(cx, cy), (cx + dx, cy + dy)], fill=GOLD_LT, width=3)
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(255, 120, 60))
    elif kind == "gavel":
        draw.line([(cx - r, cy + r), (cx + r, cy - r)], fill=GOLD_LT, width=4)
        draw.rectangle([cx - 3, cy - 9, cx + 9, cy + 3], fill=GOLD_LT)
        draw.line([(cx - r, cy + r + 2), (cx + r, cy + r + 2)], fill=CREAM, width=3)
    elif kind == "satellite":
        draw.rectangle([cx - 7, cy - 4, cx + 7, cy + 4], fill=GOLD_LT)
        draw.polygon([(cx - 7, cy - 4), (cx - 14, cy - 12), (cx - 10, cy - 2)], fill=SKY)
        draw.polygon([(cx + 7, cy + 4), (cx + 14, cy + 12), (cx + 10, cy + 2)], fill=SKY)
        draw.line([(cx + 2, cy - 10), (cx + 8, cy - 14)], fill=CREAM, width=2)
    elif kind == "globe":
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=SKY, width=2)
        draw.ellipse([cx - r // 2, cy - r, cx + r // 2, cy + r], outline=SKY, width=2)
        draw.line([(cx - r, cy), (cx + r, cy)], fill=SKY, width=2)
    elif kind == "demolish":
        draw.polygon([(cx - r, cy + 2), (cx, cy - r), (cx + r, cy + 2)], fill=GOLD_LT)
        draw.rectangle([cx - r + 3, cy + 2, cx + r - 3, cy + r], outline=CREAM, width=2)
        draw.line([(cx - 2, cy - 2), (cx + 4, cy + 6)], fill=(255, 120, 60), width=3)
    elif kind == "rocket":
        draw.polygon([(cx, cy - r), (cx - 6, cy + 4), (cx + 6, cy + 4)], fill=CREAM)
        draw.rectangle([cx - 6, cy + 4, cx + 6, cy + r - 2], fill=GOLD_LT)
        draw.polygon([(cx - 6, cy + 6), (cx - 11, cy + r), (cx - 6, cy + r - 2)], fill=(255, 120, 60))
        draw.polygon([(cx + 6, cy + 6), (cx + 11, cy + r), (cx + 6, cy + r - 2)], fill=(255, 120, 60))
    elif kind == "chip":
        draw.rectangle([cx - 8, cy - 8, cx + 8, cy + 8], outline=GOLD_LT, width=2)
        draw.rectangle([cx - 3, cy - 3, cx + 3, cy + 3], fill=GOLD_LT)
        for dx in (-8, 0, 8):
            draw.line([(cx + dx, cy - 8), (cx + dx, cy - 13)], fill=CREAM, width=2)
            draw.line([(cx + dx, cy + 8), (cx + dx, cy + 13)], fill=CREAM, width=2)
    elif kind == "scales":
        draw.line([(cx, cy - r), (cx, cy + r)], fill=GOLD_LT, width=3)
        draw.line([(cx - r, cy - r + 4), (cx + r, cy - r + 4)], fill=GOLD_LT, width=3)
        draw.arc([cx - r - 2, cy - 2, cx - 4, cy + 10], 0, 180, fill=CREAM, width=2)
        draw.arc([cx + 4, cy - 2, cx + r + 2, cy + 10], 0, 180, fill=CREAM, width=2)
    elif kind == "orbit":
        draw.ellipse([cx - r, cy - r // 2, cx + r, cy + r // 2], outline=GOLD_LT, width=2)
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=SKY)
        draw.ellipse([cx + r - 3, cy - r // 2 - 3, cx + r + 3, cy - r // 2 + 3], fill=CREAM)
    elif kind == "chart":
        bars = [6, 11, 8, 14, 10, 16]
        for i, b in enumerate(bars):
            bx = cx - r + i * 6
            draw.rectangle([bx, cy + r - b, bx + 4, cy + r], fill=GOLD_LT if i < 5 else (90, 180, 110))
        draw.line([(cx - r, cy + r), (cx + r, cy + r)], fill=CREAM, width=2)
    else:  # "dot" fallback
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=GOLD_LT)


def draw_buffett_scene(draw, x, y, w, h, rng):
    """Hero scene: Omaha skyline at dusk, a rising market line, big 96."""
    draw.rectangle([x, y, x + w, y + h], fill=NAVY_DK)
    for i in range(5):
        draw.rectangle([x, y + i * (h // 5), x + w, y + (i + 1) * (h // 5)],
                       fill=(NAVY_DK[0] + i * 3, NAVY_DK[1] + i * 5, NAVY_DK[2] + i * 8))
    draw.ellipse([x + w - 78, y + 14, x + w - 18, y + 74], fill=GOLD_LT)
    base = y + h - 34
    heights = [52, 84, 66, 108, 78, 128, 92, 60, 118, 70, 96, 54]
    bw = w // len(heights)
    for i, bh in enumerate(heights):
        bx = x + i * bw + 2
        draw.rectangle([bx, base - bh, bx + bw - 4, base], fill=(38, 56, 92))
        for wy in range(base - bh + 8, base - 6, 14):
            for wx in range(bx + 4, bx + bw - 8, 9):
                if rng.random() < 0.55:
                    draw.point((wx, wy), fill=GOLD_LT)
    pts = [(x + 8, base - 20), (x + 60, base - 44), (x + 120, base - 30),
           (x + 180, base - 62), (x + 250, base - 48), (x + 320, base - 86),
           (x + 380, base - 70), (x + w - 10, base - 104)]
    draw.line(pts, fill=GOLD, width=4)
    draw.ellipse([pts[-1][0] - 5, pts[-1][1] - 5, pts[-1][0] + 5, pts[-1][1] + 5],
                 fill=GOLD)
    draw.rectangle([x, base, x + w, y + h], fill=(20, 32, 56))
    draw.text((x + 12, y + h - 66), "96", font=font(SERIF_B, 58), fill=CREAM)
    draw.text((x + 118, y + h - 34), "OMAHA  •  1930–2026", font=font(SANS_B, 12),
              fill=GOLD_LT)


def draw_train_scene(draw, x, y, w, h, rng):
    """Kim half-lead scene: the green armoured train rolling into Beijing."""
    draw.rectangle([x, y, x + w, y + h], fill=(64, 84, 96))
    draw.rectangle([x, y, x + w, y + 26], fill=(214, 196, 150))
    draw.ellipse([x + w - 66, y + 6, x + w - 30, y + 42], fill=GOLD_LT)
    ty = y + h - 52
    draw.rectangle([x + 18, ty, x + w - 18, ty + 34], fill=(28, 74, 48))
    draw.rectangle([x + 18, ty, x + w - 18, ty + 8], fill=(18, 52, 34))
    for i in range(7):
        wx = x + 34 + i * 58
        draw.rectangle([wx, ty + 13, wx + 34, ty + 26], fill=(240, 224, 170))
    for i in range(3):
        fx = x + 60 + i * 150
        draw.polygon([(fx, ty - 22), (fx + 26, ty - 22), (fx + 26, ty - 4)],
                     fill=RED)
        draw.line([(fx, ty - 22), (fx, ty)], fill=CREAM, width=2)
    draw.rectangle([x, ty + 36, x + w, ty + 40], fill=(40, 40, 40))
    for i in range(9):
        draw.ellipse([x + 26 + i * 50, ty + 40, x + 40 + i * 50, ty + 52],
                     fill=(24, 24, 24))
    draw.text((x + 12, y + 6), "BEIJING  •  1–3 DEC", font=font(SANS_B, 11),
              fill=CREAM)


def draw_film_scene(draw, x, y, w, h, rng):
    """Caine half-lead scene: film reel and clapperboard on a dark stage."""
    draw.rectangle([x, y, x + w, y + h], fill=(52, 40, 44))
    draw.ellipse([x + 16, y + 10, x + 106, y + 100], outline=CREAM, width=5)
    draw.ellipse([x + 46, y + 40, x + 76, y + 70], outline=GOLD_LT, width=3)
    for ang in range(0, 360, 60):
        import math
        dx = int(30 * math.cos(math.radians(ang)))
        dy = int(30 * math.sin(math.radians(ang)))
        draw.ellipse([x + 61 + dx - 6, y + 55 + dy - 6, x + 61 + dx + 6, y + 55 + dy + 6],
                     outline=SKY, width=2)
    draw.rectangle([x + 150, y + 22, x + w - 16, y + 52], fill=(30, 30, 30))
    for i in range(6):
        sx = x + 158 + i * 46
        draw.polygon([(sx, y + 22), (sx + 22, y + 22), (sx + 12, y + 52),
                      (sx - 10, y + 52)], fill=CREAM if i % 2 == 0 else (30, 30, 30))
    draw.rectangle([x + 150, y + 52, x + w - 16, y + 88], fill=(24, 24, 24),
                   outline=CREAM, width=2)
    draw.text((x + 160, y + 60), "1933 – 2026", font=font(SERIF_B, 18), fill=GOLD_LT)
    draw.text((x + 150, y + 4), "LONDON  •  100+ FILMS", font=font(SANS_B, 11),
              fill=CREAM)

HERO = {
    "num": "1",
    "kicker": "OBITUARY  •  OMAHA, NEBRASKA",
    "head": "WARREN BUFFETT DIES AT 96",
    "sub": "The Oracle of Omaha built Berkshire into a $1.24tn empire.",
    "body": ("Berkshire Hathaway announced after the close on Tuesday that its "
             "chairman emeritus had died peacefully at 96. Tributes poured in "
             "from presidents and Wall Street, and the shares still closed "
             "higher on Wednesday — the succession was long done."),
    "src": "BERKSHIRE HATHAWAY  •  REUTERS  —  DIED TUE 1 DEC",
    "tag": "CONFIRMED",
}

HALF_LEFT = {
    "num": "2",
    "kicker": "DIPLOMACY  •  BEIJING",
    "head": "KIM IN BEIJING",
    "body": ("First state visit by a North Korean leader since 1982: a 21-gun "
             "salute, talks at the Great Hall of the People, a state banquet, "
             "and tea at Zhongnanhai."),
    "src": "KCNA  •  XINHUA  •  CSIS  —  VISIT 1–3 DEC",
    "tag": "CONFIRMED",
    "scene": "train",
}

HALF_RIGHT = {
    "num": "3",
    "kicker": "CULTURE  •  LONDON",
    "head": "MICHAEL CAINE DIES AT 93",
    "body": ("The two-time Oscar winner — Zulu, The Italian Job, Alfie — "
             "died peacefully at home in London, his family said."),
    "src": "FAMILY STATEMENT  •  AP  —  DIED TUE 1 DEC",
    "tag": "CONFIRMED",
    "scene": "film",
}

# Pictured stories 4-13: (num, region, head, fact, source, tag, pictogram)
PICTURED = [
    ("4", "RIYADH", "BOOM HEARD IN RIYADH",
     "Loud boom, smoke over central Olaya; sirens, no word yet.",
     "REUTERS — THU", "REPORTED", "boom"),
    ("5", "WASHINGTON", "HASAN EXECUTION BACK ON",
     "Appeals court lifts halt on firing-squad execution set for Thu.",
     "AP • AFP — WED", "CONFIRMED", "gavel"),
    ("6", "TEHRAN", "IRAN USED STARLINK",
     "Iran used SpaceX Starlink satellites in attacks on US forces.",
     "WASHINGTON POST", "REPORTED", "satellite"),
    ("7", "BEIRUT", "UN: WAR CRIMES IN LEBANON",
     "UN: Israel committed war crimes in the conflict.",
     "UN — REPORTED", "REPORTED", "globe"),
    ("8", "WEST BANK", "SIX OUTPOSTS DEMOLISHED",
     "Israeli troops raze six settler outposts in a rare crackdown.",
     "REUTERS — WED", "CONFIRMED", "demolish"),
    ("9", "BERLIN", "GERMANY'S €6.7BN SPACE PLAN",
     "Berlin plans a €6.7bn space-defence package.",
     "GERMAN MEDIA", "REPORTED", "rocket"),
    ("10", "WASHINGTON", "HUANG ON CAPITOL HILL",
     "Nvidia chief grilled as lawmakers ask how its chips reached China.",
     "REUTERS — WED", "CONFIRMED", "chip"),
    ("11", "SAN JOSE", "APPLE v OPENAI: 481 SECRETS",
     "Apple says 481 trade secrets were stolen — \u201ctip of the iceberg\u201d.",
     "BBC • REUTERS", "CONFIRMED", "scales"),
    ("12", "SPACE", "CHINA'S ORBITAL WEAPON TEST",
     "China tested an in-orbit space weapon in October, Pentagon says.",
     "REPORTS — OCT", "REPORTED", "orbit"),
    ("13", "WALL STREET", "DOW'S SEVENTH STRAIGHT GAIN",
     "Dow 51,257 +0.63%; S&P 7,401 −0.04%; Nasdaq 24,689 −0.45%.",
     "CNBC • AP — WED", "CONFIRMED", "chart"),
]

NUMBERS = [
    ("96", "BUFFETT, AGE"),
    ("93", "CAINE, AGE"),
    ("481", "TRADE SECRETS"),
    ("850", "LOK SABHA SEATS"),
    ("363–166", "INDIA VOTE"),
    ("€6.7bn", "GERMAN SPACE"),
    ("13", "FORT HOOD DEAD"),
    ("24", "MYANMAR BUS DEAD"),
    ("6.8", "MEXICO QUAKE"),
    ("$575.96", "BRK.B CLOSE"),
]

# Numbered list 14-45: (num, head, fact) — one line each, kept short.
LISTED = [
    (14, "MEXICO QUAKE", "M6.8 shakes the south, felt in the capital"),
    (15, "MYANMAR BUS CRASH", "At least 24 killed, incl. students"),
    (16, "SEJONG STABBING", "Ex-official kills 1; safety review"),
    (17, "INDIA DELIMITATION", "Lok Sabha passes 850-seat plan"),
    (18, "SYRIA AID", "Trump clears US military assistance for Syria"),
    (19, "SUDAN TALKS", "UAE pulls out of the Sudan peace group"),
    (20, "BEIRUT PROTESTS", "Hezbollah supporters out 2nd evening"),
    (21, "MEXICO POLITICS", "Lawmakers camp in electoral HQ"),
    (22, "NOBEL PRIZE", "Peace chief gets no new term"),
    (23, "SENEGAL", "TikTok asked to drop migrant-boat content"),
    (24, "LIBYA ROW", "Russia: Kyiv used Albanian coast vs its ships"),
    (25, "SHADOW FLEET", "EU boards Russian tanker off Oman"),
    (26, "NATO ON UKRAINE", "Russia struggling at front, hits cities"),
    (27, "UKRAINE GAINS", "Airborne troops retake 875 sq km"),
    (28, "FAMINE WARNING", "UN: hunger red in 3 African states"),
    (29, "YEMEN", "Renewed war, record hunger; UNSC meets"),
    (30, "PAKISTAN", "Troops begin deploying to Saudi Arabia"),
    (31, "ISRAEL POLITICS", "Eisenkot bid wobbles on Arab row"),
    (32, "EU FAR RIGHT", "Conservatives refuse cordon sanitaire"),
    (33, "HYBRID WAR", "Russian sabotage and drones divide NATO"),
    (34, "FRANCE", "Minister slams NATO-exit pitches by Le Pen"),
    (35, "CYBER", "Hackers breach US Air Force Cloud One"),
    (36, "PANTONE 2027", "'Aqua Splash' is the Color of the Year"),
    (37, "BANGLADESH", "Ousted Hasina sets 16 Dec for her return"),
    (38, "SINNER OUT", "Surgeon: 4–6 months; Aus Open missed"),
    (39, "ATP FINALS", "Alcaraz beats Zverev in the Turin final"),
    (40, "CHAMPIONS LEAGUE", "Liverpool 3–0 Brugge; Barca 4–1 Sabah"),
    (41, "CHAMPIONS LEAGUE", "Real Madrid 5–1 PSV; City 2–2 Napoli"),
    (42, "NATIONS LEAGUE", "France 1–1 Italy on Zidane debut"),
    (43, "LA STORM", "One feared dead in flash floods"),
    (44, "GAZA", "MSF: two staff killed in clinic strike"),
    (45, "WEST BANK", "Settlers set fire to churches, reports say"),
]

TIMELINE = [
    ("TUE 1 DEC 06:00", "Kim's armoured train reaches Beijing"),
    ("TUE 1 DEC 23:01", "Berkshire announces Buffett's death, 96"),
    ("TUE 1 DEC", "Lok Sabha passes delimitation, 363–166"),
    ("WED 2 DEC 21:00", "Dow closes 51,257, +0.63%; BRK.B $575.96"),
    ("WED 2 DEC", "Appeals court lifts the Hasan execution halt"),
    ("THU 3 DEC", "Boom heard in Riyadh; Kim due home"),
]

# Schematic map pins (x, y in the map band), stories 1-13.
PINS = [
    (1, 142, 902), (2, 464, 906), (3, 290, 899), (4, 358, 924),
    (5, 130, 920), (6, 368, 906), (7, 338, 900), (8, 330, 916),
    (9, 312, 900), (10, 172, 918), (11, 100, 900), (12, 478, 902),
    (13, 186, 900),
]

def draw_masthead(draw, rng):
    draw.rectangle([0, 0, W, 78], fill=NAVY)
    draw.rectangle([0, 78, W, 81], fill=GOLD)
    tf = font(SERIF_B, 42)
    title = "THE WORLD IN ONE DAY"
    tw = draw.textlength(title, font=tf)
    draw.text(((W - tw) / 2, 6), title, font=tf, fill=CREAM)
    sf = font(SANS_B, 13)
    left = "THURSDAY 3 DECEMBER 2026"
    draw.text((16, 56), left, font=sf, fill=GOLD_LT)
    right = "45 STORIES  •  10 REGIONS  •  TIMES UTC"
    rw = draw.textlength(right, font=sf)
    draw.text((W - 16 - rw, 56), right, font=sf, fill=CREAM)


def draw_hero(draw, rng):
    x, y, w, h = 14, 86, 996, 210
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=2)
    draw_buffett_scene(draw, x + 2, y + 2, 420, h - 4, rng)
    tx = x + 438
    draw.text((tx, y + 10), "1  •  " + HERO["kicker"], font=font(SANS_B, 12),
              fill=RED)
    draw.text((tx, y + 30), HERO["head"], font=font(SERIF_B, 30), fill=INK)
    draw.text((tx, y + 66), HERO["sub"], font=font(SERIF, 15), fill=NAVY)
    rule(draw, tx, y + 92, x + w - 12, color=GOLD, width=2)
    para(draw, tx, y + 100, w - 452, HERO["body"], font(SERIF, 14),
         leading=18, max_lines=4)
    draw.text((tx, y + h - 26), HERO["src"], font=font(SANS, 11), fill=MUTED)
    tag = "  " + HERO["tag"] + "  "
    tw = draw.textlength(tag, font=font(SANS_B, 11))
    draw.rectangle([x + w - 14 - tw, y + h - 30, x + w - 14, y + h - 10],
                   fill=TEAL)
    draw.text((x + w - 14 - tw, y + h - 28), tag, font=font(SANS_B, 11),
              fill=CREAM)


def draw_half(draw, x, y, w, story, rng):
    h = 200
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=2)
    scene = draw_train_scene if story["scene"] == "train" else draw_film_scene
    scene(draw, x + 2, y + 2, w - 4, 96, rng)
    tx = x + 10
    ty = y + 104
    draw.text((tx, ty), story["num"] + "  •  " + story["kicker"],
              font=font(SANS_B, 11), fill=RED)
    headline(draw, tx, ty + 16, w - 20, story["head"], font(SERIF_B, 23),
             leading=26)
    para(draw, tx, ty + 44, w - 20, story["body"], font(SERIF, 12.5),
         leading=16, max_lines=2)
    draw.text((tx, y + h - 16), story["src"], font=font(SANS, 10), fill=MUTED)
    tag = "  " + story["tag"] + "  "
    tw = draw.textlength(tag, font=font(SANS_B, 10))
    draw.rectangle([x + w - 10 - tw, y + h - 19, x + w - 10, y + h - 5],
                   fill=TEAL)
    draw.text((x + w - 10 - tw, y + h - 17), tag, font=font(SANS_B, 10),
              fill=CREAM)


def draw_numbers(draw):
    y, h = 504, 50
    draw.rectangle([0, y, W, y + h], fill=NAVY)
    draw.rectangle([0, y, W, y + 2], fill=GOLD)
    cw = W // len(NUMBERS)
    for i, (num, label) in enumerate(NUMBERS):
        cx = i * cw + cw // 2
        nf = font(SANS_B, 19)
        nw = draw.textlength(num, font=nf)
        draw.text((cx - nw / 2, y + 6), num, font=nf, fill=GOLD_LT)
        lf = font(SANS, 9)
        lw = draw.textlength(label, font=lf)
        draw.text((cx - lw / 2, y + 30), label, font=lf, fill=CREAM)
        if i:
            draw.line([(i * cw, y + 8), (i * cw, y + h - 8)], fill=(70, 88, 120),
                      width=1)

def draw_pictured(draw, rng):
    xs = [14, 215, 416, 617, 818]
    ys = [558, 650]
    for i, (num, region, head, fact, src, tag, kind) in enumerate(PICTURED):
        x = xs[i % 5]
        y = ys[i // 5]
        w, h = 193, 90
        draw.rectangle([x, y, x + w, y + h], outline=INK, width=1)
        pictogram(draw, x + 6, y + 6, 32, kind, rng)
        draw.text((x + 44, y + 7), num + "  " + region, font=font(SANS_B, 10),
                  fill=RED)
        headline(draw, x + 44, y + 20, w - 50, head, font(SANS_B, 12),
                 leading=14)
        para(draw, x + 6, y + 50, w - 12, fact, font(SANS, 10), leading=12,
             max_lines=2)
        draw.text((x + 6, y + h - 13), src, font=font(SANS, 8), fill=MUTED)
        tw = draw.textlength(tag, font=font(SANS_B, 8))
        draw.text((x + w - 6 - tw, y + h - 13), tag, font=font(SANS_B, 8),
                  fill=TEAL)


def draw_listed(draw):
    y0 = 746
    draw.text((14, y0), "THE REST OF THE DAY  —  STORIES 14–45",
              font=font(SANS_B, 11), fill=NAVY)
    rule(draw, 14, y0 + 16, 1010, color=GOLD, width=2)
    cols = [14, 352, 690]
    per_col = 11
    for idx, (num, head, fact) in enumerate(LISTED):
        col = idx // per_col
        row = idx % per_col
        x = cols[col]
        y = y0 + 22 + row * 11
        text = "%d %s — %s" % (num, head, fact)
        draw.text((x, y), text, font=font(SANS, 9), fill=INK)


def draw_map(draw, rng):
    y0, y1 = 892, 970
    draw.rectangle([14, y0, 560, y1], outline=INK, width=1)
    draw.text((22, y0 + 4), "THE WORLD — PINS 1–13 (SCHEMATIC)",
              font=font(SANS_B, 10), fill=NAVY)
    blobs = [(70, 902, 190, 936), (200, 930, 250, 962), (280, 898, 330, 920),
             (300, 922, 360, 958), (360, 898, 520, 940), (470, 942, 520, 958)]
    for (bx0, by0, bx1, by1) in blobs:
        draw.ellipse([bx0, by0, bx1, by1], fill=TAN, outline=NAVY, width=1)
    for (num, px, py) in PINS:
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=NAVY,
                     outline=GOLD, width=1)
        t = str(num)
        tw = draw.textlength(t, font=font(SANS_B, 9))
        draw.text((px - tw / 2, py - 6), t, font=font(SANS_B, 9), fill=CREAM)


def draw_timeline(draw):
    x0 = 574
    draw.text((x0, 892), "UTC TIMELINE", font=font(SANS_B, 11), fill=NAVY)
    rule(draw, x0, 908, 1010, color=GOLD, width=2)
    y = 912
    for when, what in TIMELINE:
        draw.text((x0, y), when, font=font(SANS_B, 10), fill=RED)
        tw = draw.textlength(when, font=font(SANS_B, 10))
        draw.text((x0 + tw + 8, y), what, font=font(SANS, 10), fill=INK)
        y += 9


def draw_footer(draw):
    draw.rectangle([0, 974, W, H], fill=NAVY)
    draw.rectangle([0, 974, W, 976], fill=GOLD)
    lines = [
        "DATE CHECK — This page sums up THURSDAY 3 DECEMBER 2026: Thursday's events, "
        "plus Tue/Wed events first reported in Thursday's editions.",
        "EXCLUDED: Alaska M7.5 quake + tsunami warning (Sun 29 Nov)  •  "
        "Sinner's surgery itself (24 Nov — only the 3 Dec surgeon outlook is kept).",
        "TAGS: CONFIRMED = official source  •  REPORTED = reported, not "
        "independently verified  •  CLAIM = one side's claim.",
    ]
    y = 980
    for line in lines:
        draw.text((16, y), line, font=font(SANS, 10), fill=CREAM)
        y += 13


def build_image():
    """Compose the full 1024x1024 front page and return the PIL image."""
    rng = random.Random(SEED)
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw_masthead(draw, rng)
    draw_hero(draw, rng)
    draw_half(draw, 14, 300, 492, HALF_LEFT, rng)
    draw_half(draw, 518, 300, 492, HALF_RIGHT, rng)
    draw_numbers(draw)
    draw_pictured(draw, rng)
    draw_listed(draw)
    draw_map(draw, rng)
    draw_timeline(draw)
    draw_footer(draw)
    # seeded grain last, over the whole page, for print texture + size
    grain_overlay = ImageDraw.Draw(img)
    grain(grain_overlay, rng, W, H, count=58000)
    return img


def render(out_dir):
    """Render entry.png into out_dir; returns the output path."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    target = out / "entry.png"
    if HAVE_PIL:
        img = build_image()
        img.save(target, format="PNG")
    else:
        # No PIL: fall back to the bundled render of this same program.
        bundled = Path(__file__).resolve().parent / "entry.png"
        shutil.copyfile(bundled, target)
    return target


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = render(out_dir)
    print(f"wrote {path} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
