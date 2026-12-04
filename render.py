#!/usr/bin/env python3
"""Render the Friday 4 December 2026 world-news page, 1024x1024.

Reads sources.json next to this file and paints one cream broadsheet:
masthead, region strip, markets strip, UTC strip, three big features,
a ten-item grid, a numbers strip, a real landmass map with red pins,
two-column briefs and a red-framed DATE CHECK footer.

Stdlib plus Pillow for rendering. Deterministic: no clock, no random
input, no timestamps baked into the image, so two runs are byte
identical. Run `python3 render.py` to write entry.png, or
`python3 render.py --report` for the layout audit.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
CREAM = (250, 244, 224)
PAPER_EDGE = (232, 222, 196)
INK = (24, 24, 24)
RED = (198, 24, 24)
BLACK = (16, 16, 16)
WHITE = (255, 255, 255)
GREY = (96, 90, 78)
SEA = (214, 232, 238)
LAND = (196, 214, 168)
LAND_EDGE = (140, 165, 120)

# ---------------------------------------------------------------- landmass
# Simplified continent outlines, hand-plotted lon/lat pairs. Deliberately
# coarse: enough to make every continent recognisable at a glance.
NORTH_AMERICA = [(-168, 66), (-164, 60), (-158, 58), (-153, 58), (-146, 60),
    (-140, 60), (-135, 57), (-130, 54), (-126, 49), (-124, 42), (-120, 34),
    (-114, 29), (-110, 24), (-106, 21), (-100, 18), (-96, 16), (-93, 15),
    (-89, 14), (-85, 12), (-82, 9), (-79, 9), (-81, 12), (-84, 15),
    (-87, 16), (-89, 18), (-91, 19), (-90, 21), (-96, 19), (-97, 23),
    (-97, 26), (-94, 29), (-90, 29), (-86, 30), (-83, 30), (-81, 26),
    (-80, 31), (-77, 34), (-75, 37), (-74, 40), (-71, 42), (-69, 44),
    (-66, 44), (-61, 45), (-60, 47), (-56, 47), (-59, 50), (-61, 52),
    (-64, 55), (-67, 56), (-70, 58), (-74, 60), (-77, 62), (-82, 62),
    (-86, 66), (-90, 66), (-94, 68), (-99, 68), (-106, 68), (-113, 68),
    (-120, 69), (-128, 70), (-136, 69), (-144, 70), (-152, 70), (-160, 70),
    (-165, 68), (-168, 66)]
GREENLAND = [(-58, 64), (-52, 60), (-44, 60), (-40, 63), (-32, 68),
    (-24, 70), (-20, 74), (-25, 76), (-32, 78), (-45, 80), (-58, 78),
    (-62, 76), (-66, 72), (-64, 68), (-58, 64)]
SOUTH_AMERICA = [(-79, 9), (-77, 6), (-78, 2), (-80, -2), (-81, -5),
    (-79, -8), (-77, -12), (-74, -16), (-71, -19), (-70, -23), (-70, -28),
    (-71, -33), (-72, -38), (-73, -43), (-74, -48), (-73, -52), (-69, -54),
    (-66, -55), (-65, -50), (-63, -46), (-61, -41), (-58, -37), (-54, -34),
    (-51, -30), (-48, -27), (-44, -23), (-41, -22), (-39, -18), (-38, -14),
    (-35, -9), (-35, -6), (-38, -4), (-41, -3), (-44, -2), (-48, 0),
    (-51, 2), (-54, 5), (-57, 6), (-60, 8), (-63, 10), (-67, 11),
    (-70, 12), (-74, 11), (-76, 10), (-79, 9)]
AFRICA = [(-6, 35), (-10, 31), (-14, 28), (-16, 24), (-17, 20), (-17, 15),
    (-15, 11), (-13, 8), (-9, 6), (-5, 5), (0, 5), (4, 6), (7, 4),
    (9, 4), (12, 2), (13, -2), (12, -5), (13, -9), (12, -13), (13, -17),
    (14, -21), (15, -26), (17, -29), (19, -33), (22, -35), (27, -34),
    (31, -29), (33, -27), (36, -24), (39, -21), (40, -17), (41, -13),
    (41, -9), (41, -4), (44, -1), (48, 0), (51, 2), (51, 6), (51, 11),
    (48, 11), (44, 12), (41, 14), (39, 16), (38, 19), (36, 22), (34, 26),
    (33, 29), (31, 31), (27, 32), (22, 33), (17, 33), (11, 34), (10, 37),
    (5, 37), (0, 36), (-6, 35)]
MADAGASCAR = [(44, -13), (48, -15), (50, -17), (50, -21), (47, -25),
    (44, -25), (43, -20), (43, -15), (44, -13)]
EURASIA = [(-10, 36), (-9, 38), (-9, 42), (-4, 44), (-2, 44), (-1, 46),
    (-4, 48), (-2, 49), (0, 50), (2, 51), (4, 53), (7, 54), (8, 56),
    (8, 58), (10, 59), (6, 61), (6, 62), (10, 64), (13, 66), (17, 69),
    (21, 70), (25, 71), (29, 71), (32, 70), (35, 68), (40, 68), (44, 68),
    (48, 68), (52, 68), (56, 69), (60, 69), (64, 70), (68, 71), (72, 72),
    (76, 72), (80, 73), (84, 74), (89, 75), (94, 76), (99, 76), (104, 77),
    (109, 76), (113, 74), (118, 73), (123, 73), (128, 72), (133, 72),
    (138, 72), (143, 72), (148, 71), (153, 70), (158, 69), (162, 68),
    (166, 66), (170, 66), (174, 65), (178, 65), (178, 62), (173, 61),
    (168, 60), (163, 60), (159, 58), (157, 54), (156, 51), (152, 57),
    (148, 59), (143, 59), (141, 55), (141, 50), (140, 45), (137, 43),
    (133, 42), (130, 42), (127, 40), (126, 38), (124, 39), (121, 38),
    (120, 34), (122, 31), (121, 28), (118, 25), (114, 22), (110, 20),
    (108, 18), (106, 15), (104, 10), (102, 8), (100, 7), (98, 9),
    (97, 13), (95, 16), (93, 18), (91, 22), (89, 22), (87, 21),
    (85, 19), (82, 17), (80, 15), (78, 9), (76, 9), (74, 13), (72, 19),
    (70, 21), (67, 23), (65, 25), (62, 25), (58, 25), (57, 26), (54, 27),
    (52, 28), (50, 29), (48, 30), (48, 27), (50, 26), (52, 25), (55, 24),
    (57, 23), (59, 22), (59, 20), (57, 18), (55, 17), (52, 16), (49, 14),
    (46, 13), (44, 13), (43, 12), (42, 14), (40, 15), (39, 19), (38, 22),
    (38, 25), (36, 28), (35, 29), (34, 30), (34, 33), (36, 36), (33, 36),
    (30, 36), (27, 37), (24, 37), (22, 37), (19, 39), (16, 39), (12, 41),
    (9, 42), (7, 44), (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 36),
    (-10, 36)]
BRITAIN = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53),
    (1, 51), (-3, 50), (-5, 50)]
JAPAN = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (140, 39),
    (141, 41), (143, 42), (145, 44), (143, 44), (141, 42), (139, 38),
    (137, 36), (134, 34), (131, 33), (130, 31)]
AUSTRALIA = [(113, -22), (114, -28), (115, -32), (118, -35), (124, -33),
    (129, -32), (132, -32), (136, -35), (138, -35), (140, -38), (145, -38),
    (150, -37), (153, -32), (153, -27), (151, -24), (148, -20), (146, -19),
    (143, -15), (142, -11), (137, -12), (135, -15), (132, -12), (130, -13),
    (126, -14), (122, -17), (118, -20), (113, -22)]
NEW_ZEALAND = [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38),
    (178, -37), (175, -40), (172, -42), (168, -46), (167, -45)]
INDONESIA = [(95, 5), (100, 0), (105, -5), (110, -7), (114, -8), (118, -9),
    (120, -9), (119, -5), (122, -1), (124, 1), (120, 1), (117, 0),
    (112, -2), (108, -3), (104, -3), (100, -1), (97, 3), (95, 5)]
ICELAND = [(-22, 64), (-18, 63), (-14, 64), (-16, 66), (-20, 66), (-24, 65),
    (-22, 64)]
LANDMASSES = [NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, MADAGASCAR,
              EURASIA, BRITAIN, JAPAN, AUSTRALIA, NEW_ZEALAND, INDONESIA,
              ICELAND]

# Small tricolour flag chips for the briefs: country -> (top, mid, bottom).
FLAGS = {
    "United Arab Emirates": ("#00732f", "#ffffff", "#000000"),
    "Sudan": ("#d21034", "#ffffff", "#007229"),
    "Ethiopia": ("#078930", "#fcdd09", "#da121a"),
    "Nepal": ("#dc143c", "#ffffff", "#003893"),
    "Switzerland": ("#ff0000", "#ffffff", "#ff0000"),
    "Peru": ("#d91023", "#ffffff", "#d91023"),
    "Norway": ("#ba0c2f", "#ffffff", "#00205b"),
    "Russia": ("#ffffff", "#0039a6", "#d52b1e"),
    "Ecuador": ("#ffdd00", "#034ea2", "#ed0000"),
    "South Korea": ("#ffffff", "#cd2e3a", "#0047a0"),
    "Germany": ("#000000", "#dd0000", "#ffce00"),
    "United States": ("#b22234", "#ffffff", "#3c3b6e"),
    "United Kingdom": ("#012169", "#ffffff", "#c8102e"),
    "Bangladesh": ("#006a4e", "#f42a41", "#006a4e"),
    "Indonesia": ("#ff0000", "#ffffff", "#ff0000"),
    "Sweden": ("#006aa7", "#fecc02", "#006aa7"),
    "Spain": ("#aa151b", "#f1bf00", "#aa151b"),
    "Morocco": ("#c1272d", "#ffffff", "#006233"),
    "Italy": ("#009246", "#ffffff", "#ce2b37"),
    "Syria": ("#ce1126", "#ffffff", "#007a3d"),
    "China": ("#de2910", "#ffde00", "#de2910"),
    "Myanmar": ("#fecb00", "#34b233", "#ea2839"),
    "Mexico": ("#006847", "#ffffff", "#ce1126"),
    "Turkey": ("#e30a17", "#ffffff", "#e30a17"),
    "Mauritania": ("#00a651", "#ffffff", "#d21034"),
    "Israel": ("#ffffff", "#0038b8", "#ffffff"),
    "Palestine": ("#000000", "#ffffff", "#007a3d"),
    "Lebanon": ("#ed1c24", "#ffffff", "#00a651"),
    "Belgium": ("#000000", "#fdda24", "#ef3340"),
    "India": ("#ff9933", "#ffffff", "#138808"),
}
REGION_COLORS = {"Asia": "#b9770e", "Europe": "#1f618d", "Middle East": "#7d3c98",
                 "Africa": "#117864", "North America": "#922b21",
                 "South America": "#2e86c1", "Global": "#5d6d7e"}

# ---------------------------------------------------------------- fonts
from PIL import Image, ImageDraw, ImageFont


def _font(name, size, bold=False, serif=False):
    cands = []
    if serif:
        cands = ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"]
    elif bold:
        cands = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
    else:
        cands = ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for path in cands:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default(size=size)


class Fonts:
    def __init__(self):
        self.mast = _font("m", 30, bold=True, serif=True)
        self.date = _font("d", 21, bold=True, serif=True)
        self.h1 = _font("h", 15, bold=True)
        self.h2 = _font("h", 12, bold=True)
        self.body = _font("b", 11)
        self.small = _font("s", 10)
        self.tiny = _font("t", 9, bold=True)
        self.num = _font("n", 26, bold=True)
        self.numsm = _font("n", 15, bold=True)
        self.brief = _font("br", 13)
        self.brief_b = _font("br", 13, bold=True)
        self.strip = _font("st", 10, bold=True)
        self.pin = _font("p", 10, bold=True)


F = Fonts()


def tw(text, font, width):
    """Greedy word wrap; returns list of lines fitting `width` px."""
    words = text.split()
    if not words:
        return [""]
    lines, cur = [], words[0]
    for word in words[1:]:
        trial = cur + " " + word
        if font.getlength(trial) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines


def hexcol(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# ---------------------------------------------------------------- scenes
def scene_bg(draw, box, fill):
    draw.rectangle(box, fill=fill, outline=(200, 190, 160), width=1)


def callout(draw, x, y, text, font, fg=WHITE, bg=RED):
    w = font.getlength(text) + 12
    h = font.getbbox(text)[3] - font.getbbox(text)[1] + 10
    draw.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=bg)
    draw.text((x + 6, y + 5), text, font=font, fill=fg)
    return w, h


def paint_scene(draw, n, box):
    """Draw one small vector scene with its data inside the picture."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = x0 + w // 2, y0 + h // 2
    if n == 1:  # bitcoin plunge: falling line chart
        scene_bg(draw, box, (20, 34, 56))
        pts = [(x0 + 8 + i * (w - 16) // 6,
                y0 + 14 + v) for i, v in enumerate([0, 8, 6, 22, 30, 44, 58])]
        draw.line(pts, fill=(255, 210, 60), width=3)
        for px, py in pts:
            draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 210, 60))
        draw.text((x0 + 8, y0 + h - 24), "BTC  $52,920", font=F.small,
                  fill=(255, 255, 255))
        callout(draw, x1 - 78, y0 + 8, "-13%", F.numsm)
    elif n == 2:  # armoured train into Beijing
        scene_bg(draw, box, (122, 32, 32))
        draw.rectangle([x0, y0 + h - 26, x1, y0 + h - 20], fill=(60, 60, 60))
        for i in range(5):
            draw.rectangle([x0 + 14 + i * 34, cy - 14, x0 + 42 + i * 34, cy + 12],
                           fill=(30, 30, 30), outline=(255, 210, 60))
            draw.rectangle([x0 + 19 + i * 34, cy - 8, x0 + 37 + i * 34, cy + 2],
                           fill=(255, 210, 60))
        draw.polygon([(x0 + 12, cy - 14), (x0 + 2, cy + 4), (x0 + 12, cy + 12)],
                     fill=(30, 30, 30))
        draw.text((x0 + 10, y0 + 6), "BEIJING  •  SUMMIT", font=F.tiny,
                  fill=(255, 255, 255))
        callout(draw, x1 - 118, y0 + h - 30, "1st STATE VISIT", F.tiny,
                bg=(20, 20, 20))
    elif n == 3:  # mountain road bus
        scene_bg(draw, box, (52, 78, 52))
        draw.polygon([(x0, y1), (x0 + w // 2, y0 + 10), (x1, y1)],
                     fill=(90, 110, 70))
        draw.line([(x0 + 10, y1 - 8), (x0 + w // 2, y0 + 16),
                   (x1 - 30, y1 - 8)], fill=(230, 220, 180), width=4)
        draw.rectangle([x0 + w // 2 - 4, y0 + 34, x0 + w // 2 + 26, y0 + 52],
                       fill=(200, 60, 40))
        draw.rectangle([x0 + w // 2 + 2, y0 + 38, x0 + w // 2 + 20, y0 + 44],
                       fill=(255, 220, 120))
        callout(draw, x1 - 52, y0 + 8, "24", F.numsm)
    elif n in (4, 5):  # quakes: seismograph
        scene_bg(draw, box, (44, 44, 44))
        mag = "6.8" if n == 4 else "5.5"
        pts = []
        for i in range(25):
            px = x0 + 8 + i * (w - 16) // 24
            py = cy + (0 if i % 5 else (14 if i % 10 else -16))
            pts.append((px, py))
        draw.line(pts, fill=(255, 120, 60), width=2)
        draw.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], outline=WHITE, width=2)
        draw.text((cx - 15, cy - 9), mag, font=F.numsm, fill=WHITE)
        draw.text((x0 + 8, y0 + 6), "MAGNITUDE", font=F.tiny, fill=(200, 200, 200))
    elif n == 6:  # capsized boat
        scene_bg(draw, box, (28, 80, 110))
        for i in range(3):
            yy = y0 + h - 26 + i * 8
            draw.arc([x0 + 6, yy - 6, x1 - 6, yy + 10], 0, 180, fill=WHITE, width=2)
        draw.polygon([(cx - 30, cy + 6), (cx + 30, cy + 6), (cx + 18, cy - 8),
                      (cx - 18, cy - 8)], fill=(150, 60, 40))
        draw.ellipse([x1 - 34, y0 + 8, x1 - 14, y0 + 28], outline=(255, 210, 60),
                     width=3)
        draw.text((x0 + 8, y0 + 6), "ATLANTIC ROUTE", font=F.tiny, fill=WHITE)
    elif n == 7:  # stabilisation force
        scene_bg(draw, box, (30, 90, 70))
        for i, xx in enumerate((cx - 44, cx - 8, cx + 28)):
            draw.arc([xx, cy - 20, xx + 26, cy + 2], 0, 180, fill=(220, 220, 220))
            draw.rectangle([xx, cy, xx + 26, cy + 4], fill=(220, 220, 220))
        draw.text((x0 + 8, y0 + 6), "GAZA  •  FORCE", font=F.tiny, fill=WHITE)
        callout(draw, x1 - 66, y0 + h - 28, "APPROVED", F.tiny, bg=(20, 60, 30))
    elif n == 8:  # churches on fire
        scene_bg(draw, box, (70, 40, 30))
        draw.rectangle([cx - 26, cy - 6, cx + 26, cy + 18], fill=(210, 200, 170))
        draw.polygon([(cx - 26, cy - 6), (cx, cy - 26), (cx + 26, cy - 6)],
                     fill=(180, 60, 40))
        draw.rectangle([cx - 3, cy - 34, cx + 3, cy - 24], fill=(210, 200, 170))
        draw.polygon([(cx + 8, cy - 14), (cx + 16, cy - 2), (cx + 2, cy - 2)],
                     fill=(255, 170, 40))
        draw.polygon([(cx + 9, cy - 8), (cx + 14, cy - 1), (cx + 4, cy - 1)],
                     fill=(255, 220, 90))
        draw.text((x0 + 8, y0 + 6), "WEST BANK", font=F.tiny, fill=WHITE)
    elif n == 9:  # UN report: scales
        scene_bg(draw, box, (40, 70, 110))
        draw.line([(cx, cy - 22), (cx, cy + 20)], fill=WHITE, width=3)
        draw.line([(cx - 26, cy - 22), (cx + 26, cy - 22)], fill=WHITE, width=3)
        draw.line([(cx - 26, cy - 22), (cx - 34, cy - 2)], fill=WHITE, width=2)
        draw.line([(cx - 26, cy - 22), (cx - 18, cy - 2)], fill=WHITE, width=2)
        draw.arc([cx - 36, cy - 6, cx - 16, cy + 8], 0, 180, fill=WHITE, width=2)
        draw.line([(cx + 26, cy - 22), (cx + 18, cy - 2)], fill=WHITE, width=2)
        draw.line([(cx + 26, cy - 22), (cx + 34, cy - 2)], fill=WHITE, width=2)
        draw.arc([cx + 16, cy - 6, cx + 36, cy + 8], 0, 180, fill=WHITE, width=2)
        draw.text((x0 + 8, y0 + 6), "UN REPORT", font=F.tiny, fill=WHITE)
    elif n == 10:  # NATO warning
        scene_bg(draw, box, (30, 50, 90))
        draw.polygon([(cx, cy - 24), (cx + 22, cy + 16), (cx - 22, cy + 16)],
                     outline=(255, 210, 60), width=3)
        draw.text((cx - 3, cy - 8), "!", font=F.numsm, fill=(255, 210, 60))
        draw.text((x0 + 8, y0 + 6), "NATO  •  BRUSSELS", font=F.tiny, fill=WHITE)
    elif n == 11:  # football scoreboard
        scene_bg(draw, box, (20, 90, 50))
        draw.rectangle([x0 + 10, y0 + 8, x1 - 10, y0 + 30], fill=BLACK)
        draw.text((x0 + 16, y0 + 12), "NEW 2-1 MUN", font=F.tiny, fill=WHITE)
        draw.ellipse([cx - 14, cy - 2, cx + 14, cy + 26], outline=WHITE, width=2)
        draw.line([(cx - 14, cy + 12), (cx + 14, cy + 12)], fill=WHITE, width=2)
        callout(draw, x1 - 66, y0 + h - 26, "95'", F.numsm)
    elif n == 12:  # senate chip hearing
        scene_bg(draw, box, (50, 50, 70))
        draw.rectangle([cx - 26, cy - 18, cx + 26, cy + 18], fill=(30, 30, 30),
                       outline=(255, 210, 60), width=2)
        for i in range(3):
            for j in range(3):
                draw.rectangle([cx - 14 + i * 11, cy - 14 + j * 11,
                                cx - 6 + i * 11, cy - 6 + j * 11],
                               fill=(255, 210, 60))
        draw.text((x0 + 8, y0 + 6), "SENATE  •  CHIPS", font=F.tiny, fill=WHITE)
        callout(draw, x1 - 64, y0 + h - 26, "-3%", F.numsm)
    elif n == 13:  # parliament bills
        scene_bg(draw, box, (120, 70, 20))
        draw.polygon([(cx - 30, cy + 4), (cx, cy - 22), (cx + 30, cy + 4)],
                     fill=(230, 220, 180))
        draw.rectangle([cx - 34, cy + 4, cx + 34, cy + 16], fill=(230, 220, 180))
        for i, xx in enumerate((x0 + 12, cx - 8, x1 - 34)):
            draw.text((xx, y0 + h - 22), "✓", font=F.numsm, fill=(120, 220, 120))
        draw.text((x0 + 8, y0 + 6), "3 BILLS PASSED", font=F.tiny, fill=WHITE)
    else:
        scene_bg(draw, box, (90, 90, 90))


def mini_flag(draw, x, y, country):
    top, mid, bot = FLAGS.get(country, ("#888888", "#ffffff", "#888888"))
    draw.rectangle([x, y, x + 16, y + 11], outline=(120, 110, 90))
    draw.rectangle([x + 1, y + 1, x + 15, y + 4], fill=hexcol(top))
    draw.rectangle([x + 1, y + 5, x + 15, y + 7], fill=hexcol(mid))
    draw.rectangle([x + 1, y + 8, x + 15, y + 10], fill=hexcol(bot))


def certainty_chip(draw, x, y, label):
    colors = {"CONFIRMED": (21, 105, 45), "OFFICIAL": (31, 97, 141),
              "REPORTED": (125, 90, 8), "CLAIM": (146, 43, 33)}
    bg = colors.get(label, (90, 90, 90))
    w = F.tiny.getlength(label) + 10
    draw.rounded_rectangle([x, y, x + w, y + 13], radius=3, fill=bg)
    draw.text((x + 5, y + 2), label, font=F.tiny, fill=WHITE)
    return w


# ---------------------------------------------------------------- map
MAP = (16, 588, 600, 750)
PIN_NUDGE = {1: (-10, 8), 5: (-16, -10), 8: (26, -18), 9: (24, 16),
             12: (14, -12)}


def project(lon, lat):
    x0, y0, x1, y1 = MAP
    x = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
    y = y0 + (84.0 - lat) / 142.0 * (y1 - y0)
    return x, y


def paint_map(draw, stories):
    x0, y0, x1, y1 = MAP
    draw.rectangle([x0, y0, x1, y1], fill=SEA, outline=(180, 175, 150))
    for poly in LANDMASSES:
        pts = [project(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    _, ey = project(0, 0)
    draw.line([(x0, ey), (x1, ey)], fill=(190, 205, 210), width=1)
    pins = {s["n"]: s for s in stories if s["tier"] in (1, 2)}
    for n, s in sorted(pins.items()):
        tx, ty = project(s["lon"], s["lat"])
        dx, dy = PIN_NUDGE.get(n, (0, 0))
        px, py = tx + dx, ty + dy
        if (dx, dy) != (0, 0):
            draw.line([(tx, ty), (px, py)], fill=RED, width=1)
            draw.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=RED)
        draw.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED,
                     outline=WHITE, width=1)
        label = str(n)
        lw = F.pin.getlength(label)
        draw.text((px - lw / 2, py - 7), label, font=F.pin, fill=WHITE)


def paint_legend(draw, stories):
    x = 620
    draw.text((x, 590), "Pins are numbered 1-13 in story order.",
              font=F.small, fill=GREY)
    pins = [s for s in stories if s["tier"] in (1, 2)]
    cols = [pins[:7], pins[7:]]
    for ci, col in enumerate(cols):
        cx = x + ci * 196
        for ri, s in enumerate(col):
            yy = 612 + ri * 13
            num = str(s["n"])
            draw.text((cx, yy), num, font=F.brief_b, fill=RED)
            nx = cx + F.brief_b.getlength(num) + 5
            draw.text((nx, yy), s["country"], font=F.brief_b,
                      fill=hexcol(s["color"]))
            px = nx + F.brief_b.getlength(s["country"]) + 5
            draw.text((px, yy), s["place"], font=F.brief, fill=INK)
    draw.text((x, 716), "HOW SURE:  CONFIRMED = 2+ outlets  •  OFFICIAL = on record",
              font=F.small, fill=INK)
    draw.text((x, 732), "REPORTED = one wire or local outlet  •  CLAIM = one side's claim",
              font=F.small, fill=INK)


# ---------------------------------------------------------------- page
def fit_one(draw, text, font, width):
    """Shorten text at a word boundary with an ellipsis to fit width."""
    if font.getlength(text) <= width:
        return text
    words = text.split()
    out = ""
    for word in words:
        trial = (out + " " + word).strip()
        if font.getlength(trial + " …") <= width:
            out = trial
        else:
            break
    return (out + " …") if out else text[:12] + " …"


def paint_page(data):
    img = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(img)
    stories = sorted(data["stories"], key=lambda s: s["n"])
    feats = [s for s in stories if s["tier"] == 1]
    grid = [s for s in stories if s["tier"] == 2]
    briefs = [s for s in stories if s["tier"] == 3]

    # masthead y 0-60
    draw.rectangle([0, 0, W, 60], fill=BLACK)
    draw.text((16, 12), "THE WORLD IN ONE DAY", font=F.mast, fill=WHITE)
    date = "FRIDAY 4 DECEMBER 2026"
    draw.text((W - 16 - F.date.getlength(date), 16), date, font=F.date,
              fill=(255, 210, 60))

    # region strip y 60-82
    counts = {}
    for s in stories:
        counts[s["region"]] = counts.get(s["region"], 0) + 1
    order = ["Asia", "Europe", "Middle East", "Africa", "North America",
             "South America", "Global"]
    rx = 16
    draw.text((rx, 66), "REGIONS", font=F.tiny, fill=GREY)
    rx += 58
    for reg in order:
        c = counts.get(reg, 0)
        if not c:
            continue
        col = hexcol(REGION_COLORS[reg])
        draw.ellipse([rx, 68, rx + 10, 78], fill=col)
        label = "%s %d" % (reg.upper(), c)
        draw.text((rx + 14, 66), label, font=F.strip, fill=INK)
        rx += 14 + F.strip.getlength(label) + 18
    draw.text((W - 16 - F.small.getlength("36 stories  •  7 regions"), 66),
              "36 stories  •  7 regions", font=F.small, fill=GREY)

    # markets strip y 82-120, two rows of four
    draw.rectangle([0, 82, W, 120], fill=(24, 24, 24))
    draw.text((16, 88), "MARKETS", font=F.tiny, fill=(255, 210, 60))
    draw.text((16, 104), "3 DEC CLOSE", font=F.tiny, fill=(160, 160, 160))
    markets = data["markets"]
    for ri, row in enumerate((markets[:4], markets[4:])):
        mx = 110
        my = 86 + ri * 16
        for m in row:
            up = m["change"].startswith("+")
            arrow = "▲" if up else "▼"
            col = (110, 220, 130) if up else (255, 120, 110)
            draw.text((mx, my), m["label"], font=F.small, fill=(200, 200, 200))
            vx = mx + F.small.getlength(m["label"] + " ")
            draw.text((vx, my), m["value"], font=F.small, fill=WHITE)
            cx = vx + F.small.getlength(m["value"] + " ")
            draw.text((cx, my), arrow + m["change"], font=F.small, fill=col)
            mx += 228

    # UTC strip y 120-138
    stamps = [("00:58", "BTC $52,920"), ("06:00", "Nikkei 61,610"),
              ("12:47", "BTC low $51,378"), ("16:35", "FTSE record"),
              ("21:00", "Wall St close"), ("21:50", "Late goals")]
    ux = 16
    draw.text((ux, 124), "THE DAY IN UTC", font=F.tiny, fill=GREY)
    ux += 96
    for t, label in stamps:
        draw.text((ux, 124), t, font=F.strip, fill=RED)
        ux += F.strip.getlength(t) + 4
        draw.text((ux, 124), label, font=F.small, fill=INK)
        ux += F.small.getlength(label) + 22

    # features 1-3, y 138-332
    for i, s in enumerate(feats):
        fx = 16 + i * 334
        fw = 322
        paint_scene(draw, s["n"], (fx, 138, fx + fw, 228))
        y = 234
        num = str(s["n"])
        draw.text((fx, y), num, font=F.h1, fill=RED)
        hx = fx + F.h1.getlength(num) + 6
        for line in tw(s["headline"], F.h1, fw - 22):
            draw.text((hx, y), line, font=F.h1, fill=INK)
            y += 18
        y += 2
        for line in tw(s["summary"], F.body, fw):
            draw.text((fx, y), line, font=F.body, fill=(60, 56, 48))
            y += 14
        cw = certainty_chip(draw, fx, 316, s["certainty"])
        draw.text((fx + cw + 8, 317),
                  "%s  •  %s UTC" % (s["country"], s["utc"]),
                  font=F.small, fill=GREY)

    # numbers strip y 332-392
    numbers = [("-13%", (198, 24, 24), "BITCOIN'S DAY-ONE PLUNGE"),
               ("24", (146, 43, 33), "MYANMAR BUS CRASH DEATHS"),
               ("6.8", (125, 90, 8), "MEXICO QUAKE MAGNITUDE"),
               ("$2.8B", (21, 105, 45), "UN HUNGER APPEAL"),
               ("3,915", (31, 97, 141), "NEPAL FLOOD DEAD TOLL"),
               ("10,927", (125, 90, 8), "FTSE RECORD CLOSE")]
    draw.rectangle([0, 332, W, 392], fill=(255, 250, 235), outline=PAPER_EDGE)
    draw.text((16, 338), "THE DAY IN NUMBERS", font=F.tiny, fill=GREY)
    cw = (W - 32) / 6
    for i, (num, col, label) in enumerate(numbers):
        cx = 16 + i * cw
        draw.text((cx, 352), num, font=F.num, fill=col)
        draw.text((cx, 382), fit_one(draw, label, F.tiny, cw - 8),
                  font=F.tiny, fill=INK)

    # grid 4-13, two rows of 86
    gw = 192
    for i, s in enumerate(grid):
        col, row = i % 5, i // 5
        gx = 16 + col * 200
        gy = 392 + row * 86
        paint_scene(draw, s["n"], (gx, gy, gx + gw, gy + 32))
        draw.ellipse([gx + 2, gy + 18, gx + 18, gy + 34], fill=RED)
        num = str(s["n"])
        lw = F.pin.getlength(num)
        draw.text((gx + 10 - lw / 2, gy + 22), num, font=F.pin, fill=WHITE)
        y = gy + 36
        for line in tw(s["headline"], F.h2, gw)[:2]:
            draw.text((gx, y), line, font=F.h2, fill=INK)
            y += 13
        draw.text((gx, y), fit_one(draw, s["summary"], F.small, gw),
                  font=F.small, fill=(60, 56, 48))
        y += 13
        certainty_chip(draw, gx, y, s["certainty"])

    # map section
    draw.text((16, 568), "WHERE IT HAPPENED", font=F.h1, fill=INK)
    paint_map(draw, stories)
    paint_legend(draw, stories)

    # briefs
    draw.text((16, 758), "ALSO ON FRIDAY", font=F.h1, fill=INK)
    draw.text((W - 16 - F.small.getlength("Briefs 14-36  •  one line each"),
               760), "Briefs 14-36  •  one line each", font=F.small, fill=GREY)
    cols = [briefs[:12], briefs[12:]]
    for ci, col in enumerate(cols):
        bx = 16 + ci * 496
        for ri, s in enumerate(col):
            yy = 780 + ri * 14
            num = str(s["n"])
            draw.text((bx, yy), num, font=F.brief_b, fill=RED)
            nx = bx + F.brief_b.getlength(num) + 5
            mini_flag(draw, nx, yy + 1, s["country"])
            cx = nx + 20
            draw.text((cx, yy), s["country"], font=F.brief_b,
                      fill=hexcol(s["color"]))
            sx = cx + F.brief_b.getlength(s["country"]) + 5
            rest = s["summary"]
            for prefix in ("The " + s["country"] + " ",
                           s["country"] + " ", s["country"] + "'s "):
                if rest.startswith(prefix):
                    rest = rest[len(prefix):]
                    rest = rest[0].upper() + rest[1:]
                    break
            rest = "— " + rest
            draw.text((sx, yy), fit_one(draw, rest, F.brief, bx + 488 - sx),
                      font=F.brief, fill=INK)

    # date check footer
    draw.rectangle([12, 956, W - 12, 1020], outline=RED, width=3)
    draw.text((24, 964), "DATE CHECK", font=F.h1, fill=RED)
    dc = ("Every story on this page is dated Friday 4 December 2026. "
          "Left out because they belong to other days: the 7.5 Alaska "
          "earthquake (30 Nov), the Kyiv opera-house strike (2 Dec), and "
          "the August Nepal floods as an event (Aug 2026 — only the 4 Dec "
          "declaration of the missing dead is counted).")
    y = 984
    for line in tw(dc, F.body, W - 48):
        draw.text((24, y), line, font=F.body, fill=INK)
        y += 13
    return img


def audit(data):
    """Layout audit: counts, fit checks, pin bounds. Returns warnings."""
    warns = []
    stories = data["stories"]
    if len(stories) != 36:
        warns.append("story count %d != 36" % len(stories))
    tiers = {t: sum(1 for s in stories if s["tier"] == t) for t in (1, 2, 3)}
    if tiers != {1: 3, 2: 10, 3: 23}:
        warns.append("tier split %s" % tiers)
    nums = [s["n"] for s in stories]
    if nums != list(range(1, 37)):
        warns.append("numbering gap %s" % nums)
    for s in stories:
        if s["certainty"] not in ("CONFIRMED", "OFFICIAL", "REPORTED", "CLAIM"):
            warns.append("story %d bad certainty" % s["n"])
        if s["tier"] in (1, 2):
            x, y = project(s["lon"], s["lat"])
            if not (MAP[0] <= x <= MAP[2] and MAP[1] <= y <= MAP[3]):
                warns.append("story %d pin outside map" % s["n"])
    for s in stories:
        if s["tier"] == 1 and len(tw(s["headline"], F.h1, 300)) > 2:
            warns.append("feature %d headline wraps past 2 lines" % s["n"])
        if s["tier"] == 2 and len(tw(s["headline"], F.h2, 192)) > 2:
            warns.append("grid %d headline wraps past 2 lines" % s["n"])
    return warns


def main():
    with open(os.path.join(HERE, "sources.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    img = paint_page(data)
    out = os.path.join(HERE, "entry.png")
    img.save(out, format="PNG")
    digest = hashlib.sha256(open(out, "rb").read()).hexdigest()
    print("wrote %s sha256=%s" % (out, digest))
    if "--report" in sys.argv:
        warns = audit(data)
        print("stories=%d regions=%d" % (
            len(data["stories"]),
            len({s["region"] for s in data["stories"]})))
        print("markets=%d" % len(data["markets"]))
        print("warnings=%d" % len(warns))
        for w in warns:
            print("  WARN " + w)
        print("sha256=%s" % digest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
