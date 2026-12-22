"""If Earth Stopped Spinning, the Oceans Would Go Here."""
from film import *
from sound import Score
from still import city, flat, globe, hud, rise

F = Film("03-earth-stops-spinning", "If Earth Stopped Spinning, the Oceans Would Go Here",
         music=Score(tempo=76, chords=[[36, 55, 60, 63, 67], [44, 56, 60, 63, 68], [41, 56, 60, 65, 68], [43, 55, 59, 62, 67]], lead="string", pattern=(0, 2, 1, 3, 2, 4, 3, 1), groove="half", bright=1100, seed="standstill"))


F.sub = (880, 1040)


def day(h):
    """Share of today's speed when a day lasts h hours."""
    return 24 / h


M1, M15, M30, H1 = day(24 + 1 / 60), day(24.25), day(24.5), day(25)


def sea(ctx, x0, x1, y, bottom, a=1.0, color="#1E8FB5"):
    """A slice of water with a moving surface."""
    xs = np.linspace(x0, x1, 60)
    top = [(x, y + 5 * math.sin(x / 38 + ctx.t * 2.6) + 3 * math.sin(x / 17 - ctx.t * 1.9)) for x in xs]
    ctx.pen.poly([top + [(x1, bottom), (x0, bottom)]], color, 0.62 * a)
    ctx.pen.line(top, "#A9E9F2", 5, 0.95 * a)


def big_ben(ctx, x, y0, k, a=1.0):
    p, X, Y = ctx.pen, lambda m: x + m * k, lambda m: y0 - m * k
    body, trim = "#C9A66B", "#8E6F42"
    p.rect(X(-6), Y(62), 12 * k, 62 * k, body, a)
    for m in range(-5, 6, 2):
        p.rect(X(m) - 1.5, Y(48), 3, 48 * k, trim, 0.6 * a)
    p.rect(X(-7), Y(63), 14 * k, 14 * k, body, a)
    p.rect(X(-7.4), Y(64), 14.8 * k, 1.6 * k, trim, a)
    p.circle(X(0), Y(55), 4.6 * k, trim, a)
    p.circle(X(0), Y(55), 4.0 * k, WHITE, a)
    p.line([(X(0), Y(55)), (X(0), Y(58.2))], INK, 5, a)
    p.line([(X(0), Y(55)), (X(1.9), Y(54.1))], INK, 5, a)
    p.rect(X(-5.6), Y(71), 11.2 * k, 7 * k, trim, a)
    p.poly([[(X(-6.2), Y(71)), (X(6.2), Y(71)), (X(2.6), Y(83)), (X(-2.6), Y(83))]], "#5C6B73", a)
    p.poly([[(X(-3), Y(84)), (X(3), Y(84)), (X(0), Y(96))]], "#5C6B73", a)


def eiffel(ctx, x, y0, k, a=1.0):
    p, X, Y = ctx.pen, lambda m: x + m * k, lambda m: y0 - m * k
    c = "#B98A5A"
    w = lambda h: 62.5 * math.exp(-h / 78) + 2.2
    hs = np.linspace(0, 300, 60)
    outer = [(X(-w(h)), Y(h)) for h in hs] + [(X(w(h)), Y(h)) for h in hs[::-1]]
    arch = [(X(37 * math.cos(t)), Y(41 * math.sin(t))) for t in np.linspace(0, math.pi, 30)]
    v = lambda h: max(w(h) - 15 * math.exp(-h / 150) - 1.5, 0)
    mid = [(X(-v(h)), Y(h)) for h in np.linspace(61, 112, 20)] + [(X(v(h)), Y(h)) for h in np.linspace(112, 61, 20)]
    up = [(X(-v(h)), Y(h)) for h in np.linspace(120, 190, 20)] + [(X(v(h)), Y(h)) for h in np.linspace(190, 120, 20)]
    p.poly([outer, arch, mid, up], c, a)
    for h, e in ((57, 6), (115, 4), (276, 3)):
        p.rect(X(-w(h) - e), Y(h + 3), 2 * (w(h) + e) * k, 5 * k, "#8A6238", a)
    p.rect(X(-1), Y(330), 2 * k, 32 * k, c, a)


def liberty(ctx, x, y0, k, a=1.0):
    p, X, Y = ctx.pen, lambda m: x + m * k, lambda m: y0 - m * k
    stone, edge, green, dark = "#C9B691", "#9C8A68", "#86BCA6", "#5E9482"
    p.rect(X(-30), Y(8), 60 * k, 8 * k, edge, a)
    p.poly([[(X(-15), Y(8)), (X(15), Y(8)), (X(11), Y(20)), (X(-11), Y(20))]], stone, a)
    p.poly([[(X(-9.5), Y(20)), (X(9.5), Y(20)), (X(7), Y(44)), (X(-7), Y(44))]], stone, a)
    p.rect(X(-8), Y(47), 16 * k, 3 * k, edge, a)
    for m in (-5.4, 0, 5.4):
        p.rect(X(m) - 1.1 * k, Y(38), 2.2 * k, 12 * k, edge, 0.8 * a, 4)
    p.poly([[(X(-5.6), Y(47)), (X(5.8), Y(47)), (X(4.4), Y(60)), (X(3.9), Y(71)), (X(1.6), Y(73.6)), (X(-1.6), Y(73.6)), (X(-3.7), Y(71)), (X(-4.6), Y(60))]], green, a)
    for m in (-3.2, -1.2, 1.0, 3.0):
        p.line([(X(m * 1.35), Y(47.4)), (X(m), Y(66))], dark, 3, 0.7 * a)
    p.poly([[(X(-3.9), Y(71.5)), (X(-1.7), Y(73.4)), (X(-4.4), Y(85.4)), (X(-6.2), Y(85))]], green, a)
    p.rect(X(-7.1), Y(87), 3.6 * k, 2 * k, dark, a)
    p.poly([[(X(-6.7), Y(87)), (X(-3.9), Y(87)), (X(-4.5), Y(90.5)), (X(-5.4), Y(93.4)), (X(-6.3), Y(90.5))]], YELLOW, a)
    p.poly([[(X(2.4), Y(63)), (X(6.0), Y(64.2)), (X(6.6), Y(71.4)), (X(3.4), Y(70.6))]], dark, a)
    p.circle(X(0), Y(76.6), 2.5 * k, green, a)
    for i in range(7):
        t = math.radians(20 + i * 23.3)
        p.line([(X(2.0 * math.cos(t)), Y(78 + 1.6 * math.sin(t))), (X(5.4 * math.cos(t)), Y(78 + 5.0 * math.sin(t)))], green, 5, a)


