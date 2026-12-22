"""Fourteen Shorts. Each one is its own small film with its own question; the last line leads back into the first."""
import flip
import night
import still
from film import *
from night import GOLD, calendar, great_circle, meridians
from sound import Score
from videos.stop_spinning import F as _SPIN, big_ben, day, sea
from videos.walk_every_country import NORTH_SEA, BERING, PACIFIC, ROUTE, atolls, droplet, everyone, lit_codes

del _SPIN                                                       # only its drawings are used here
C1, C2, C3 = [[45, 57, 60, 64, 69], [41, 57, 60, 65, 69], [36, 55, 60, 64, 67], [43, 55, 59, 62, 67]], [[38, 57, 62, 65, 69], [46, 58, 62, 65, 70], [41, 57, 60, 65, 69], [48, 55, 60, 64, 67]], [[40, 55, 59, 64, 67], [36, 55, 60, 64, 67], [43, 55, 59, 62, 67], [38, 57, 62, 66, 69]]


def short(slug, title, tempo=100, chords=C1, lead="pluck", groove="drive", **kw):
    f = Film(slug, title, size=(1080, 1920), fps=30, captions=True, music=Score(tempo=tempo, chords=chords, lead=lead, groove=groove, bright=1500, seed=slug), **kw)
    return f


def top(s, text, start, end=None, size=120, color=WHITE, y=470, sub=None):
    s.big(text, y, start, end, size=size, color=color, sub=sub)


def outline(ctx, code, color, a=1.0):
    """A small country's true outline: the elevation grid is too coarse for islands this size."""
    import earth
    for r in earth.by_code("10m")[code]["rings"]:
        q = ctx.at(r[:, 0], r[:, 1])
        if np.isfinite(q).all() and np.ptp(q[:, 0]) > 6:
            ctx.pen.poly([q], color, 0.9 * a)
            ctx.pen.line(q, WHITE, 3, a, close=True)


# ------------------------------------------------------------------ the sea falls
A1 = short("s01-britain", "Britain Isn't Really an Island", 96, C1, "kalimba", "pulse")


@A1.scene("""
Drop the sea by thirty-five metres, and Britain stops being an island.
You could leave Paris on foot, and be in London after three hundred and forty kilometres.
The land in between has a name: {Doggerland|Dogger-land}. It was real. People hunted here, until the sea came back about eight thousand years ago.
In {1931|nineteen thirty-one}, a fishing boat pulled one of their spearpoints up from the bottom.
So Britain isn't really an island. It's just a hill, with its valley under water.
""", level=[(0, -2), (0.75, -36), (5, -38)], hud=dict(chips=False), sfx=[("rush", 0, dict(dur=3.0)), ("whoosh", 1), ("hit", "Doggerland")], tail=0.1)
def britain(s):
    s.fly(NORTH_SEA, (0, cam(0.2, 53.6, 760, 72, 0)), (1, cam(1.3, 51.6, 560, 66, -6)), (2, cam(1.4, 51.0, 480, 62, -8)), (2.5, cam(2.6, 53.6, 620, 60, 6)), (5, cam(2.2, 53.6, 480, 54, 18)), lit=lit_codes(["GB"], 0.55 * s.rise(0.85, 0.6)))
    if s.bt < 2.3:
        s.route(ROUTE["london"], s.key((1.1, 0), (1.95, 1)), w=11)
        s.pin(2.35, 48.85, "PARIS", "Paris", side="t", size=60, end=2.2)
        s.pin(-0.12, 51.5, "LONDON", "London", side="l", size=60, end=2.2)
        top(s, "340 KM ON FOOT", "three", 2.1, 110)
    top(s, "DOGGERLAND", "Doggerland", 3.0, 150, SAND)
    if s.bt >= 3:
        s.pin(2.05, 53.2, "SPEARPOINT", "spearpoints", sub="found 1931, carved antler", side="t", size=60)


A2 = short("s02-russia-alaska", "You Could Walk From Russia to Alaska", 108, C2, "pluck", "drive")


@A2.scene("""
The sea between Russia and Alaska is so shallow, a jumbo jet standing on its nose would stick out.
It's only fifty-three metres. Drain it, and twenty-two countries connect in one step.
Canada, Mexico, Brazil, all the way down to Chile.
Now you can walk from Paris to New York. Fourteen and a half thousand kilometres, through Siberia.
Or do what people did in the last ice age, and just cross right here.
""", level=[(0, 0), (1, 0), (1.55, -53.5), (5, -54)], hud=dict(chips=False, a=lambda c: smooth((c.bt - 0.9) / 0.1)), sfx=[("whoosh", 0), ("rush", 1, dict(dur=2.6)), ("boom", 1.6), ("whoosh", 3)], tail=0.1)
def bering(s):
    if s.bt < 3 or s.bt > 4:
        s.fly(BERING, (0, cam(190.6, 64.6, 1150, 76, 0)), (1, cam(190.8, 65.0, 860, 70, 4)), (3, cam(191.0, 64.8, 1050, 70, -6)), (4, cam(191, 65.0, 800, 68, 6)), (5, cam(190.8, 64.6, 1150, 76, 0)), lit=lit_codes(["US", "CA", "MX"], 0.6 * s.rise(1.6, 0.5)))
        s.pin(187.2, 65.9, "RUSSIA", 0.12, side="t", color=TEAL, size=60, end=1.0)
        s.pin(195.6, 65.1, "ALASKA", 0.25, side="t", color=TEAL, size=60, end=1.0)
        top(s, "53 METRES", "fifty", 1.98, 150, ORANGE)
        top(s, "+22 COUNTRIES", 2.0, 2.98, 130)
        if s.bt > 4:
            s.route([(184.5, 66.0), (188.0, 65.9), (191.0, 65.7), (194.5, 65.6)], s.key((4.3, 0), (4.95, 1)), w=12)
    else:
        s.globe((3, dict(lon=70, lat=60, r=0.50, cy=0.45)), (4, dict(lon=262, lat=52, r=0.50, cy=0.45)), lit=everyone(s, 0.35))
        s.route(ROUTE["new_york"], s.key((3.05, 0), (3.95, 1), ease=lambda x: x), w=12)
        top(s, "14,500 KM", "Fourteen", 3.98, 140, ORANGE, y=430)


