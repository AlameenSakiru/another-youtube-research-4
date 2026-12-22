"""Covers for the long videos: python3 thumbs.py <folder> [name ...]   (1280x720 JPEG, under 2 MB)

Each video gets three different ideas, not three colours of one idea, so a test between them teaches something.
Rules: at most four words, one subject, readable at 168 pixels wide, nothing important bottom right (the length sits there)."""
import sys
from pathlib import Path

import cv2

import night
import still
from film import *
from night import GOLD, great_circle
from videos.stop_spinning import big_ben, day, eiffel, sea
from videos.walk_every_country import NORTH_SEA, PACIFIC, ROUTE, droplet, everyone, lit_codes

DAY = Film("thumbs-day", size=(1920, 1080), count_start=("last", 0.0, 0.5))
NIGHT = Film("thumbs-night", size=(1920, 1080), theme="night")
ALL = {}


def cover(film=DAY, level=0):
    def deco(fn):
        film.scene("[1.0]", level=[(0, level)], hud=False)(fn)
        ALL[fn.__name__] = (film, film.scenes[-1])
        return fn
    return deco


def words(s, lines, x, y, size, align="l", gap=0.86, outline=None):
    for i, (t, c) in enumerate(lines):
        s.pen.text(t, x, y + i * size * gap, size, c, HEAD, align, shadow=0.95, outline=size * 0.10 if outline is None else outline)


def arrow(s, x0, y0, x1, y1, color=WHITE, w=22, head=62):
    p, a = s.pen, math.atan2(y1 - y0, x1 - x0)
    tip = (x1, y1)
    wing = [(x1 - head * math.cos(a + d), y1 - head * math.sin(a + d)) for d in (0.55, -0.55)]
    stem = (x1 - head * 0.75 * math.cos(a), y1 - head * 0.75 * math.sin(a))
    for c, k, g in ((INK, 14, 10), (color, 0, 0)):
        p.line([(x0, y0), stem], c, w + k)
        p.poly([[tip, wing[0], wing[1]]], c)
        if g:
            p.line([tip, wing[0], wing[1], tip], c, g * 1.6)


def walker(s, x, y, h, color=WHITE):
    """A person mid-stride, feet at (x, y)."""
    p, u = s.pen, h / 100
    for c, k in ((INK, 9), (color, 0)):
        p.circle(x + 4 * u, y - 91 * u, (8 * u) + k * 0.5, c)
        for a, b, w in (((3, 78), (0, 46), 15), ((0, 46), (13, 25), 10), ((13, 25), (12, 2), 9), ((0, 46), (-9, 24), 10), ((-9, 24), (-22, 5), 9), ((3, 74), (18, 56), 7), ((3, 74), (-12, 57), 7)):
            p.line([(x + a[0] * u, y - a[1] * u), (x + b[0] * u, y - b[1] * u)], c, w * u + k)


# ------------------------------------------------------------------ 1. walk to every country
@cover(level=-4614)
def walk_a(s):
    s.globe((0, dict(lon=-32, lat=12, r=0.60, cx=0.66, cy=0.53)), lit=everyone(s, 0.0))
    s.pen.side(0, 1150, 0.75, 0.0)
    words(s, [("WALK", WHITE), ("THERE?", ORANGE)], 60, 500, 330)
    x, y = s.at(-33, 4)
    walker(s, x, y, 400)


@cover(level=-4614)
def walk_b(s):
    s.fly(PACIFIC, (0, cam(179.35, -8.95, 560, 30, -40)), lit={})
    x, y = s.at(179.2, -8.52)
    s.pen.shade(0, 420, 0.75, 0)
    words(s, [("COUNTRY 195", WHITE)], 960, 250, 250, "c")
    s.pen.circle(x, y, 118, ORANGE, stroke=16)
    s.pen.flag("TV", x + 180, y - 100, 250)


@cover(level=-38)
def walk_c(s):
    s.fly(NORTH_SEA, (0, cam(-0.6, 53.4, 1500, 66, -2)), lit=lit_codes(["GB"], 0.55))
    s.route(ROUTE["london"], 1.0, w=16)
    s.pen.shade(0, 520, 0.72, 0)
    words(s, [("NOT AN ISLAND", WHITE)], 960, 250, 270, "c")


# ------------------------------------------------------------------ 2. new year
@cover(NIGHT, level=510)
def year_a(s):
    night.globe(s, (0, dict(lon=66, lat=22, r=0.62, cx=0.5, cy=0.54)))
    for x, t, c, al in ((60, "2026", "#C9D6E8", "l"), (1860, "2027", GOLD, "r")):
        words(s, [(t, c)], x, 640, 330, al, outline=34)


@cover(NIGHT, level=850)
def year_b(s):
    night.globe(s, (0, dict(lon=-40, lat=24, r=0.80, cx=0.76, cy=0.56)))
    s.pen.side(0, 1500, 0.92, 0.0)
    p = s.pen
    p.rect(90, 170, 560, 700, "#0B1320", 0.5, 44, blur=30)
    p.rect(90, 160, 560, 700, WHITE, 1, 44)
    p.rect(90, 160, 560, 190, ORANGE, 1, 44)
    p.rect(90, 280, 560, 70, ORANGE, 1)
    p.text("JANUARY", 370, 300, 130, WHITE, HEAD, "c", shadow=0)
    p.text("1", 370, 780, 500, INK, HEAD, "c", shadow=0)
    words(s, [("50", GOLD), ("HOURS?", WHITE)], 720, 560, 380)