def gauge(ctx, tower, name, tall, lon, lat, ground, f0, f1, k, y0, start, label_x=1130):
    """A landmark with the new sea level drawn against it, to scale."""
    p = ctx.pen
    p.fade(0.50, INK)
    tower(ctx, 960, y0, k)
    f = lerp(f0, f1, ctx.key((start, 0), (start + 0.45, 1)))
    lv = rise(lon, lat, f)
    y = y0 - max(lv - ground, 0) * k
    sea(ctx, 520, 1400, y, y0)
    p.line([(520, y0), (1400, y0)], SAND, 4)
    p.text(name, label_x, 270, 56, WHITE, BOLD, shadow=0.9, a=ctx.rise(start + 0.03, 0.4))
    p.text(tall, label_x, 312, 34, SAND, TEXT, shadow=0.9, a=ctx.rise(start + 0.03, 0.4))
    p.text(f"SEA +{lv:.0f} m", label_x + 60, y - 22, 56, "#A9E9F2", BOLD, shadow=0.9)


# ------------------------------------------------------------------ hook
@F.scene("""
This is Earth, with its spin switched off.
London is nearly three kilometres underwater. Singapore stands higher than {La Paz|la pahss} does today.
It's the same planet, with the same amount of water. We only changed one thing.
""", level=[(0, 0.0), (2.2, 0.0), (3, 1.0)], sfx=[("drone", 0), ("hit", 1), ("rush", 2.3)], music=0.7, tail=0.2)
def opening(s):
    w = s.on("Singapore")
    globe(s, (0, dict(lon=30, lat=6, r=0.60)), (1, dict(lon=8, lat=34, r=0.60)), (w - 0.12, dict(lon=30, lat=30, r=0.59)), (w + 0.12, dict(lon=94, lat=8, r=0.56)), (3, dict(lon=128, lat=8, r=0.52)))
    city(s, -0.12, 51.5, "LONDON", 1.0, w - 0.02, ground=11, mode="new", size=60)
    city(s, 103.8, 1.35, "SINGAPORE", w, 2.5, ground=15, mode="new", size=60)
    s.big("NO SPIN", 190, 0.25, 0.98, size=170, color=ORANGE)


@F.scene("""
Right now, if you stand on the equator, the ground is carrying you east at almost {1,700|seventeen hundred} kilometres an hour.
That spin flings the oceans outwards. The sea around the equator is piled up more than four kilometres higher than it would be on a planet standing still.
So what happens if we turn the spin down, slowly, and let the water go where it wants?
We took real elevation data for the whole planet, froze the rock in place, and ran the numbers.
""", level=[(0, 1.0), (4, 1.0)], sfx=[("whoosh", 0), ("tilt", 2)], music=1.4)
def why(s):
    globe(s, (0, dict(lon=128, lat=8, r=0.52)), (1, dict(lon=190, lat=0, r=0.36)), (3, dict(lon=330, lat=0, r=0.36)), (4, dict(lon=390, lat=20, r=0.46)))
    g, p = s._globe, s.pen
    a = s.window(1.0, 2.95)
    if a > 0:
        f = s.key((1.1, 0.0), (1.6, 1.0), (2.2, 1.0), (2.85, 0.12))
        t = np.linspace(0, 2 * math.pi, 181)
        ring = lambda r: np.stack([g["x"] + r * np.cos(t), g["y"] + r * np.sin(t)], 1)
        wet = g["r"] * (1.03 + 0.30 * f * np.cos(t) ** 2)
        p.poly([ring(wet), ring(np.full(181, g["r"]))], TEAL, 0.55 * a)
        p.line(ring(wet), "#A9E9F2", 4, a)
        p.text("THE SEA'S BULGE", g["x"] + g["r"] * 1.44, g["y"] - 8, 48, WHITE, BOLD, a=a * f, shadow=0.9)
        p.text("not to scale", g["x"] + g["r"] * 1.44, g["y"] + 36, 32, SAND, TEXT, a=a * f, shadow=0.9)
    s.big("1,670 KM/H", 170, "almost", 0.98, size=130)
    s.big("SAME WATER. SAME ROCK. LESS SPIN.", 170, "froze", size=90)


@F.scene("""
And no, we're not doing it in one second. If the ground stopped dead, everything that isn't bolted down would keep flying east, at almost twice the speed of a passenger jet.
That would be a very short video. So we'll do it gently, one minute at a time.
""", level=[(0, 1.0), (2, 1.0)], sfx=[("whoosh", "keep"), ("stop", 1)], music=1.5)
def gently(s):
    globe(s, (0, dict(lon=30, lat=20, r=0.46)), (0.4, dict(lon=24, lat=4, r=0.48)), (2, dict(lon=24, lat=4, r=0.46)))
    g, p, u = s._globe, s.pen, s.since("keep")
    a = clamp(u / 0.2) * (1 - s.rise(1.02, 0.5))
    if a > 0:
        r = np.random.default_rng(11)
        for i in range(90):
            la, x0, v, d = r.uniform(-0.94, 0.94), r.uniform(-1, 1), r.uniform(0.8, 1.25), r.uniform(0, 0.5)
            q = math.sqrt(1 - la * la)
            x = g["x"] + g["r"] * (x0 * q + v * max(u - d, 0) ** 1.3 * 1.5 * q)
            n = 40 + 150 * clamp(u - d) * q
            if u > d:
                p.line([(x - n, g["y"] - la * g["r"]), (x, g["y"] - la * g["r"])], SAND if i % 3 else ORANGE, 3 + 2 * q, a * 0.85)
    s.big("1,670 KM/H, WITHOUT BRAKES", 170, "twice", 0.98, size=100, color=ORANGE)


