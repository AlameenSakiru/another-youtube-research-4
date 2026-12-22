"""We Flooded Every Place Where Nobody Lives."""
import json as _json
from functools import lru_cache

from film import *
import empty
from empty import Film, counter, raised, water
from sound import Score

F = Film("05-nobody-lives-here", "We Flooded Every Place Where Nobody Lives",
         music=Score(tempo=88, chords=[[43, 58, 62, 65, 69], [39, 58, 62, 65, 67], [46, 57, 62, 65, 69], [41, 57, 60, 65, 67], [43, 58, 62, 65, 70], [36, 58, 60, 63, 67], [39, 55, 58, 62, 65], [38, 57, 60, 62, 66]],
                     lead="glass", pattern=(0, 2, 4, 3, 1, 3, 2, 4), groove="half", bright=1350, seed="crumbs"))
F.sub = (1040, 1060)

FARM = ((-21.3, 64.3, -18.1, 63.4, 10), dict(exaggeration=2.6))
ICE = ((-25.5, 67.4, -12.5, 62.6, 8), dict(exaggeration=9))
SAHARA = ((-24, 41, 46, 6, 6), dict(exaggeration=14))
TENERE = ((7.0, 21.5, 17.5, 15.0, 8), dict(exaggeration=9))
NILE = ((20, 35, 40, 18, 8), dict(exaggeration=9))
STEPPE = ((78, 57, 129, 36, 6), dict(exaggeration=12))
SIBERIA = ((48, 76, 150, 42, 6), dict(exaggeration=14))
CANADA = ((-150, 77, -45, 30, 6), dict(exaggeration=14))
ALERT = ((-92, 83.7, -48, 78.8, 6), dict(exaggeration=5))
CHINA = ((68, 57, 142, 12, 6), dict(exaggeration=12))
AMAZON = ((-79, 12, -42, -15, 7), dict(exaggeration=12))
OZ = ((108, -6, 159, -47, 6), dict(exaggeration=14))
ALPS = ((-12, 60.5, 20, 40, 7), dict(exaggeration=10))
JAVA = ((101, 1, 119, -13, 8), dict(exaggeration=8))
KULON = ((104.4, -6.1, 106.6, -7.5, 10), dict(exaggeration=4))
LONE = ((134.6, -24.6, 138.0, -26.8, 9), dict(exaggeration=6))
ALASKA = ((-176, 73, -124, 50, 6), dict(exaggeration=14))
NEVADA = ((-122.5, 43.5, -109, 32, 8), dict(exaggeration=8))
USA = ((-130, 53, -62, 21, 6), dict(exaggeration=14))
GANGES = ((60, 40, 104, 3, 6), dict(exaggeration=36))
WALL = ((22, 34, 40, 20, 7), dict(exaggeration=13))
FARMER, HERMIT = (-19.707, 63.881), (136.317, -25.707)
MINE, YOURS = "#B6C46B", "#1F86B2"


def G(lon, lat, r=0.46, **k):
    return dict(lon=lon, lat=lat, r=r, **k)


def flood(s, a=1.0, wet=True):
    counter(s, empty.land_left(getattr(s, "front", 0.0)), a, wet=wet)


def house(p, x, y, k=1.0, a=1.0):
    p.poly([[(x - 30 * k, y - 26 * k), (x, y - 58 * k), (x + 30 * k, y - 26 * k)]], ORANGE, a)
    p.rect(x - 22 * k, y - 28 * k, 44 * k, 30 * k, WHITE, a)
    p.rect(x - 7 * k, y - 18 * k, 14 * k, 20 * k, INK, a)


def tag(s, text, x, y, start, end=None, size=64, color=WHITE, align="c"):
    """A label with a dark plate, for facts that sit on the map."""
    a = s.rise(start, 0.35) * (1 - smooth(s.since(end) / 0.3) if end is not None else 1)
    if a > 0:
        s.pen.plate(x, y, text, size, INK, color, 0.86 * a if a < 1 else 0.9, align, (22, 14))


def label(s, lon, lat, text, start, end=None, size=58, color=WHITE, dx=0, dy=0, sub=None):
    """Plain words lying next to a place."""
    a = s.rise(start, 0.4) * (1 - smooth(s.since(end) / 0.3) if end is not None else 1)
    x, y = s.at(lon, lat)
    if a > 0 and math.isfinite(x):
        s.pen.text(text, x + dx, y + dy, size, color, HEAD, "c", a, shadow=1.0, outline=size * 0.10)
        if sub:
            s.pen.text(sub, x + dx, y + dy + size * 0.72, size * 0.56, SAND, TEXT, "c", a, shadow=1.0, outline=5)


# ------------------------------------------------------------------ hook
@F.scene("""
This is Earth, after the sea took every place where nobody lives.
Half of all the land is gone. And not one single person got wet.
Russia is a pile of crumbs. Canada is mostly missing. And the biggest country in the world is suddenly a different one.
So let's flood the planet, and see what's left of your country.
""", hud=lambda s: flood(s, 1 - s.key((1.95, 0), (2.1, 1))), sfx=[("rush", 0, dict(dur=3.8)), ("hit", 1), ("whoosh", 2), ("whoosh", "Canada"), ("swell", 3)], music=[(0, 1.0), (2, 1.6), (3, 2.2)], tail=0.15)
def hook(s):
    s.front = water(s.key((0.0, 0.30), (0.86, 1.0)) if s.bt < 3 else 1 - s.key((3.0, 0), (3.75, 1)))
    empty.globe(s, (0, G(26, 22, 0.50)), (1, G(42, 34, 0.52)), (1.9, G(62, 44, 0.60)), (s.on("crumbs"), G(92, 58, 0.78)), (s.on("Canada"), G(110, 58, 0.72)),
                (s.on("missing"), G(262, 58, 0.74)), (s.on("biggest"), G(280, 40, 0.50)), (3, G(330, 24, 0.46)), (4, G(376, 20, 0.46)), front=s.front, quiet=0.0)
    s.big("NEW NUMBER ONE: ?", 200, "different", 2.99, size=130)