A3 = short("s03-last-country", "The Last Country You Could Walk To", 84, C1, "glass", "half")


@A3.scene("""
This is the last country on Earth you could walk to.
{Tuvalu|Too-vah-loo}. Nine tiny islands, about ten and a half thousand people.
To get here on foot, you would have to drain ninety-five percent of the ocean.
And then walk for eighteen thousand, eight hundred and fifty kilometres from Paris.
But the highest point in the whole country is under five metres. So the last place you could walk to, is one of the first the sea could take.
Remember the name. Because...
""", level=[(0, 0), (1.95, 0), (2.9, -4614), (4, -4614), (4.35, 0), (6, 0)], hud=dict(chips=False, a=lambda c: 1.0 if 1.9 < c.bt < 4.4 else 0.0), sfx=[("drone", 0), ("rush", 2, dict(dur=3.4)), ("whoosh", 3), ("sea", 4.2)], tail=0.0)
def last(s):
    if s.bt < 3 or s.bt >= 4:
        s.fly(PACIFIC, (0, cam(179.12, -8.54, 46, 80, 0)), (0.9, cam(179.1, -8.5, 120, 76, 0)), (2, cam(179.0, -8.2, 640, 66, -8)), (3, cam(179.4, -8.9, 900, 42, -30)), (4, cam(179.4, -8.8, 900, 46, -20)), (5, cam(179.1, -8.5, 160, 74, 0)), (6, cam(179.12, -8.54, 46, 80, 0)))
        if s.level > -30:
            atolls(s, 1.0)
        top(s, "TUVALU", 0.08, 1.98, 190, y=520)
        top(s, "95% DRAINED", "ninety", 2.98, 140, ORANGE)
        top(s, "HIGHEST POINT: 4.6 m", "highest", 4.98, 104, ORANGE)
    else:
        s.globe((3, dict(lon=60, lat=34, r=0.48, cy=0.45)), (4, dict(lon=168, lat=6, r=0.50, cy=0.45)), lit=everyone(s, 0.3))
        s.route(ROUTE["funafuti"], s.key((3.05, 0), (3.9, 1), ease=lambda x: x), w=12)
        top(s, "18,850 KM", "eighteen", 3.98, 140, y=430)


A4 = short("s04-ocean-ball", "Every Ocean on Earth, in One Ball", 92, C3, "glass", "pulse")


@A4.scene("""
This is every ocean on Earth, in one ball.
It's {1,366|thirteen hundred and sixty-six} kilometres across. It would fit between Paris and Warsaw.
We say Earth is a blue planet. But that blue is thinner than the skin on an apple.
Still, pour the ball over the United States, and the water would stand a hundred and thirty-six kilometres high. That's past the edge of space.
So it's a lot. And it's also all there is. Because...
""", level=[(0, -11000), (5, -11000)], sfx=[("boom", 0), ("swell", 1), ("whoosh", 2), ("rush", 3, dict(dur=3.0))], tail=0.0)
def allwater(s):
    s.globe((0, dict(lon=-30, lat=24, r=0.44, cy=0.52)), (0.95, dict(lon=0, lat=30, r=0.44, cy=0.52)), (1.3, dict(lon=12, lat=47, r=1.5, cy=0.46)), (1.95, dict(lon=12, lat=47, r=1.6, cy=0.46)), (2.25, dict(lon=-20, lat=20, r=0.44, cy=0.52)), (3, dict(lon=-80, lat=30, r=0.46, cy=0.52)), (4, dict(lon=-108, lat=42, r=0.60, cy=0.52)), (5, dict(lon=-10, lat=24, r=0.44, cy=0.52)))
    g = s._globe
    R = g["r"] * 683 / 6371
    pour = s.key(("pour", 0), ("stand", 1))
    x, y = 860, 520
    if 0.95 <= s.bt < 2.3:
        a, b = s.at(2.35, 48.85), s.at(21.0, 52.2)
        q = s.key((0.95, 0), (1.3, 1), (1.95, 1), (2.25, 0))
        mx, my = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) if math.isfinite(a[0]) and math.isfinite(b[0]) else (g["x"], g["y"])
        x, y = lerp(860, mx, q), lerp(520, my, q)
    if s.bt >= 3:
        x, y = 860, 520
    if 3 <= s.bt < 4.02 and pour > 0:
        a = 1 - smooth((s.bt - 3.97) / 0.05)
        import earth
        for r in earth.by_code("50m")["US"]["rings"] if "US" in earth.by_code("50m") else []:
            if len(r) < 200 or r[:, 0].max() > -60:
                continue
            p0 = s.at(r[:, 0], r[:, 1])
            h = g["r"] * 136 / 6371 * pour * 6
            for q in range(14):
                s.pen.poly([p0 - [0, h * q / 13]], "#2A9FC4" if q < 13 else "#9BE3F0", 0.30 * a if q < 13 else 0.85 * a)
        top(s, "136 KM HIGH", "hundred", 3.98, 140, "#9BE3F0", y=400)
    droplet(s, x, y, R * (1 - pour if 3 <= s.bt < 4.02 else back(s.t / 0.5) if s.bt < 0.5 else 1 if s.bt < 4 else back((s.bt - 4) / 0.12)) + 0.01)
    if s.bt < 0.98:
        s.pen.text("ALL OF IT", x, y + R + 74, 70, WHITE, HEAD, "c", s.rise(0.3, 0.3), shadow=0.9)
    s.pin(2.35, 48.85, "PARIS", "Paris", side="b", size=60, end=1.98)
    s.pin(21.0, 52.2, "WARSAW", "Warsaw", side="b", size=60, end=1.98)
    top(s, "1,366 KM", "kilometres", 1.98, 140, y=400)
    top(s, "THINNER THAN APPLE SKIN", "thinner", 2.98, 96, TEAL, y=400)