# ------------------------------------------------------------------ small changes
@F.scene("""
Start small. Make every day one minute longer. Just one.
The sea drops by five metres at the equator, and all of that water slides towards the poles.
In Amsterdam, it rises by five metres. In {St|Saint} Petersburg, by seven.
Sixteen million people already have to move. For one minute.
""", level=[(0, 1.0), (0.4, 1.0), (1.6, M1), (4, M1)], sfx=[("hit", 0.4), ("sea", 1.6)], music=1.3)
def minute(s):
    globe(s, (0, dict(lon=30, lat=20, r=0.46)), (1, dict(lon=14, lat=6, r=0.56)), (2, dict(lon=10, lat=36, r=0.85)), (2.6, dict(lon=15, lat=55, r=1.9)), (4, dict(lon=19, lat=56, r=2.05)))
    hud(s)
    if s.bt < 2:
        s.route([(-60, 0), (100, 0)], s.key((1.0, 0), (1.5, 1)), color=SAND, w=5, head=False, dash=(18, 12))
        city(s, 9.45, 0.4, "EQUATOR", 1.15, 1.95, side="r")
    city(s, 4.9, 52.37, "AMSTERDAM", "Amsterdam", side="b", size=56)
    city(s, 30.3, 59.94, "ST PETERSBURG", "Petersburg", side="t", size=56)
    s.big("+1 MINUTE", 200, "Just", 1.4, size=170, color=ORANGE)


@F.scene("""
Fifteen minutes longer.
In London, the sea is now seventy-two metres higher than today. The water is above the clock on Big Ben.
But look at Singapore. There, the sea has dropped by seventy-seven metres.
The shallow water between Thailand, Borneo and Java has almost gone, and Singapore isn't an island any more.
""", level=[(0, M1), (0.95, M15), (4, M15)], sfx=[("rush", 0, dict(dur=2.4)), ("sea", 1), ("whoosh", 2)], music=1.7)
def quarter(s):
    if 0.98 <= s.bt < 2:
        globe(s, (1, dict(lon=-8, lat=51, r=2.2)), (2, dict(lon=-5, lat=52, r=2.5)))
        gauge(s, big_ben, "BIG BEN", "96 m TALL", -0.12, 51.5, 5, 1.0, M15, 5.9, 790, 1.02)
        hud(s)
        return
    globe(s, (0, dict(lon=16, lat=50, r=1.4)), (1, dict(lon=-2, lat=52, r=2.3)), (2, dict(lon=100, lat=10, r=1.1)), (3, dict(lon=106, lat=3, r=2.0)), (4, dict(lon=107, lat=2, r=2.2)))
    hud(s)
    if s.bt < 1:
        city(s, -0.12, 51.5, "LONDON", 0.4, size=56)
        return
    city(s, 103.8, 1.35, "SINGAPORE", 2.15, side="l", size=56)
    for lon, lat, n in ((101, 15.4, "THAILAND"), (114, 1, "BORNEO"), (110, -7.3, "JAVA")):
        x, y = s.at(lon, lat)
        s.pen.text(n, x, y, 44, WHITE, BOLD, "c", s.rise(n.capitalize(), 0.3), shadow=0.95)


@F.scene("""
Half an hour longer, and one country gets pulled in both directions.
In New York, the sea is up by forty-seven metres. It's almost at the feet of the Statue of Liberty.
But in Florida, it has dropped by sixty-six. The beach is up to a hundred and eighty kilometres further out, and the state has doubled in size.
""", level=[(0, M15), (0.95, M30), (3, M30)], sfx=[("rush", 0, dict(dur=2.4)), ("sea", 1), ("whoosh", 2)], music=1.8)
def split(s):
    if 0.98 <= s.bt < 2:
        globe(s, (1, dict(lon=-72, lat=40, r=2.3)), (2, dict(lon=-71, lat=40.4, r=2.6)))
        gauge(s, liberty, "STATUE OF LIBERTY", "93 m, WITH PEDESTAL", -74.04, 40.69, 3, 1.0, M30, 6.0, 800, 1.02)
        hud(s)
        return
    globe(s, (0, dict(lon=-60, lat=20, r=0.9)), (1, dict(lon=-78, lat=36, r=1.5)), (2, dict(lon=-80, lat=30, r=2.0)), (3, dict(lon=-82, lat=27.4, r=3.2)))
    hud(s)
    if s.bt < 1:
        city(s, -74, 40.7, "NEW YORK", 0.3, size=56)
        city(s, -80.2, 25.8, "MIAMI", 0.45, size=56)
        return
    city(s, -80.2, 25.8, "MIAMI", 2.1, size=56)
    p = s.key(("beach", 0), ("kilometres", 1))
    if p > 0:
        s.route([(-81.8, 26.14), (-83.62, 26.14)], p, color=ORANGE, w=6)
        x, y = s.at(-83.7, 26.14)
        s.pen.text("180 KM", x - 24, y + 16, 60, WHITE, HEAD, "r", s.rise("kilometres", 0.3), shadow=0.9)
    s.big("FLORIDA × 2", 200, "doubled", size=150, color=YELLOW)


@F.scene("""
One hour longer. A twenty-five hour day. Honestly, that sounds quite nice.
But in Paris, the sea is more than two hundred metres up, and over half of the Eiffel Tower is under it.
Three quarters of a billion people have lost their homes.
And the planet is still spinning at ninety-six percent of its normal speed.
""", level=[(0, M30), (0.9, H1), (4, H1)], sfx=[("rush", 0, dict(dur=3.0)), ("hit", 2)], music=2.0)
def hour(s):
    if 0.98 <= s.bt < 2:
        globe(s, (1, dict(lon=2, lat=48, r=2.2)), (2, dict(lon=4, lat=48.5, r=2.4)))
        gauge(s, eiffel, "EIFFEL TOWER", "330 m TALL", 2.3, 48.86, 33, 1.0, H1, 1.75, 800, 1.02, 1090)
        hud(s)
        return
    globe(s, (0, dict(lon=-40, lat=40, r=0.8)), (1, dict(lon=10, lat=50, r=1.2)), (2, dict(lon=-10, lat=50, r=0.62)), (4, dict(lon=-70, lat=44, r=0.60)))
    hud(s)
    s.big("96% SPEED", 210, "ninety", size=150, color=ORANGE)