# ------------------------------------------------------------------ the rule
@F.scene("""
Here's the rule. We cut all the land on Earth into four million hexagons, each one about six kilometres wide.
If at least one person lives in a hexagon, it stays. One farmer is enough.
If nobody does, the sea takes it.
So this is Iceland before. And this is Iceland after. The biggest glacier in the country is now its biggest lake.
""", sfx=[("whoosh", 0), ("tick", "hexagons"), ("bell", "farmer"), ("drain", 2), ("rush", "after", dict(dur=2.4))], music=[(0, 1.0), (2, 1.5), (3, 2.0)], tail=0.5)
def rule(s):
    p = s.pen
    if s.bt < 3:
        sink = s.key((2.15, 0), (2.8, 1))
        empty.fly(s, FARM, (0, cam(-19.55, 63.96, 150, 50, -14)), (1, cam(-19.66, 63.90, 62, 44, -4)), (3, cam(-19.70, 63.885, 40, 42, 8)), front=14 * (1 - sink) ** 2 if sink < 1 else 0, gold=0.0, cap=60)
        p = s.pen
        a = s.rise("hexagons", 0.9)
        empty.net(s, (-20.9, 63.45, -18.5, 64.3), 0.75 * a, w=3)
        s.big("4,000,000 HEXAGONS", 190, "million", s.on("six"), size=150)
        x, y = s.at(*FARMER)
        if s.bt < 1.1:
            L, R = s.at(FARMER[0] - 0.066, FARMER[1]), s.at(FARMER[0] + 0.066, FARMER[1])
            b = s.window("six", 1.0)
            p.line([L, R], ORANGE, 7, b)
            for q in (L, R):
                p.line([(q[0], q[1] - 18), (q[0], q[1] + 18)], ORANGE, 7, b)
            p.text("6 KM", (L[0] + R[0]) / 2, L[1] - 28, 74, WHITE, HEAD, "c", b, shadow=1)
        b = s.rise(1.05, 0.4)
        if b > 0:
            ring, pop, far, mid = empty.hexagons(-20.9, 63.45, -18.5, 64.3)
            i = int(np.argmin(np.hypot((mid[:, 0] - FARMER[0]) * 0.44, mid[:, 1] - FARMER[1])))
            q = s._proj(ring[i, :, 0], ring[i, :, 1], None)
            p.poly([q], MINE, 0.35 * b)
            p.line(q, MINE, 8, b)
            house(p, x, y + 6, 1.15, b)
            p.text("1 PERSON", x, y + 78, 60, WHITE, HEAD, "c", s.rise(1.3, 0.4), shadow=1)
            for j in np.nonzero(pop < 1)[0]:
                u, v = s.at(*mid[j])
                e = s.rise(1.98, 0.35)
                if math.isfinite(u) and 120 < u < s.W - 120 and 200 < v < 820:
                    p.text("NOBODY", u, v + 16, 46, SAND, HEAD, "c", e, shadow=1)
        return
    u = s.key((s.on("after") - 0.03, 0), (s.on("glacier"), 1))
    empty.fly(s, ICE, (3, cam(-18.7, 65.05, 640, 54, 0)), (4, cam(-17.7, 64.75, 500, 48, 10)), front=60 * (1 - u) ** 2.2 if u < 1 else 0, gold=0.35)
    s.big("BEFORE", 170, "before", s.on("after"), size=150)
    s.big("AFTER", 170, "after", "biggest", size=150, color=TEAL)
    s.pin(-16.8, 64.42, "VATNAJÖKULL", s.on("glacier"), side="t", size=62)


# ------------------------------------------------------------------ the flood
@F.scene("""
Now do that everywhere. We start with the loneliest places on Earth, and stop when the water reaches the first house.
Antarctica goes first. All of it. Nobody lives there for good.
Then the ice of Greenland, and the far north.
Then the Sahara, and Arabia, and the middle of Australia.
And when it stops, half of all the land on the planet is under water.
Number of people who had to move? Zero.
And there's still a whole football pitch left, for every person on Earth.
""", hud=lambda s: flood(s, s.rise(0.45, 0.6), wet=s.bt > 4.95), sfx=[("drone", 0), ("rush", 1, dict(dur=3.5)), ("rush", 2, dict(dur=3.5)), ("rush", 3, dict(dur=4.5)), ("stop", "stops"), ("hit", "Zero")], music=[(0, 0.8), (1, 1.8), (4, 0.6), (5, 1.2), (6, 1.8)], tail=0.7)
def deluge(s):
    g, n, d, r, o = (s.on(w) for w in ("Greenland", "north", "Sahara", "Arabia", "Australia"))
    s.front = water(s.key((0.95, 0.0), (1.92, 0.095), (g - 0.05, 0.10), (n + 0.1, 0.19), (3.0, 0.20), (d + 0.1, 0.25), (r + 0.05, 0.31), (o, 0.36), (4.0, 0.46), (4.8, 1.0)))
    empty.globe(s, (0, G(16, 12, 0.45)), (0.5, G(10, -10, 0.45)), (0.97, G(0, -80, 0.50)), (1.88, G(24, -76, 0.52)), (g, G(-42, 66, 0.52)), (n + 0.06, G(-60, 80, 0.54)), (d + 0.02, G(12, 24, 0.56)), (r + 0.02, G(36, 22, 0.56)),
                (o + 0.04, G(134, -24, 0.56)), (4.1, G(128, -8, 0.48)), (4.8, G(72, 34, 0.45)), (6, G(30, 26, 0.45)), (7, G(4, 24, 0.47)), front=s.front, gold=0.55)
    s.big("1.2 PITCHES EACH", 200, "football", size=130, x=1240)


