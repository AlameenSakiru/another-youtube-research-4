"""Close This One Gap and the Mediterranean Disappears."""
from film import *
import basin
from basin import Film, clock, fly, globe      # after film, so that this Film is the one used
from sound import Score

F = Film("04-gibraltar-closes", "Close This One Gap and the Mediterranean Disappears",
         music=Score(tempo=92, chords=[[40, 55, 59, 64, 66], [36, 55, 60, 64, 67], [43, 55, 59, 62, 67], [38, 54, 57, 62, 69], [40, 55, 59, 64, 67], [45, 57, 60, 64, 67], [47, 54, 59, 63, 66], [47, 57, 59, 63, 66]],
                     lead="marimba", pattern=(0, 3, 1, 4, 2, 4, 3, 1), groove="pulse", bright=1200, seed="salt"))
F.sub = (1040, 1080)

SEA = (basin.BOX[:4] + (6,), dict(exaggeration=14))
GIB = ((-12.5, 40.5, 6, 32, 8), dict(exaggeration=7))
ADRIA = ((9, 47, 21, 34.5, 7), dict(exaggeration=14))
SICILY = ((3, 44, 28, 30.5, 7), dict(exaggeration=11))
WEST = ((-3, 45, 13, 35, 7), dict(exaggeration=9))
DRY = (-2668.0, -1364.0)
WALL = ((-5.607, 36.002), (-5.49, 35.915))
FLOOR = [-94, -142, -196, -256, -325, -390, -452, -510, -555, -588, -615, -634, -644, -649, -650, -648, -645, -642, -639, -637, -637, -639, -642, -647, -653, -662, -676, -694, -711, -727, -742, -755, -764, -766, -762, -749, -722, -680, -628, -573, -523, -484, -455, -428, -395, -356, -318, -282, -246, -210, -173]   # metres, every 2% of the wall