# ------------------------------------------------------------------ the planet stops
B1 = short("s05-fifteen-minutes", "If Every Day Was 15 Minutes Longer", 104, C2, "string", "half")


@B1.scene("""
What if every day was just fifteen minutes longer?
Earth would only have to spin one percent slower. But the oceans would notice.
Spin throws water towards the equator. Less spin, and it slides back to the poles.
In London, the sea rises by seventy-two metres. That's above the clock on Big Ben.
In Singapore, it drops by seventy-seven, and the city isn't on an island any more.
Two hundred and seventy-seven million people would have to move. All for a quarter of an hour. So...
""", level=[(0, 1.0), (1, 1.0), (2.9, day(24.25)), (6, day(24.25))], sfx=[("clock", 0.2), ("clock", 0.4), ("tilt", 1), ("sea", 3), ("whoosh", 4), ("hit", 5)], tail=0.0)
def fifteen(s):
    still.globe(s, (0, dict(lon=0, lat=20, r=0.47, cy=0.45)), (1, dict(lon=60, lat=10, r=0.47, cy=0.45)), (2, dict(lon=30, lat=14, r=0.47, cy=0.45)), (3, dict(lon=2, lat=50, r=1.5, cy=0.45)), (3.95, dict(lon=0, lat=51, r=1.8, cy=0.45)), (4.25, dict(lon=105, lat=5, r=1.3, cy=0.45)), (5, dict(lon=106, lat=4, r=1.5, cy=0.45)), (5.4, dict(lon=60, lat=20, r=0.47, cy=0.45)), (6, dict(lon=0, lat=20, r=0.47, cy=0.45)))
    if s.bt < 3 or s.bt > 5.2:
        still.hud(s)
    if 3 <= s.bt < 4:
        s.pen.fade(0.45 * s.rise(3, 0.3), INK)
        k, y0 = 7.2, 1180
        big_ben(s, 400, y0, k)
        lv = still.rise(-0.12, 51.5, lerp(1.0, day(24.25), s.key((3.02, 0), (3.55, 1))))
        y = y0 - max(lv - 5, 0) * k
        sea(s, 60, 875, y, y0)
        s.pen.line([(60, y0), (875, y0)], SAND, 5)
        s.pen.text(f"SEA +{lv:.0f} m", 860, y - 26, 84, "#A9E9F2", HEAD, "r", shadow=0.9)
        s.pen.text("LONDON", 60, 440, 96, WHITE, HEAD, shadow=0.9)
    if 4 <= s.bt < 5.1:
        still.city(s, 103.8, 1.35, "SINGAPORE", 4.05, 5.0, side="l", size=66)
    top(s, "277 MILLION PEOPLE", 5.05, None, 104, ORANGE, y=620)


B2 = short("s06-outwalk-night", "On This Earth, You Can Outwalk the Night", 88, C1, "glass", "half")


@B2.scene("""
On this version of Earth, you can walk faster than the night.
It doesn't spin. So a single day lasts a whole year.
The line between day and night crawls along the equator at four and a half kilometres an hour. That's walking speed.
Follow the sunset, and the sun never goes down. But stop for a long nap, and you wake up in the dark. For six months.
So keep moving. Because...
""", level=[(0, 0.0), (5, 0.0)], sfx=[("drone", 0), ("tick", 2), ("tick", 2.1), ("tick", 2.2), ("tick", 2.3), ("stop", "dark")], tail=0.0)
def outwalk(s):
    L = -30 + 22 * s.bt
    still.globe(s, (0, dict(lon=-14, lat=5, r=0.62, cy=0.44)), (1, dict(lon=0, lat=5, r=0.50, cy=0.44)), (2, dict(lon=22, lat=4, r=0.62, cy=0.44)), (5, dict(lon=94, lat=5, r=0.62, cy=0.44)), night=1.0, sunlon=L + 90)
    lag = 0 if s.bt < s.on("stop") else 26 * smooth((s.bt - s.on("stop")) / 0.35) * (1 - smooth((s.bt - 4.0) / 0.3))
    X = L + 1 - lag
    s.route([(L0, 0) for L0 in np.linspace(X - 26, X, 30)], 1.0, color=YELLOW, w=8, dash=(18, 14))
    x, y = s.at(X, 0)
    s.pen.plate(x + 26, y - 108, "YOU", 64)
    top(s, "1 DAY = 1 YEAR", "single", 1.98, 130, YELLOW, y=420)
    top(s, "4.6 KM/H", "four", 2.98, 170, YELLOW, y=430)
    top(s, "6 MONTHS OF NIGHT", "dark", 4.0, 108, y=420)


B3 = short("s07-everest-underwater", "Everest, 4 km Under Water", 90, C3, "string", "pulse")