# ------------------------------------------------------------------ desert islands
@F.scene("""
The Sahara is now a sea, about the size of Australia. And the oases are what they always looked like. Islands.
This one is Fachi, in Niger. A bit more than two thousand people live here.
The next town is four days away, by camel. Well. Now by boat.
""", sfx=[("sea", 0), ("whoosh", 1), ("wind", 1.2), ("bell", "boat")], music=[(0, 1.4), (1, 0.8), (2, 1.0)], tail=0.6)
def oases(s):
    if s.bt < 1:
        empty.fly(s, SAHARA, (0, cam(11, 21.5, 5200, 58, 0)), (1, cam(12.5, 20.0, 2500, 48, -8)), gold=0.4)
        s.big("A SEA OF 7.7 MILLION KM²", 190, "size", 0.985, size=120)
        return
    empty.fly(s, TENERE, (1, cam(12.0, 18.5, 640, 46, -14)), (2, cam(11.8, 18.25, 300, 38, -20)), (3, cam(12.3, 18.35, 340, 42, -6)), gold=0.2)
    s.pin(11.57, 18.10, "FACHI", 1.02, side="t", size=76)
    s.big("2,300 PEOPLE", 190, "thousand", 1.97, size=130)
    s.pin(12.92, 18.69, "BILMA", 2.05, side="t", size=70)
    s.route([(11.62, 18.13), (12.2, 18.46), (12.86, 18.68)], s.key((2.1, 0), (s.on("camel"), 1)), dash=(26, 20), w=8)
    s.big("4 DAYS BY CAMEL", 190, "four", s.on("Well"), size=130)
    s.big("NOW BY BOAT", 190, "boat", size=140, color=TEAL)


@F.scene("""
Next door, Egypt turns inside out. The river is now the land, and the land is now the water.
A hundred and twelve million people live here. And ninety-five percent of them, on less than four percent of the country.
""", sfx=[("whoosh", 0), ("sea", 0.5), ("boom", "ninety")], music=[(0, 1.3), (1, 1.8)])
def egypt(s):
    empty.fly(s, NILE, (0, cam(28.6, 27.0, 1500, 56, 22)), (1, cam(31.0, 28.6, 880, 42, 14)), (2, cam(31.6, 25.6, 760, 42, -16)), gold=0.75)
    s.pin(31.24, 30.05, "CAIRO", 0.35, side="t", size=60, end=1.75)
    s.big("95% OF THE PEOPLE", 330, "ninety", size=112, x=470)
    s.big("ON 4% OF THE LAND", 440, "four", size=112, x=470, color=YELLOW)


@F.scene("""
Mongolia is the opposite. No other country has so few people per square kilometre.
But many of them are herders, spread out over all of it. So there's somebody almost everywhere.
Egypt loses seventy-eight percent of its land. Mongolia, only forty-two.
It isn't about how many people you have. It's about how far apart they live.
""", sfx=[("wind", 0), ("tick", 1), ("hit", 2), ("hit", "forty")], music=[(0, 1.2), (2, 1.5), (3, 2.0)])
def mongolia(s):
    if s.bt < 2:
        empty.fly(s, STEPPE, (0, cam(103.5, 45.5, 3100, 56, 0)), (1, cam(104, 46.6, 2100, 50, -10)), (2, cam(101, 47.2, 1500, 44, 8)), gold=0.5)
        empty.lines(s, _border("Mongolia"), WHITE, 5, 0.85 * s.rise(0.1, 0.8))
        s.pin(106.9, 47.92, "ULAANBAATAR", 0.3, side="t", size=54)
        s.big("2 PEOPLE PER KM²", 190, "few", 0.985, size=130)
        return
    empty.globe(s, (2, G(66, 34, 0.56)), (4, G(72, 36, 0.60)), gold=0.4, quiet=0.0)
    p = s.pen
    p.fade(0.55 * s.rise(2.0, 0.4), INK)
    for i, (code, name, ppl, loss, w) in enumerate((("EG", "EGYPT", "112 MILLION PEOPLE", 78, "seventy"), ("MN", "MONGOLIA", "3.5 MILLION PEOPLE", 42, "forty"))):
        a, x = s.rise(2.02 + 0.1 * i, 0.4), 330 + i * 720
        p.flag(code, x, 190, 200, a)
        p.text(name, x + 230, 268, 100, WHITE, HEAD, a=a)
        p.text(ppl, x + 232, 326, 44, SAND, TEXT, a=a)
        b = s.rise(w, 0.7)
        n = 100
        for j in range(n):
            c, r = j % 14, j // 14
            u, v = x + 22 + c * 40 + (20 if r % 2 else 0), 420 + r * 35
            gone = j >= n - loss
            f = clamp(b * 1.6 - (j - (n - loss)) / loss * 0.6) if gone else 0
            h = [(u + 20 * math.cos(math.radians(k * 60 + 30)), v + 20 * math.sin(math.radians(k * 60 + 30))) for k in range(6)]
            p.poly([h], YOURS if f > 0.5 else MINE, a * (0.5 if f > 0.5 else 1))
        p.text(f"−{loss * b:.0f}%", x + 280, 790, 150, ORANGE if i == 0 else WHITE, HEAD, "c", s.rise(w, 0.3), shadow=0.9)


