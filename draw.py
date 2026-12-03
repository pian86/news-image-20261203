#!/usr/bin/env python3
"""Draw the 3 December 2026 world-news front page (1024x1024 PNG).

Local build tool only: renders entry.png with Pillow. The submitted
main.py is a separate stdlib-only copy program; the grading sandbox
has no Pillow, so this file is NOT the entrypoint.
"""
import hashlib
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
M = 16                      # side margin
CW = W - 2 * M              # 992 content width
PAPER = (253, 253, 248)
INK = (17, 17, 17)
RED = (192, 57, 43)
GRAY = (110, 110, 105)
LIGHT = (238, 238, 232)
LINE = (200, 200, 192)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def F(path, size):
    return ImageFont.truetype(path, size)

def wrap(text, font, max_w, draw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

WARNINGS = []

def fit_lines(text, font, max_w, draw, max_lines):
    """Wrap text; if it overflows max_lines, drop trailing words with ..."""
    lines = wrap(text, font, max_w, draw)
    if len(lines) <= max_lines:
        return lines
    WARNINGS.append("TRUNCATED: %r -> %d lines, max %d" % (text, len(lines), max_lines))
    out = lines[:max_lines]
    while out and draw.textlength(out[-1] + " ...", font=font) > max_w:
        out[-1] = out[-1].rsplit(" ", 1)[0] if " " in out[-1] else ""
    out[-1] = (out[-1] + " ...").strip()
    return out

CRED_COLOR = {"OFFICIAL": (27, 94, 32), "CONFIRMED": (21, 101, 192),
              "REPORTED": (194, 106, 0), "CLAIM": (183, 28, 28)}

STORIES = [
    dict(n=1, color=(31, 78, 121), region="USA", cred="CONFIRMED",
         scene="capitol", source="AP",
         title="Senate votes to open the Epstein files",
         summ="States and victims could sue to release the files; the bill now goes to Trump to sign.",
         why="Years of secrecy around the case may finally end."),
    dict(n=2, color=(176, 48, 48), region="ASIA", cred="CONFIRMED",
         scene="flags", source="AFP via Manila Times",
         title="Xi and Kim agree closer ties in Beijing",
         summ="Kim's first state visit to China ends with a pledge of closer cooperation.",
         why="A tighter Beijing-Pyongyang axis reshapes Asia."),
    dict(n=3, color=(122, 92, 0), region="EUROPE", cred="CONFIRMED",
         scene="drone", source="Reuters",
         title="Russia claims gains; Kyiv pleads for air defence",
         summ="Putin won't yield territory; 60 Patriot interceptors await US approval; 5 killed in Kyiv.",
         why="The war's endgame hinges on air defence."),
    dict(n=4, color=(46, 125, 50), region="MIDDLE EAST", cred="REPORTED",
         scene="table", source="NZ Herald",
         title="Lebanon and Israel talk directly, a first in decades",
         summ="The two neighbours hold their first direct talks in decades.",
         why="A rare opening after years of open hostility."),
    dict(n=5, color=(106, 27, 154), region="USA", cred="CONFIRMED",
         scene="passport", source="NZ Herald",
         title="US pauses immigration from 19 countries",
         summ="Washington halts immigration applications from 19 countries.",
         why="The widest US immigration clampdown in years."),
    dict(n=6, color=(194, 106, 0), region="MIDDLE EAST", cred="REPORTED",
         scene="crate", source="Manila Times",
         title="Trump authorises military aid to Syria",
         summ="The US president approves military aid for Syria.",
         why="A sharp turn in US policy toward Damascus."),
    dict(n=7, color=(0, 131, 143), region="ASIA", cred="REPORTED",
         scene="school", source="Qatar Tribune",
         title="Blast kills three schoolchildren in Pakistan",
         summ="An explosion kills three schoolchildren.",
         why="Children again caught in Pakistan's violence."),
    dict(n=8, color=(0, 77, 122), region="AMERICAS", cred="REPORTED",
         scene="boat", source="Qatar Tribune",
         title="US sinks suspected drug boat; six dead",
         summ="The US military sinks a suspected drug boat in the Caribbean, killing six.",
         why="The drug-boat campaign's toll keeps rising."),
    dict(n=9, color=(21, 101, 192), region="USA", cred="CONFIRMED",
         scene="rain", source="Manila Times",
         title="Extreme rain floods Southern California",
         summ="Floods and mudslides hit Southern California.",
         why="The season's first big storm tests fire-scarred hillsides."),
    dict(n=10, color=(74, 20, 140), region="EUROPE", cred="CONFIRMED",
         scene="gavel", source="NZ Herald",
         title="UK plans to scrap jury trials for some offences",
         summ="The move aims to clear the court backlog; Germany's president is on a state visit.",
         why="A historic change to how Britain tries crimes."),
    dict(n=11, color=(191, 54, 12), region="ASIA", cred="REPORTED",
         scene="parliament", source="Times Now",
         title="India votes to expand parliament",
         summ="Parliament votes to expand; women's bill passes; phones ordered to carry a tracking app.",
         why="The biggest democracy rewrites its own rules."),
    dict(n=12, color=(27, 94, 32), region="SPORT", cred="OFFICIAL",
         scene="football", source="Reuters",
         title="Arsenal draw again; Marsh 105 lifts Australia",
         summ="Arsenal 1-1 Brentford, fourth straight draw; Australia beat England by 33 runs.",
         why="The title race tightens; the Ashes turn."),
    dict(n=13, color=(55, 71, 79), region="TECH", cred="REPORTED",
         scene="chip", source="Reuters",
         title="OpenAI joins Grok; Tesla cuts chip; Huang testifies",
         summ="OpenAI models join Grok Build; Tesla cuts AI4.5 chip; Huang testifies to Congress.",
         why="AI's biggest players redraw their alliances."),
]

# (number, text, source, credibility)
ONE_LINERS = [
    (14, "EU boards Russian shadow-fleet ship", "Reuters", "REPORTED"),
    (15, "UAE quits US-led Sudan peace group", "Reuters", "REPORTED"),
    (16, "Bangladesh: Hasina arrested on return", "AP", "REPORTED"),
    (17, "Pakistan-Russia agree $5bn trade by 2030", "Reuters", "REPORTED"),
    (18, "Thailand passes clean air bill", "AP", "REPORTED"),
    (19, "UN launches strategic foresight centre", "UN News", "OFFICIAL"),
    (20, "Solomon Islands free education plan", "AFP", "REPORTED"),
    (21, "Spain's Feijoo vows stable government", "Reuters", "REPORTED"),
    (22, "Estonia closes Russia border crossings", "Reuters", "REPORTED"),
    (23, "UK police arrest two 'Iran aides'", "AP", "REPORTED"),
    (24, "Norway moves to replace Nobel chair", "Reuters", "REPORTED"),
    (25, "Guatemala shooting kills 7", "AP", "REPORTED"),
    (26, "Mexico lawmakers occupy election body", "AP", "REPORTED"),
    (27, "Paraguay ex-first lady charged", "AP", "REPORTED"),
    (28, "Uganda musician Jose Chameleone dies", "AFP", "REPORTED"),
    (29, "Haiti's largest public hospital reopens", "AP", "REPORTED"),
    (30, "NJ man kills 2 children, 1 officer", "AP", "REPORTED"),
    (31, "Trump pardons boxer Joe Louis", "AP", "REPORTED"),
    (32, "US top court split on assault-weapons ban", "AP", "REPORTED"),
    (33, "Jeffries to push Congress stock-trade ban", "AP", "REPORTED"),
    (34, "YouTube opposes Australia social ban", "Reuters", "REPORTED"),
    (35, "French woman jailed for drugging daughter", "AFP", "REPORTED"),
    (36, "Unseen Epstein island photos surface", "AP", "REPORTED"),
    (37, "MH370 search to restart, Malaysia says", "Reuters", "REPORTED"),
    (38, "Tesla cuts AI4.5 chip on memory limits", "Reuters", "REPORTED"),
    (39, "Nvidia's Huang testifies to Congress", "Reuters", "REPORTED"),
    (40, "Japan Nov services PMI 50.9, a six-month low", "Reuters", "REPORTED"),
    (41, "UK Nov pure-EV share 34.3%, a record", "Reuters", "REPORTED"),
    (42, "Dow 51,257, 7th straight gain; gold $3,687", "Investopedia", "REPORTED"),
    (43, "Bitcoin slips below $60,000, near $59,300", "Longbridge", "REPORTED"),
]

STATS = [
    ("19", "countries hit by the US immigration pause"),
    ("6", "dead in the Caribbean drug-boat strike"),
    ("5", "killed in strikes on Kyiv"),
    ("105", "Marsh's runs in Australia's T20 win"),
    ("34.3%", "UK Nov pure-EV share - a record"),
    ("50.9", "Japan Nov services PMI - six-month low"),
]

TIMELINE = [
    ("00-06 UTC", "Australia beat England by 33 runs in the T20"),
    ("06-12 UTC", "Xi hosts Kim in Beijing"),
    ("12-18 UTC", "UK jury-trial plan; German state visit"),
    ("18-24 UTC", "Senate passes Epstein bill; Calif. floods"),
]

PLACES = [
    (1, "Washington, US", -77, 39), (2, "Beijing, China", 116, 40),
    (3, "Kyiv, Ukraine", 30, 50), (4, "Beirut, Lebanon", 35.5, 33.9),
    (5, "Washington, US", -77, 39), (6, "Damascus, Syria", 36.3, 33.5),
    (7, "Islamabad, Pakistan", 73, 33.7), (8, "Caribbean Sea", -70, 15),
    (9, "Los Angeles, US", -118, 34), (10, "London, UK", -0.1, 51.5),
    (11, "New Delhi, India", 77.2, 28.6), (12, "Sydney, Australia", 151, -33.9),
    (13, "San Francisco, US", -122, 37.8),
]

# ---------- flat-vector scenes (PIL shapes only, no photos) ----------
def scene_capitol(d, x, y, w, h, c):
    d.rectangle([x, y + h - 14, x + w, y + h], fill=c)
    d.rectangle([x + w * 0.30, y + h - 34, x + w * 0.70, y + h - 14], fill=c)
    d.ellipse([x + w * 0.36, y + 2, x + w * 0.64, y + 26], fill=c)
    d.rectangle([x + w * 0.485, y - 2, x + w * 0.515, y + 6], fill=c)
    for i in range(4):
        cx = x + w * (0.34 + i * 0.11)
        d.rectangle([cx, y + h - 30, cx + 3, y + h - 14], fill=PAPER)

def scene_flags(d, x, y, w, h, c):
    d.rectangle([x + 4, y + 6, x + w * 0.48, y + h - 6], fill=(176, 48, 48))
    d.rectangle([x + w * 0.52, y + 6, x + w - 4, y + h - 6], fill=(31, 78, 121))
    for sx in (x + w * 0.24, x + w * 0.76):
        for k in range(5):
            d.ellipse([sx - 2 + (k % 2) * 4 - 2, y + h * 0.30 + (k // 2) * 6,
                       sx + 2 + (k % 2) * 4 - 2, y + h * 0.30 + (k // 2) * 6 + 4],
                      fill=(255, 215, 0))

def scene_drone(d, x, y, w, h, c):
    for bx, bh in ((0.05, 0.55), (0.22, 0.75), (0.60, 0.62), (0.78, 0.85)):
        d.rectangle([x + w * bx, y + h - h * bh, x + w * (bx + 0.14), y + h], fill=(90, 90, 90))
    cx, cy = x + w * 0.48, y + h * 0.34
    d.line([cx - 16, cy - 10, cx + 16, cy + 10], fill=c, width=3)
    d.line([cx - 16, cy + 10, cx + 16, cy - 10], fill=c, width=3)
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=c)
    for dx, dy in ((-16, -10), (16, -10), (-16, 10), (16, 10)):
        d.ellipse([cx + dx - 5, cy + dy - 5, cx + dx + 5, cy + dy + 5], outline=c, width=2)

def scene_table(d, x, y, w, h, c):
    d.rectangle([x + 6, y + h * 0.55, x + w - 6, y + h * 0.62], fill=c)
    d.rectangle([x + w * 0.45, y + h * 0.62, x + w * 0.55, y + h - 4], fill=c)
    d.rectangle([x + 8, y + 8, x + w * 0.42, y + h * 0.50], fill=(46, 125, 50))
    d.rectangle([x + w * 0.58, y + 8, x + w - 8, y + h * 0.50], fill=(31, 78, 121))
    d.ellipse([x + w * 0.44, y + 4, x + w * 0.56, y + 16], fill=(255, 215, 0))

def scene_passport(d, x, y, w, h, c):
    d.rectangle([x + w * 0.30, y + 4, x + w * 0.70, y + h - 4], fill=c)
    d.ellipse([x + w * 0.42, y + 10, x + w * 0.58, y + 26], outline=(255, 215, 0), width=2)
    for i in range(3):
        d.line([x + w * 0.38, y + 30 + i * 6, x + w * 0.62, y + 30 + i * 6],
               fill=(255, 215, 0), width=2)

def scene_crate(d, x, y, w, h, c):
    d.rectangle([x + 8, y + h * 0.42, x + w - 8, y + h - 6], fill=c)
    d.line([x + 8, y + h * 0.42, x + w - 8, y + h - 6], fill=PAPER, width=2)
    d.line([x + w - 8, y + h * 0.42, x + 8, y + h - 6], fill=PAPER, width=2)
    d.polygon([(x + w * 0.5, y + 2), (x + w * 0.62, y + 12), (x + w * 0.38, y + 12)],
              fill=(90, 90, 90))
    d.rectangle([x + w * 0.30, y + 12, x + w * 0.70, y + 18], fill=(90, 90, 90))

def scene_school(d, x, y, w, h, c):
    d.polygon([(x + 4, y + h * 0.55), (x + w * 0.5, y + 6), (x + w - 4, y + h * 0.55)],
              fill=c)
    d.rectangle([x + 8, y + h * 0.55, x + w - 8, y + h - 4], fill=c)
    d.rectangle([x + w * 0.44, y + h * 0.68, x + w * 0.56, y + h - 4], fill=PAPER)
    d.rectangle([x + w * 0.18, y + h * 0.62, x + w * 0.30, y + h * 0.74], fill=PAPER)
    d.rectangle([x + w * 0.70, y + h * 0.62, x + w * 0.82, y + h * 0.74], fill=PAPER)

def scene_boat(d, x, y, w, h, c):
    d.polygon([(x + 6, y + h * 0.5), (x + w - 6, y + h * 0.5),
               (x + w - 18, y + h - 10), (x + 18, y + h - 10)], fill=c)
    d.rectangle([x + w * 0.48, y + 4, x + w * 0.52, y + h * 0.5], fill=c)
    d.polygon([(x + w * 0.52, y + 6), (x + w * 0.52, y + h * 0.44),
               (x + w * 0.82, y + h * 0.44)], fill=(200, 60, 60))
    for wy in (h - 6, h - 2):
        for wx in range(0, int(w), 14):
            d.arc([x + wx, y + wy - 3, x + wx + 12, y + wy + 3], 180, 360,
                  fill=(21, 101, 192), width=2)

def scene_rain(d, x, y, w, h, c):
    d.ellipse([x + 6, y + 4, x + w * 0.55, y + h * 0.55], fill=(90, 90, 90))
    d.ellipse([x + w * 0.35, y + 2, x + w * 0.85, y + h * 0.50], fill=(70, 70, 70))
    d.ellipse([x + w * 0.15, y + h * 0.28, x + w * 0.65, y + h * 0.62], fill=(110, 110, 110))
    for i, rx in enumerate((0.20, 0.45, 0.70)):
        d.line([x + w * rx, y + h * 0.62 + (i % 2) * 4, x + w * rx - 3,
                y + h * 0.82 + (i % 2) * 4], fill=c, width=3)
    d.polygon([(x + w * 0.82, y + h * 0.55), (x + w * 0.72, y + h * 0.80),
               (x + w * 0.80, y + h * 0.80), (x + w * 0.70, y + h * 0.98),
               (x + w * 0.88, y + h * 0.72), (x + w * 0.80, y + h * 0.72)],
              fill=(255, 215, 0))

def scene_gavel(d, x, y, w, h, c):
    d.rectangle([x + w * 0.30, y + h * 0.28, x + w * 0.72, y + h * 0.52], fill=c)
    d.line([x + w * 0.50, y + h * 0.50, x + w * 0.78, y + h * 0.92], fill=c, width=4)
    d.rectangle([x + w * 0.18, y + h * 0.82, x + w * 0.86, y + h * 0.92], fill=(120, 90, 40))
    d.ellipse([x + w * 0.14, y + h * 0.10, x + w * 0.30, y + h * 0.26], outline=c, width=2)

def scene_parliament(d, x, y, w, h, c):
    d.rectangle([x + 4, y + h - 8, x + w - 4, y + h], fill=c)
    d.rectangle([x + w * 0.12, y + h * 0.42, x + w * 0.88, y + h - 8], fill=c)
    d.ellipse([x + w * 0.38, y + 2, x + w * 0.62, y + h * 0.42], fill=c)
    for i in range(5):
        cx = x + w * (0.18 + i * 0.16)
        d.rectangle([cx, y + h * 0.50, cx + 3, y + h - 8], fill=PAPER)

def scene_football(d, x, y, w, h, c):
    cx, cy, r = x + w * 0.32, y + h * 0.52, min(w, h) * 0.34
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 250, 250), outline=c, width=2)
    d.polygon([(cx, cy - r * 0.45), (cx + r * 0.42, cy - r * 0.14),
               (cx + r * 0.26, cy + r * 0.36), (cx - r * 0.26, cy + r * 0.36),
               (cx - r * 0.42, cy - r * 0.14)], fill=c)
    d.line([x + w * 0.62, y + 4, x + w * 0.62, y + h - 6], fill=c, width=2)
    d.line([x + w * 0.95, y + 4, x + w * 0.95, y + h - 6], fill=c, width=2)
    d.line([x + w * 0.62, y + 4, x + w * 0.95, y + 4], fill=c, width=2)
    for gy in (h * 0.30, h * 0.55, h * 0.80):
        d.line([x + w * 0.62, y + gy, x + w * 0.95, y + gy], fill=c, width=1)

def scene_chip(d, x, y, w, h, c):
    s = min(w, h) * 0.52
    cx, cy = x + w * 0.5, y + h * 0.5
    d.rectangle([cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2], fill=c)
    d.rectangle([cx - s * 0.28, cy - s * 0.28, cx + s * 0.28, cy + s * 0.28],
                outline=(255, 215, 0), width=2)
    for i in range(4):
        px = cx - s * 0.36 + i * s * 0.24
        d.line([px, cy - s / 2 - 6, px, cy - s / 2], fill=c, width=2)
        d.line([px, cy + s / 2, px, cy + s / 2 + 6], fill=c, width=2)
        py = cy - s * 0.36 + i * s * 0.24
        d.line([cx - s / 2 - 6, py, cx - s / 2, py], fill=c, width=2)
        d.line([cx + s / 2, py, cx + s / 2 + 6, py], fill=c, width=2)

SCENES = {"capitol": scene_capitol, "flags": scene_flags, "drone": scene_drone,
          "table": scene_table, "passport": scene_passport, "crate": scene_crate,
          "school": scene_school, "boat": scene_boat, "rain": scene_rain,
          "gavel": scene_gavel, "parliament": scene_parliament,
          "football": scene_football, "chip": scene_chip}

# ---------- story card ----------
def draw_card(d, x, y, w, h, s, big):
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=LINE, width=1)
    d.rectangle([x, y, x + w, y + 5], fill=s["color"])
    scene_h = 36 if big else 30
    sy = y + 5
    d.rectangle([x, y + 5, x + w, sy + scene_h], fill=(244, 244, 238))
    # number badge over the scene's top-left corner
    d.rectangle([x + 5, sy + 4, x + 25, sy + 24], fill=s["color"])
    d.text((x + 15, sy + 14), str(s["n"]), font=F(SANS_B, 12), fill=(255, 255, 255),
           anchor="mm")
    SCENES[s["scene"]](d, x + w - 78, sy + 3, 72, scene_h - 6, s["color"])
    ty = sy + scene_h + 4
    tag_f = F(SANS_B, 10 if big else 9)
    d.text((x + 7, ty), s["region"], font=tag_f, fill=INK)
    cred = s["cred"]
    cw = d.textlength(cred, font=tag_f)
    d.rectangle([x + w - cw - 11, ty - 1, x + w - 5, ty + 11], fill=CRED_COLOR[cred])
    d.text((x + w - cw - 8, ty + 5), cred, font=tag_f, fill=(255, 255, 255), anchor="lm")
    ty += 13 if big else 12
    title_f = F(SANS_B, 15 if big else 12)
    title_lines = fit_lines(s["title"], title_f, w - 14, d, 2)
    for ln in title_lines:
        d.text((x + 7, ty), ln, font=title_f, fill=INK)
        ty += 16 if big else 13
    summ_f = F(SANS, 11 if big else 10)
    summ_lines = fit_lines(s["summ"], summ_f, w - 14, d, 2 if big else 3)
    for ln in summ_lines:
        d.text((x + 7, ty), ln, font=summ_f, fill=(40, 40, 40))
        ty += 12 if big else 11
    why_f = F(SANS, 10 if big else 9)
    why_prefix = "WHY IT MATTERS: " if big else "WHY: "
    why_lines = fit_lines(why_prefix + s["why"], why_f, w - 14, d, 2)
    for ln in why_lines:
        d.text((x + 7, ty), ln, font=why_f, fill=(90, 40, 40))
        ty += 11 if big else 10
    src_f = F(SANS, 9 if big else 8)
    d.text((x + 7, y + h - 11), "Source: " + s["source"], font=src_f, fill=GRAY)

