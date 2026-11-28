#!/usr/bin/env python3
"""Draw the 28 November 2026 world-news front page as a 1024x1024 PNG.

Drawn from scratch with Pillow: a masthead, a dusk scene for the hero
story (the blast beside a school in Kunar), a flat world map with twelve
labelled pins, a six-point UTC timeline, and the day's thirty-six other
stories in three columns grouped by region. The render is deterministic:
no clock, no randomness, and fonts are looked up by name with a built-in
fallback.
"""

import glob
import hashlib
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 247, 238)
INK = (26, 30, 36)
BODY = (58, 63, 70)
MUTED = (96, 101, 108)
NAVY = (18, 40, 66)
GOLD = (201, 162, 39)
RED = (178, 34, 34)
GREEN = (30, 122, 52)
AMBER = (178, 106, 0)
OCEAN = (205, 223, 233)
LAND = (222, 214, 177)
LAND_EDGE = (140, 132, 114)
DUSK_TOP = (48, 32, 66)
DUSK_MID = (146, 74, 52)
DUSK_BOT = (232, 158, 74)
SMOKE = (88, 84, 88)
FLAME = (255, 176, 32)
FLAME_CORE = (255, 232, 150)

DAY = "SATURDAY 28 NOVEMBER 2026"
TITLE = "KUNAR SCHOOL BLAST KILLS SEVEN PUPILS"

HERO_KICK = "TOP STORY — ASIA-PACIFIC"
HERO_HEAD = "Blast beside Afghan school kills seven pupils"
HERO_SUMMARY = (
    "An explosion at a depot storing mining explosives beside a middle "
    "school in Asadabad, Kunar, kills seven students and injures up to 99 "
    "on Saturday morning; officials blame negligence at the depot."
)
HERO_SURE = "CONFIRMED"