# ------------------------------------------------------------------ the giants
@F.scene("""
Now for the giants. Russia loses three quarters of its land. What's left is about the size of the European Union.
And look at these chains of islands. That's the Ob. That's the {Yenisei|Yeni-say}. And that's the Lena.
In Siberia, the river is the road. So that's where the towns are.
Everywhere else, a river is a blue line through green land. Here, it's a green line through a blue sea.
""", sfx=[("boom", 0), ("rush", "loses", dict(dur=3.0)), ("tick", "Ob"), ("tick", "Yenisei"), ("tick", "Lena"), ("whoosh", 2)], music=[(0, 1.6), (1, 1.2), (3, 1.9)])
def russia(s):
    u = s.key((s.on("loses") - 0.02, 0.0), (s.on("Whats"), 1))
    empty.fly(s, SIBERIA, (0, cam(93, 60, 5600, 58, 0)), (1, cam(88, 62, 3600, 52, 0)), (2, cam(98, 63, 3600, 52, 6)), (3, cam(118, 61.5, 2300, 46, 14)), (4, cam(121, 61, 1900, 42, 20)), front=water(0.05 + 0.95 * u), gold=0.35)
    s.big("−76%", 210, "three", s.on("Whats"), size=190, color=ORANGE)
    for name, word, lon, lat, end in (("Ob", "Ob", 66.0, 61.9, 2.5), ("Yenisei", "Yenisei", 92.6, 64.4, 2.5), ("Lena", "Lena", 124.6, 61.7, None)):
        a = s.rise(word, 0.7) * (1 - s.key((2.2, 0), (2.5, 1)) if end else 1)
        empty.rivers(s, name, 0.85 * a)
        label(s, lon, lat, name.upper(), word, end, 84)


@F.scene("""
Canada loses even more. Eighty-one percent.
The north is called Nunavut. It's bigger than Mexico. It had fifty-one thousand hexagons. It has a hundred and fifty-four.
One of them is Alert, the most northern place on Earth where people live all year. The nearest village is seven hundred kilometres away.
And everybody else is pressed up against the American border, as if they're trying to stay warm.
""", sfx=[("rush", 0, dict(dur=2.6)), ("hit", "Eighty"), ("stop", "hundred"), ("wind", 2), ("whoosh", 3)], music=[(0, 1.6), (1, 1.0), (2, 0.8), (3, 1.8)])
def canada(s):
    if 2 <= s.bt < 3:
        empty.fly(s, ALERT, (2, cam(-66, 81.9, 520, 54, 0)), (3, cam(-63.5, 82.25, 260, 44, 12)), gold=0.3)
        s.pin(-62.35, 82.5, "ALERT", 2.05, side="t", size=70)
        s.big("NEAREST VILLAGE: 700 KM", 200, "seven", 2.99, size=130)
        return
    u = s.key((0.0, 0), (0.75, 1))
    empty.fly(s, CANADA, (0, cam(-96, 58, 5600, 60, 0)), (1, cam(-94, 64, 4300, 56, 0)), (2, cam(-92, 66, 3300, 52, 0)), (3, cam(-95, 56, 4000, 54, 0)), (4, cam(-97, 51.0, 3300, 52, 0)), front=water(0.05 + 0.95 * u), gold=0.6)
    s.big("−81%", 210, "Eighty", 0.98, size=190, color=ORANGE)
    label(s, -94, 66.5, "NUNAVUT", "Nunavut", "had", 96)
    s.big("51,265 HEXAGONS", 200, "fifty", s.on("hundred"), size=140)
    s.big("154 LEFT", 200, "hundred", 1.985, size=170, color=ORANGE)


@F.scene("""
China breaks in two. In 1935, a geographer called {Hu Huanyong|Hoo Hwan-yong} drew one straight line across the map. He said, nearly everyone lives on this side of it.
Ninety years later, ninety-four percent still do.
And now you don't even need the line. You can just follow the beach.
""", sfx=[("whoosh", 0), ("tick", "drew"), ("bell", 1), ("sea", 2)], music=[(0, 1.2), (1, 1.6), (2, 2.0)])
def china(s):
    u = s.key((0.0, 0), (0.45, 1))
    empty.fly(s, CHINA, (0, cam(104, 34.5, 5000, 60, 0)), (1, cam(107, 35.5, 4200, 56, 0)), (3, cam(106, 35, 3300, 50, -10)), front=water(0.05 + 0.95 * u), gold=0.75)
    A, B = (127.5, 50.24), (98.49, 25.02)
    q = np.linspace(0, 1, 60)
    X = lambda lo, la: np.array([math.cos(math.radians(la)) * math.cos(math.radians(lo)), math.cos(math.radians(la)) * math.sin(math.radians(lo)), math.sin(math.radians(la))])
    v = X(*A)[None] * (1 - q[:, None]) + X(*B)[None] * q[:, None]
    line = np.stack([np.degrees(np.arctan2(v[:, 1], v[:, 0])), np.degrees(np.arctan2(v[:, 2], np.hypot(v[:, 0], v[:, 1])))], 1)
    s.route(line, s.key((s.on("drew"), 0), (s.on("map"), 1)), color=ORANGE, w=9, head=False, a=1 - 0.75 * s.key((2.2, 0), (2.5, 1)))
    s.big("6%", 420, "ninety", 2.3, size=170, x=640, color=SAND)
    s.big("94%", 560, "ninety", 2.3, size=210, x=1320)
    s.big("OF THE PEOPLE", 630, "ninety", 2.3, size=64, x=1320, color=SAND)


@F.scene("""
In the Amazon, it's the rivers again. If you want to know where the water used to be, just look for the land.
And Suriname and Guyana lose eighty percent each. Nearly everyone lives by the coast. Behind them, it was only forest.
""", sfx=[("whoosh", 0), ("sea", 0.4)], music=[(0, 1.3), (1, 1.5)])
def amazon(s):
    empty.fly(s, AMAZON, (0, cam(-66, -3.6, 2100, 50, -10)), (1, cam(-59, -2.4, 1900, 48, 0)), (1.5, cam(-57.5, 3.6, 1300, 46, 8)), (2, cam(-57, 4.4, 1100, 44, 12)), gold=0.5)
    s.pin(-60.0, -3.1, "MANAUS", 0.25, side="t", size=56, end=1.1)
    empty.rivers(s, "Amazon", 0.8 * s.window("where", 1.15, 0.6))
    s.pin(-55.2, 5.85, "PARAMARIBO", "Suriname", side="t", size=54)
    s.pin(-58.16, 6.8, "GEORGETOWN", "Guyana", side="t", size=54)
    s.big("−80%", 560, "eighty", size=190, color=ORANGE)