# ---------- world map ----------
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 62), (-60, 55), (-55, 47), (-70, 42), (-75, 35), (-80, 26),
     (-90, 21), (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 48),
     (-135, 58), (-155, 60), (-168, 66)],
    [(-80, 10), (-70, 12), (-60, 8), (-50, 0), (-35, -8), (-40, -20),
     (-48, -28), (-58, -35), (-65, -45), (-70, -52), (-73, -40), (-75, -20),
     (-80, -5), (-80, 10)],
    [(-10, 36), (-9, 43), (0, 44), (3, 48), (8, 54), (12, 56), (18, 56),
     (24, 60), (30, 62), (32, 70), (40, 68), (45, 60), (40, 50), (35, 45),
     (28, 41), (22, 38), (18, 40), (12, 44), (8, 44), (3, 43), (-2, 37),
     (-10, 36)],
    [(-6, 35), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12), (48, 11),
     (51, 2), (40, -10), (35, -18), (28, -26), (20, -35), (15, -28),
     (12, -18), (9, -1), (4, 6), (-8, 5), (-16, 12), (-17, 20), (-15, 28),
     (-10, 31), (-6, 35)],
    [(40, 68), (55, 72), (70, 73), (90, 75), (110, 76), (130, 72), (160, 70),
     (178, 66), (170, 60), (162, 55), (158, 50), (142, 45), (140, 40),
     (135, 35), (127, 35), (122, 30), (120, 25), (110, 20), (105, 10),
     (100, 8), (95, 15), (90, 22), (80, 20), (75, 10), (72, 20), (65, 25),
     (58, 26), (52, 28), (48, 30), (42, 38), (40, 45), (40, 55), (40, 68)],
    [(114, -22), (124, -15), (132, -12), (142, -11), (150, -22), (153, -28),
     (150, -37), (140, -38), (130, -32), (124, -33), (115, -35), (114, -22)],
]