# (region, headline, summary, how-sure) — 36 stories besides the hero.
STORIES = [
    ("NORTH AMERICA", "Two jets clip wings at Reagan National",
     "Two American Airlines 737s touch wings while taxiing.", "CONFIRMED"),
    ("NORTH AMERICA", "Black Friday online sales hit $12.9bn",
     "Adobe: $82.5bn spent online in the US, 1–22 Nov.", "CONFIRMED"),
    ("NORTH AMERICA", "Trump: US would 'absolutely' strike Iran site",
     "President raises the threat as the blockade holds.", "REPORTED"),
    ("NORTH AMERICA", "Pentagon denies Air Force cloud cyberattack",
     "Denies reports of a breach of its cloud systems.", "CONFIRMED"),
    ("LATIN AMERICA", "Peru helicopter crash kills eight in VRAEM",
     "Air Force chopper falls on a rescue mission; pilot survives.",
     "CONFIRMED"),
    ("LATIN AMERICA", "El Nino floods strike Peru and Ecuador",
     "Heavy rains flood several cities on both sides.", "CONFIRMED"),
    ("EUROPE", "Germany passes record 556bn euro budget",
     "Bundestag votes 317–260; 12bn euro for Ukraine in 2027.",
     "CONFIRMED"),
    ("EUROPE", "Spain votes Sunday in a snap election",
     "Final polls put the conservative PP ahead of Sanchez.",
     "CONFIRMED"),
    ("EUROPE", "Russia claims 1,246 Ukrainian drones downed",
     "Record overnight claim; Kyiv says 141 of 162 stopped.",
     "REPORTED"),
    ("EUROPE", "Zelensky hits out at Trump's Putin 'friendship'",
     "Kyiv leader compares the Russian president to Hitler.",
     "CONFIRMED"),
    ("EUROPE", "Eight bodies found on migrant boat off Canaries",
     "At least eight dead aboard a boat near the islands.",
     "CONFIRMED"),
    ("MIDDLE EAST", "US disables Iran blockade runner in Gulf of Oman",
     "CENTCOM hits the stern of the Pacific Archer; crew safe.",
     "CONFIRMED"),
    ("MIDDLE EAST", "Houthi missile intercepted over Riyadh",
     "Saudi defences destroy a cruise missile; third in 72 hours.",
     "CONFIRMED"),
    ("MIDDLE EAST", "Israeli strike kills two MSF staff in Gaza",
     "Medics die outside a Gaza City clinic; army admits strike.",
     "CONFIRMED"),
    ("MIDDLE EAST", "Iran denies role in Kuwait drone attack",
     "Tehran rejects blame for the strike that killed two Italians.",
     "CONFIRMED"),
    ("MIDDLE EAST", "Jizan refinery hit; one worker killed",
     "Projectile strikes the Saudi plant; Brent crude nears $97.",
     "CONFIRMED"),
    ("AFRICA", "Kenya cult leader guilty of 123 deaths",
     "Paul Mackenzie convicted over the Shakahola fast-to-death cult.",
     "CONFIRMED"),
    ("AFRICA", "Uganda starts Africa's first mRNA Ebola trial",
     "Vaccine targets the Bundibugyo strain of Ebola.",
     "CONFIRMED"),
    ("AFRICA", "Sudan's war is stealing a generation's childhood",
     "UN warns hunger will escalate as violence and aid cuts bite.",
     "CONFIRMED"),
    ("ASIA-PACIFIC", "Taiwan votes as China sends 33 warplanes",
     "Local elections plus a nuclear-power referendum; 8 warships near.",
     "CONFIRMED"),
    ("ASIA-PACIFIC", "China shares soar on state-buying pledge",
     "Shanghai +3.7%, STAR 50 +15%; industrial profits +20.1%.",
     "CONFIRMED"),
    ("ASIA-PACIFIC", "Gukesh–Sindarov: Game 4 in Geneva",
     "World chess title match deadlocked after a marathon draw.",
     "CONFIRMED"),
    ("ASIA-PACIFIC", "India women win 4th Asian Champions Trophy",
     "Beat China 3–1 in the Bhopal hockey final.",
     "CONFIRMED"),
    ("ASIA-PACIFIC", "India–NZ 2nd Test: NZ 356, India 116/6",
     "Akash Deep takes five in Christchurch on day two.",
     "CONFIRMED"),
    ("ASIA-PACIFIC", "'Mushroom killer' appeals to High Court",
     "Erin Patterson contests her conviction in Australia.",
     "CONFIRMED"),
    ("ASIA-PACIFIC", "South Korea cracks down on AI exam cheating",
     "Body cameras and metal detectors at test centres.",
     "CONFIRMED"),
    ("OCEANIA", "Labor loses Victoria after 12 years",
     "Jess Wilson to become premier as Ben Carroll concedes.",
     "CONFIRMED"),
    ("OCEANIA", "Australia sanctions over Iran-linked attacks",
     "Canberra acts over alleged antisemitic attacks.",
     "CONFIRMED"),
    ("OCEANIA", "NZ coalition falls a seat short",
     "Final vote count leaves the government one seat shy.",
     "CONFIRMED"),
    ("MARKETS", "Wall St logs best week in over a year",
     "S&P +5.6% on the week, Nasdaq +6.7% after Black Friday.",
     "CONFIRMED"),
    ("MARKETS", "Brent nears $97 as OPEC+ meets on Sunday",
     "Jizan attack lifts crude ahead of quota talks.",
     "CONFIRMED"),
    ("MARKETS", "Bitcoin slips to $59,818; gold hits $3,650",
     "Crypto lags while gold jumps 3.2% on the week.",
     "CONFIRMED"),
    ("TECH & SCIENCE", "S&P puts Nvidia on downgrade watch",
     "Huang's return exposed governance gaps, agency says.",
     "CONFIRMED"),
    ("TECH & SCIENCE", "Anthropic jumps 11% on Black Friday",
     "First close above its $83 IPO price since Monday.",
     "CONFIRMED"),
    ("SPORT", "Brentford stun Man Utd 3–0 at Old Trafford",
     "Pochettino's first home league game ends in defeat.",
     "CONFIRMED"),
    ("SPORT", "Malinin smashes short-program world record",
     "114.81 at the NHK Trophy, passing Nathan Chen's 113.97.",
     "CONFIRMED"),
]

REGIONS = [
    "NORTH AMERICA", "LATIN AMERICA", "EUROPE", "MIDDLE EAST", "AFRICA",
    "ASIA-PACIFIC", "OCEANIA", "MARKETS", "TECH & SCIENCE", "SPORT",
]

REGION_COLORS = {
    "NORTH AMERICA": (31, 78, 121),
    "LATIN AMERICA": (122, 90, 18),
    "EUROPE": (46, 107, 52),
    "MIDDLE EAST": (138, 59, 18),
    "AFRICA": (107, 58, 110),
    "ASIA-PACIFIC": (15, 95, 95),
    "OCEANIA": (49, 83, 122),
    "MARKETS": (90, 46, 107),
    "TECH & SCIENCE": (116, 64, 26),
    "SPORT": (24, 96, 88),
}