@F.scene("""
Australia breaks into thousands of pieces. One big island in the east. A small one around Perth. And in between, dots.
Each of those dots can be a single house. On this map, almost a hundred thousand hexagons are only here because of one person. And a quarter of them are in Australia.
If that person moves to the city, the island sinks.
""", sfx=[("rush", 0, dict(dur=2.6)), ("bell", "single"), ("drain", "sinks")], music=[(0, 1.5), (1, 1.0), (2, 0.5)], tail=0.8)
def australia(s):
    if s.bt < 2:
        u = s.key((0.0, 0), (0.4, 1))
        empty.fly(s, OZ, (0, cam(134, -27.5, 5000, 62, 0)), (1, cam(133, -26.5, 4000, 58, 0)), (2, cam(136.0, -25.6, 1100, 46, 8)), front=water(0.05 + 0.95 * u), gold=0.5)
        s.pin(151.2, -33.87, "SYDNEY", "big", side="l", size=54, end=1.3)
        s.pin(115.86, -31.95, "PERTH", "Perth", side="r", size=54, end=1.3)
        s.big("98,179 HEXAGONS", 200, "hundred", 1.985, size=130)
        s.big("WITH ONE PERSON", 310, "because", 1.985, size=110, color=YELLOW)
        return
    empty.fly(s, LONE, (2, cam(HERMIT[0], HERMIT[1] + 0.02, 120, 46, 6)), (3, cam(HERMIT[0], HERMIT[1] + 0.01, 52, 38, -8)), gold=0)
    p, (x, y) = s.pen, s.at(*HERMIT)
    ring, pop, far, mid = empty.hexagons(135.9, -26.1, 136.7, -25.3)
    q = ring[int(np.argmin(np.hypot(mid[:, 0] - HERMIT[0], mid[:, 1] - HERMIT[1])))]
    u = s.key(("sinks", 0), (s.on("sinks") + 0.12, 1))
    v = s.key(("moves", 0), (s.on("island#2"), 1))
    if u > 0:
        c = s._proj(q[:, 0], q[:, 1], None)
        p.poly([c], "#43BFCD", u)
        p.line(c, "#D9FBF6", 7, u * (1 - 0.7 * u))
    if v < 1:
        house(p, x + 900 * v ** 2, y + 14 - 90 * math.sin(math.pi * min(v * 1.2, 1)) * (v > 0), 2.0, 1 - smooth(v * 3 - 2))
    s.big("1 PERSON", 200, 2.03, s.on("moves"), size=150)
    s.big("0 PEOPLE", 200, "island#2", size=150, color=ORANGE)


# ------------------------------------------------------------------ the full ones
@F.scene("""
And then there are the countries that hardly notice.
Germany has almost eleven thousand hexagons. Two of them are empty. And both of those are in the middle of a lake.
Mainland France? Also two. Also water.
Britain loses thirty-one. Most of them are in Scotland. Four are a lake in Northern Ireland. And in England? Not a single one.
""", sfx=[("whoosh", 0), ("tick", "Two"), ("stop", "lake"), ("tick", 2), ("whoosh", 3), ("bell", "Not#2")], music=[(0, 1.4), (1, 0.9), (3, 1.3)], tail=0.4)
def full(s):
    empty.fly(s, ALPS, (0, cam(8, 49.4, 1900, 54, 0)), (1, cam(9.8, 49.6, 1200, 50, 0)), (s.on("lake"), cam(9.5, 47.62, 190, 44, 0)), (2, cam(9.5, 47.6, 170, 42, 0)), (2.5, cam(4.8, 45.1, 950, 50, 0)), (2.95, cam(4.6, 45.2, 930, 50, 0)),
              (s.on("Most"), cam(-3.6, 55.9, 900, 50, 0)), (s.on("Four"), cam(-5.2, 55.0, 560, 46, 0)), (s.on("England"), cam(-1.6, 52.9, 800, 50, 0)), (4, cam(-1.5, 52.7, 760, 50, 0)), gold=0.6)
    s.big("10,959 HEXAGONS", 190, "eleven", s.on("Two"), size=130)
    s.big("2 EMPTY", 190, "Two", 1.985, size=170, color=ORANGE)
    s.pin(9.45, 47.6, "LAKE CONSTANCE", "lake", side="t", size=64, end=1.99)
    s.pin(6.41, 46.4, "LAKE GENEVA", 2.45, side="t", size=54, end=2.99)
    s.pin(4.56, 43.51, "CAMARGUE", 2.6, side="t", size=54, end=2.99)
    s.big("31 EMPTY", 190, "thirty", s.on("England"), size=150, color=ORANGE)
    s.pin(-6.43, 54.6, "LOUGH NEAGH", "Four", side="t", size=60, end=s.on("England"))
    s.big("ENGLAND: 0", 190, "Not#2", size=170, color=YELLOW)


@F.scene("""
Java, in Indonesia, has a hundred and fifty million people, and three thousand eight hundred hexagons. Only thirteen are empty.
Thirteen. Remember that number. We'll come back to it.
""", sfx=[("whoosh", 0), ("tick", "thirteen"), ("hit", 1)], music=[(0, 1.3), (1, 0.4)], tail=0.5)
def java(s):
    empty.fly(s, JAVA, (0, cam(110.2, -7.0, 1500, 56, 0)), (1, cam(109.9, -7.1, 1250, 52, 0)), (2, cam(109.7, -7.1, 1200, 52, 0)), gold=0.8)
    spots(s, s.rise("thirteen", 0.6), ORANGE)
    s.big("150 MILLION PEOPLE", 190, "fifty", s.on("thirteen"), size=130)
    s.big("13 EMPTY", 190, "thirteen", 0.985, size=160, color=ORANGE)
    s.big("REMEMBER: 13", 190, 1.0, size=180, color=YELLOW)