@F.scene("""
But the ocean isn't rising everywhere. There's a line, around thirty-five degrees north and south, where almost nothing happens.
Tokyo sits right next to it. The sea there came up by less than five metres, stopped, and now it's already going back down.
Beyond that line, towards the poles, the water climbs. Between the two lines, the beaches just keep walking away from you.
""", level=[(0, H1), (1, H1), (2, day(26)), (3, day(28))], sfx=[("tilt", 0), ("whoosh", 2)], music=1.5)
def hinge(s):
    k = [(0, dict(lon=-100, lat=18, r=0.52, cy=0.5)), (0.9, dict(lon=110, lat=26, r=0.62, cy=0.5)), (1.2, dict(lon=138, lat=35, r=1.7, cy=0.5)), (2, dict(lon=139, lat=35, r=1.9, cy=0.5)), (2.5, dict(lon=100, lat=2, r=0.42, cy=0.445)), (3, dict(lon=70, lat=2, r=0.42, cy=0.445))]
    globe(s, *k)
    hud(s)
    lon0 = track(s.bt, k)["lon"]
    for lat in (35.3, -35.3):
        s.route([(lon0 - 88 + i * 4, lat) for i in range(45)], min(s.rise(0.45, 0.6), 1.0), color=YELLOW, w=5, head=False, a=0.95)
    city(s, 139.7, 35.7, "TOKYO", 1.05, 2.05, side="l", size=60)
    if s.bt > 2:
        for lat, t, w in ((58, "RISING", "climbs"), (0, "FALLING", "Between"), (-56, "RISING", "climbs")):
            if lat < 0 and s.film.captions:
                continue                                       # the subtitles sit there
            x, y = s.at(lon0, lat)
            s.pen.text(t, x, y + 20, 76, WHITE if t == "RISING" else SAND, HEAD, "c", s.rise(w, 0.3), shadow=0.9)


@F.scene("""
And as the middle of the planet dries out, the continents start holding hands.
When a day lasts thirty hours, you can walk from Asia to Australia. At thirty-one, from Cuba to Florida.
At forty-four, Madagascar joins Africa.
And the Maldives, the lowest country on the planet, turn into a mountain range, three kilometres high.
""", level=[(0, day(28)), (1, day(30)), (2, day(31.5)), (3, day(44)), (4, day(44.5))], sfx=[("rush", 0, dict(dur=3.0)), ("whoosh", "Cuba"), ("rush", 2, dict(dur=2.4)), ("tilt", 3)], music=1.9)
def joins(s):
    c = s.on("Cuba")
    globe(s, (0, dict(lon=70, lat=8, r=0.47)), (1, dict(lon=118, lat=-2, r=1.1)), (c - 0.18, dict(lon=121, lat=-5, r=1.25)), (c, dict(lon=-79, lat=24, r=1.6)), (2, dict(lon=-79, lat=24, r=1.8)), (2.4, dict(lon=42, lat=-16, r=1.25)), (3, dict(lon=44, lat=-17, r=1.35)), (3.35, dict(lon=74, lat=6, r=1.1)), (4, dict(lon=74, lat=4, r=1.6)))
    hud(s)
    if s.bt < c - 0.05:
        s.route([(101, 3), (105, -3), (111, -7.4), (117, -8.6), (122, -9.2), (124.5, -10.4), (127, -13), (131.5, -14.5), (134, -20)], s.key((1.1, 0), (c - 0.2, 1)))
    elif s.bt < 2.05:
        s.route([(-79.5, 22.4), (-78.6, 23.2), (-79.3, 24.6), (-79.4, 26.6), (-81.2, 27.6)], s.key((c + 0.05, 0), (1.98, 1)))
    elif s.bt < 3:
        s.route([(36.5, -13.5), (40.5, -15.6), (43.4, -16.6), (46.8, -18.6)], s.key((2.3, 0), (2.9, 1)))
    else:
        city(s, 73.5, 4.2, "MALDIVES", "Maldives", ground=1, mode="new", size=60)


# ------------------------------------------------------------------ all the way
@F.scene("""
Forty-eight hours. The day is now twice as long, so you'd think we're halfway there.
We're not. The push of the spin depends on the square of the speed, and three quarters of it is already gone.
In Moscow, the sea has risen by almost three kilometres. Canada is a sea.
And at the equator, the bottom of the ocean is starting to look at the sky.
""", level=[(0, day(44.5)), (0.6, day(48)), (4, day(52))], sfx=[("boom", 0), ("hit", 1)], music=2.3)
def double(s):
    globe(s, (0, dict(lon=74, lat=6, r=0.50)), (1, dict(lon=30, lat=46, r=0.56)), (2, dict(lon=38, lat=54, r=0.80)), (2.6, dict(lon=-60, lat=54, r=0.66)), (3, dict(lon=-88, lat=52, r=0.70)), (4, dict(lon=-30, lat=2, r=0.62)))
    hud(s)
    city(s, 37.6, 55.75, "MOSCOW", "Moscow", 2.6, size=56)
    s.big("HALF THE SPEED", 210, "twice", 0.98, size=130)
    s.big("75% DONE", 210, "three", 1.98, size=150, color=ORANGE)


@F.scene("""
And now, we stop it.
[1.4]
There's no sunrise tomorrow. Without spin, one day lasts a whole year: six months of sun, then six months of night.
And when the sun does finally come up, it comes up in the west.
""", level=[(0, day(52)), (0.7, 0.0), (4, 0.0)], sfx=[("stop", 0.7), ("wind", 1)], music=[(0, 2.0), (0.6, 2.0), (0.75, 0.0), (2, 0.25), (4, 0.6)], gap=0.4)
def stop(s):
    n = s.key((1.9, 0), (2.4, 1))
    globe(s, (0, dict(lon=-30, lat=2, r=0.62)), (0.7, dict(lon=-4, lat=6, r=0.56)), (4, dict(lon=-4, lat=6, r=0.54)), night=n, sunlon=-128 + 78 * s.key((2.6, 0), (4, 1), ease=lambda x: x))
    hud(s)
    s.big("ONE DAY = ONE YEAR", 210, "whole", 2.98, size=120)
    s.big("SUNRISE IN THE WEST", 210, "west", size=120, color=YELLOW)