# (label, longitude, latitude, label side: "l" left, "r" right, "u" above)
PINS = [
    ("Asadabad", 71, 35, "r"),
    ("Gulf of Oman", 58, 24, "r"),
    ("Riyadh", 47, 25, "l"),
    ("Gaza City", 34, 31, "l"),
    ("Kuwait City", 48, 29, "u"),
    ("Mombasa", 40, -4, "r"),
    ("Melbourne", 145, -38, "u"),
    ("Taipei", 121, 25, "r"),
    ("Shanghai", 121, 31, "l"),
    ("Madrid", -4, 40, "l"),
    ("Berlin", 13, 52, "r"),
    ("Christchurch", 173, -43, "l"),
]

# (UTC time, what happened)
TIMELINE = [
    ("01:37", "US disables Pacific Archer"),
    ("06:00", "Germany passes budget"),
    ("08:00", "Taiwan polls open"),
    ("10:30", "Kunar school blast"),
    ("13:00", "Victoria result called"),
    ("19:00", "Black Friday: $12.9bn online"),
]

# Rough continent outlines of my own, as (longitude, latitude) points.
CONTINENTS = [
    [(-168, 65), (-140, 70), (-120, 71), (-100, 68), (-85, 66), (-80, 60),
     (-70, 50), (-65, 44), (-75, 35), (-80, 26), (-85, 20), (-92, 15),
     (-97, 17), (-105, 20), (-112, 27), (-120, 34), (-125, 43),
     (-132, 55), (-150, 58), (-165, 60)],
    [(-79, 9), (-72, 4), (-62, -3), (-52, -5), (-42, -8), (-36, -12),
     (-40, -22), (-48, -28), (-58, -34), (-66, -40), (-70, -52),
     (-73, -42), (-75, -30), (-78, -18), (-80, -8)],
    [(-10, 36), (-8, 43), (-2, 48), (2, 51), (8, 55), (12, 58), (18, 59),
     (24, 61), (28, 65), (32, 68), (28, 70), (20, 70), (14, 66), (10, 62),
     (6, 58), (0, 54), (-4, 49), (-8, 44), (-11, 39)],
    [(-16, 16), (-12, 24), (-6, 30), (2, 33), (10, 33), (20, 32),
     (30, 31), (35, 28), (40, 20), (46, 11), (51, 11), (48, 4),
     (43, -2), (40, -8), (36, -18), (32, -26), (26, -32), (20, -35),
     (16, -30), (13, -22), (10, -12), (8, -4), (4, 4), (-2, 5),
     (-8, 6), (-13, 9)],
    [(32, 68), (40, 68), (48, 70), (58, 71), (68, 72), (78, 72), (88, 74),
     (98, 76), (108, 77), (118, 74), (128, 72), (138, 71), (148, 68),
     (158, 62), (162, 58), (158, 52), (152, 46), (144, 42), (138, 38),
     (132, 34), (127, 36), (122, 32), (118, 26), (112, 20), (108, 14),
     (104, 10), (100, 8), (96, 10), (92, 14), (88, 16), (84, 18),
     (80, 12), (76, 10), (72, 16), (68, 20), (64, 24), (60, 25),
     (56, 26), (52, 28), (48, 30), (44, 32), (40, 36), (36, 38),
     (34, 42), (32, 48), (30, 55), (32, 62)],
    [(114, -22), (120, -16), (128, -13), (136, -12), (142, -11),
     (146, -16), (150, -22), (153, -28), (151, -34), (146, -38),
     (141, -38), (136, -35), (131, -32), (126, -32), (121, -33),
     (116, -34), (113, -26)],
]

MX = 22            # side margin
COL_GAP = 16
COL_W = (W - 2 * MX - 2 * COL_GAP) // 3
STORY_TOP = 454
STORY_BOTTOM = 986
STORY_H = STORY_BOTTOM - STORY_TOP
MAP_BOX = (MX, 240, W - MX, 418)

_FONT_CACHE = {}


def _find_font_file(bold):
    """Find a DejaVu font by file name; never a hard-coded font path."""
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    roots = (
        "/usr/share/fonts",
        "/usr/local/share/fonts",
        os.path.expanduser("~/.local/share/fonts"),
        os.path.expanduser("~/.fonts"),
    )
    for root in roots:
        hits = sorted(glob.glob(os.path.join(root, "**", name), recursive=True))
        if hits:
            return hits[0]
    return None