def spots(s, a, color):
    """Rings around the thirteen empty hexagons of Java."""
    if a <= 0:
        return
    ring, pop, far, mid = empty.hexagons(105.05, -8.9, 114.65, -5.85)
    for n, (lo, la) in zip(pop, mid):
        if n < 1 and not (lo > 114.42 and la < -8.05):
            x, y = s.at(lo, la)
            s.pen.circle(x, y, 26 + 60 * (1 - a), INK, a * 0.6, stroke=11)
            s.pen.circle(x, y, 26 + 60 * (1 - a), color, a, stroke=6)


@F.scene("""
Haven't heard your country yet? Here's every single one. Pause the video, if you have to.
[7.0]
Thirty-three of them didn't lose a single hexagon.
""", sfx=[("whoosh", 0), ("tick", 0.3), ("bell", 2)], music=[(0, 1.6), (1, 2.0), (2, 2.4)], tail=0.6)
def everyone(s):
    s.blank("#0A1322")
    empty.rollcall(s, s.key((0.15, 0), (0.95, 1), ease=clamp))
    s.pen.text("SHARE OF ITS LAND EACH COUNTRY KEEPS", 52, 46, 36, SAND, TEXT, a=s.rise(0.05, 0.5), shadow=0, spacing=1.2)
    s.pen.text("ALL 195 COUNTRIES", 1868, 46, 36, MIST, TEXT, "r", s.rise(0.05, 0.5), shadow=0, spacing=1.2)


# ------------------------------------------------------------------ the new order
@F.scene("""
So who's the biggest now? Before the flood, it's Russia. Then Canada, the United States, China, and Brazil.
And now, take out every hexagon where nobody lives.
[2.2]
Canada falls from second to seventh. Russia, from first to fourth. Even Brazil is bigger.
And the biggest country in the world is the United States.
""", sfx=[("tick", 0), ("drain", 1.4, dict(dur=3.0)), ("whoosh", 3), ("tilt", 3.2), ("hit", 4)], music=[(0, 0.8), (1, 1.4), (2, 1.8), (4, 2.6)], tail=1.0)
def ranking(s):
    s.blank("#0A1322")
    empty.honeycomb(s, s.key((1.45, 0), (2.9, 1), ease=clamp), s.key((2.95, 0), (3.5, 1), ease=clamp), s.rise(0.05, 0.5))
    p = s.pen
    p.text("THE BIGGEST COUNTRIES" if s.bt < 2.9 else "THE BIGGEST COUNTRIES, ONLY WHERE PEOPLE LIVE", 92, 66, 44, SAND, TEXT, a=s.rise(0.05, 0.5), shadow=0, spacing=1.2)
    p.text("⬢ = 100,000 KM²".replace("⬢ ", "1 HEXAGON "), 1830, 66, 34, MIST, TEXT, "r", s.rise(0.2, 0.5), shadow=0)


@F.scene("""
But not all of it. Alaska loses ninety-six percent. What's left is about the size of West Virginia.
Nevada loses more than half. And yet, right in the emptiest corner, there's one strange island.
This data is made from satellite pictures of buildings. It has no idea what this place is. It just sees houses, and puts a hundred and nineteen people in them.
It's Area 51.
And Iowa? Iowa has four thousand and forty-six hexagons. There's somebody in every single one.
""", sfx=[("rush", 0.1, dict(dur=2.4)), ("whoosh", 1), ("drone", 2), ("hit", 3), ("whoosh", 4), ("bell", "every")], music=[(0, 1.6), (1, 1.2), (2, 0.4), (3, 0.6), (4, 1.8)], tail=0.6)
def states(s):
    if s.bt < 1:
        u = s.key((0.0, 0), (0.6, 1))
        empty.fly(s, ALASKA, (0, cam(-152, 63.5, 3500, 58, 0)), (1, cam(-151, 63.6, 2600, 52, 8)), front=water(0.05 + 0.95 * u), gold=0.5)
        s.big("ALASKA −96%", 200, "Alaska", size=160, color=ORANGE)
        return
    if s.bt < 4:
        empty.fly(s, NEVADA, (1, cam(-116.6, 38.7, 1000, 52, 0)), (2, cam(-116.0, 37.6, 420, 44, 0)), (3, cam(-115.81, 37.25, 150, 38, 14)), (4, cam(-115.81, 37.25, 120, 36, 20)), gold=0.15)
        empty.lines(s, _states(), a=0.8)
        s.big("NEVADA −59%", 200, "Nevada", s.on("yet"), size=160, color=ORANGE)
        x, y = s.at(-115.79, 37.24)
        a = s.rise("strange", 0.5)
        s.pen.circle(x, y, 60 + 90 * (1 - a), ORANGE, a, stroke=7)
        s.big("119 PEOPLE", 200, "nineteen", 2.985, size=150)
        s.big("AREA 51", 200, 3.0, size=230, color=YELLOW)
        return
    empty.fly(s, USA, (4, cam(-97, 40, 3300, 56, 0)), (5, cam(-93.6, 41.9, 1150, 48, 0)), gold=0.6)
    empty.lines(s, _states(), a=0.75)
    label(s, -93.5, 41.8, "IOWA", 4.12, None, 110)
    s.big("4,046 OF 4,046", 200, "forty", size=170, color=YELLOW)


@lru_cache(maxsize=1)
def _states():
    return _json.load(open(HERE / "data" / "us_state_lines.json"))


@lru_cache(maxsize=4)
def _border(name):
    """Outline of a country, for the few cases where it helps and nobody disputes it."""
    import earth
    import shapely.geometry as sg
    big = max(next(c for c in earth.countries("10m") if c["name"] == name)["rings"], key=len)
    return [list(sg.LineString(big).simplify(0.03).coords)]