@F.scene("""
The line between day and night now crawls. At the equator, it moves at about four and a half kilometres an hour.
That's walking speed. You could stroll along with the sunset, all the way around the planet, and the sun would never go down.
You'd just have to keep going for a year. Without sleeping.
""", level=[(0, 0.0), (3, 0.0)], sfx=[("tilt", 0), ("tick", 1), ("tick", 1.1), ("tick", 1.2)], music=1.2)
def sunset(s):
    L = -36 + 24 * s.bt
    globe(s, (0, dict(lon=-20, lat=6, r=0.54)), (1, dict(lon=-4, lat=4, r=0.80)), (3, dict(lon=44, lat=4, r=0.86)), night=1.0, sunlon=L + 90)
    a = s.rise("walking", 0.4)
    if a > 0:
        s.route([(-12 - 0.5 * i, 0) for i in range(24, 0, -1)] + [(x, 0) for x in np.linspace(-12, L, 12)], 1.0, color=YELLOW, w=6, a=a, dash=(16, 12))
        x, y = s.at(L, 0)
        s.pen.plate(x + 34, y - 78, "YOU", 48, a=a)
    s.big("4.6 KM/H", 190, "four", 0.98, size=150, color=YELLOW)
    s.big("40,075 KM TO GO", 190, "year", size=120)


@F.scene("""
It's not all bad. There are no hurricanes any more, because a storm needs the planet's spin to start turning.
And you'd weigh a little more. At the equator, somebody who weighs seventy kilos today would gain about two hundred and forty grams.
And for once, it's not the food.
""", level=[(0, 0.0), (3, 0.0)], sfx=[("wind", 0), ("stop", "spin"), ("whoosh", 1)], music=1.3)
def storms(s):
    globe(s, (0, dict(lon=-48, lat=14, r=0.82)), (1, dict(lon=-56, lat=16, r=1.0)), (1.3, dict(lon=-20, lat=0, r=0.52)), (3, dict(lon=20, lat=0, r=0.50)))
    p = s.pen
    if s.bt < 1.1:
        x0, y0 = s.at(-54, 15)
        u = 1 - s.key(("spin", 0), (0.98, 1))
        a = s.rise(0.1, 0.5) * (1 - smooth((s.bt - 0.93) / 0.12))
        R = 270
        for j in range(5):
            for w, al in ((40, 0.16), (17, 0.75)):
                r = np.linspace(0.10, 1.0, 50)
                t = j * 2 * math.pi / 5 + 2.6 * u * np.log(r) - s.t * 1.9 * u
                p.line([(x0 + R * q * math.cos(b), y0 + R * q * 0.92 * math.sin(b)) for q, b in zip(r, t)], WHITE, w * (0.5 + 0.5 * u), al * a * (0.35 + 0.65 * u), blur=6 if w > 20 else 2)
        if u > 0.3:
            p.circle(x0, y0, 17, "#1C5D8C", 0.9 * a)
        s.big("NO SPIN, NO HURRICANES", 190, "needs", 0.98, size=100)
    else:
        v = 70 + 0.243 * s.key(("gain", 0), (1.98, 1))
        a = s.rise("weigh", 0.4)
        p.rect(660, 330, 600, 260, INK, 0.86 * a, 26)
        p.rect(660, 330, 600, 260, SAND, 0.9 * a, 26, stroke=5)
        p.text(f"{v:.2f}", 960, 505, 170, YELLOW if v > 70.01 else WHITE, HEAD, "c", a)
        p.text("KG", 960, 562, 44, SAND, BOLD, "c", a)


# ------------------------------------------------------------------ the new world
@F.scene("""
So this is the new map of the world.
Today, a third of the ocean's water lies in the far north and the far south. Now, it's almost four fifths.
The northern sea covers nearly all of Europe, Russia and Canada. Fifty-one capital cities are underwater.
And around the middle, there are eighty-three million square kilometres of new land. That's more than Africa and Asia put together.
""", level=[(0, 0.0), (4, 0.0)], sfx=[("tilt", 0), ("swell", 3)], music=1.9)
def newmap(s):
    flat(s, center=20.0, w=1.0, y=0.0)
    hud(s)
    for lon, lat, t in ((16, 58, "33% → 79% OF THE WATER"), (16, -58, "")):
        x, y = s.at(lon, lat)
        if t:
            s.big("WATER NEAR THE POLES", y - 40, "third", 1.98, size=64)
            s.big(f"{32 + 47 * s.key(('almost', 0), (1.95, 1)):.0f}%", y + 74, "third", 1.98, size=130, color="#A9E9F2")
    s.big("51 CAPITALS UNDERWATER", 250, "capital", 2.98, size=96)
    s.big("+83 MILLION KM² OF LAND", 560, "eighty", size=120, color=YELLOW)


@F.scene("""
Let's look around. In Europe, the Alps are an island, and Spain has joined Africa.
The highest point in Britain is two and a half kilometres below the surface.
Nobody needs the Panama Canal any more. It's four kilometres up in the mountains, and ships sail straight across Canada.
And Antarctica's ice, kilometres thick, has lifted off the rock and floated away.
""", level=[(0, 0.0), (4, 0.0)], sfx=[("whoosh", 0), ("sea", 1), ("whoosh", 2), ("wind", 3)], music=1.6)
def tour(s):
    c = s.on("ships")
    globe(s, (0, dict(lon=20, lat=30, r=0.8)), (0.3, dict(lon=8, lat=40, r=2.0)), (0.8, dict(lon=1, lat=36.5, r=2.2)), (1, dict(lon=-3, lat=40, r=2.2)), (1.4, dict(lon=-5, lat=56, r=2.6)), (2, dict(lon=-6, lat=56, r=2.7)), (2.3, dict(lon=-79, lat=6, r=2.4)), (c, dict(lon=-82, lat=14, r=1.4)), (c + 0.25, dict(lon=-98, lat=55, r=0.86)), (3, dict(lon=-104, lat=56, r=0.86)), (3.35, dict(lon=-60, lat=-66, r=0.72)), (4, dict(lon=-10, lat=-70, r=0.76)))
    city(s, 7.7, 45.9, "THE ALPS", "Alps", 1.0, ground=4600, mode="new", size=60, side="t")
    city(s, -5.6, 35.95, "GIBRALTAR", "Spain", 1.0, ground=-280, mode="new", size=56, side="b")
    city(s, -5.0, 56.8, "BEN NEVIS", 1.15, 2.05, ground=1345, mode="new", size=60)
    city(s, -79.6, 9.1, "PANAMA CANAL", 2.15, c - 0.03, ground=0, mode="new", size=60)
    if c + 0.05 < s.bt < 3.1:
        s.route([(-42, 47), (-62, 52), (-82, 57), (-104, 59.5), (-126, 59.5), (-142, 57), (-158, 50)], s.key((c + 0.08, 0), (2.98, 1)), w=8)
    if s.bt > 3:
        r, u = np.random.default_rng(8), s.key((3.25, 0), (4, 1), ease=lambda x: x)
        for i in range(120):
            lo, la, sz, v = r.uniform(-180, 180), -90 + 24 * math.sqrt(r.uniform(0, 1)), r.uniform(9, 34), r.uniform(0.4, 1.0)
            x, y = s.at(lo + 12 * u * v, la + 17 * u * v)
            if math.isfinite(x):
                t = np.linspace(0, 2 * math.pi, 7)[:-1] + r.uniform(0, 1, 6) * 0.7
                q = sz * (1 - 0.25 * u) * (0.7 + 0.5 * r.uniform(0, 1, 6))
                f = 0.95 * s.rise(3.12, 0.8)
                s.pen.poly([[(x + 4 + a * math.cos(b), y + 7 + 0.8 * a * math.sin(b)) for a, b in zip(q, t)]], "#3E6F98", 0.6 * f)
                s.pen.poly([[(x + a * math.cos(b), y + 0.8 * a * math.sin(b)) for a, b in zip(q, t)]], "#F4F8FA", f)