@B3.scene("""
Drop Mount Everest into this ocean, and you would never see it again.
This is Earth after it stops spinning. The water slides to the poles, and the Arctic gets more than twelve kilometres deep.
Stand Everest on the bottom, and there are still almost four kilometres of water above the summit.
Down at the equator, it's the opposite. Rio, two thousand seven hundred metres up. {Mumbai|mum-bye}, three thousand two hundred. {Lagos|lay-goss}, over four thousand.
Where would your city end up? Because if it's up north...
""", level=[(0, 0.0), (5, 0.0)], sfx=[("boom", 0), ("rush", 1, dict(dur=3.0)), ("drone", 2), ("whoosh", 3)], tail=0.0)
def everest(s):
    p = s.pen if False else None
    if s.bt < 1 or 2 <= s.bt < 3 or s.bt >= 4.4:
        s.blank("#0B1320")
        p = s.pen
        k, y0, y1 = 0.062, 420, 420 + 12700 * 0.062
        for i in range(130):
            a = i / 129
            p.rect(0, y0 + (y1 - y0) * i / 130, s.W, (y1 - y0) / 130 + 1, "#" + "".join(f"{round(c * (1 - a) + d * a):02x}" for c, d in zip((32, 142, 181), (6, 22, 56))))
        p.poly([[(x, y0 + 5 * math.sin(x / 60 + s.t * 2)) for x in np.linspace(0, s.W, 70)] + [(s.W, y0 - 20), (0, y0 - 20)]], "#0B1320")
        p.rect(0, y1, s.W, s.H - y1, "#33261F")
        drop = s.key((0.0, 0), (0.42, 1), ease=lambda x: x * x) if s.bt < 1 else 1.0
        h, foot = 8849 * k, lerp(y0 - 90, y1, drop)
        ridge = [(-430, 0), (-330, 0.16), (-276, 0.13), (-192, 0.42), (-146, 0.40), (-73, 0.78), (-46, 0.76), (0, 1.0), (35, 0.86), (62, 0.88), (130, 0.55), (177, 0.58), (254, 0.27), (308, 0.30), (430, 0)]
        p.poly([[(470 + x, foot - v * h) for x, v in ridge]], "#5C6B7A")
        p.poly([[(470 + x, foot - v * h) for x, v in ((-73, 0.78), (-46, 0.76), (0, 1.0), (35, 0.86), (62, 0.88), (46, 0.80), (17, 0.83), (-5, 0.77), (-31, 0.72))]], "#EAF1F5")
        p.text("EVEREST", 470, foot - 60, 74, WHITE, HEAD, "c", 1)
        a = s.rise("almost", 0.3) if 2 <= s.bt < 3 else 1.0 * (s.bt >= 4.4)
        if a > 0:
            yt = y1 - h
            p.line([(470, y0 + 8), (470, yt - 10)], YELLOW, 8, a)
            for y, d in ((y0 + 8, 1), (yt - 10, -1)):
                p.line([(450, y + 22 * d), (470, y), (490, y + 22 * d)], YELLOW, 8, a)
            p.text("3.9 KM", 510, (y0 + yt) / 2 + 30, 100, YELLOW, HEAD, a=a, shadow=0.9)
        return
    still.globe(s, (1, dict(lon=0, lat=40, r=0.48, cy=0.45)), (2, dict(lon=0, lat=74, r=0.70, cy=0.45)), (s.on("Rio") - 0.03, dict(lon=-46, lat=-16, r=0.80, cy=0.45)), (s.on("Mumbai") - 0.05, dict(lon=-45, lat=-16, r=0.84, cy=0.45)), (s.on("Mumbai") + 0.04, dict(lon=70, lat=16, r=0.84, cy=0.45)), (s.on("Lagos") - 0.05, dict(lon=71, lat=16, r=0.86, cy=0.45)), (s.on("Lagos") + 0.04, dict(lon=5, lat=6, r=0.86, cy=0.45)), (4, dict(lon=4, lat=6, r=0.84, cy=0.45)), (4.4, dict(lon=0, lat=30, r=0.48, cy=0.45)))
    s.pin(2.8, 79.14, "12,700 m DEEP", "twelve", size=66, color=TEAL, side="b", end=2.0)
    if s.bt > 2.9:
        still.city(s, -43.2, -22.9, "RIO", "Rio", "Mumbai", ground=5, mode="new", size=72)
        still.city(s, 72.87, 19.07, "MUMBAI", "Mumbai", "Lagos", ground=10, mode="new", size=72, side="b")
        still.city(s, 3.4, 6.5, "LAGOS", "Lagos", 4.1, ground=5, mode="new", size=72)


# ------------------------------------------------------------------ New Year
N1 = short("s08-next-year-island", "From This Island, You Can See Next Year", 100, C2, "glass", "four", theme="night")