# ------------------------------------------------------------------ the pieces
@F.scene("""
Count all the pieces, and you get fifty-one thousand islands.
But one of them is a monster. Almost five billion people, on one single island.
You can still walk from Lisbon to Shanghai. Fourteen thousand kilometres, and your feet stay dry.
From Cairo to Cape Town? Not any more. There's a sea in the way now.
And the two Americas are cut apart, by a jungle that never had a road.
""", sfx=[("tick", 0), ("swell", 1), ("whoosh", 2), ("stop", "Not"), ("whoosh", 4)], music=[(0, 1.2), (1, 1.8), (3, 1.2), (4, 1.6)], tail=0.5)
def pieces(s):
    g1 = s.window(1.0, 2.99, 0.6)
    ga = s.rise(3.0, 0.5) * (1 - s.key((3.9, 0), (4.0, 1)))
    gb = s.rise(4.05, 0.5)
    am = s.key((3.95, 0), (4.15, 1))
    empty.globe(s, (0, G(20, 20, 0.45)), (1, G(48, 34, 0.47)), (2, G(66, 34, 0.50)), (3, G(70, 32, 0.52)), (3.12, G(30, -14, 0.46)), (3.92, G(28, -17, 0.46)), (4.25, G(-80, 14, 0.54)), (5, G(-78, 10, 0.66)),
                gold=0.4, quiet=0.5 * max(g1, ga, gb), glow={1: 0.55 * max(g1, 0.6 * ga), 2: 0.55 * ga, 3: 0.55 * gb, 4: 0.55 * gb})
    s.big("51,179 ISLANDS", 190, "fifty", 0.985, size=150)
    s.big("4.9 BILLION PEOPLE", 190, "five", 1.985, size=150)
    s.route(empty.data()["walk"]["path"], s.key((2.05, 0), (2.85, 1)), a=1 - s.key((2.95, 0), (3.05, 1)), w=7)
    s.pin(-9.14, 38.72, "LISBON", 2.0, side="l", size=52, end=2.98)
    s.pin(121.47, 31.23, "SHANGHAI", 2.72, side="t", size=52, end=2.98)
    s.big("14,000 KM", 190, "Fourteen", 2.985, size=150)
    s.pin(31.24, 30.05, "CAIRO", 3.0, side="r", size=52, end=3.93)
    s.pin(18.42, -33.93, "CAPE TOWN", 3.1, side="r", size=52, end=3.93)
    a = s.window("Not", 3.93)
    if a > 0:
        x, y = s.at(28, 18.5)
        for q in (-1, 1):
            s.pen.line([(x - 34, y - 34 * q), (x + 34, y + 34 * q)], ORANGE, 16, a)
    s.pin(-77.4, 8.0, "DARIÉN GAP", "jungle", side="r", size=60)


# ------------------------------------------------------------------ height is people
@F.scene("""
But one person per hexagon is a very low bar. So let's raise it.
And to make that easy to see, we'll change what a mountain is. From now on, height isn't rock. It's people.
The Himalayas are gone. And the highest mountains on Earth run along the Ganges. That peak is Delhi. That one's Dhaka.
And Egypt is one long wall, from Cairo to Aswan. With almost nothing on either side.
""", sfx=[("whoosh", 0), ("tilt", 1), ("boom", "people"), ("whoosh", 2), ("tick", "Delhi"), ("tick", "Dhaka"), ("whoosh", 3)], music=[(0, 1.0), (1, 1.6), (2, 2.0), (3, 1.7)], tail=0.3)
def mountains(s):
    if s.bt >= 3:
        empty.fly_people(s, WALL, (3, cam(31.2, 28.9, 1150, 48, 24)), (4, cam(32.0, 26.8, 760, 38, -14)), fog=(1.2, 2.6))
        s.pin(31.24, 30.05, "CAIRO", 3.12, side="t", size=64)
        s.pin(32.90, 24.09, "ASWAN", "Aswan", side="t", size=64)
        return
    if s.bt >= 2:
        empty.fly_people(s, GANGES, (2, cam(84, 27, 3000, 50, 0)), (2.45, cam(84, 25.6, 2000, 40, -10)), (3, cam(82.5, 25.8, 1500, 34, -22)))
        s.pin(77.2, 28.62, "DELHI", "Delhi", side="t", size=64)
        s.pin(90.41, 23.80, "DHAKA", "Dhaka", side="t", size=64)
        return
    if s.bt < s.on("height") - 0.02:
        empty.globe(s, (0, G(-40, 20, 0.46)), (1, G(40, 24, 0.46)), (2, G(80, 24, 0.52)), gold=0.55)
        return
    empty.globe_people(s, (s.on("height") - 0.02, G(66, 24, 0.50)), (2, G(80, 24, 0.54)), mix=s.key((s.on("height") - 0.02, 0), (s.on("people") + 0.02, 1)))


def level(s):
    """People per km2 that the water demands at this moment."""
    if s.s.name == "last":
        return 10 ** s.key((0, math.log10(900)), (0.55, 4), (1.0, 4), (1.35, math.log10(40000)))
    ten, hundred = s.on("ten"), s.on("hundred")
    return 10 ** s.key((0.0, 0.0), (ten + 0.16, 1.0), (hundred, 1.0), (hundred + 0.3, 2.0), (2.0, 2.0), (2.4, math.log10(900)))


@F.scene("""
Now the water comes up again. At ten people per square kilometre, almost eighty percent of the land is gone. And ninety-nine percent of us are still dry.
At a hundred, more than ninety percent is gone. And every country on Earth still has at least one island.
At nine hundred, there's one percent left. And half of humanity is standing on it. That's about four hundred square metres each.
""", sfx=[("rush", 0, dict(dur=5.0)), ("rush", 1, dict(dur=4.0)), ("rush", 2, dict(dur=3.5)), ("hit", "half")], music=[(0, 1.6), (1, 1.8), (2, 2.4)], tail=0.9,
         hud=lambda s: raised(s, level(s), s.rise(0.03, 0.5), s.rise("every", 0.4)))
def raise_it(s):
    empty.globe_people(s, (0, G(84, 24, 0.50, cx=0.57)), (0.5, G(60, 30, 0.47, cx=0.57)), (1, G(18, 34, 0.47, cx=0.57)), (1.5, G(-60, 22, 0.47, cx=0.57)), (2, G(-78, 26, 0.47, cx=0.57)), (2.35, G(20, 30, 0.47, cx=0.57)), (3, G(88, 26, 0.50, cx=0.57)), minimum=level(s))