@F.scene("""
The deepest water on Earth isn't in the Pacific any more. It's in the Arctic, between Greenland and {Svalbard|svahl-bar}.
And it's more than twelve kilometres deep. You could stand Mount Everest on the bottom, and its summit would still be almost four kilometres below the waves.
""", level=[(0, 0.0), (2, 0.0)], sfx=[("swell", 0), ("drone", 1)], music=1.3)
def pole(s):
    if s.bt < 1:
        globe(s, (0, dict(lon=20, lat=20, r=0.58)), (0.5, dict(lon=-20, lat=70, r=0.72)), (1, dict(lon=0, lat=76, r=1.3)))
        s.pin(2.8, 79.14, "MOLLOY DEEP", "Greenland", sub="12,700 m OF WATER", size=60, color=TEAL)
        return
    p = s.pen
    k, y0, y1 = 0.0545, 120, 812                       # pixels per metre, surface, seabed
    for i in range(130):
        a = i / 129
        p.rect(0, y0 + (y1 - y0) * i / 130, s.W, (y1 - y0) / 130 + 1, "#" + "".join(f"{round(c * (1 - a) + d * a):02x}" for c, d in zip((32, 142, 181), (6, 22, 56))))
    xs = np.linspace(0, s.W, 90)
    p.poly([[(x, y0 + 5 * math.sin(x / 60 + s.t * 2)) for x in xs] + [(s.W, y0 - 20), (0, y0 - 20)]], "#0B1320")
    p.rect(0, y1, s.W, s.H - y1, "#33261F")
    g = back(s.since("Everest") / 0.8, 0.5)
    if g > 0:
        h = 8849 * k * clamp(g, 0, 1.04)
        ridge = [(-560, 0), (-430, 0.16), (-360, 0.13), (-250, 0.42), (-190, 0.40), (-95, 0.78), (-60, 0.76), (0, 1.0), (45, 0.86), (80, 0.88), (170, 0.55), (230, 0.58), (330, 0.27), (400, 0.30), (560, 0)]
        p.poly([[(960 + x, y1 - v * h) for x, v in ridge]], "#5C6B7A")
        p.poly([[(960 - 95, y1 - 0.78 * h), (960 - 60, y1 - 0.76 * h), (960, y1 - h), (960 + 45, y1 - 0.86 * h), (960 + 80, y1 - 0.88 * h), (960 + 60, y1 - 0.80 * h), (960 + 22, y1 - 0.83 * h), (960 - 6, y1 - 0.77 * h), (960 - 40, y1 - 0.72 * h)]], "#EAF1F5")
        p.text("MOUNT EVEREST", 960, y1 - 60, 54, WHITE, HEAD, "c", clamp(g))
    a = s.rise("almost", 0.35)
    if a > 0:
        yt = y1 - 8849 * k
        p.line([(960, y0 + 8), (960, yt - 10)], YELLOW, 6, a)
        for y, d in ((y0 + 8, 1), (yt - 10, -1)):
            p.line([(944, y + 18 * d), (960, y), (976, y + 18 * d)], YELLOW, 6, a)
        p.text("3.9 KM OF WATER", 996, (y0 + yt) / 2 + 20, 64, YELLOW, HEAD, a=a, shadow=0.9)
    b = s.rise(1.1, 0.5)
    yy = y0 + 10935 * k
    p.line([(1500, yy), (1840, yy)], WHITE, 3, 0.7 * b, dash=(14, 10))
    p.text("MARIANA TRENCH TODAY", 1840, yy - 14, 32, WHITE, TEXT, "r", 0.85 * b, shadow=0.9)
    p.text("12,700 m", 80, y1 - 26, 84, WHITE, HEAD, a=b, shadow=0.9)
    p.text("NEW SEA LEVEL", 80, y0 + 56, 36, WHITE, TEXT, a=b, shadow=0.9)