def strait(ctx, new, ice):
    """Winter night in the Bering Strait, seen from the American island. new = 0..1 as the year turns on the left."""
    ctx.blank("#060B18")
    p, t, hz = ctx.pen, ctx.t, 1010
    for i in range(110):
        u = i / 109
        p.rect(0, hz * u, ctx.W, hz / 109 + 1, "#" + "".join(f"{round(c * (1 - u) + d * u):02x}" for c, d in zip((5, 9, 22), (24, 64, 96))))
    r = np.random.default_rng(3)
    for i in range(170):
        p.circle(r.uniform(0, 1080), r.uniform(0, hz - 190), r.uniform(1, 3.0), WHITE, r.uniform(0.2, 0.9) * (0.75 + 0.25 * math.sin(t * 3 + i)))
    for j, (c, y0) in enumerate((("#3BE8A0", 330), ("#48D5E8", 420), ("#3BE8A0", 520))):
        for i in range(0, 1080, 12):
            y = y0 + 60 * math.sin(i / 170 + t * 0.55 + j * 2) + 26 * math.sin(i / 60 - t * 0.8)
            h = 150 + 70 * math.sin(i / 90 + t * 0.7 + j)
            for q in range(4):
                p.rect(i, y - h * (q + 1) / 4, 12, h / 4 + 1, c, 0.085 * (4 - q) * (0.55 + 0.45 * math.sin(i / 240 + j * 1.7 + t * 0.4)))
    if new > 0:
        p.circle(250, 800, 420, GOLD, 0.20 * new, blur=120)
    big = [(-20, 1012), (-20, 806), (40, 778), (120, 762), (210, 756), (300, 762), (360, 780), (410, 826), (446, 900), (486, 968), (520, 1012)]
    p.poly([big], "#22344F")
    p.poly([[(-20, 806), (40, 778), (120, 762), (210, 756), (300, 762), (360, 780), (410, 826), (372, 836), (330, 808), (282, 822), (230, 794), (170, 820), (110, 800), (60, 832), (-20, 836)]], "#C8D8E8")
    p.rect(0, 1010, ctx.W, ctx.H - 1010, "#0B2036")
    for i in range(60):
        y = 1016 + 900 * (i / 60) ** 1.6
        p.rect(0, y, ctx.W, 2 + 5 * i / 60, "#1B4467", 0.35)
    for i in range(120):
        d = r.uniform(0, 1)
        x, y, w = r.uniform(-60, 1140), 1020 + 860 * d ** 1.5, (26 + 190 * d ** 1.2) * r.uniform(0.7, 1.3)
        a = clamp(ice * 1.6 - r.uniform(0, 0.6)) if i > 46 else 1.0
        x += 7 * math.sin(t * 0.5 + i)
        k = np.linspace(0, 2 * math.pi, 8)[:-1] + r.uniform(0, 0.6, 7)
        p.poly([[(x + w * 0.5 * math.cos(q) * 1.0, y + w * 0.13 * math.sin(q)) for q in k]], "#D6E4F0" if i % 3 else "#AFC6DA", a * (0.55 + 0.4 * d))
    near = [(1100, 640), (1010, 612), (940, 640), (880, 716), (838, 800), (800, 880), (770, 962), (742, 1040), (700, 1100), (760, 1150), (900, 1190), (1100, 1230)]
    p.poly([near], "#0E1A2E")
    p.poly([[(1100, 640), (1010, 612), (940, 640), (880, 716), (912, 722), (948, 690), (980, 716), (1020, 676), (1060, 716), (1100, 690)]], "#B9CBDD")
    for i in range(22):
        hx, hy = 772 + (i % 8) * 24 + r.uniform(-5, 5), 1058 + (i // 8) * 26 + r.uniform(-4, 4)
        p.rect(hx, hy, 18, 13, "#26364F")
        p.rect(hx + 5, hy + 4, 7, 6, "#FFD98A", 0.95)
    x, y = 716, 1092
    p.circle(x, y - 46, 9, "#05080F")
    p.poly([[(x - 11, y - 36), (x + 11, y - 36), (x + 13, y), (x - 13, y)]], "#05080F")
    p.line([(560, 1360 - 0 * t), (560, 250)], YELLOW, 7, 0.95 * ctx.rise("date", 0.5), dash=(28, 20))


@N1.scene("""
From this island, you can look at next year.
On the left, Big {Diomede|dye-oh-meed}. That's Russia. On the right, Little {Diomede|dye-oh-meed}. That's Alaska.
They're less than four kilometres apart. But the date line runs right between them, and their clocks are twenty-one hours apart.
So when {2027|twenty twenty-seven} starts on the left, there's still most of a day of {2026|twenty twenty-six} left on the right.
In winter, the sea here can freeze solid. You could walk into tomorrow. It's just very illegal.
But nobody can stop you from looking. Because...
""", level=[(0, 0), (6, 0)], sfx=[("wind", 0), ("whoosh", 1), ("bell", 3), ("firework", 3.1), ("wind", 4)], tail=0.0)
def diomede(s):
    new = s.key((3.0, 0), (3.3, 1))
    strait(s, new if s.bt < 5.6 else 1 - s.key((5.6, 0), (6, 1)), s.key((4.0, 0), (4.6, 1), (5.5, 1), (6, 0)))
    p = s.pen
    if s.bt < 1:
        top(s, "NEXT YEAR", 0.12, 0.98, 120, GOLD, y=690)
        p.line([(690, 1040), (470, 900)], GOLD, 7, s.rise(0.25, 0.3) * (1 - s.rise(0.9, 0.2)), dash=(20, 14))
    for w, x, y, n, sub, c in (("Big", 236, 640, "BIG DIOMEDE", "RUSSIA", GOLD), ("Little", 850, 520, "LITTLE DIOMEDE", "ALASKA, USA", "#5FD7E6")):
        a = s.rise(w, 0.35)
        p.text(n, x, y, 58, WHITE, HEAD, "c", a, shadow=0.9)
        p.text(sub, x, y + 46, 42, c, BOLD, "c", a * (1 - new), shadow=0.9)
    if new > 0:
        p.text("1 JAN 2027", 236, 698, 60, GOLD, HEAD, "c", new, shadow=0.9)
        p.text("31 DEC 2026", 850, 578, 60, "#5FD7E6", HEAD, "c", new, shadow=0.9)
        for i in range(3):
            u = (s.since(3.05) - i * 0.45) / 1.3
            if 0 < u < 1:
                cx, cy = (120, 330, 230)[i], (520, 470, 400)[i]
                for q in np.linspace(0, 2 * math.pi, 17)[:-1]:
                    d0, d1 = 110 * out(u) * (0.3 + 0.7 * u), 110 * out(u)
                    p.line([(cx + math.cos(q) * d0, cy + math.sin(q) * d0), (cx + math.cos(q) * d1, cy + math.sin(q) * d1 + 26 * u * u)], (GOLD, WHITE, ORANGE)[i], 6 * (1 - u) + 1, (1 - u) ** 1.2)
    top(s, "3.8 KM", "less", "But", 150, y=420)
    top(s, "21 HOURS APART", "twenty", 2.98, 120, YELLOW, y=420)


N2 = short("s09-first-in-2027", "The First Place to Enter 2027", 112, C3, "pluck", "four", theme="night")


@N2.scene("""
This island enters {2027|twenty twenty-seven} before anywhere else on Earth.
{Kiritimati|kih-ris-mass}, in {Kiribati|kih-ree-bass}. About seven thousand people live here.
One hour later, it's New Zealand's turn. Then Japan. And after eight and a half hours, half of humanity is in the new year.
London has to wait fourteen hours. New York, nineteen. Los Angeles, twenty-two.
The last people to get there are in American Samoa. They're a full twenty-five hours behind.
And by then, it's already the second of January, on the island where it all started.
""", level=[(0, 0), (1.95, 12), (2, 55), (2.35, 80), (2.6, 330), (2.98, 520), (3, 820), (3.3, 850), (3.55, 1150), (3.95, 1330), (4, 1400), (4.4, 1503), (6, 1510)], sfx=[("firework", 0.1), ("bell", 0.1), ("whoosh", 2), ("bell", 3), ("firework", 4.5), ("firework", 3.0)], tail=0.0)
def first(s):
    night.globe(s, (0, dict(lon=-157.38, lat=1.86, r=46, cy=0.42)), (0.45, dict(lon=-157.38, lat=1.86, r=40, cy=0.42)), (1.1, dict(lon=-157.4, lat=2, r=1.4, cy=0.45)), (1.5, dict(lon=-157, lat=2, r=0.75, cy=0.45)), (1.95, dict(lon=-160, lat=0, r=0.52, cy=0.45)), (2.35, dict(lon=-188, lat=-22, r=0.62, cy=0.45)), (2.6, dict(lon=-222, lat=24, r=0.62, cy=0.45)), (3, dict(lon=-290, lat=24, r=0.52, cy=0.45)),
                (3.2, dict(lon=-360, lat=40, r=0.62, cy=0.45)), (3.55, dict(lon=-434, lat=36, r=0.62, cy=0.45)), (3.95, dict(lon=-476, lat=30, r=0.62, cy=0.45)), (4.4, dict(lon=-530, lat=-10, r=0.80, cy=0.45)), (5, dict(lon=-522, lat=-6, r=0.80, cy=0.45)), (5.45, dict(lon=-517.4, lat=2, r=1.5, cy=0.45)), (6, dict(lon=-517.38, lat=1.86, r=46, cy=0.42)))
    if s.bt < 1.05 or s.bt > 5.5:
        outline(s, "KI", GOLD)
    night.clock(s)
    night.fireworks(s, 1.4)
    s.pin(-157.4, 1.9, "KIRITIMATI", 1.02 if s.bt < 3 else 5.05, sub="KIRIBATI" if s.bt < 3 else "2 JANUARY, 01:00", side="r" if s.bt > 3 else "t", size=64, color=GOLD, end=2.0 if s.bt < 3 else 5.7)
    top(s, "FIRST IN 2027", 0.03, 0.98, 150, GOLD, y=560)
    for n, lo, la, w, e in (("AUCKLAND", 174.8, -36.9, "New", 2.5), ("TOKYO", 139.7, 35.7, "Japan", 2.85), ("LONDON", -0.1, 51.5, "London", 3.5), ("NEW YORK", -74, 40.7, "York", 3.8), ("LOS ANGELES", -118.2, 34.1, "Los", 4.05), ("AMERICAN SAMOA", -170.7, -14.3, "American", 5.2)):
        s.pin(lo, la, n, w, side="b", size=58, color=GOLD, end=e)
    top(s, "50% OF HUMANITY", "half#2", 2.99, 110, GOLD, y=600)


N3 = short("s10-deleted-friday", "The Country That Deleted a Friday", 96, C1, "kalimba", "half", theme="night")


@N3.scene("""
This country deleted a Friday.
On Thursday the {29th|twenty-ninth} of December, {2011|twenty eleven}, people in Samoa went to bed. They woke up on Saturday, the {31st|thirty-first}.
The thirtieth never happened. No birthdays. But by order of the government, everybody still got paid for it.
Why? Samoa trades with Australia and New Zealand, and it was always almost a day behind them. So it jumped over the date line.
American Samoa, a hundred and twenty-five kilometres away, stayed. Today, both islands show the same time, on a different date.
All because...
""", level=[(0, -400), (6, -400)], sfx=[("stop", 0.5), ("whoosh", 1), ("tick", "woke"), ("tilt", 3), ("hit", "stayed")], tail=0.0)
def friday(s):
    night.globe(s, (0, dict(lon=-171.8, lat=-14, r=2.0, cy=0.60)), (3, dict(lon=-171.8, lat=-14, r=2.0, cy=0.60)), (3.4, dict(lon=-196, lat=-24, r=0.62, cy=0.50)), (4, dict(lon=-190, lat=-22, r=0.70, cy=0.50)), (4.4, dict(lon=-171.4, lat=-14, r=6.5, cy=0.50)), (6, dict(lon=-171.4, lat=-14, r=6.0, cy=0.50)))
    if s.bt < 3.05:
        calendar(s, [("THURSDAY", "29", "DECEMBER 2011"), ("FRIDAY", "30", "DECEMBER 2011"), ("SATURDAY", "31", "DECEMBER 2011")], 420, 0.05, gone=1 if s.bt >= 0.4 else None, cut="woke" if s.bt > 1 else "deleted", w=270)
    if s.bt < 3 or s.bt > 4.1:
        outline(s, "WS", GOLD)
        outline(s, "AS", TEAL)
    s.pin(-171.8, -13.8, "SAMOA", 0.3, side="b", size=70, color=GOLD, end=4.0)
    if s.bt >= 4:
        s.pin(-172.1, -13.65, "SAMOA", 4.02, sub="FRIDAY, 09:00", side="t", size=66, color=GOLD)
        s.pin(-170.7, -14.3, "AMERICAN SAMOA", "American", sub="THURSDAY, 09:00", side="b", size=66, color=TEAL)
        top(s, "125 KM. ONE DAY.", "different", None, 120, y=560)
    elif s.bt >= 3.1:
        s.pin(174.8, -41, "NEW ZEALAND", 3.3, side="b", size=54, color=ORANGE)
        s.pin(151.2, -33.9, "AUSTRALIA", 3.3, side="t", size=54, color=ORANGE)
        g = s.key(("jumped", 0), (3.95, 1))
        s.route([(-160 - 28 * g, la) for la in np.linspace(38, -58, 40)], 1.0, color=YELLOW, w=6, head=False, dash=(22, 16))
    top(s, "PAID IN FULL", "order", 2.98, 120, GOLD, y=860)


N4 = short("s11-landed-a-year-earlier", "This Plane Landed a Year Before It Took Off", 120, C2, "pluck", "four", theme="night")


@N4.scene("""
This plane took off in {2018|twenty eighteen}, and landed in {2017|twenty seventeen}.
Hawaiian Airlines {446|four four six} was supposed to leave Auckland five minutes before midnight, on New Year's Eve.
It was ten minutes late. So it took off at five past twelve, on the first of January, {2018|twenty eighteen}.
Then it crossed the date line, into yesterday.
It landed in Honolulu at a quarter past ten in the morning, on the thirty-first of December, {2017|twenty seventeen}.
So everybody on board got a second New Year's Eve. All because...
""", level=[(0, 60), (6, 60)], sfx=[("whoosh", 0), ("clock", 1.5), ("clock", 1.6), ("tilt", 2), ("whoosh", 3), ("bell", 4), ("firework", 5)], tail=0.0)
def plane(s):
    akl, hnl = (174.78, -37.0), (-157.92, 21.32)
    night.globe(s, (0, dict(lon=188, lat=-14, r=0.60, cy=0.44)), (1, dict(lon=176, lat=-34, r=1.1, cy=0.46)), (2, dict(lon=176, lat=-34, r=1.2, cy=0.46)), (3, dict(lon=186, lat=-18, r=0.66, cy=0.44)), (4, dict(lon=194, lat=6, r=0.72, cy=0.46)), (5, dict(lon=200, lat=16, r=0.9, cy=0.46)), (6, dict(lon=188, lat=-14, r=0.60, cy=0.44)))
    s.route([(180, x) for x in np.linspace(52, -62, 40)], 1, color=WHITE, w=4, head=False, a=0.45, dash=(18, 16))
    p = s.key((0.05, 0), (0.95, 1)) if s.bt < 1 else s.key((2.4, 0), (3.3, 0.45), (4.0, 0.92), (4.3, 1)) if s.bt >= 2 else 0
    s.route(great_circle(akl, hnl), p, w=10)
    s.pin(*akl, "AUCKLAND", 0.1, sub="1 JAN 2018, 00:05" if s.bt > 2.2 or s.bt < 1 else "31 DEC 2017, 23:55", side="b", size=58)
    s.pin(*hnl, "HONOLULU", 0.5 if s.bt < 1 else 3.6, sub="31 DEC 2017, 10:16", side="t", size=58, color=GOLD)
    top(s, "2018 › 2017", 0.3, 0.98, 160, GOLD, y=430)
    top(s, "10 MINUTES LATE", "late", 2.98, 116, ORANGE, y=430)
    top(s, "YESTERDAY ›", "yesterday", 3.99, 130, GOLD, y=430)


N5 = short("s12-every-time-zone", "Walk Through Every Time Zone in 10 Seconds", 108, C3, "kalimba", "drive", theme="night")


@N5.scene("""
Here, you can walk through every time zone on Earth in ten seconds.
This is the South Pole. All the lines that divide the hours on your map, meet in this one point.
Walk one small circle around it, and you've crossed all twenty-four.
So what time is it here? They use New Zealand's, because that's where the planes come from.
The Sun doesn't help. At the pole, it comes up once a year.
So if you're ever late, just come down here. Because...
""", level=[(0, 300), (6, 300)], sfx=[("wind", 0), ("tilt", 1)] + [("tick", 2.2 + 0.07 * i) for i in range(10)] + [("whoosh", 3)], tail=0.0)
def southpole(s):
    night.globe(s, (0, dict(lon=170, lat=-86, r=1.0, cy=0.46)), (1, dict(lon=172, lat=-70, r=0.62, cy=0.46)), (2, dict(lon=190, lat=-87, r=1.6, cy=0.46)), (3, dict(lon=215, lat=-88.6, r=2.2, cy=0.46)), (4, dict(lon=172, lat=-62, r=0.70, cy=0.46)), (5, dict(lon=172, lat=-80, r=0.8, cy=0.46)), (6, dict(lon=170, lat=-86, r=1.0, cy=0.46)))
    meridians(s, 1.0)
    x, y = s.at(0, -89.98)
    s.pen.circle(x, y, 34, ORANGE, 0.4, blur=16)
    s.pen.circle(x, y, 15, WHITE)
    s.pen.circle(x, y, 9, ORANGE)
    f = s.key((0.0, 0.03), (0.95, 1), ease=lambda v: v) if s.bt < 1 else s.key((2.1, 0), (2.95, 1), ease=lambda v: v)
    if s.bt < 1 or 2.05 < s.bt < 3:
        la = -78 if s.bt < 1 else -83
        ring = [(170 + 360 * f * q, la) for q in np.linspace(0, 1, 60)]
        s.route(ring, 1.0, color=YELLOW, w=10)
        s.pen.text(f"{round(24 * f)} / 24 HOURS", s.W / 2, 440, 130, YELLOW, HEAD, "c", shadow=0.8)
    s.pin(174.8, -41, "NEW ZEALAND", "Zealand", side="t", size=58, color=GOLD, end=4.3)
    top(s, "1 SUNRISE A YEAR", "comes", 4.98, 116, GOLD, y=440)


# ------------------------------------------------------------------ straight through, straight ahead
D1 = short("s13-dig-straight-down", "Dig Straight Down: Where Do You Come Out?", 104, C1, "pluck", "drive")


@D1.scene("""
If everybody on Earth dug straight down, four out of five would come out in the ocean.
Here is the planet, with its own other side laid on top. Orange is land with land right behind it.
It's almost nothing. China, and the south of South America. Spain and New Zealand. Indonesia and the Amazon.
From the United States, you don't get China. You get the Indian Ocean. India and Nigeria? Also water.
The best place to dig is the Philippines. Every single person there would come out on land. Nearly all of them in Brazil.
So check your side before you start. Because...
""", level=[(0, 0), (6, 0)], sfx=[("drill" if False else "rush", 0, dict(dur=2.6)), ("tilt", 1), ("whoosh", 2), ("whoosh", 3), ("hit", "Brazil")], tail=0.0)
def dig(s):
    flip.globe(s, (0, dict(lon=20, lat=20, r=0.50, cy=0.46)), (1, dict(lon=70, lat=20, r=0.47, cy=0.46)), (2, dict(lon=104, lat=30, r=0.56, cy=0.46)), (2.3, dict(lon=104, lat=34, r=0.62, cy=0.46)), (s.on("Spain"), dict(lon=0, lat=38, r=0.90, cy=0.46)), (s.on("Indonesia"), dict(lon=112, lat=-2, r=0.80, cy=0.46)), (3, dict(lon=112, lat=-2, r=0.80, cy=0.46)), (3.35, dict(lon=-98, lat=36, r=0.66, cy=0.46)), (3.7, dict(lon=-98, lat=36, r=0.66, cy=0.46)), (4, dict(lon=60, lat=14, r=0.56, cy=0.46)),
               (4.4, dict(lon=122, lat=12, r=1.1, cy=0.46)), (5, dict(lon=122, lat=12, r=1.2, cy=0.46)), (6, dict(lon=20, lat=20, r=0.50, cy=0.46)), show=s.key((1.0, 0), (1.4, 1), (5.2, 1), (5.9, 0)))
    top(s, "4 OUT OF 5", 0.45, 0.98, 170, "#5FD7E6", y=430)
    top(s, "LAND ON LAND", "Orange", 1.98, 130, ORANGE, y=430)
    if 1.98 < s.bt < 3:
        for a, b, n, m, lo, la in (("China", "Spain", "CHINA", "ARGENTINA & CHILE", 104, 33), ("Spain", "Indonesia", "SPAIN", "NEW ZEALAND", -4, 40), ("Indonesia", 3.0, "INDONESIA", "BRAZIL & COLOMBIA", 113, -2)):
            s.pin(lo, la, n, a, sub="› " + m, side="t", size=64, color=ORANGE, end=b)
    s.pin(-98, 38, "USA", "United", sub="› INDIAN OCEAN", side="t", size=70, color=TEAL, end=3.72)
    s.pin(78, 21, "INDIA", "India", sub="› PACIFIC", side="t", size=60, color=TEAL, end=4.1)
    s.pin(8, 9.5, "NIGERIA", "Nigeria", sub="› PACIFIC", side="b", size=60, color=TEAL, end=4.1)
    s.pin(122, 13, "PHILIPPINES", "Philippines", sub="› BRAZIL", side="t", size=70, color=ORANGE, end=5.1)


D2 = short("s14-longest-straight-line", "Sail From Pakistan to Russia in a Straight Line", 100, C2, "string", "drive")


def _line(n=400):
    a, b = np.array([66 + 40 / 60, 25 + 17 / 60]), np.array([162 + 14 / 60, 58 + 37 / 60])
    v = lambda p: np.array([math.cos(math.radians(p[1])) * math.cos(math.radians(p[0])), math.cos(math.radians(p[1])) * math.sin(math.radians(p[0])), math.sin(math.radians(p[1]))])
    A, B = v(a), v(b)
    m = np.cross(A, B)
    m /= np.linalg.norm(m)
    w = np.linspace(0, 2 * math.pi - math.acos(float(A @ B)), n)[:, None]
    P = np.cos(w) * A - np.sin(w) * np.cross(m, A)
    return np.stack([np.degrees(np.unwrap(np.arctan2(P[:, 1], P[:, 0]))), np.degrees(np.arcsin(P[:, 2]))], 1)


LINE = _line()


@D2.scene("""
You can sail from Pakistan to Russia in one straight line, and never touch land.
It's thirty-two thousand kilometres. That's eighty percent of the way around the planet.
You head south, squeeze between Africa and Madagascar, and slip past the bottom of South America.
Then comes the entire Pacific Ocean. And the first land you see is Russia.
On a flat map, it looks like a wild curve. On the real Earth, you never turn the wheel once.
In {2018|twenty eighteen}, two researchers proved there's no longer one. So, one more time...
""", level=[(0, 0), (6, 0)], sfx=[("sea", 0), ("whoosh", 1), ("sea", 2), ("tilt", 4), ("hit", 5)], tail=0.0)
def straight(s):
    f = s.key((0.1, 0.0), (0.95, 0.05), (1.95, 0.08), ("squeeze", 0.11), ("Madagascar", 0.18), ("slip", 0.25), ("America", 0.48), (3, 0.56), (3.95, 1.0), (6, 1.0), ease=lambda x: x)
    i = min(int(f * 399), 399)
    if 4 <= s.bt < 5:
        s.flat((4, dict(w=1.72, x=0.0, y=-0.14)), center=-60)
        s.route(LINE, 1.0, w=9)
        s.pen.text("SAME LINE, FLAT MAP", s.W / 2, 470, 96, WHITE, HEAD, "c", s.rise(4.05, 0.3), shadow=0.9)
        return
    look_at = LINE[min(int(clamp(f + 0.02) * 399), 399)]
    if s.bt >= 5:
        s.globe((5, dict(lon=LINE[230][0], lat=-28, r=0.47, cy=0.46)), (6, dict(lon=LINE[0][0] - 360, lat=14, r=0.50, cy=0.46)))
    else:
        r = s.key((0, 0.72), (1, 0.62), (1.4, 0.48), (2, 0.62), (3, 0.56), (3.4, 0.48), (4, 0.62))
        s.globe((0, dict(lon=float(look_at[0]), lat=float(look_at[1]) * 0.8, r=r, cy=0.46)))
    s.route(LINE, f, w=11)
    s.pin(*LINE[0], "PAKISTAN", 0.05, side="r", size=60)
    s.pin(*LINE[-1], "RUSSIA", "Russia#2", side="t", size=60)
    top(s, "32,090 KM", "thirty", 1.98, 150, ORANGE, y=430)
    for w, n, lo, la in (("Africa", "AFRICA", 31, -14), ("Madagascar", "MADAGASCAR", 47, -20), ("bottom", "SOUTH AMERICA", -69, -47)):
        if 2 <= s.bt < 3.05:
            x, y = s.at(lo, la)
            s.pen.text(n, x, y, 50, WHITE, BOLD, "c", s.rise(w, 0.3), shadow=0.95)
