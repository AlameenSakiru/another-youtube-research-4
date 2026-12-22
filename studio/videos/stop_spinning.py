"""If Earth Stopped Spinning, the Oceans Would Go Here."""
from film import *
from sound import Score
from still import city, flat, globe, hud, rise

F = Film("03-earth-stops-spinning", "If Earth Stopped Spinning, the Oceans Would Go Here",
         music=Score(tempo=76, chords=[[36, 55, 60, 63, 67], [44, 56, 60, 63, 68], [41, 56, 60, 65, 68], [43, 55, 59, 62, 67]], lead="string", pattern=(0, 2, 1, 3, 2, 4, 3, 1), groove="half", bright=1100, seed="standstill"))


def day(h):
    """Share of today's speed when a day lasts h hours."""
    return 24 / h


M1, M15, H1 = day(24 + 1 / 60), day(24.25), day(25)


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


# ------------------------------------------------------------------ hook
@F.scene("""
This is Earth, with its spin switched off.
London is two and a half kilometres underwater. Singapore stands higher than {La Paz|la pass} does today.
It's the same planet, with the same amount of water. We only changed one thing.
""", level=[(0, 0.0), (2.2, 0.0), (3, 1.0)], sfx=[("drone", 0), ("hit", 1), ("rush", 2.3)], music=0.7, tail=0.2)
def opening(s):
    globe(s, (0, dict(lon=30, lat=6, r=0.60)), (1, dict(lon=8, lat=34, r=0.60)), (1.55, dict(lon=40, lat=26, r=0.58)), (2, dict(lon=94, lat=8, r=0.56)), (3, dict(lon=128, lat=8, r=0.52)))
    city(s, -0.12, 51.5, "LONDON", 1.0, 1.62, ground=11, mode="new")
    city(s, 103.8, 1.35, "SINGAPORE", 1.6, 2.4, ground=15, mode="new")
    s.big("NO SPIN", 190, 0.25, 0.98, size=170, color=ORANGE)