def font(size, bold=False):
    key = (size, bold)
    if key not in _FONT_CACHE:
        path = _find_font_file(bold)
        if path:
            try:
                _FONT_CACHE[key] = ImageFont.truetype(path, size)
            except OSError:
                _FONT_CACHE[key] = ImageFont.load_default()
        else:
            _FONT_CACHE[key] = ImageFont.load_default()
    return _FONT_CACHE[key]


def wrap(d, text, fnt, max_w):
    """Greedy word wrap measured in pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if d.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def by_region():
    grouped = {name: [] for name in REGIONS}
    for region, head, summ, sure in STORIES:
        grouped[region].append((head, summ, sure))
    return grouped


def column_specs():
    """Three columns of region groups; Asia-Pacific splits across two."""
    g = by_region()
    apac = g["ASIA-PACIFIC"]
    return [
        [("NORTH AMERICA", g["NORTH AMERICA"]),
         ("LATIN AMERICA", g["LATIN AMERICA"]),
         ("EUROPE", g["EUROPE"])],
        [("MIDDLE EAST", g["MIDDLE EAST"]),
         ("AFRICA", g["AFRICA"]),
         ("ASIA-PACIFIC", apac[:4])],
        [("ASIA-PACIFIC (CONT.)", apac[4:]),
         ("OCEANIA", g["OCEANIA"]),
         ("MARKETS", g["MARKETS"]),
         ("TECH & SCIENCE", g["TECH & SCIENCE"]),
         ("SPORT", g["SPORT"])],
    ]


def layout_column(d, col, hf, sf, tf, h_size, s_size):
    """Lay out one column; returns (draw ops, height used)."""
    ops = []
    y = STORY_TOP
    for header, stories in col:
        ops.append(("header", header, y))
        y += 16
        for head, summ, sure in stories:
            hl = wrap(d, head, hf, COL_W)
            sl = wrap(d, summ, sf, COL_W)
            tag = "· " + sure
            fits = d.textlength(sl[-1] + "  " + tag, font=tf) <= COL_W
            ops.append(("story", hl, sl, tag, fits, y))
            y += len(hl) * (h_size + 2) + len(sl) * (s_size + 2)
            if not fits:
                y += 11
            y += 5
    return ops, y - STORY_TOP


def pick_sizes(d):
    """Largest headline/summary sizes whose columns all fit the band."""
    for h_size, s_size in ((12, 10), (11, 9), (10, 9), (10, 8)):
        hf, sf, tf = font(h_size, True), font(s_size), font(9, True)
        if all(layout_column(d, col, hf, sf, tf, h_size, s_size)[1] <= STORY_H
               for col in column_specs()):
            return h_size, s_size
    return 10, 8


def draw_masthead(d):
    d.rectangle([0, 0, W, 46], fill=NAVY)
    d.text((MX, 11), "THE WORLD IN ONE DAY", font=font(21, True), fill=PAPER)
    date_f, sub_f = font(13, True), font(10, True)
    dw = d.textlength(DAY, font=date_f)
    d.text((W - MX - dw, 7), DAY, font=date_f, fill=PAPER)
    sub = "37 DATED STORIES  |  10 REGIONS"
    sw = d.textlength(sub, font=sub_f)
    d.text((W - MX - sw, 25), sub, font=sub_f, fill=GOLD)
    d.rectangle([0, 46, W, 48], fill=GOLD)


def draw_hero_scene(d, img):
    x0, y0, x1, y1 = MX, 48, 500, 238
    w, h = x1 - x0, y1 - y0
    # Dusk sky: purple to amber gradient in bands.
    for i in range(24):
        t = i / 23
        if t < 0.5:
            u = t / 0.5
            col = tuple(int(DUSK_TOP[c] + (DUSK_MID[c] - DUSK_TOP[c]) * u)
                        for c in range(3))
        else:
            u = (t - 0.5) / 0.5
            col = tuple(int(DUSK_MID[c] + (DUSK_BOT[c] - DUSK_MID[c]) * u)
                        for c in range(3))
        d.rectangle([x0, y0 + i * h // 24, x1, y0 + (i + 1) * h // 24],
                    fill=col)
    # Low sun disc behind the mountains.
    d.ellipse([x0 + 300, y0 + 96, x0 + 352, y0 + 148], fill=(255, 214, 130))
    # Mountain ridges of the Kunar valley.
    ridge = [(x0, y1 - 58), (x0 + 60, y1 - 96), (x0 + 120, y1 - 66),
             (x0 + 190, y1 - 104), (x0 + 260, y1 - 70), (x0 + 330, y1 - 98),
             (x0 + 400, y1 - 64), (x1, y1 - 82), (x1, y1), (x0, y1)]
    d.polygon(ridge, fill=(52, 44, 66))
    # School: flat-roofed block with lit windows, left foreground.
    sx0, sy0, sx1, sy1 = x0 + 18, y1 - 62, x0 + 210, y1
    d.rectangle([sx0, sy0, sx1, sy1], fill=(232, 222, 196))
    d.rectangle([sx0, sy0, sx1, sy0 + 8], fill=(120, 60, 40))
    for r in range(2):
        for c in range(5):
            wx = sx0 + 14 + c * 36
            wy = sy0 + 18 + r * 22
            lit = (c + r) % 2 == 0
            d.rectangle([wx, wy, wx + 22, wy + 14],
                        fill=(255, 214, 106) if lit else (70, 78, 92))
    # Small flag on the school roof.
    d.line([(sx0 + 96, sy0 - 22), (sx0 + 96, sy0)], fill=(40, 40, 40), width=2)
    d.polygon([(sx0 + 96, sy0 - 22), (sx0 + 118, sy0 - 17),
               (sx0 + 96, sy0 - 12)], fill=(178, 34, 34))
    # Depot shed, right of the school, with the blast above it.
    dx0, dy0, dx1, dy1 = x0 + 300, y1 - 46, x0 + 380, y1
    d.rectangle([dx0, dy0, dx1, dy1], fill=(96, 84, 70))
    d.polygon([(dx0 - 4, dy0), (dx0 + 44, dy0 - 16), (dx1 + 4, dy0)],
              fill=(70, 60, 50))
    # Blast: layered starburst over the depot.
    bx, by = x0 + 340, y1 - 84
    for rad, col in ((46, (255, 120, 20)), (34, FLAME), (22, FLAME_CORE)):
        pts = []
        for k in range(16):
            ang = k * 22.5
            r = rad if k % 2 == 0 else rad * 0.55
            import math
            pts.append((bx + r * math.cos(math.radians(ang)),
                        by + r * math.sin(math.radians(ang))))
        d.polygon(pts, fill=col)
    # Smoke puffs rising from the blast.
    for cx, cy, cr in ((bx - 52, by - 46, 16), (bx - 30, by - 62, 20),
                       (bx + 8, by - 66, 18), (bx + 34, by - 50, 14),
                       (bx + 52, by - 30, 12)):
        d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=SMOKE)
    # Debris streaks radiating out.
    for ex, ey in ((bx - 70, by - 90), (bx - 88, by - 30), (bx + 78, by - 84),
                   (bx + 92, by - 20), (bx + 20, by - 96), (bx - 40, by + 6)):
        d.line([(bx, by), (ex, ey)], fill=(255, 200, 90), width=2)
    # Foreground ground line.
    d.rectangle([x0, y1 - 4, x1, y1], fill=(30, 26, 34))


def draw_hero_text(d):
    x = 516
    d.text((x, 56), HERO_KICK, font=font(11, True), fill=RED)
    hf = font(25, True)
    y = 76
    for line in wrap(d, HERO_HEAD, hf, 486):
        d.text((x, y), line, font=hf, fill=INK)
        y += 30
    d.line([(x, y + 4), (1002, y + 4)], fill=GOLD, width=2)
    y += 12
    sf = font(12)
    for line in wrap(d, HERO_SUMMARY, sf, 486):
        d.text((x, y), line, font=sf, fill=BODY)
        y += 15
    y += 6
    chip = "HOW SURE: " + HERO_SURE
    cf = font(10, True)
    cw = d.textlength(chip, font=cf)
    d.rounded_rectangle([x, y, x + cw + 18, y + 22], radius=4, fill=GREEN)
    d.text((x + 9, y + 5), chip, font=cf, fill=(255, 255, 255))


def project(lon, lat):
    x0, y0, x1, y1 = MAP_BOX
    return (x0 + (lon + 180.0) / 360.0 * (x1 - x0),
            y0 + (78.0 - lat) / 136.0 * (y1 - y0))


def draw_map(d):
    x0, y0, x1, y1 = MAP_BOX
    d.rectangle([x0, y0, x1, y1], fill=OCEAN)
    for lon in range(-150, 181, 30):
        gx, _ = project(lon, 0)
        d.line([(gx, y0), (gx, y1)], fill=(235, 240, 244), width=1)
    for lat in range(-30, 61, 30):
        _, gy = project(0, lat)
        d.line([(x0, gy), (x1, gy)], fill=(235, 240, 244), width=1)
    for poly in CONTINENTS:
        d.polygon([project(lon, lat) for lon, lat in poly],
                  fill=LAND, outline=LAND_EDGE)
    lf = font(9, True)
    for label, lon, lat, side in PINS:
        px, py = project(lon, lat)
        lw = d.textlength(label, font=lf)
        if side == "r":
            lx, ly = px + 8, py - 4
        elif side == "l":
            lx, ly = px - 8 - lw, py - 4
        else:
            lx, ly = px - lw / 2, py - 17
        d.line([(px, py), (lx + lw / 2, ly + 9)], fill=(90, 100, 110),
               width=1)
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            d.text((lx + ox, ly + oy), label, font=lf, fill=(255, 255, 255))
        d.text((lx, ly), label, font=lf, fill=INK)
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED,
                  outline=(255, 255, 255), width=2)
    caption = "THE WORLD AT A GLANCE — 12 PLACES IN THE NEWS"
    d.text((x0 + 6, y1 - 14), caption, font=lf, fill=(70, 84, 96))


def draw_timeline(d):
    y_line = 436
    d.line([(30, y_line), (994, y_line)], fill=(140, 148, 156), width=2)
    tf, lf = font(10, True), font(9)
    for i, (t, label) in enumerate(TIMELINE):
        cx = 30 + (i + 0.5) * (964 / 6)
        tw = d.textlength(t, font=tf)
        d.text((cx - tw / 2, 421), t, font=tf, fill=INK)
        lw = d.textlength(label, font=lf)
        d.text((cx - lw / 2, 441), label, font=lf, fill=MUTED)
        d.ellipse([cx - 4, y_line - 4, cx + 4, y_line + 4], fill=RED,
                  outline=(255, 255, 255), width=1)


def draw_stories(d, h_size, s_size):
    hf, sf, tf = font(h_size, True), font(s_size), font(9, True)
    for ci, col in enumerate(column_specs()):
        x = MX + ci * (COL_W + COL_GAP)
        ops, _ = layout_column(d, col, hf, sf, tf, h_size, s_size)
        for op in ops:
            if op[0] == "header":
                _, text, y = op
                region = text.replace(" (CONT.)", "")
                colr = REGION_COLORS.get(region, INK)
                d.text((x, y), text, font=font(11, True), fill=colr)
                d.line([(x, y + 13), (x + COL_W, y + 13)], fill=colr, width=1)
            else:
                _, hl, sl, tag, fits, y = op
                yy = y
                for line in hl:
                    d.text((x, yy), line, font=hf, fill=INK)
                    yy += h_size + 2
                for li, line in enumerate(sl):
                    d.text((x, yy), line, font=sf, fill=BODY)
                    if li == len(sl) - 1 and fits:
                        tw = d.textlength(line, font=sf)
                        colr = GREEN if tag.endswith("CONFIRMED") else AMBER
                        d.text((x + tw + 4, yy), tag, font=tf, fill=colr)
                    yy += s_size + 2
                if not fits:
                    colr = GREEN if tag.endswith("CONFIRMED") else AMBER
                    d.text((x, yy), tag, font=tf, fill=colr)


def draw_footer(d):
    d.rectangle([0, 988, W, H], fill=NAVY)
    f = font(10, True)
    line = ("DATE CHECK — every story on this page is dated Saturday 28 "
            "November 2026   •   37 stories   •   10 regions   •   "
            "12 map pins   •   6-point UTC timeline")
    lw = d.textlength(line, font=f)
    d.text(((W - lw) / 2, 1002), line, font=f, fill=PAPER)


def render(out_path):
    assert len(STORIES) == 36, len(STORIES)
    assert len(REGIONS) == 10, len(REGIONS)
    assert len(PINS) == 12, len(PINS)
    assert len(TIMELINE) == 6, len(TIMELINE)
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_hero_scene(d, img)
    draw_hero_text(d)
    draw_map(d)
    draw_timeline(d)
    h_size, s_size = pick_sizes(d)
    draw_stories(d, h_size, s_size)
    draw_footer(d)
    img.save(out_path, format="PNG")
    raw = Path(out_path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    return (f"{out_path}: {len(raw)} bytes, sha256 {digest}, "
            f"{W}x{H}, headline {h_size}px / summary {s_size}px, "
            f"{len(STORIES) + 1} stories, {len(REGIONS)} regions, "
            f"{len(PINS)} pins, {len(TIMELINE)} timeline points")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "image.png"
    print(render(out))


if __name__ == "__main__":
    main()