@cover(NIGHT, level=1446)
def year_c(s):
    night.globe(s, (0, dict(lon=-171.35, lat=-13.75, r=11.0, cy=0.5)))
    from videos.shorts import outline
    outline(s, "WS", GOLD)
    outline(s, "AS", "#5FD7E6")
    p = s.pen
    (xa, ya), (xb, yb) = s.at(-172.1, -13.65), s.at(-170.7, -14.3)
    p.shade(0, 470, 0.8, 0)
    words(s, [("125 KM = 1 DAY", WHITE)], 960, 235, 240, "c")
    for x, y, t, d, c in ((xa, ya, "FRI", "1", GOLD), (xb, yb, "THU", "31", "#5FD7E6")):
        x, y = (400, 690) if t == "FRI" else (1470, 740)
        p.rect(x - 200, y - 215, 400, 460, INK, 0.6, 40, blur=24)
        p.rect(x - 200, y - 230, 400, 460, WHITE, 1, 40)
        p.rect(x - 200, y - 230, 400, 140, c, 1, 40)
        p.rect(x - 200, y - 140, 400, 50, c, 1)
        p.text(t, x, y - 112, 124, INK, HEAD, "c", shadow=0)
        p.text(d, x, y + 190, 330, INK, HEAD, "c", shadow=0)


# ------------------------------------------------------------------ 3. earth stops spinning
@cover(level=0.0)
def spin_a(s):
    still.globe(s, (0, dict(lon=-12, lat=4, r=0.62, cx=0.64, cy=0.52)))
    s.pen.side(0, 1000, 0.7, 0.0)
    words(s, [("NO", WHITE), ("SPIN", ORANGE)], 70, 500, 400)
    g = s._globe
    for d in (-1, 1):
        arrow(s, g["x"] - 40, g["y"] + d * 120, g["x"] - 40, g["y"] + d * 450, "#A9E9F2", 38, 110)


@cover(level=day(24.25))
def spin_b(s):
    s.blank("#0A1830")
    p = s.pen
    for i in range(90):
        a = i / 89
        p.rect(0, 1080 * a, 1920, 13, "#" + "".join(f"{round(c * (1 - a) + d * a):02x}" for c, d in zip((18, 40, 78), (118, 158, 190))))
    k, y0 = 11.6, 1130
    for x, w, h in ((30, 150, 26), (200, 120, 34), (1120, 150, 30), (1290, 190, 24), (1500, 130, 36), (1650, 230, 25)):
        p.rect(x, y0 - h * k, w, h * k, "#22334F")
    big_ben(s, 560, y0, k)
    y = y0 - 72 * k
    sea(s, 0, 1920, y, 1080, 0.55, "#127AA6")
    words(s, [("+15 MIN", WHITE), ("PER DAY", YELLOW)], 800, 560, 330)


@cover(level=0.0)
def spin_c(s):
    s.blank("#0B1320")
    p = s.pen
    for i in range(120):
        a = i / 119
        p.rect(0, 110 + 870 * a, 1920, 9, "#" + "".join(f"{round(c * (1 - a) + d * a):02x}" for c, d in zip((36, 160, 200), (5, 22, 60))))
    p.poly([[(x, 116 + 9 * math.sin(x / 80)) for x in range(0, 1930, 20)] + [(1920, 0), (0, 0)]], "#9CC9E8")
    p.rect(0, 975, 1920, 110, "#33261F")
    ridge = [(-520, 0), (-400, 0.16), (-330, 0.13), (-232, 0.42), (-176, 0.40), (-88, 0.78), (-55, 0.76), (0, 1.0), (42, 0.86), (75, 0.88), (158, 0.55), (214, 0.58), (307, 0.27), (372, 0.30), (520, 0)]
    h, cx = 600, 640
    p.poly([[(cx + x, 980 - v * h) for x, v in ridge]], "#66768A")
    p.poly([[(cx + x, 980 - v * h) for x, v in ((-88, 0.78), (-55, 0.76), (0, 1.0), (42, 0.86), (75, 0.88), (55, 0.80), (20, 0.83), (-6, 0.77), (-37, 0.72))]], "#F2F7FA")
    p.text("EVEREST", cx, 860, 120, WHITE, HEAD, "c", shadow=0.8)
    arrow(s, cx, 260, cx, 372, YELLOW, 20, 60)
    arrow(s, cx, 260, cx, 128, YELLOW, 20, 60)
    words(s, [("4 KM", YELLOW), ("UNDER", WHITE)], 1060, 480, 330)


if __name__ == "__main__":
    dst = Path(sys.argv[1])
    dst.mkdir(parents=True, exist_ok=True)
    for name, (film, sc) in ALL.items():
        if len(sys.argv) > 2 and name not in sys.argv[2:]:
            continue
        film.timeline
        im = cv2.cvtColor(film.frame(sc.start + 0.5), cv2.COLOR_RGBA2BGR)
        im = cv2.resize(im, (1280, 720), interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(dst / f"{name}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 93])
        print(name, f"{(dst / f'{name}.jpg').stat().st_size / 1e3:.0f} kB")