@F.scene("""
You may have seen this map before. In the famous version, the new land joins up into one giant continent around the entire equator.
When we ran the numbers, the ring never closed.
Here's why. The rock bulges too. Stop the spin, and the solid planet still has its belly, and its gravity keeps holding water there. Only a little more than half of the sea's bulge lets go.
So you get two supercontinents instead. The Americas, and nearly everything else: Africa, Asia, Australia, even Madagascar, all joined by land. You could walk from Cape Town to Tokyo.
""", level=[(0, 0.0), (4, 0.0)], sfx=[("whoosh", 0), ("hit", 1), ("tilt", 2), ("whoosh", 3)], music=1.6)
def ring(s):
    if s.bt < 2:
        globe(s, (0, dict(lon=10, lat=-20, r=0.62)), (0.35, dict(lon=-60, lat=2, r=0.56)), (1, dict(lon=-150, lat=2, r=0.58)), (2, dict(lon=-158, lat=2, r=0.72)))
        s.big("STILL OPEN WATER", 190, "never", 1.98, size=120, color=ORANGE)
        return
    if s.bt < 3:
        globe(s, (2, dict(lon=-20, lat=0, r=0.36)), (3, dict(lon=30, lat=0, r=0.36)))
        g, p = s._globe, s.pen
        t = np.linspace(0, 2 * math.pi, 181)
        shape = lambda k: np.stack([g["x"] + g["r"] * (1.0 + k * np.cos(t) ** 2) * np.cos(t), g["y"] + g["r"] * np.sin(t)], 1)
        k = 0.42 - 0.24 * s.key(("Only", 0), (2.95, 1))
        p.poly([shape(k), shape(0.14)], TEAL, 0.55)
        p.poly([shape(0.14), shape(0.0)], "#B86B3D", 0.75)
        p.line(shape(k), "#A9E9F2", 4)
        p.text("WATER", g["x"] + g["r"] * 1.52, g["y"] - 40, 52, "#A9E9F2", BOLD, a=s.rise(2.1, 0.4), shadow=0.9)
        p.text("ROCK", g["x"] + g["r"] * 1.52, g["y"] + 24, 52, "#F0A46C", BOLD, a=s.rise("rock", 0.4), shadow=0.9)
        p.text("not to scale", g["x"] + g["r"] * 1.52, g["y"] + 70, 32, SAND, TEXT, a=s.rise("rock", 0.4), shadow=0.9)
        s.big("ONLY ABOUT HALF THE BULGE LETS GO", 170, "Only", size=90)
        return
    flat(s, center=20.0, w=1.0, y=0.0)
    for lon, lat, t, w in ((-78, 2, "THE AMERICAS", "Americas"), (72, 2, "NEARLY EVERYTHING ELSE", "everything")):
        x, y = s.at(lon, lat)
        s.pen.text(t, x, y, 76, WHITE, HEAD, "c", s.rise(w, 0.35), shadow=0.95)


@F.scene("""
Life on the new land would be strange. The air follows the water, down towards the poles.
So old beach cities are suddenly up in thin mountain air. Singapore, {4,400|forty-four hundred} metres. {Quito|Key-toe}, over seven thousand.
And Everest loses its crown. By our numbers, it's now only the fourth highest mountain on Earth. The new number one is {Huascarán|wass-ka-ran}, in Peru.
""", level=[(0, 0.0), (3, 0.0)], sfx=[("wind", 0), ("hit", 2)], music=1.3)
def heights(s):
    if s.bt < 2:
        a, b = s.on("Singapore"), s.on("Quito")
        globe(s, (0, dict(lon=60, lat=6, r=0.60)), (1, dict(lon=92, lat=4, r=0.9)), (a, dict(lon=102, lat=3, r=1.1)), (b - 0.12, dict(lon=103, lat=3, r=1.1)), (b + 0.04, dict(lon=-77, lat=0, r=1.1)), (2, dict(lon=-77, lat=-1, r=1.2)))
        city(s, 103.8, 1.35, "SINGAPORE", a, b - 0.06, ground=15, mode="new", size=64)
        city(s, -78.5, -0.2, "QUITO", b, ground=2850, mode="new", size=64)
        return
    globe(s, (2, dict(lon=-76, lat=-8, r=1.2)), (3, dict(lon=-74, lat=-8, r=1.0)))
    p = s.pen
    p.fade(0.62 * s.rise(2, 0.4), INK)
    y0, k = 760, 0.040
    for i, (n, h, sub, w) in enumerate((("HUASCARÁN", 10970, "PERU", "Huascarán"), ("YERUPAJÁ", 10756, "PERU", "fourth"), ("CHIMBORAZO", 10742, "ECUADOR", "fourth"), ("EVEREST", 10697, "NEPAL / CHINA", "Everest"))):
        g = back((s.since(w) - (0.15 if i == 1 else 0)) / 0.7, 0.6)
        if g > 0:
            cx, hh = 300 + i * 440, (h - 6500) * k * 2.5 * clamp(g, 0, 1.05)
            p.poly([[(cx - 200, y0), (cx, y0 - hh), (cx + 200, y0)]], ORANGE if i == 0 else SAND if i == 3 else "#A79C80", 0.95)
            p.poly([[(cx - 40, y0 - hh * 0.80), (cx, y0 - hh), (cx + 40, y0 - hh * 0.80), (cx + 14, y0 - hh * 0.84), (cx - 10, y0 - hh * 0.78)]], WHITE, 1)
            p.text(n, cx, y0 + 56, 54, WHITE, HEAD, "c", clamp(g))
            p.text(sub, cx, y0 + 92, 30, SAND, TEXT, "c", clamp(g))
            p.text(f"{h:,} m", cx, y0 - hh - 26, 60, WHITE, HEAD, "c", clamp(g))
    p.line([(80, y0), (1840, y0)], TEAL, 6)
    p.text("HEIGHT ABOVE THE NEW SEA", 960, 170, 56, WHITE, BOLD, "c", s.rise(2.1, 0.4))


@F.scene("""
Rivers have a problem, too. The old mouth of the Nile is now more than a kilometre above the sea.
So the river would pour over the edge, and start cutting a canyon backwards, all the way into Egypt.
That sounds made up. But it has happened before, for real. We'll come back to that.
""", level=[(0, 0.0), (3, 0.0)], sfx=[("tilt", 0), ("rush", 1, dict(dur=3.0))], music=1.4)
def nile(s):
    globe(s, (0, dict(lon=-20, lat=6, r=0.62)), (0.45, dict(lon=30, lat=25, r=2.0)), (1, dict(lon=30.5, lat=30.4, r=3.4)), (2, dict(lon=30.5, lat=29.6, r=3.8)), (3, dict(lon=28, lat=32, r=1.5)))
    N = [(32.5, 15.6), (33.7, 18.6), (31.0, 19.2), (30.6, 20.6), (32.9, 24.1), (32.65, 25.7), (32.3, 26.2), (31.2, 27.2), (30.8, 28.1), (31.2, 29.3), (31.2, 30.05), (30.95, 30.8), (30.4, 31.45)]
    s.route(N, s.key((0.35, 0), (1, 1)), color="#7FE3EE", w=6, head=False)
    s.route([(30.4, 31.45), (30.2, 32.0), (30.0, 32.6)], s.key((1.05, 0), (1.4, 1)), color="#7FE3EE", w=9)
    s.route([(30.4, 31.45), (30.95, 30.8), (31.2, 30.05), (31.2, 29.3), (30.8, 28.1), (31.2, 27.2)], s.key(("canyon", 0), (1.98, 1)), color=ORANGE, w=9)
    city(s, 30.4, 31.45, "OLD COAST", 0.72, 2.2, ground=0, mode="new", size=60)
    city(s, 31.24, 30.05, "CAIRO", "Egypt", 2.2, ground=23, mode="new", size=52)
    s.big("THIS REALLY HAPPENED", 190, "before", size=110, color=YELLOW)