def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 236, 242), outline=LINE, width=1)
    for poly in CONTINENTS:
        pts = [(x + (lon + 180) / 360 * w, y + (90 - lat) / 180 * h) for lon, lat in poly]
        d.polygon(pts, fill=(205, 205, 195), outline=(150, 150, 140))
    offs = {5: (13, -9), 6: (11, 9)}
    for n, name, lon, lat in PLACES:
        px = x + (lon + 180) / 360 * w
        py = y + (90 - lat) / 180 * h
        dx, dy = offs.get(n, (0, 0))
        px, py = px + dx, py + dy
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=(255, 255, 255), width=1)
        d.text((px, py), str(n), font=F(SANS_B, 9), fill=(255, 255, 255), anchor="mm")

# ---------- page ----------
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # top stats line
    stats_line = ("THE WORLD IN ONE DAY  \u00b7  43 STORIES  \u00b7  10 REGIONS  \u00b7  "
                  "14 FIELDS  \u00b7  ALL HAPPENED OR FIRST REPORTED ON THU 3 DEC 2026")
    d.text((W / 2, 16), stats_line, font=F(SANS_B, 13), fill=INK, anchor="mm")
    d.line([M, 28, W - M, 28], fill=INK, width=2)

    # date title + lead
    d.text((W / 2, 60), "Thursday 3 December 2026", font=F(SERIF_B, 52),
           fill=INK, anchor="mm")
    lead = ("Senate votes to open the Epstein files  \u00b7  Xi hosts Kim in Beijing  "
            "\u00b7  Kyiv hit as Russia refuses to yield")
    d.text((W / 2, 100), lead, font=F(SERIF, 19), fill=RED, anchor="mm")

    # six stat bars
    bx, by, bw, bh, gap = M, 122, 158, 62, 8.8
    bar_colors = [(31, 78, 121), (0, 77, 122), (122, 92, 0), (27, 94, 32),
                  (191, 54, 12), (55, 71, 79)]
    for i, (num, label) in enumerate(STATS):
        x = bx + i * (bw + gap)
        d.rectangle([x, by, x + bw, by + bh], fill=(255, 255, 255), outline=LINE, width=1)
        d.rectangle([x, by, x + bw, by + 3], fill=bar_colors[i])
        d.text((x + bw / 2, by + 20), num, font=F(SANS_B, 26), fill=INK, anchor="mm")
        lab_lines = fit_lines(label, F(SANS, 10), bw - 12, d, 2)
        ly = by + 38
        for ln in lab_lines:
            d.text((x + bw / 2, ly), ln, font=F(SANS, 10), fill=(60, 60, 60), anchor="ma")
            ly += 12

    # black UTC timeline strip
    ty, th = 192, 28
    d.rectangle([M, ty, W - M, ty + th], fill=INK)
    seg_w = CW / 4
    for i, (t, item) in enumerate(TIMELINE):
        x = M + i * seg_w + 8
        d.text((x, ty + 6), t, font=F(SANS_B, 10), fill=(255, 215, 0))
        it = item
        f = F(SANS, 10)
        while d.textlength(it, font=f) > seg_w - 16 and " " in it:
            it = it.rsplit(" ", 1)[0] + " ..."
        d.text((x, ty + 17), it, font=f, fill=(255, 255, 255))

    # story cards: 3 big, then 5 + 5 small
    cy, ch, cgap = 228, 150, 5
    big_w = (CW - 2 * 8) / 3
    for i in range(3):
        draw_card(d, M + i * (big_w + 8), cy, big_w, ch, STORIES[i], big=True)
    small_w = (CW - 4 * 6) / 5
    for r in range(2):
        for i in range(5):
            s = STORIES[3 + r * 5 + i]
            draw_card(d, M + i * (small_w + 6), cy + ch + cgap + r * (ch + cgap),
                      small_w, ch, s, big=False)

    # map section
    my = 694
    d.text((M, my), "WHERE IT HAPPENED", font=F(SANS_B, 14), fill=INK)
    d.text((M + 175, my + 1), "13 stories, 13 places - numbers match the cards",
           font=F(SANS, 11), fill=GRAY)
    draw_map(d, M, my + 20, 620, 88)
    lx = M + 620 + 14
    d.text((lx, my + 20), "PLACES", font=F(SANS_B, 10), fill=GRAY)
    leg_f = F(SANS, 10)
    for col in range(2):
        for row in range(7):
            idx = col * 7 + row
            if idx >= len(PLACES):
                break
            n, name, _, _ = PLACES[idx]
            yy = my + 36 + row * 12
            xx = lx + col * 178
            d.text((xx, yy), "%d  %s" % (n, name), font=leg_f, fill=INK)

    # ALSO ON section: 30 one-liners in 3 columns x 10 rows
    ay = 806
    d.text((M, ay), "ALSO ON THURSDAY 3 DECEMBER", font=F(SANS_B, 14), fill=INK)
    d.text((M + 285, ay + 1), "stories 14-43, one line each", font=F(SANS, 11), fill=GRAY)
    col_w = (CW - 2 * 8) / 3
    item_f = F(SANS, 9)
    cred_short = {"OFFICIAL": "OFF", "CONFIRMED": "CON", "REPORTED": "REP", "CLAIM": "CLM"}
    for col in range(3):
        for row in range(10):
            n, text, src, cred = ONE_LINERS[col * 10 + row]
            line = "%d. %s \u00b7 %s [%s]" % (n, text, src, cred_short[cred])
            if d.textlength(line, font=item_f) > col_w:
                WARNINGS.append("ONE-LINER TOO LONG: %r" % line)
            while d.textlength(line, font=item_f) > col_w and " " in text:
                text = text.rsplit(" ", 1)[0]
                line = "%d. %s... \u00b7 %s [%s]" % (n, text, src, cred_short[cred])
            d.text((M + col * (col_w + 8), ay + 22 + row * 13.8), line,
                   font=item_f, fill=(30, 30, 30))

    # DATE CHECK box
    dy = 968
    d.rectangle([M, dy, W - M, dy + 33], fill=(253, 240, 238),
                outline=RED, width=2)
    dc_f = F(SANS, 10)
    d.text((M + 8, dy + 5),
           "DATE CHECK \u2014 Every story above happened or was first reported on "
           "Thursday 3 December 2026. Markets are Dec 2 closes, reported Dec 3.",
           font=F(SANS_B, 10), fill=(140, 20, 20))
    d.text((M + 8, dy + 19),
           "Excluded: Hong Kong fire (3 Dec 2025; 2026 has only anniversary coverage)  "
           "\u00b7  Spain election (29 Nov)  \u00b7  Libertadores Cup final (28\u201329 Nov).",
           font=dc_f, fill=(140, 20, 20))

    # footer
    fy = 1006
    foot = ("HOW SURE:  OFFICIAL official record  \u00b7  CONFIRMED 2+ outlets  "
            "\u00b7  REPORTED single outlet  \u00b7  CLAIM unverified    |    "
            "\u2248 approx.  \u00b7  all scenes drawn, not photos")
    d.text((W / 2, fy), foot, font=F(SANS, 9), fill=GRAY, anchor="ma")

    img.save("entry.png", format="PNG")
    print("saved entry.png", img.size,
          hashlib.sha256(open("entry.png", "rb").read()).hexdigest())
    if WARNINGS:
        print("WARNINGS (%d):" % len(WARNINGS))
        for w in WARNINGS:
            print("  " + w)
    else:
        print("no truncation warnings")

if __name__ == "__main__":
    main()