# ------------------------------------------------------------------ the last ones
@F.scene("""
Keep going. At ten thousand, there are eighty-five countries left.
At forty thousand, it's nine. Twenty-six hexagons, and that's it.
Shanghai. Dhaka. Mumbai. Karachi. Cairo. Istanbul. Kinshasa.
Forty million people, on an area the size of Berlin.
""", sfx=[("rush", 0, dict(dur=4.0)), ("rush", 1, dict(dur=2.5)), ("hit", "nine"), ("tick", 2), ("swell", 3)], music=[(0, 1.6), (1, 1.2), (2, 2.0), (3, 1.0)], tail=0.8,
         hud=lambda s: raised(s, level(s), 1, 1))
def last(s):
    empty.globe_people(s, (0, G(88, 26, 0.50, cx=0.57)), (1, G(100, 24, 0.50, cx=0.57)), (2, G(106, 26, 0.52, cx=0.57)), (s.on("Karachi"), G(84, 24, 0.52, cx=0.57)), (3, G(40, 20, 0.52, cx=0.57)), (4, G(52, 22, 0.50, cx=0.57)), minimum=level(s))
    up = s.key((1.0, 0), (1.7, 1), ease=out)
    if up > 0:
        for lon, lat, rho in empty.data()["peaks"]:
            q = [empty.above(s, lon, lat, 0.22 * up * v * rho / 46000) for v in (0, 1)]
            if q[0] and q[1]:
                s.pen.line(q, ORANGE, 20, 0.35 * up, blur=9)
                s.pen.line(q, YELLOW, 7, up)
                s.pen.circle(*q[1], 7, WHITE, up)
    for word, lon, lat in (("Shanghai", 121.47, 31.23), ("Dhaka", 90.41, 23.80), ("Mumbai", 72.85, 19.05), ("Karachi", 67.02, 24.9), ("Cairo", 31.24, 30.05), ("Istanbul", 28.95, 41.03), ("Kinshasa", 15.3, -4.35)):
        q = empty.above(s, lon, lat, 0.24)
        if q:
            s.pen.text(word.upper(), q[0], q[1] - 14, 50, WHITE, HEAD, "c", s.rise(word, 0.3), shadow=1, outline=6)


# ------------------------------------------------------------------ the other half
@F.scene("""
So that's us. Now turn it around. Bring back all the land we took. And flood every place where somebody does live.
[1.6]
No Europe. No India. No Japan.
What's left is just as big. Ice, and desert, and mountains, and forest. And those thirteen hexagons on Java.
Four of them are in a national park. And in that park live the last Javan rhinos on Earth. Fewer than a hundred.
We called this half empty. It never was. It just isn't ours.
""", sfx=[("tilt", 0), ("rush", "flood", dict(dur=4.5)), ("stop", 2), ("wind", 3), ("whoosh", "Java"), ("bell", 4), ("swell", "never")], music=[(0, 1.2), (1, 1.8), (2, 0.6), (3, 1.2), (4, 0.7), (5, 2.0)], tail=1.6)
def other_half(s):
    j = s.on("those")
    if s.bt < j:
        back_ = s.key((s.on("Bring"), 1), (s.on("took") + 0.02, 0))
        dive = s.key((s.on("flood"), 0), (1.9, 1))
        flip = s.bt >= s.on("flood")
        front = 150 * (1 - dive) ** 2 if dive < 1 else 0.0
        empty.globe(s, (0, G(52, 22, 0.47)), (1, G(62, 26, 0.47)), (2, G(20, 40, 0.52)), (s.on("India"), G(60, 30, 0.52)), (s.on("Japan"), G(112, 32, 0.52)), (3, G(112, 36, 0.50)), (3.3, G(100, 66, 0.52)), (j, G(108, 8, 0.56)),
                    flip=flip, front=front if flip else water(back_), gold=0.55 * (1 - dive))
        s.big("THE OTHER HALF", 190, "big", s.on("Ice"), size=150)
        return
    if s.bt < 4:
        empty.fly(s, JAVA, (j, cam(109.8, -7.1, 1350, 54, 0)), (4, cam(108.4, -7.0, 900, 48, 0)), flip=True, cap=50)
        spots(s, s.rise(j + 0.02, 0.6), YELLOW)
        s.big("13", 200, j + 0.04, size=230, color=YELLOW)
        return
    empty.fly(s, KULON, (4, cam(105.52, -6.80, 170, 46, 0)), (5, cam(105.34, -6.80, 92, 40, -8)), (6, cam(105.33, -6.79, 70, 36, -22)), flip=True, cap=50)
    s.big("UJUNG KULON", 190, "national", s.on("last"), size=130)
    s.big("THE LAST JAVAN RHINOS", 190, "last", s.on("Fewer"), size=130)
    s.big("FEWER THAN 100", 190, "Fewer", 4.985, size=150, color=ORANGE)


@F.scene("""
We've done the opposite, too. We drained the ocean, until you could walk to every country on Earth.
That film is right here.
[5.6]
""", level=[(0, 0)], sfx=[("whoosh", 0)], music=[(0, 1.8), (1, 2.0), (2, 1.2)], cut="dip")
def outro(s):
    u = s.key((0.2, 0), (1.6, 1))
    s.level = -4614 * u
    s.globe((0, dict(lon=10, lat=30, r=0.44, cx=0.27)), (2.9, dict(lon=-60, lat=12, r=0.44, cx=0.27)))
    a = s.rise(0.5, 0.6)
    s.pen.rect(1010, 300, 800, 450, WHITE, 0.10 * a, 18)
    s.pen.rect(1010, 300, 800, 450, WHITE, 0.55 * a, 18, stroke=4)
    s.pen.text("WALK TO EVERY COUNTRY", 1410, 270, 58, WHITE, HEAD, "c", a, shadow=0.6)