def dam(ctx, a, b, h, p, color="#D7DEE6", label=None):
    """A wall standing on the sea floor, h metres above the water on this vertical scale."""
    if p <= 0:
        return
    u = np.linspace(0, 1, 30)
    lon, lat = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
    lo, hi = ctx._proj(lon, lat, np.zeros(30)), ctx._proj(lon, lat, np.full(30, h * clamp(p)))
    if not (np.isfinite(lo).all() and np.isfinite(hi).all()):
        return
    ctx.pen.poly([np.vstack([lo, hi[::-1]])], color, 1)
    for i in range(0, 30, 3):
        ctx.pen.line([lo[i], hi[i]], INK, 2, 0.35)
    ctx.pen.line(hi, WHITE, 6)
    ctx.pen.line(lo, INK, 3, 0.5)
    if label:
        x, y = hi[len(hi) // 2]
        ctx.pen.text(label, x, y - 26, 46, WHITE, BOLD, "c", clamp(p * 2 - 1), shadow=0.95)


def years(s, **k):
    clock(s, "YEAR", **k)


def stream(ctx, pts, a=1.0, w=26, seed=0):
    """Fast white water running along a line on the ground."""
    P = np.asarray(pts, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    q = np.linspace(0, d[-1], 160)
    c = ctx._proj(np.interp(q, d, P[:, 0]), np.interp(q, d, P[:, 1]), None)
    if not np.isfinite(c).all():
        return
    ctx.pen.line(c, "#DDF6FA", w * 1.7, 0.30 * a, blur=w * 0.6)
    ctx.pen.line(c, "#E9FBFD", w, 0.55 * a)
    t = np.gradient(c, axis=0)
    n = np.stack([-t[:, 1], t[:, 0]], 1) / (np.hypot(*t.T)[:, None] + 1e-6)
    r = np.random.default_rng(seed + 5)
    for i in range(46):
        o, v, z, L = (r.random() - 0.5) * w * 0.9, 0.55 + 0.6 * r.random(), r.random(), 5 + int(9 * r.random())
        j = int(((z + ctx.t * v) % 1) * (159 - L))
        ctx.pen.line(c[j:j + L] + n[j:j + L] * o, WHITE, 2.5 + 2 * r.random(), 0.8 * a * min(j / 12, 1))


# ------------------------------------------------------------------ hook
@F.scene("""
This is the Mediterranean, after you close one single gap.
Three quarters of the water, gone. A desert of salt and dust, kilometres below the beach.
It sounds like science fiction. But it has already happened once. And the way the water came back may have been the biggest flood in the history of the Earth.
The gap is here, between Spain and Morocco. It's fourteen kilometres wide.
So let's close it.
""", level=[(0, 0)], sfx=[("drone", 0), ("rush", "biggest", dict(dur=3.2)), ("whoosh", 3), ("hit", 4)], tail=0.2, music=[(0, 0.8), (2, 1.2), (3, 2.0)])
def hook(s):
    if s.bt < 3:
        u = s.key(("biggest", 0.0), (3, 1.0))
        lv = (DRY[0] * (1 - u), DRY[1] * (1 - u))
        fly(s, SEA, (0, cam(15.5, 36.4, 4100, 66, 0)), (1.2, cam(12, 37, 2900, 54, -8)), (3, cam(9, 37.4, 2300, 48, -16)), levels=lv, salt=1.0)
        s.big("¾ OF THE SEA", 880, "quarters", 1.98, size=150)
        s.big("GONE", 990, "gone", 1.98, size=100, color=ORANGE)
        return
    fly(s, GIB, (3, cam(-5.2, 36.1, 900, 56, 20)), (4, cam(-5.45, 35.98, 230, 40, 62)), (5, cam(-5.46, 35.97, 190, 36, 74)), levels=(0, 0))
    s.pin(-5.75, 36.35, "SPAIN", 3.2, side="t", color=TEAL)
    s.pin(-5.30, 35.62, "MOROCCO", 3.35, side="b", color=TEAL)
    if s.bt < 4.1:
        s.route([WALL[0], WALL[1]], s.key(("fourteen", 0), (3.95, 1)), w=8, head=False)
        s.big("14 KM", 200, "fourteen", 4.0, size=150)
    dam(s, *WALL, 900, s.key((4.05, 0), (4.7, 1)))


@F.scene("""
It has to be a serious wall. The sea floor here is up to seven hundred and seventy metres down.
So at its deepest point, our wall is almost as tall as the Burj Khalifa.
But it's finished. The Atlantic stays on this side, and the Mediterranean is on its own.
""", level=[(0, 0)], sfx=[("whoosh", 0), ("boom", 2)], music=1.6)
def wall(s):
    if s.bt >= 2:
        fly(s, GIB, (2, cam(-5.52, 35.97, 260, 40, 80)), (3, cam(-5.52, 35.97, 330, 44, 66)), levels=(0, 0))
        dam(s, *WALL, 900, 1)
        s.pin(-6.02, 35.97, "ATLANTIC", 2.2, side="t", color=TEAL)
        s.pin(-4.6, 36.0, "MEDITERRANEAN", 2.5, side="t", color=TEAL)
        return
    s.blank("#0E1B2E")
    x0, w, y0, k = 220, 1480, 250, 0.66
    xs = np.linspace(x0, x0 + w, len(FLOOR))
    ground = [(x, y0 - f * k) for x, f in zip(xs, FLOOR)]
    g = s.key((0.15, 0), (0.95, 1))
    s.pen.rect(0, y0, s.W, 900, "#17537F", 0.75)
    s.pen.shade(y0, s.H, 0.0, 0.55, "#06182E")
    s.pen.line([(0, y0 + 4 * math.sin(s.t * 2)), (s.W, y0 + 4 * math.sin(s.t * 2 + 2))], "#A9E9F2", 5, 0.9)
    top = y0 - 60
    n = max(2, int(len(FLOOR) * g))
    s.pen.poly([ground[:n] + [(ground[n - 1][0], top), (ground[0][0], top)]], "#C9D1DA", 1)
    for i in range(0, n, 2):
        s.pen.line([(ground[i][0], top), ground[i]], INK, 2, 0.22)
    s.pen.line([(ground[0][0], top), (ground[n - 1][0], top)], WHITE, 8)
    s.pen.poly([[(0, y0 - 20)] + [(x0 - 60, y0 - 14)] + ground + [(x0 + w + 60, y0 + 40), (s.W, y0 - 20), (s.W, s.H), (0, s.H)]], "#6E5443", 1)
    s.pen.line([(x0 - 60, y0 - 14)] + ground + [(x0 + w + 60, y0 + 40)], "#E8C99A", 5, 0.9)
    s.pen.text("SPAIN", 40, y0 - 70, 54, WHITE, HEAD, shadow=0.6)
    s.pen.text("MOROCCO", s.W - 40, y0 - 70, 54, WHITE, HEAD, "r", shadow=0.6)
    i = FLOOR.index(min(FLOOR))
    X, Y = ground[i]
    a = s.rise("seven", 0.5)
    s.pen.line([(X + 70, y0), (X + 70, y0 + (Y - y0) * a)], ORANGE, 7, a)
    s.pen.text("770 M", X + 96, y0 + 190, 110, ORANGE, HEAD, a=a, shadow=0.7)
    b = back(s.since("Burj") / 0.7 + 0.3)
    if b > 0:
        s.pen.c.save()
        s.pen.c.clipRect(__import__("skia").Rect.MakeLTRB(0, 0, s.W, Y))
        burj(s, X - 120, Y + 828 * k * (1 - min(b, 1)), k, 1, INK)
        s.pen.c.restore()
        s.pen.text("BURJ KHALIFA", X - 180, y0 + 250, 64, INK, HEAD, "r", clamp(b), shadow=0)
        s.pen.text("828 M", X - 180, y0 + 304, 50, INK, BOLD, "r", clamp(b), shadow=0)


# ------------------------------------------------------------------ the leak
def account(ctx, x, y0, k, a, atlantic=1.0):
    """What leaves the sea in a year against what comes back, in cubic kilometres."""
    p = ctx.pen
    ctx.pen.side(ctx.W * 0.46, ctx.W, 0, 0.80 * a)
    g = lambda t, d=0.6: out(ctx.since(t) / d) * a
    e = g("sun")
    p.rect(x, y0 - 1776 * k * e, 210, 1776 * k * e, ORANGE, a, 8)
    p.text("OUT", x + 105, y0 + 50, 46, WHITE, HEAD, "c", e, shadow=0.9)
    p.text("1,776", x + 105, y0 - 1776 * k + 66, 58, WHITE, HEAD, "c", e, shadow=0)
    p.text("TO THE SKY", x + 105, y0 - 1776 * k + 104, 36, WHITE, TEXT, "c", e, shadow=0)
    X, y = x + 300, y0
    p.text("BACK IN", X + 105, y0 + 50, 46, WHITE, HEAD, "c", g("rivers"), shadow=0.9)
    for word, v, n, c in (("rivers", 504, "RIVERS", "#2FA6C9"), ("Black", 214, "BLACK SEA", "#1C7FA8"), ("pours", 1058, "ATLANTIC", "#8FE0EE")):
        q = g(word)
        if n == "ATLANTIC":
            q *= atlantic
            if atlantic < 1:
                p.rect(X, y - v * k, 210, v * k, WHITE, 0.8 * a, 8, stroke=4)
        h = v * k * q
        p.rect(X, y - h, 210, max(h - 4, 0), c, a, 8)
        if q > 0.6:
            dark = n == "ATLANTIC"
            p.text(f"{v:,}", X + 105, y - v * k / 2 + (8 if v < 300 else 4), 40 if v < 300 else 52, INK if dark else WHITE, HEAD, "c", (q - 0.6) / 0.4 * a, shadow=0)
            p.text(n, X + 228, y - v * k / 2 + 13, 42, WHITE, BOLD, "l", (q - 0.6) / 0.4 * a, shadow=0.9)
        y -= v * k
    p.text("CUBIC KILOMETRES A YEAR", x, y0 - 1776 * k - 30, 38, SAND, TEXT, a=e, shadow=0.95, spacing=1.0)


@F.scene("""
On the first day, almost nothing happens. The sea drops by one millimetre.
But it doesn't stop. Because the Mediterranean has a leak, and the leak is the sun.
Every year, sunshine takes almost eighteen hundred cubic kilometres more water out of it than the rain puts back.
All of its rivers together replace less than a third of that. The Black Sea adds a little.
Everything else pours in from the Atlantic, through that one gap.
That is fourteen Niagara Falls, day and night, just to keep the sea where it is.
And we've just switched them off.
""", level=[(0, 0)], sfx=[("tick", "millimetre"), ("sea", 2), ("whoosh", 4), ("stop", 6)], music=1.3)
def leak(s):
    if s.bt < 1:
        fly(s, GIB, (0, cam(-5.45, 35.97, 260, 40, -112)), (1, cam(-5.5, 35.96, 200, 34, -104)), levels=(0, 0))
        dam(s, *WALL, 900, 1)
        s.big("−1 MM", 220, "one", size=190)
        return
    fly(s, SEA, (1, cam(15, 38, 3600, 70, 0)), (2.2, cam(21, 37.5, 4300, 74, 0)), (6, cam(20, 37.5, 4100, 72, 0)), (7, cam(20, 37.5, 4000, 72, 0)), levels=(0, 0))
    r = np.random.default_rng(3)
    a = s.rise("sun", 0.6)
    for lon, lat, z in zip(-3 + 38 * r.random(260), 31.5 + 12 * r.random(260), r.random(260)):
        i, j = np.searchsorted(basin.master()[1], lon), np.searchsorted(-basin.master()[2], -lat)
        if basin.master()[3][j, i] in (1, 2) and basin.master()[0].elev[j, i] < -40:
            x, y = s.at(lon, lat)
            u = (z + s.t * 0.28) % 1
            s.pen.line([(x, y - 110 * u), (x, y - 110 * u - 46)], "#FFE3B0", 5, a * 0.85 * math.sin(math.pi * u))
    if s.bt >= 2:
        account(s, 1120, 780, 0.335, s.rise(2.0, 0.5), 1 - s.key((6.1, 0), (6.6, 1)))
    s.big("14 × NIAGARA", 200, "fourteen", 6.0, size=150, x=520)
    s.big("OFF", 220, "off", size=190, color=ORANGE, x=520)


# ------------------------------------------------------------------ the years
@F.scene("""
Ten years in, the sea is four metres lower. The marinas are mud, and the canals of Venice are drying out.
After sixty years, the northern end of the Suez Canal is dry. It's twenty-four metres deep.
Around year eighty-five, you can walk from Venice to Croatia, straight across the sea floor.
And there's no reason for any of this to stop.
""", level=[(0, 0), (0.35, 10), (0.98, 12), (1.0, 40), (1.9, 60), (2.6, 86), (4, 110)], hud=years, sfx=[("tick", 0.1), ("tick", 0.2), ("tick", 0.3), ("whoosh", 1), ("whoosh", 2)], music=1.7)
def early(s):
    if 1 <= s.bt < 1.97:
        fly(s, SEA, (1, cam(32.6, 32.0, 700, 58, 0)), (2, cam(32.4, 31.6, 420, 52, 8)))
        s.pin(32.31, 31.26, "SUEZ CANAL", 1.1, sub="24 M DEEP", side="r")
        return
    fly(s, ADRIA, (0, cam(12.5, 45.0, 330, 54, -6)), (0.95, cam(12.5, 45.25, 210, 48, -14)), (2.05, cam(13.2, 44.9, 420, 50, 6)), (3, cam(13.4, 44.5, 560, 48, -14)), (4, cam(15.4, 42.8, 900, 48, -30)))
    s.pin(12.33, 45.44, "VENICE", 0.3, side="t", end=3.6)
    if s.bt > 2:
        s.route([(12.42, 45.38), (12.9, 45.22), (13.35, 45.12), (13.6, 45.08)], s.key(("walk", 0), (2.9, 1)), w=8, a=1 - smooth((s.bt - 3.5) / 0.3))
        s.pin(13.95, 45.12, "CROATIA", "Croatia", side="t", end=3.6, color=TEAL)


@F.scene("""
Around year two hundred, Sicily joins Italy. Forty years later, Malta joins Sicily.
By now the sea has fallen by almost a hundred metres, and the new land is nearly as big as Germany.
""", level=[(0, 110), (0.35, 196), (0.5, 200), (1, 243), (2, 252)], hud=years, sfx=[("hit", "Sicily"), ("hit", "Malta")], music=1.9)
def joins(s):
    if s.bt >= 1:
        fly(s, SEA, (1, cam(16, 38.4, 2600, 62, 0)), (2, cam(15, 38.4, 3300, 66, 0)))
    else:
        fly(s, SICILY, (0, cam(15.4, 38.0, 700, 52, -8)), (0.45, cam(15.5, 38.1, 420, 46, -16)), (1, cam(14.5, 36.4, 520, 46, 6)))
        s.pin(14.2, 37.5, "SICILY", 0.1, side="t", size=56)
        s.pin(14.42, 35.9, "MALTA", 0.55, side="b", size=56)
    s.big("+350,000 KM² OF LAND", 200, "new", size=110, x=1130)


# ------------------------------------------------------------------ it can be done
def boat(ctx, x, y, k, tilt, a=1.0):
    """A small fishing boat, seen from the side. (x, y) = keel."""
    p, c = ctx.pen, ctx.pen.c
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    c.scale(k, k)
    p.poly([[(-210, -96), (232, -112), (176, -8), (150, 0), (-160, 0), (-190, -14)]], "#8C4A2F", a)
    p.poly([[(-210, -96), (232, -112), (222, -92), (-206, -76)]], "#D9CFC0", a)
    p.poly([[(-196, -34), (192, -38), (176, -8), (150, 0), (-160, 0), (-190, -14)]], "#5E2F22", a)
    for q, w in ((-150, 60), (-40, 96), (90, 70)):
        p.poly([[(q, -74), (q + w, -76), (q + w - 14, -38), (q + 8, -40)]], "#6E3A28", a * 0.55)
    p.rect(-120, -196, 128, 104, "#CFC6B6", a, 4)
    p.rect(-132, -208, 152, 16, "#8E857A", a, 3)
    for q in (-104, -52):
        p.rect(q, -176, 38, 34, "#22344A", a, 3)
    p.line([(60, -100), (60, -300)], "#4C4038", 8, a)
    p.line([(60, -290), (206, -118)], "#4C4038", 3, a)
    p.line([(60, -290), (-128, -208)], "#4C4038", 3, a)
    p.line([(60, -220), (150, -262)], "#4C4038", 5, a)
    c.restore()


@F.scene("""
If that sounds impossible, we've already done it to a smaller sea.
In the nineteen sixties, the Aral Sea was the fourth largest lake in the world. Then the rivers that fed it were led away, to water cotton fields.
Within about fifty years, ninety percent of it was gone.
Today there are fishing boats rusting in the middle of a desert, and storms that carry salt instead of rain.
""", level=[(0, 1960), (1, 1961), (1.35, 1964), (2.9, 2012), (4, 2014)], sfx=[("sea", 0, dict(dur=9.0)), ("wind", 2, dict(dur=12.0)), ("stop", 2.9)], music=[(0, 1.2), (2, 0.8), (4, 0.5)], cut="dip")
def aral(s):
    u = clamp((s.level - 1962) / 50)
    W, H, hz = s.W, s.H, 560
    for i in range(28):
        q = i / 27
        s.pen.rect(0, hz * q - 22, W, 44, "#%02X%02X%02X" % tuple(int(a + (b - a) * q) for a, b in zip((38, 66, 98), (240, 188, 122))), 1)
    s.pen.circle(1500, 430, 74, "#FFF0C8", 0.9)
    s.pen.circle(1500, 430, 150, "#FFD890", 0.35, blur=60)
    s.pen.rect(0, hz, W, H - hz, "#C79A60")
    s.pen.shade(hz, H, 0.0, 0.35, "#5B3A20")
    r = np.random.default_rng(4)
    for i in range(70):
        y = hz + 14 + (H - hz) * r.random() ** 1.6
        d = (y - hz) / (H - hz)
        x, L = W * r.random(), (30 + 130 * r.random()) * (0.3 + d)
        s.pen.line([(x, y), (x + L * 0.5, y + 7 * d), (x + L, y - 5 * d)], "#7B5531", 1 + 3 * d, 0.5 * clamp(u * 2))
    for i in range(60):                                          # salt crust
        y = hz + 6 + (H - hz) * r.random()
        d = (y - hz) / (H - hz)
        s.pen.rect(W * r.random(), y, (60 + 160 * r.random()) * (0.4 + d), 3 + 6 * d, "#F2ECE0", 0.55 * smooth((u - 0.35) / 0.5), 4)
    far = hz + 4 + (H - hz + 40) * (1 - out(u * 1.02))              # the shoreline walks away towards the horizon
    if u < 1:
        xs = np.linspace(0, W, 70)
        edge = [(x, far + (6 + 14 * (far - hz) / (H - hz)) * math.sin(x / 90 + s.t * 1.4) + 4 * math.sin(x / 37 - s.t * 2)) for x in xs]
        s.pen.poly([[(0, hz), (W, hz)] + edge[::-1]], "#2C8FB4", 1)
        s.pen.line(edge, "#D9F4F7", 5, 0.8)
        for i in range(40):
            y = hz + 5 + (far - hz - 8) * r.random()
            if y > hz + 4:
                x = (W * r.random() + s.t * 26) % W
                s.pen.line([(x, y), (x + 60, y)], "#8FD6E4", 3, 0.5)
    afloat = 1 - smooth((u - 0.10) / 0.16)
    boat(s, 760, 800 + 7 * math.sin(s.t * 1.7) * afloat, 1.5, 1.8 * math.sin(s.t * 1.2) * afloat - 9 * (1 - afloat))
    if afloat > 0:
        xs = np.linspace(300, 1230, 40)
        s.pen.poly([[(x, 776 + 5 * math.sin(x / 40 + s.t * 2)) for x in xs] + [(1230, 850), (300, 850)]], "#2C8FB4", afloat)
    for i in range(26):                                          # salt storm
        z = (r.random() + s.t * (0.10 + 0.12 * r.random())) % 1
        s.pen.line([(W * 1.2 * z - 200, 420 + 420 * r.random()), (W * 1.2 * z + 80, 410 + 420 * r.random())], "#F7EBD3", 16, 0.16 * smooth((s.bt - 2.9) / 0.5), blur=12)
    s.pen.shade(0, 230, 0.55, 0)
    s.pen.text("THE ARAL SEA", 66, 64, 32, WHITE, TEXT, shadow=0.9, spacing=1.2)
    s.pen.text(f"{min(s.level, 2010):.0f}", 64, 176, 132, WHITE, HEAD, shadow=0.85)
    gone = s.rise("ninety", 0.4)
    s.pen.text("90% GONE", W - 64, 176, 132, ORANGE, HEAD, "r", gone, shadow=0.85)
    s.pen.text("4TH LARGEST LAKE ON EARTH", W - 64, 176, 76, WHITE, HEAD, "r", s.rise("fourth", 0.4) * (1 - smooth((s.bt - 1.9) / 0.1)), shadow=0.85)


# ------------------------------------------------------------------ the man who wanted it
def paper(s):
    """Blueprint look: ink wash, grid and drawn dams."""
    s.pen.rect(0, 0, s.W, s.H, "#0B3A66", 0.56)
    for x in range(0, s.W, 96):
        s.pen.line([(x, 0), (x, s.H)], WHITE, 1.5, 0.12)
    for y in range(0, s.H, 96):
        s.pen.line([(0, y), (s.W, y)], WHITE, 1.5, 0.12)


@F.scene("""
And somebody once wanted to do it to the Mediterranean. On purpose.
In the nineteen twenties, the German architect Herman Sörgel drew up a plan to dam Gibraltar, and lower the whole sea.
There would be new farmland, endless electricity, and a road from Europe to Africa. He called it {Atlantropa|Atlan-tro-pa}.
He wanted to bring the water down by as much as two hundred metres. At today's rate of evaporation, that takes about five hundred and thirty years.
He was still promoting it when he died, in {1952|nineteen fifty-two}.
""", level=[(0, 252), (3, 252), (3.4, 252), (4.0, 531), (5, 531)], sfx=[("tilt", 0), ("whoosh", 1)], music=[(0, 0.6), (1, 1.5)])
def sorgel(s):
    k = s.key((0.9, 0), (1.6, 1))
    lv = (-100 * k, -200 * k) if s.bt < 3 else basin.levels_at(s.level)
    fly(s, SEA, (0, cam(15.5, 37.6, 4400, 88, 0)), (5, cam(14.6, 37.8, 4150, 88, 0)), levels=lv, fog=(9, 12))
    paper(s)
    for word, a, b, n, side in (("dam", (-5.9, 36.2), (-5.5, 35.75), "GIBRALTAR", "b"), ("road", (12.5, 37.7), (11.0, 36.95), "SICILY TO TUNISIA", "b"), ("road", (26.1, 40.2), (26.5, 39.9), "DARDANELLES", "t")):
        q = s.rise(word, 0.7)
        if q <= 0:
            continue
        A, B = np.array(s.at(*a)), np.array(s.at(*b))
        d = (B - A) / np.hypot(*(B - A)) * 26
        s.pen.line([A - d, A - d + (B - A + 2 * d) * q], WHITE, 13)
        s.pen.line([A - d, A - d + (B - A + 2 * d) * q], ORANGE, 6)
        m = (A + B) / 2
        s.pen.text(n, m[0], m[1] + (74 if side == "b" else -46), 36, WHITE, BOLD, "c", q, shadow=0.9)
    s.big("ATLANTROPA", 200, "Atlantropa", 3.0, size=180)
    s.big("−200 M = 530 YEARS", 200, "hundred", 4.0, size=130, color=YELLOW)
    s.big("HERMAN SÖRGEL  1885 – 1952", 200, "promoting", size=96)


# ------------------------------------------------------------------ where it goes
@F.scene("""
But there's a catch. The water doesn't disappear. It goes up as vapour, comes down as rain, and ends up in every other ocean.
Five hundred years in, sea level in New York, in Lagos and in Shanghai is more than a metre higher.
You can't empty this sea. You can only move it onto everybody else.
""", level=[(0, 531), (1, 531), (3, 560)], hud=lambda s: clock(s, "YEAR", others=s.rise("every", 0.5)), sfx=[("whoosh", 0.2), ("hit", 1), ("hit", 2)], music=1.6)
def elsewhere(s):
    globe(s, (0, dict(lon=16, lat=34, r=0.62)), (0.9, dict(lon=-20, lat=26, r=0.47)), (1.4, dict(lon=-50, lat=26, r=0.47)), (1.75, dict(lon=10, lat=14, r=0.47)), (2, dict(lon=112, lat=24, r=0.47)), (3, dict(lon=150, lat=16, r=0.46)))
    u = s.key(("goes", 0), (0.95, 1), ease=lambda x: x)
    if 0 < u and s.bt < 1.3:
        for i, end in enumerate(((-38, 48), (-34, 18), (-14, -14), (62, 2), (-62, 34))):
            m = ((15 + end[0]) / 2, (36 + end[1]) / 2 + 12)
            s.route([(15, 36), m, end], clamp(u * 1.5 - i * 0.12), color=TEAL, w=6, a=1 - smooth((s.bt - 1.05) / 0.2))
    for lon, lat, n, t, e in ((-74, 40.7, "NEW YORK", "New", 1.62), (3.4, 6.45, "LAGOS", "Lagos", 1.9), (121.5, 31.2, "SHANGHAI", "Shanghai", 2.9)):
        if t == "New":
            t = s.s.bt(s.s.sec("York"))
        s.pin(lon, lat, n, t, sub="+1.2 M", end=e, side="t", size=62)


# ------------------------------------------------------------------ two seas
@F.scene("""
Then, a little more than twelve hundred years in, a ridge comes up between Sicily and Tunisia. The Mediterranean splits into two.
From here, the halves live different lives. The east still gets the Nile, and the Black Sea. The west has much less coming in, so it falls faster.
Around year two thousand, one hundred, you can walk from Spain to Mallorca.
A thousand years after that, Cyprus joins Turkey.
""", level=[(0, 560), (0.6, 1236), (1, 1240), (1.9, 1900), (2.6, 2095), (3, 2110), (3.6, 3060), (4, 3120)], hud=lambda s: clock(s, "YEAR", others=True), sfx=[("rush", 0, dict(dur=3.0)), ("boom", "splits"), ("whoosh", 2), ("whoosh", 3)], music=2.0)
def split(s):
    if s.bt < 1:
        fly(s, SICILY, (0, cam(14, 37.6, 1700, 60, 0)), (0.6, cam(11.6, 37.2, 560, 46, 24)), (1, cam(11.6, 37.1, 480, 44, 34)))
        s.pin(12.6, 37.75, "SICILY", 0.35, side="t")
        s.pin(10.6, 36.7, "TUNISIA", 0.45, side="b")
        s.big("TWO SEAS", 230, "two", size=150, x=1150)
    elif s.bt < 2:
        fly(s, SEA, (1, cam(16.5, 36.8, 3900, 64, 0)), (2, cam(16.5, 36.8, 3700, 62, 0)))
        for lon, lat, n, t in ((31.3, 30.3, "THE NILE", "Nile"), (28.8, 42.2, "BLACK SEA", "Black")):
            s.pin(lon, lat, n, t, side="t", color=TEAL, size=52)
    elif s.bt < 3:
        fly(s, WEST, (2, cam(2.4, 39.8, 900, 56, 0)), (3, cam(1.6, 39.5, 560, 46, -26)))
        s.route([(-0.09, 38.75), (0.5, 38.75), (0.7, 38.82), (0.9, 38.92), (1.09, 39.07), (1.29, 39.11), (1.88, 39.11), (2.28, 39.23), (2.48, 39.38), (2.75, 39.59)], s.key(("walk", 0), (2.92, 1)), w=9)
        s.pin(3.0, 39.65, "MALLORCA", 2.1, side="t")
        s.pin(-0.6, 39.3, "SPAIN", 2.2, side="t", color=TEAL)
    else:
        fly(s, SEA, (3, cam(33, 35.6, 900, 56, 0)), (4, cam(33.2, 35.4, 620, 46, 20)))
        s.pin(33.2, 35.0, "CYPRUS", 3.1, side="b")
        s.pin(33.4, 37.0, "TURKEY", 3.2, side="t", color=TEAL)


@F.scene("""
And after about ten thousand years, it finally stops.
Three quarters of the water is gone. What's left is so small that the rivers can keep up with the sun.
Two bitter lakes, almost four times as salty as the sea is now, at the bottom of a hole more than two and a half kilometres deep.
Everywhere else on Earth, the ocean now stands nearly eight metres higher. That's more than if all the ice on Greenland had melted.
""", level=[(0, 3120), (0.9, 10500), (4, 12000)], hud=lambda s: clock(s, "YEAR", others=True), sfx=[("rush", 0, dict(dur=3.0)), ("wind", 1), ("boom", 3)], music=[(0, 2.0), (1, 0.9), (3, 1.4)])
def bottom(s):
    if s.bt < 3:
        fly(s, SEA, (0, cam(24, 36, 2600, 58, 0)), (1, cam(9, 38, 2700, 56, 0)), (2, cam(5, 39.2, 1500, 40, -20)), (3, cam(5.5, 39.6, 1100, 32, -34)), salt=s.key((0.3, 0), (1.2, 1)), fog=(1.2, 2.9))
        return
    globe(s, (3, dict(lon=10, lat=30, r=0.56)), (4, dict(lon=-34, lat=40, r=0.50)), salt=1.0)
    s.pin(-41, 73, "GREENLAND'S ICE", "ice", sub="WOULD ADD 7.4 M", side="b")


@F.scene("""
Go and stand on the shore of the western lake, and look up.
That is Corsica. From down here it's a mountain more than five thousand metres high, taller than Mont Blanc.
The old beach hotels are still up there. They're halfway to the top.
And climate models suggest that with the sea gone, the whole region could get up to fifteen degrees hotter.
""", level=[(0, 12000)], hud=lambda s: clock(s, "YEAR", a=1 - s.rise(0.8, 0.6)), sfx=[("wind", 0, dict(dur=14.0)), ("tilt", 1)], music=[(0, 0.8), (1, 1.4)])
def hole(s):
    fly(s, WEST, (0, cam(7.4, 41.6, 700, 44, 40)), (1, cam(8.3, 42.1, 380, 24, 62)), (2, cam(8.5, 42.15, 330, 21, 74)), (4, cam(8.7, 42.2, 300, 20, 92)), salt=1.0, fog=(1.5, 3.6))
    s.pin(8.945, 42.38, "CORSICA", 1.05, sub="5,370 M ABOVE THE LAKE", side="t")
    s.big("+15 °C", 220, "fifteen", size=190, color=ORANGE)


# ------------------------------------------------------------------ it happened
def core(ctx, x, w, y0, h, a, seed=1):
    """A slab of layered salt."""
    r = np.random.default_rng(seed)
    p = ctx.pen
    p.rect(x, y0 - h, w, h, "#ECE7DD", a, 4)
    y = y0
    while h > 30 and y > y0 - h + 8:
        t = 5 + 15 * r.random()
        p.rect(x, max(y - t, y0 - h), w, min(t * 0.45, y - y0 + h), ("#D8C9B4", "#C9B79C", "#DDE4E6", "#E3C9BC")[int(r.random() * 4)], a * 0.8)
        y -= t
    p.rect(x, y0 - h, w, h, WHITE, a, 4, stroke=3)


def burj(ctx, x, y0, k, a, color=MIST):
    p = ctx.pen
    for f0, f1, w in ((0, 200, 62), (200, 330, 50), (330, 440, 38), (440, 540, 27), (540, 620, 16), (620, 720, 8), (720, 828, 4)):
        p.rect(x - w * k / 2, y0 - f1 * k, w * k, (f1 - f0) * k + 1, color, a)


@F.scene("""
Now, here's the thing. That is not a prediction. It's a memory.
In {1970|nineteen seventy}, a drilling ship bored into the floor of the real Mediterranean, more than two kilometres down. And it brought up the minerals that seawater leaves behind when it dries out.
Dry out the whole sea once, and you'd get a layer of salt about twenty-eight metres thick.
The layer that's really down there is up to three *thousand* metres thick.
You can't get that from one sea. One study says it takes the salt of seven or eight of them.
On and off, for more than six hundred thousand years, the Atlantic kept trickling in, and the sun kept drying it out.
""", level=[(0, 0)], sfx=[("stop", 0.3), ("whoosh", 1), ("hit", 2), ("boom", 3)], music=[(0, 0.3), (1, 1.3), (3, 2.0)])
def memory(s):
    if s.bt < 2:
        fly(s, SEA, (0, cam(5.5, 39.6, 1100, 32, -34)), (1, cam(5.2, 39.0, 900, 40, -10)), (2, cam(5.0, 38.9, 420, 40, 14)), levels=(0, 0) if s.bt > 0.75 else basin.levels_at(12000), salt=1.0)
        if s.bt > 1:
            x, y = s.at(5.0, 38.87)
            a = s.rise(1.05, 0.5)
            s.pen.poly([[(x - 60, y - 34), (x + 62, y - 34), (x + 44, y - 8), (x - 48, y - 8)]], WHITE, a)
            s.pen.poly([[(x - 12, y - 34), (x + 12, y - 34), (x + 4, y - 128), (x - 4, y - 128)]], ORANGE, a)
            s.pen.rect(x - 46, y - 54, 26, 20, WHITE, a)
            s.pen.line([(x, y - 8), (x, y - 8 + 330 * s.key((1.15, 0), (1.9, 1), ease=lambda q: q))], ORANGE, 7, a)
            s.big("1970: GLOMAR CHALLENGER", 200, "drilling", size=110)
        else:
            s.big("IT'S A MEMORY", 540, "memory", 1.0, size=170)
        return
    s.blank("#101B2C")
    k, y0 = 0.255, 800
    a = s.rise(2, 0.4)
    s.pen.line([(170, y0), (1760, y0)], WHITE, 3, 0.5 * a)
    core(s, 330, 330, y0, 28 * k * back(s.since("twenty") / 0.5), a)
    s.pen.text("28 M", 495, y0 - 40, 96, WHITE, HEAD, "c", s.rise("twenty", 0.4), shadow=0)
    s.pen.text("DRY THE SEA ONCE", 495, y0 + 52, 40, SAND, TEXT, "c", a, shadow=0)
    g = s.key(("really", 0), (3.9, 1))
    if g > 0:
        core(s, 830, 330, y0, 3000 * k * g, 1, 4)
        s.pen.text(f"{3000 * g:,.0f} M", 1190, y0 - 3000 * k * g + 64, 96, WHITE, HEAD, a=clamp(g * 4), shadow=0)
        s.pen.text("WHAT'S REALLY THERE", 995, y0 + 52, 40, SAND, TEXT, "c", clamp(g * 4), shadow=0)
        burj(s, 1420, y0, k, s.rise(3.5, 0.5))
        s.pen.text("BURJ KHALIFA", 1420, y0 + 52, 34, MIST, TEXT, "c", s.rise(3.5, 0.5), shadow=0)
    n = s.since("seven")
    if n > 0:
        for i in range(8):
            q = back((n - i * 0.11) / 0.35)
            if q > 0:
                s.pen.circle(1540 + (i % 4) * 84, 300 + (i // 4) * 88, 33 * q, "#2FA6C9", 0.55 if i == 7 else 1)
        s.pen.text("7 TO 8 SEAS", 1666, 496, 66, WHITE, HEAD, "c", s.rise("seven", 0.4), shadow=0)
        s.pen.text("OF SALT", 1666, 544, 42, SAND, TEXT, "c", s.rise("seven", 0.4), shadow=0)
    s.pen.text("SALT, DRAWN TO SCALE", 170, 120, 40, MIST, TEXT, a=a, shadow=0, spacing=1.2)


@F.scene("""
The rivers remember it as well. When the sea dropped away, the Nile had to cut its way down after it.
Near Cairo there's a buried canyon, with its floor about fifteen hundred metres below the ground.
How low did the sea go? That's still a fight. One study says six hundred metres. Another says around two thousand, in the east.
But everybody agrees on how the story ends. The water came back.
""", level=[(0, 0)], sfx=[("whoosh", 0), ("tilt", 1), ("stop", 3)], music=[(0, 1.5), (3, 1.2), (3.6, 0.1)])
def nile(s):
    if s.bt >= 2:
        k = s.key((2.0, 0), ("hundred#2", 1))
        q = s.key(("Another", 0), (2.9, 1))
        lv = (-600 * k - 250 * q, -600 * k - 1300 * q)
        fly(s, SEA, (2, cam(27, 34, 2300, 58, 0)), (4, cam(25, 34.6, 2700, 58, 0)), levels=lv, salt=q)
        s.big("−600 M", 200, "six", s.on("Another"), size=150)
        s.big("−2,000 M", 200, "two", 2.98, size=150, color=ORANGE)
        return
    fly(s, SEA, (0, cam(30.6, 31.6, 1500, 60, 0)), (1, cam(32.4, 30.6, 560, 50, 0)), (2, cam(32.5, 30.5, 520, 48, 0)), levels=(-1200 * s.key((0.2, 0), (0.9, 1)),) * 2)
    s.pin(31.24, 30.04, "CAIRO", 0.5, side="t", size=56)
    a = s.rise(1.0, 0.5)
    if a > 0:
        # a slice through the ground: canyon walls, river, fill
        x0, w, top, k = 1060, 740, 300, 0.27
        s.pen.rect(x0 - 40, top - 110, w + 80, 620, INK, 0.86 * a, 14)
        v = np.linspace(-1, 1, 80)
        cut = 1500 * k * np.exp(-np.abs(v / 0.34) ** 2.4)
        g = s.key(("canyon", 0), ("fifteen", 1))
        pts = [(x0 + w * (q + 1) / 2, top + c * g) for q, c in zip(v, cut)]
        s.pen.poly([pts + [(x0 + w, top + 460), (x0, top + 460)]], "#7A5B43", a)
        s.pen.poly([pts + [(x0 + w, top), (x0, top)]], "#CDB083", 0.55 * a * g)
        s.pen.line(pts, "#F1D9A8", 5, a)
        s.pen.line([(x0, top), (x0 + w, top)], WHITE, 4, a)
        for i in range(9):
            h = 18 + 26 * ((i * 7) % 5) / 4
            s.pen.rect(x0 + w / 2 - 110 + i * 25, top - h, 19, h, SAND, a)
        s.pen.text("CAIRO TODAY", x0 + w / 2, top - 62, 34, WHITE, BOLD, "c", a, shadow=0)
        f = s.rise("fifteen", 0.5)
        s.pen.line([(x0 + w / 2, top + 8), (x0 + w / 2, top + 1500 * k * f)], ORANGE, 6, f)
        s.pen.text("1,500 M", x0 + w / 2 + 26, top + 230, 76, WHITE, HEAD, a=f, shadow=0.6)


# ------------------------------------------------------------------ the flood
def days(s, **k):
    clock(s, "DAY", **k)


@F.scene("""
Around five point three million years ago, the Atlantic broke in.
[1.0]
One estimate puts the peak at a hundred million cubic metres, every second. That's almost five hundred Amazon rivers, in one channel.
At that rate, the western half of the sea rises by more than ten metres a day.
""", level=[(0, 0), (1, 0), (2, 1), (4, 24)], hud=lambda s: days(s, a=s.rise(1.0, 0.5)), sfx=[("boom", 1), ("rush", 1, dict(dur=5.0)), ("sea", 2.2)], music=[(0, 0.2), (1, 0.6), (1.5, 2.4)], gap=0.3)
def breach(s):
    q = s.key((1.0, 0), (1.6, 1))
    fly(s, GIB, (0, cam(-5.6, 35.95, 260, 36, 84)), (1, cam(-5.5, 35.98, 230, 34, 78)), (2.2, cam(-4.6, 36.0, 400, 38, 68)), (4, cam(-3.4, 36.0, 620, 42, 52)), levels=basin.flood_at(s.level), salt=0.6, fog=(1.3, 3.0))
    if s.bt < 1.5:
        dam(s, *WALL, 260, 1 - q, color="#8C7A62")
    if q > 0:
        stream(s, [(-6.6, 35.93), (-5.9, 35.93), (-5.5, 35.96), (-5.0, 36.0), (-4.3, 36.02), (-3.6, 35.98), (-2.6, 36.05)], q, 30)
    s.big("500 × THE AMAZON", 210, "Amazon", 3.0, size=130, x=1180)
    s.big("+10 M A DAY", 210, "ten", size=150, x=1180, color=YELLOW)


@F.scene("""
After about a month, the west is full to the ridge at Sicily. And then it goes over.
On the far side is a cliff called the Malta Escarpment. One study found signs of a waterfall here, about fifteen hundred metres high.
The highest waterfall on land today is nine hundred and seventy-nine.
At full power, the whole Mediterranean is back in about nine months. Real estimates run from a few months, up to sixteen years.
Either way, it may be the biggest flood that ever happened on this planet.
""", level=[(0, 24), (0.6, 30), (1, 34), (3, 60), (3.05, 60), (3.8, 279.2), (5, 279.2)], hud=lambda s: days(s, a=1 - smooth((s.bt - 4.4) / 0.4)), sfx=[("rush", 0.5, dict(dur=4.0)), ("sea", 1), ("rush", 3, dict(dur=4.6)), ("boom", 4)], music=[(0, 2.4), (4, 2.4), (5, 1.4)])
def spill(s):
    if s.bt < 3:
        k = [(0, cam(9.6, 37.8, 1100, 52, 40)), (1, cam(12.8, 36.7, 860, 42, 66))] if s.bt < 1 else [(1, cam(15.9, 36.5, 560, 40, -58)), (3, cam(15.5, 36.42, 300, 25, -82))]
        fly(s, SICILY, *k, levels=basin.flood_at(s.level), salt=0.7, fog=(1.3, 3.0))
        q = s.key((0.55, 0), (1.1, 1))
        if q > 0:
            stream(s, [(10.9, 37.6), (11.6, 37.25), (12.4, 36.9), (13.4, 36.65), (14.6, 36.5), (15.2, 36.46), (15.45, 36.45), (15.75, 36.44), (16.1, 36.42)], q, 24 if s.bt < 1 else 34, 2)
        if s.bt >= 1:
            x, y = s.at(15.72, 36.44)
            for i in range(7):
                z = (s.t * 0.5 + i / 7) % 1
                s.pen.circle(x + 40 * math.sin(i * 2.4), y - 26 * z, 30 + 90 * z, WHITE, 0.34 * (1 - z), blur=26)
        s.pin(14.9, 37.2, "SICILY", 0.5, side="t", size=56)
        s.big("1,500 M WATERFALL", 210, "fifteen", 1.98, size=120, x=1180)
        s.big("ANGEL FALLS: 979 M", 210, "nine", 2.98, size=120, x=1180)
        return
    fly(s, SEA, (3, cam(17, 36.2, 3000, 58, 0)), (5, cam(14, 37.4, 3900, 66, 0)), levels=basin.flood_at(s.level), salt=1 - s.key((3, 0), (3.9, 1)))


# ------------------------------------------------------------------ what was left
@F.scene("""
Everything that lived in the sea had to start again. Of seven hundred and seventy-nine species found only in the Mediterranean, eighty-six made it through.
And on Mallorca, there was a small animal, a bit like a goat. Its ancestors had probably walked there, while the sea was gone.
Now it was on an island. And it stayed there for more than five million years.
With nothing hunting it, its legs got shorter, and its eyes moved round to the front.
It was still there about five thousand years ago. Around the time the first people arrived.
""", level=[(0, 0)], sfx=[("stop", 0), ("sea", 1), ("whoosh", 2)], music=[(0, 0.8), (4, 0.6), (5, 0.3)])
def survivors(s):
    if s.bt < 1:
        s.blank("#0A1626")
        r = np.random.default_rng(11)
        order = r.permutation(779)
        q = s.key(("eighty", 0), (0.96, 1))
        for i in range(779):
            c, w = i % 41, i // 41
            keep = order[i] < 86
            f = 0 if keep else clamp(q * 1.6 - order[i] / 779 * 0.6)
            a = clamp((s.t - 0.2) * 3 - c * 0.03)
            s.pen.circle(300 + c * 33, 200 + w * 33, 11, ORANGE if keep and q > 0 else "#4FC3DC", a * (1 - 0.88 * f))
        s.big("779 SPECIES", 140, "seven", s.on("eighty"), size=90)
        s.big("86 LEFT", 140, "eighty", size=110, color=ORANGE)
        return
    fly(s, WEST, (1, cam(2.6, 39.4, 900, 54, 0)), (2, cam(4.1, 39.7, 460, 46, 0)), (5, cam(3.75, 39.65, 330, 38, 16)), levels=(-1500 * (1 - s.key((1.6, 0), (2.15, 1))),) * 2, salt=0.6)
    a = s.window("animal", 4.98, 0.6)
    if a > 0:
        goat(s, 1330, 520, 1.25, a, s.key(("legs", 0), (3.95, 1)))
    s.big("5 MILLION YEARS ALONE", 170, "five", 2.98, size=110, x=600)
    s.big("MYOTRAGUS", 170, "shorter", 3.98, size=130)
    s.big("GONE", 170, "arrived", size=150, color=ORANGE)


def goat(ctx, x, y, k, a, m=1.0):
    """Myotragus, the mouse-goat. m = 0 is an ordinary mountain goat, 1 the island form: short legs, eyes facing forward."""
    p = ctx.pen
    leg = 88 + 110 * (1 - m)
    X, Y = lambda q: x + q * k, lambda q: y + (q - (leg - 88)) * k
    dark, fur, light = "#4A3527", "#8A6547", "#B98F68"
    p.poly([[(X(4 + 190 * math.cos(t)), Y(70 + leg + 20 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 50)]], INK, 0.45 * a)
    for lx, c in ((-118, dark), (74, dark), (-86, fur), (108, fur)):
        p.poly([[(X(lx - 17), Y(60)), (X(lx + 17), Y(60)), (X(lx + 12), Y(60 + leg)), (X(lx - 12), Y(60 + leg))]], c, a)
        p.rect(X(lx - 15), Y(56 + leg), 30 * k, 14 * k, INK, a, 3)
    u = np.linspace(0, 2 * math.pi, 60)
    p.poly([[(X(-6 + 156 * math.cos(t)), Y(10 + (78 + 8 * math.cos(t)) * math.sin(t))) for t in u]], fur, a)
    p.poly([[(X(-6 + 130 * math.cos(t)), Y(44 + 42 * math.sin(t))) for t in u]], light, 0.55 * a)
    p.poly([[(X(-150), Y(-20)), (X(-186), Y(6)), (X(-152), Y(18))]], dark, a)
    p.poly([[(X(80), Y(-50)), (X(150), Y(-138)), (X(208), Y(-96)), (X(140), Y(40))]], fur, a)
    p.poly([[(X(168 + 66 * math.cos(t)), Y(-118 + 50 * math.sin(t))) for t in u]], fur, a)
    p.poly([[(X(228 + 34 * math.cos(t)), Y(-98 + 30 * math.sin(t))) for t in u]], light, a)
    p.poly([[(X(132), Y(-158)), (X(150), Y(-160)), (X(134), Y(-216)), (X(122), Y(-208))]], "#D9C9A8", a)
    p.poly([[(X(158), Y(-164)), (X(176), Y(-162)), (X(166), Y(-222)), (X(154), Y(-216))]], "#D9C9A8", a)
    p.poly([[(X(112), Y(-140)), (X(70), Y(-150)), (X(112), Y(-118))]], dark, a)
    blink = 0.12 if (ctx.t % 3.1) < 0.12 else 1
    for ex, v in ((160 + 28 * m, 1.0), (180 + 34 * m, clamp(m * 2.5 - 1))):
        p.poly([[(X(ex + 9 * math.cos(t)), Y(-128 + 10 * blink * math.sin(t))) for t in u]], INK, a * v)
        p.circle(X(ex + 3), Y(-132), 3 * k * blink, WHITE, a * v)
    p.circle(X(252), Y(-104), 6 * k, dark, a)


# ------------------------------------------------------------------ and again?
@F.scene("""
So, could it happen again? Give it time.
Africa is still pushing towards Europe, by about five millimetres a year. Your fingernails grow eight times faster than that.
At that speed, the last fourteen kilometres take almost three million years.
But the next time you stand on a beach in Spain, or Greece, or Tunisia, remember what you're looking at.
It isn't an old sea. It's a refill. And it's only there because, right now, fourteen Niagaras are still pouring in.
""", level=[(0, 0)], sfx=[("tilt", 0), ("sea", 3), ("swell", "fourteen")], music=[(0, 1.0), (3, 1.5), (5, 2.0)], tail=0.6)
def again(s):
    if s.bt < 3:
        fly(s, GIB, (0, cam(-5.3, 35.95, 700, 54, 0)), (3, cam(-5.5, 35.96, 260, 42, 40)), levels=(0, 0))
        a = s.window("Africa", 3.0, 0.4)
        for i in range(3):
            u = (s.t * 0.5 + i / 3) % 1
            A, B = np.array(s.at(-5.1 + i * 0.0, 35.05)), np.array(s.at(-5.35, 35.75))
            q = A + (B - A) * u
            s.pen.line([(q[0] - 34, q[1] + 22), (q[0], q[1] - 14), (q[0] + 34, q[1] + 22)], ORANGE, 11, a * math.sin(math.pi * u))
        s.big("5 MM A YEAR", 200, "five", 1.98, size=150)
        s.big("3 MILLION YEARS", 200, "three", 2.98, size=150)
        return
    fly(s, SEA, (3, cam(9, 38, 1500, 40, -20)), (4, cam(10, 37.6, 2900, 56, -6)), (4.5, cam(-2.5, 36.8, 1500, 50, 10)), (5, cam(-5.2, 36.0, 620, 46, 20)), levels=(0, 0))
    if s.bt > 4.5:
        stream(s, [(-7.2, 35.95), (-6.2, 35.93), (-5.6, 35.95), (-5.0, 36.02), (-4.0, 36.05)], s.rise("fourteen", 0.6), 20)
    s.big("IT'S A REFILL", 220, "refill", s.on("fourteen"), size=170)
    s.big("14 × NIAGARA", 220, "fourteen", size=170, color=TEAL)


@F.scene("""
We've also done this to every other ocean at once. We drained them, metre by metre, until you could walk to every country on Earth.
The last one took ninety-five percent of the water. That film is right here.
[4.5]
""", level=[(0, 0)], sfx=[("whoosh", 0)], music=[(0, 1.8), (2, 2.0), (3, 1.2)], cut="dip")
def outro(s):
    s.film.base("globe")
    u = s.key((0.2, 0), (1.6, 1))
    s.level = -4614 * u
    s.globe((0, dict(lon=10, lat=30, r=0.44, cx=0.27)), (3, dict(lon=-60, lat=12, r=0.44, cx=0.27)))
    a = s.rise(1.0, 0.6)
    s.pen.rect(1010, 300, 800, 450, WHITE, 0.10 * a, 18)
    s.pen.rect(1010, 300, 800, 450, WHITE, 0.55 * a, 18, stroke=4)
    s.pen.text("WALK TO EVERY COUNTRY", 1410, 270, 58, WHITE, HEAD, "c", a, shadow=0.6)