@F.scene("""
Here are a few more. {Mumbai|mum-bye}, three thousand two hundred metres up. {Lagos|lay-goss}, over four thousand. Los Angeles, a thousand.
New York, five hundred metres down. Rome, eight hundred. Toronto, a thousand. Berlin, three thousand.
""", level=[(0, 0.0), (2, 0.0)], sfx=[("tick", w) for w in ("Mumbai", "Lagos", "Los")] + [("sea", 1)], music=1.8)
def cities(s):
    flat(s, center=-5.0, w=1.0, y=0.0)
    for lon, lat, h, n, w, side in ((72.87, 19.07, 10, "MUMBAI", "Mumbai", "b"), (3.4, 6.5, 5, "LAGOS", "Lagos", "b"), (-118.25, 34.05, 90, "LOS ANGELES", "Los", "l"), (-74, 40.7, 10, "NEW YORK", "York", "b"),
                                    (12.5, 41.9, 21, "ROME", "Rome", "b"), (-79.4, 43.65, 76, "TORONTO", "Toronto", "t"), (13.4, 52.5, 34, "BERLIN", "Berlin", "t")):
        v = h - rise(lon, lat, s.level)
        s.pin(lon, lat, n, w, sub=f"{'+' if v > 0 else '−'}{abs(v):,.0f} m", side=side, size=58, color=ORANGE if v > 0 else TEAL)


@F.scene("""
Only a few cities would still recognise their own coast. Athens. Melbourne. Sendai, in Japan.
In all three, the sea ends up within seventy metres of today's level. If you want a sea view that lasts, that's where to buy. Everybody else gets a cliff, or a submarine.
""", level=[(0, 0.0), (2, 0.0)], sfx=[("whoosh", 0)], music=1.5)
def lucky(s):
    a, b, c = s.on("Athens"), s.on("Melbourne"), s.on("Sendai")
    globe(s, (0, dict(lon=28, lat=34, r=1.3)), (a, dict(lon=24, lat=37, r=1.8)), (b - 0.06, dict(lon=24, lat=37, r=1.8)), (b + 0.05, dict(lon=145, lat=-36, r=1.4)), (c - 0.06, dict(lon=145, lat=-36, r=1.4)), (c + 0.06, dict(lon=139, lat=37, r=1.5)), (2, dict(lon=139, lat=36, r=1.8)))
    city(s, 23.73, 37.98, "ATHENS", a, b, size=64)
    city(s, 144.96, -37.85, "MELBOURNE", b, c, size=64)
    city(s, 140.95, 38.25, "SENDAI", c, size=64)


@F.scene("""
Now, the strange part. This is already happening.
The Moon pulls on our oceans, and that drag is slowing the planet down. Six hundred and twenty million years ago, a day lasted just under twenty-two hours.
It's slow, though: less than two milliseconds every century. At that speed, one extra minute takes more than three million years.
And that's enough time for the rock to change shape as well, so the sea never gets its chance.
So yes, your days really are getting longer. Just not in time for Monday.
""", level=[(0, 1.0), (5, 1.0)], sfx=[("drone", 0), ("clock", 2.2), ("clock", 2.4), ("clock", 2.6)], music=1.0)
def moon(s):
    globe(s, (0, dict(lon=0, lat=14, r=0.52, cx=0.5)), (1, dict(lon=30, lat=12, r=0.40, cx=0.36)), (5, dict(lon=150, lat=12, r=0.40, cx=0.36)))
    a = s.rise(1.0, 0.8)
    x, y = 1560 - 60 * s.key((1, 0), (5, 1)), 360 + 20 * math.sin(s.t * 0.5)
    import skia
    from look import argb
    q = skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(x - 34, y - 34), 150, [argb("#F4F1EA", a).toColor(), argb("#A9A7A2", a).toColor(), argb("#3A3D45", a).toColor()], [0.0, 0.5, 1.0]))
    q.setAntiAlias(True)
    s.pen.c.drawCircle(x, y, 104, q)
    for dx, dy, r in ((-30, -20, 18), (24, 18, 24), (-10, 44, 12), (40, -34, 10)):
        s.pen.circle(x + dx, y + dy, r, "#8D8B87", 0.45 * a)
    s.big("620 MILLION YEARS AGO: 22 H", 170, "hundred", 1.98, size=100)
    s.big("LESS THAN 2 MS PER CENTURY", 170, "milliseconds", 2.98, size=100, color=ORANGE)


@F.scene("""
So, would your city be a sea, or a mountain? Tell us where you live, and we'll reply with its new height.
Coming up: a sea that really did disappear, and the day it came back.
Subscribe if you like maps that get pushed until they break. This is Tilt The Map.
[7.0]
""", level=[(0, 1.0), (0.2, 1.0), (1, 0.0), (2, 0.0), (3, 1.0)], sfx=[("tilt", 0)], music=1.8)
def outro(s):
    globe(s, (0, dict(lon=150, lat=12, r=0.44)), (3, dict(lon=300, lat=14, r=0.40)), (4, dict(lon=340, lat=14, r=0.38)))
    a = s.rise(3.02, 0.6)
    s.pen.fade(0.45 * a, INK)
    for x, t in ((110, "WATCH NEXT"), (1210, "MORE FROM THIS MAP")):
        s.pen.rect(x, 330, 600, 338, WHITE, 0.10 * a, 18)
        s.pen.rect(x, 330, 600, 338, WHITE, 0.55 * a, 18, stroke=3)
        s.pen.text(t, x, 300, 44, WHITE, BOLD, a=a)
    s.pen.text("TILT THE MAP", s.W / 2, 880, 110, WHITE, HEAD, "c", a)