@F.scene("""
Right now, if you stand on the equator, the ground is carrying you east at almost {1,700|seventeen hundred} kilometres an hour.
That spin flings the oceans outwards. The sea around the equator is piled up kilometres higher than it would be on a planet standing still.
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
    s.big("1,670 KM/H", 960, "almost", 0.98, size=130)
    s.big("SAME WATER. SAME ROCK. LESS SPIN.", 960, "froze", size=90)


# ------------------------------------------------------------------ small changes
@F.scene("""
Start small. Make every day one minute longer. Just one.
The sea drops by five metres at the equator, and all of that water slides towards the poles.
In Amsterdam, it rises by five metres. In St Petersburg, by more than six.
More than ten million people already have to move. For one minute.
""", level=[(0, 1.0), (0.4, 1.0), (1.6, M1), (4, M1)], hud=hud, sfx=[("hit", 0.4), ("sea", 1.6)], music=1.3)
def minute(s):
    globe(s, (0, dict(lon=30, lat=20, r=0.46)), (1, dict(lon=14, lat=6, r=0.56)), (2, dict(lon=10, lat=36, r=0.85)), (3, dict(lon=17, lat=55, r=1.9)), (4, dict(lon=18, lat=55, r=2.05)))
    if s.bt < 2:
        s.route([(-60, 0), (100, 0)], s.key((1.0, 0), (1.5, 1)), color=SAND, w=5, head=False, dash=(18, 12))
        city(s, 9.45, 0.4, "EQUATOR", 1.15, 1.95, side="r")
    city(s, 4.9, 52.37, "AMSTERDAM", "Amsterdam", side="b")
    city(s, 30.3, 59.94, "ST PETERSBURG", "Petersburg", side="t")
    s.big("+1 MINUTE", 200, "Just", 1.4, size=170, color=ORANGE)


@F.scene("""
Fifteen minutes longer.
In London, the sea is now sixty-six metres higher than today. That's above the clock on Big Ben.
But look at Singapore. There, the sea has dropped by seventy-two metres.
The shallow water between Thailand, Borneo and Java has simply gone, and Singapore isn't an island any more.
""", level=[(0, M1), (0.95, M15), (4, M15)], hud=hud, sfx=[("rush", 0, dict(dur=2.4)), ("sea", 1), ("whoosh", 2)], music=1.7)
def quarter(s):
    if 0.98 <= s.bt < 2:
        globe(s, (1, dict(lon=-8, lat=51, r=2.2)), (2, dict(lon=-5, lat=52, r=2.5)))
        s.pen.fade(0.45, INK)
        k, y0 = 6.6, 830
        big_ben(s, 960, y0, k)
        lv = rise(51.5, M15 + (1 - M15) * (1 - s.key((1.02, 0), (1.45, 1)))) - 5
        sea(s, 520, 1400, y0 - lv * k, y0)
        s.pen.line([(520, y0), (1400, y0)], SAND, 4)
        s.pen.text("BIG BEN, 96 m", 1130, 300, 56, WHITE, BOLD, shadow=0.9, a=s.rise(1.05, 0.4))
        s.pen.text(f"SEA {'+'}{lv + 5:.0f} m", 1130, y0 - lv * k - 22, 56, "#A9E9F2", BOLD, shadow=0.9)
    else:
        globe(s, (0, dict(lon=16, lat=50, r=1.4)), (1, dict(lon=-2, lat=52, r=2.3)), (2, dict(lon=100, lat=10, r=1.1)), (3, dict(lon=106, lat=3, r=2.0)), (4, dict(lon=107, lat=2, r=2.2)))
        if s.bt < 1:
            city(s, -0.12, 51.5, "LONDON", 0.4)
        else:
            city(s, 103.8, 1.35, "SINGAPORE", 2.15, side="l")
            for lon, lat, n in ((101, 15.4, "THAILAND"), (114, 1, "BORNEO"), (110, -7.3, "JAVA")):
                x, y = s.at(lon, lat)
                s.pen.text(n, x, y, 40, WHITE, BOLD, "c", s.rise(n.capitalize(), 0.3), shadow=0.95)


@F.scene("""
One hour longer. A twenty-five hour day. Honestly, that sounds quite nice.
But the sea in Paris is now two hundred metres up, and half of the Eiffel Tower is under it.
Three quarters of a billion people have lost their homes.
And the planet is still spinning at ninety-six percent of its normal speed.
""", level=[(0, M15), (0.9, H1), (4, H1)], hud=hud, sfx=[("rush", 0, dict(dur=3.0)), ("hit", 2)], music=2.0)
def hour(s):
    if 0.98 <= s.bt < 2:
        globe(s, (1, dict(lon=2, lat=48, r=2.2)), (2, dict(lon=4, lat=48.5, r=2.4)))
        s.pen.fade(0.45, INK)
        k, y0 = 1.95, 850
        eiffel(s, 960, y0, k)
        lv = rise(48.86, H1 + (M15 - H1) * (1 - s.key((1.02, 0), (1.5, 1)))) - 33
        sea(s, 520, 1400, y0 - lv * k, y0)
        s.pen.line([(520, y0), (1400, y0)], SAND, 4)
        s.pen.text("EIFFEL TOWER, 330 m", 1060, 300, 56, WHITE, BOLD, shadow=0.9, a=s.rise(1.05, 0.4))
        s.pen.text(f"SEA +{lv + 33:.0f} m", 1180, y0 - lv * k - 22, 56, "#A9E9F2", BOLD, shadow=0.9)
    else:
        globe(s, (0, dict(lon=30, lat=50, r=0.9)), (1, dict(lon=10, lat=50, r=1.2)), (2, dict(lon=-10, lat=50, r=0.62)), (4, dict(lon=-70, lat=44, r=0.60)))
        s.big("96% SPEED", 210, "ninety", size=150, color=ORANGE)


@F.scene("""
But the ocean isn't rising everywhere. There's a line, around thirty-five degrees north and south, where almost nothing happens.
Tokyo sits right on it. The sea there comes up by seven metres, stops, and goes back down again.
Beyond that line, towards the poles, the water climbs. Between the two lines, the beaches just keep walking away from you.
""", level=[(0, H1), (1, H1), (1.05, day(24.4)), (1.5, day(24.7)), (2, day(26)), (3, day(28))], hud=hud, sfx=[("tilt", 0), ("whoosh", 2)], music=1.5)
def hinge(s):
    globe(s, (0, dict(lon=-100, lat=18, r=0.52)), (0.9, dict(lon=110, lat=26, r=0.62)), (1.2, dict(lon=138, lat=35, r=1.7)), (2, dict(lon=139, lat=35, r=1.9)), (2.6, dict(lon=100, lat=10, r=0.50)), (3, dict(lon=70, lat=10, r=0.50)))
    a = min(s.rise(0.45, 0.6), 1.0)
    c = s.film.base("globe")
    lon0 = track(s.bt, [(0, -100), (0.9, 110), (1.2, 138), (2, 139), (2.6, 100), (3, 70)])
    for lat in (35.2, -35.2):
        s.route([(lon0 - 88 + i * 4, lat) for i in range(45)], a, color=YELLOW, w=5, head=False, a=0.95)
    city(s, 139.7, 35.7, "TOKYO", 1.05, 2.05, side="l", size=60)
    if s.bt > 2:
        for lat, t, w in ((58, "RISING", "climbs"), (4, "FALLING", "Between"), (-52, "RISING", "climbs")):
            x, y = s.at(lon0, lat)
            s.pen.text(t, x, y, 76, WHITE if t == "RISING" else SAND, HEAD, "c", s.rise(w, 0.3), shadow=0.9)


# ------------------------------------------------------------------ all the way
@F.scene("""
Now keep going. Thirty hours. Thirty-six. Forty-eight.
The push of the spin depends on the square of the speed. So when a day is twice as long, three quarters of the job is already done.
At Moscow, the sea has risen by two and a half kilometres. Canada is a sea.
And at the equator, the bottom of the ocean is starting to look at the sky.
""", level=[(0, day(28)), (0.95, day(48)), (4, day(52))], hud=hud, sfx=[("rush", 0, dict(dur=4.0)), ("boom", 0.95)], music=2.3)
def double(s):
    globe(s, (0, dict(lon=70, lat=10, r=0.50)), (1, dict(lon=30, lat=46, r=0.56)), (2, dict(lon=38, lat=54, r=0.80)), (2.6, dict(lon=-60, lat=54, r=0.66)), (3, dict(lon=-88, lat=52, r=0.70)), (4, dict(lon=-30, lat=2, r=0.62)))
    city(s, 37.6, 55.75, "MOSCOW", "Moscow", 2.75)
    s.big("75% DONE", 210, "three", 1.98, size=150, color=ORANGE)


@F.scene("""
And now, we stop it.
[1.4]
There's no sunrise tomorrow. Without spin, one day lasts a whole year: six months of sun, then six months of night.
And when the sun does finally come up, it comes up in the west.
""", level=[(0, day(52)), (0.7, 0.0), (4, 0.0)], hud=hud, sfx=[("stop", 0.7), ("wind", 1)], music=[(0, 2.0), (0.6, 2.0), (0.75, 0.0), (2, 0.25), (4, 0.6)], gap=0.4)
def stop(s):
    n = s.key((1.9, 0), (2.4, 1))
    globe(s, (0, dict(lon=-30, lat=2, r=0.62)), (0.7, dict(lon=-4, lat=6, r=0.56)), (4, dict(lon=-4, lat=6, r=0.54)), night=n, sunlon=78 - 70 * s.key((2.5, 0), (4, 1), ease=lambda x: x))
    s.big("ONE DAY = ONE YEAR", 210, "whole", 2.98, size=120)
    s.big("SUNRISE IN THE WEST", 210, "west", size=120, color=YELLOW)


@F.scene("""
So this is the new map of the world.
There are two oceans now, one at each end. The northern one covers almost all of Europe, Russia and Canada. Fifty-four capital cities are underwater.
And around the middle, there are sixty million square kilometres of new land. That's about twice the size of Africa.
""", level=[(0, 0.0), (3, 0.0)], hud=hud, sfx=[("tilt", 0), ("swell", 2)], music=1.9)
def newmap(s):
    flat(s, center=20.0, w=1.0, y=0.0)
    for lon, lat, t, w in ((20, 66, "NORTH OCEAN", "two"), (20, -68, "SOUTH OCEAN", "two")):
        x, y = s.at(lon, lat)
        s.pen.text(t, x, y, 72, WHITE, HEAD, "c", s.rise(w, 0.4) * (1 - 0.0), shadow=0.9)
    s.big("+60,000,000 KM² OF NEW LAND", 560, "sixty", size=110, color=YELLOW)


@F.scene("""
You may have seen this map before. In the famous version, the new land joins up into one giant continent around the entire equator.
When we ran the numbers, the ring never closed.
Here's why. The rock bulges too. Stop the spin, and the solid planet still has its belly, and its gravity keeps holding water there. Only about half of the sea's bulge lets go.
So you get two supercontinents instead. The Americas, and everything else: Africa, Asia, Australia, even Madagascar, all joined by land.
""", level=[(0, 0.0), (4, 0.0)], sfx=[("whoosh", 0), ("hit", 1), ("tilt", 2), ("whoosh", 3)], music=1.6)
def ring(s):
    if s.bt < 2:
        globe(s, (0, dict(lon=-140, lat=2, r=0.56)), (1, dict(lon=-14, lat=2, r=0.60)), (2, dict(lon=-20, lat=2, r=0.80)))
        s.big("OUR RESULT: NO RING", 960, "never", 1.98, size=120, color=ORANGE)
    elif s.bt < 3:
        globe(s, (2, dict(lon=-20, lat=0, r=0.36)), (3, dict(lon=30, lat=0, r=0.36)))
        g, p = s._globe, s.pen
        t = np.linspace(0, 2 * math.pi, 181)
        shape = lambda k: np.stack([g["x"] + g["r"] * (1.0 + k * np.cos(t) ** 2) * np.cos(t), g["y"] + g["r"] * np.sin(t)], 1)
        k = 0.40 - 0.20 * s.key((2.55, 0), (2.9, 1))
        p.poly([shape(k), shape(0.13)], TEAL, 0.55)
        p.poly([shape(0.13), shape(0.0)], "#B86B3D", 0.75)
        p.line(shape(k), "#A9E9F2", 4)
        p.text("WATER", g["x"] + g["r"] * 1.52, g["y"] - 40, 52, "#A9E9F2", BOLD, a=s.rise(2.1, 0.4), shadow=0.9)
        p.text("ROCK", g["x"] + g["r"] * 1.52, g["y"] + 24, 52, "#F0A46C", BOLD, a=s.rise("rock", 0.4), shadow=0.9)
        p.text("not to scale", g["x"] + g["r"] * 1.52, g["y"] + 70, 32, SAND, TEXT, a=s.rise("rock", 0.4), shadow=0.9)
        s.big("ONLY HALF THE BULGE LETS GO", 960, "Only", size=96)
    else:
        flat(s, center=20.0, w=1.0, y=0.0)
        for lon, lat, t, w in ((-78, 2, "THE AMERICAS", "Americas"), (72, 2, "EVERYTHING ELSE", "everything")):
            x, y = s.at(lon, lat)
            s.pen.text(t, x, y, 76, WHITE, HEAD, "c", s.rise(w, 0.35), shadow=0.95)


@F.scene("""
Life on the new land would be strange. The air follows the water, down towards the poles.
So old beach cities are suddenly up in thin mountain air. Singapore, {4,200|forty-two hundred} metres. {Quito|Key-toe}, seven thousand.
And Everest loses its crown. Measured from the new sea, the highest point on Earth is {Huascarán|Wass-ka-ran}, in Peru, by about sixty metres.
""", level=[(0, 0.0), (3, 0.0)], sfx=[("wind", 0), ("hit", 2)], music=1.3)
def heights(s):
    if s.bt < 2:
        globe(s, (0, dict(lon=60, lat=6, r=0.60)), (1, dict(lon=96, lat=4, r=0.95)), (1.5, dict(lon=100, lat=4, r=1.0)), (2, dict(lon=-76, lat=0, r=1.0)))
        city(s, 103.8, 1.35, "SINGAPORE", 1.2, 1.75, ground=15, mode="new", size=60)
        city(s, -78.5, -0.2, "QUITO", 1.62, ground=2850, mode="new", size=60)
        return
    globe(s, (2, dict(lon=-76, lat=-8, r=1.2)), (3, dict(lon=-74, lat=-8, r=1.0)))
    p = s.pen
    p.fade(0.62 * s.rise(2, 0.4), INK)
    y0, k = 860, 0.055
    for i, (n, h, sub, w) in enumerate((("EVEREST", 10591, "NEPAL / CHINA", "Everest"), ("HUASCARÁN", 10656, "PERU", "Huascarán"))):
        g = back(s.since(w) / 0.7, 0.6)
        if g > 0:
            cx, hh = 620 + i * 680, h * k * clamp(g, 0, 1.05)
            p.poly([[(cx - 260, y0), (cx, y0 - hh), (cx + 260, y0)]], SAND if i == 0 else ORANGE, 0.95)
            p.poly([[(cx - 52, y0 - hh * 0.80), (cx, y0 - hh), (cx + 52, y0 - hh * 0.80), (cx + 18, y0 - hh * 0.84), (cx - 12, y0 - hh * 0.78)]], WHITE, 1)
            p.text(n, cx, y0 + 62, 60, WHITE, HEAD, "c", clamp(g))
            p.text(f"{h:,} m", cx, y0 - hh - 28, 66, WHITE, HEAD, "c", clamp(g))
    p.line([(200, y0), (1720, y0)], TEAL, 6)
    p.text("ABOVE THE NEW SEA LEVEL", 960, 170, 60, WHITE, BOLD, "c", s.rise(2.1, 0.4))


@F.scene("""
Only a few cities would still recognise their own coast. San Francisco. Melbourne. Seoul.
In all three, the sea ends up less than a hundred metres from where it is now. If you want a sea view that lasts, that's where to buy.
""", level=[(0, 0.0), (2, 0.0)], hud=None, sfx=[("whoosh", 0)], music=1.5)
def lucky(s):
    globe(s, (0, dict(lon=-122, lat=36, r=1.0)), (0.35, dict(lon=-122, lat=37, r=1.2)), (0.75, dict(lon=145, lat=-36, r=1.2)), (1.1, dict(lon=127, lat=36, r=1.2)), (2, dict(lon=128, lat=36, r=1.35)))
    city(s, -122.4, 37.77, "SAN FRANCISCO", 0.3, size=60)
    city(s, 144.96, -37.8, "MELBOURNE", 0.6, size=60)
    city(s, 127, 37.57, "SEOUL", 0.8, size=60)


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
    s.big("620 MILLION YEARS AGO: 22 H", 960, "hundred", 1.98, size=100)
    s.big("LESS THAN 2 MS PER CENTURY", 960, "milliseconds", 2.98, size=100, color=ORANGE)


@F.scene("""
So, would your city be a sea, or a mountain? Tell us where you live, and we'll reply with its new height.
Next time, an ocean that really did disappear, and the day it came back.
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
