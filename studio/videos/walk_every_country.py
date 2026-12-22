"""Flagship: We Drained the Ocean Until You Could Walk to Every Country."""
import json

from film import *
from sound import Score

F = Film("01-walk-to-every-country", "We Drained the Ocean Until You Could Walk to Every Country", count_start=("today", 0.35, 1.95),
         music=Score(tempo=84, chords=[[38, 57, 60, 64, 65], [34, 58, 62, 65, 69], [41, 57, 60, 65, 67], [36, 55, 60, 64, 67]], lead="kalimba", groove="pulse", bright=1250, seed="deep"))
INTENSITY = dict(opening=0.7, today=1.4, promise=2.2, rules=1.6, lanka=1.4, doggerland=1.2, bering=2.2, stall=[(0, 2.2), (2.9, 2.2), (3, 0.05)], edge=1.6, nothing=0.25, iceland=1.8,
                 caribbean=1.9, australia=1.4, islands=2.0, door=1.8, ridge=2.3, air=1.5, four=1.0, tuvalu=[(0, 1.0), (0.8, 0.4), (1, 2.6), (3, 2.2)], walk=1.0, ball=0.9, refill=0.45, turn=0.35, outro=1.8)
ROUTE = json.load(open(HERE / "data" / "routes.json"))
PARIS = (2.35, 48.85)

LANKA = ((74.5, 13.5, 85.5, 4.0, 8), dict(exaggeration=20))
NORTH_SEA = ((-12, 60.5, 14, 46.5, 7), dict(exaggeration=16))
BERING = ((150, 74, 215, 48, 6), dict(exaggeration=14))
MED = ((-14, 48, 40, 29, 6), dict(exaggeration=14))
DENMARK = ((-50, 72, -6, 58, 6), dict(exaggeration=10))
CARIB = ((-90, 29, -56, 8, 6), dict(exaggeration=8))
TIMOR = ((108, 4, 146, -20, 6), dict(exaggeration=8))
CORAL = ((142, -6, 186, -48, 5), dict(exaggeration=7))
PACIFIC = ((160, 6, 194, -18, 6), dict(exaggeration=6))
EUROPE = ((-25, 66, 45, 30, 5), dict(exaggeration=20))


def everyone(ctx, v=0.42, but=()):
    import earth
    return {c["id"]: v for a, c in earth.by_code().items() if a not in but and a != "AQ"}


def ring(ctx, lon, lat, start, label=None, size=46, r=70, side="r"):
    """Pulsing circle on the gap that is about to close."""
    x, y = ctx.at(lon, lat)
    a = ctx.rise(start, 0.4)
    if a <= 0 or x != x:
        return
    u = ctx.since(start)
    for k in (0, 0.5):
        q = (u * 0.7 + k) % 1
        ctx.pen.circle(x, y, r * (0.45 + 0.75 * q), WHITE, a * (1 - q) * 0.8, stroke=5)
    ctx.pen.circle(x, y, r * 0.45, ORANGE, a, stroke=7)
    if label:
        d = r * 0.8
        ctx.pen.text(label, x + (d if side == "r" else -d), y + size * 0.34, size, WHITE, BOLD, "l" if side == "r" else "r", a, shadow=0.95)


# ------------------------------------------------------------------ hook
@F.scene("""
This is Earth with {95|ninety-five} percent of its ocean missing.
It's the first version of this planet where you can *walk* to every single country.
To find it, we put the water back, and drained it one metre at a time.
""", level=[(0, -4614), (2.05, -4614), (2.75, 0)], sfx=[("drone", 0), ("rush", 2.05)], tail=0.15)
def opening(s):
    s.globe((0, dict(lon=-28, lat=8, r=0.60, roll=-14)), (2, dict(lon=-62, lat=16, r=0.47, roll=-14)), (3, dict(lon=2, lat=38, r=0.47, roll=0)), lit=everyone(s, 0.30))
    a = 1 - smooth(s.since(2.0) / 0.3)
    s.pen.shade(s.H * 0.62, s.H, 0, 0.8 * a)
    s.big("95% OF THE OCEAN", 900, "missing", 2.0, size=132)
    s.big("GONE", 1010, "missing", 2.0, size=96, color=ORANGE)


@F.scene("""
At today's sea level, {126|a hundred and twenty-six} countries are already open.
Leave Paris on foot, never touch the sea, and you can reach every one of their capitals.
One of them only just made it. In January, Equatorial Guinea moved its capital from an island to the mainland.
The other {69|sixty-nine} are behind water.
""", level=[(0, 0)], hud=dict(tape=False), sfx=[("ticks", 0.35), ("hit", 2.5)])
def today(s):
    s.globe((0, dict(lon=2, lat=38, r=0.47)), (1.2, dict(lon=46, lat=26, r=0.47)), (2.15, dict(lon=9, lat=3, r=1.9)), (2.9, dict(lon=9.4, lat=2.8, r=2.3)), (3.35, dict(lon=178, lat=2, r=0.47)), (4, dict(lon=182, lat=2, r=0.47)), lit=s.lit())
    s.pin(*PARIS, "PARIS", 0.1, end=1.6, side="l")
    if 1.8 < s.bt < 3.2:
        s.pin(8.78, 3.75, "MALABO", 2.1, sub="CAPITAL UNTIL JANUARY 2026", side="l", color=TEAL, end=3.0)
        s.pin(10.82, 1.59, "CIUDAD DE LA PAZ", 2.45, sub="CAPITAL NOW", side="r", end=3.0)
        s.route([(8.78, 3.75), (9.9, 3.1), (10.82, 1.59)], s.key((2.4, 0), (2.75, 1)), w=8, a=1 - smooth((s.bt - 2.95) / 0.1))
    a = s.window(3.3, 4.5)
    for lon, lat, n in ((174.8, -41.3, "NEW ZEALAND"), (178.4, -18.1, "FIJI"), (139.7, 36, "JAPAN"), (134, -25, "AUSTRALIA"), (-157, 1.9, "KIRIBATI")):
        x, y = s.at(lon, lat)
        s.pen.text(n, x, y, 34, WHITE, BOLD, "c", a, shadow=0.95)


@F.scene("""
Thirty of those fall in the first sixty metres.
One takes a thirteen-thousand-kilometre detour.
Four arrive through the same hidden door.
And the last one won't open until the ocean is almost gone.
""", level=[(0, -20), (0.9, -60), (0.999, -60), (1, -650), (1.999, -650), (2, -2600), (2.9, -2800), (2.999, -2800), (3, -4300), (4, -4600)],
         sfx=[("hit", 0), ("hit", 1), ("hit", 2), ("hit", 3)], tail=0.25)
def promise(s):
    if s.bt < 1:
        s.fly(BERING, (0, cam(191, 63.5, 3300, 62, 0)), (1, cam(191, 65, 2500, 54, 6)), lit={**lit_codes(["US"], s.rise(0.45, 0.6) * 0.8), **lit_codes(["RU"], 0.5)})
        s.big("30 COUNTRIES", 880, 0.05, size=150)
        s.big("IN 60 METRES", 985, 0.05, size=80, color=SAND)
    elif s.bt < 2:
        s.globe((1, dict(lon=-20, lat=66, r=0.62)), (2, dict(lon=-60, lat=72, r=0.56)), lit=everyone(s, 0.2))
        s.route(ROUTE["reykjavik"], (s.bt - 1) * 1.25, w=9)
        s.big("13,000 KM DETOUR", 985, 1.05, size=130)
    elif s.bt < 3:
        s.fly(CORAL, (2, cam(163, -24, 3900, 58, -12)), (3, cam(160, -21, 2700, 50, 4)))
        ring(s, 157.6, -19.3, 2.1, r=110)
        s.big("FOUR COUNTRIES, ONE DOOR", 985, 2.05, size=120)
    else:
        s.globe((3, dict(lon=205, lat=-6, r=0.50)), (4, dict(lon=182, lat=-8, r=0.60)), lit=everyone(s, 0.25))
        x, y = s.at(181, -9)
        s.pen.text("?", s.W / 2, s.H / 2 + 110, 330, WHITE, HEAD, "c", s.rise(3.15, 0.5), shadow=0.6)


def atolls(ctx, a):
    """Tuvalu's nine atolls, too small for the elevation grid, drawn from their mapped outlines."""
    import earth
    for r in earth.by_code("10m")["TV"]["rings"]:
        p = ctx.at(np.where(r[:, 0] < 0, r[:, 0] + 360, r[:, 0]), r[:, 1])
        ctx.pen.poly([p], SAND, a)
        ctx.pen.line(p, WHITE, 2.5, a, close=True)


def droplet(ctx, x, y, r):
    """The removed water as one sphere, to the same scale as the planet beside it."""
    import skia
    from look import argb
    p = skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(x - r * 0.35, y - r * 0.4), r * 1.5, [argb(c).toColor() for c in ("#9BE3F0", "#2A9FC4", "#0D4E85", "#072A55")], [0.0, 0.35, 0.75, 1.0]))
    p.setAntiAlias(True)
    ctx.pen.circle(x, y, r * 1.12, "#6fb7ff", 0.35, blur=r * 0.35)
    ctx.pen.c.drawCircle(x, y, r, p)


def lit_codes(codes, v):
    import earth
    ids = earth.by_code()
    return {ids[c]["id"]: clamp(v) for c in codes}


@F.scene("""
Two rules. A country only counts once you can reach its capital.
And rivers, canals, or any gap under two kilometres get a bridge.
Everything else, we drain.
""", level=[(0, 0)], sfx=[("tilt", 0.1)])
def rules(s):
    s.fly(EUROPE, (0, cam(8, 49, 4300, 88, 0)), (1.0, cam(6, 49, 3300, 52, -8)), (3, cam(2, 49.5, 2500, 48, -14)), lit=s.lit())
    s.pin(*PARIS, "PARIS", 0.2, sub="START", side="t")
    for i, t in enumerate(("REACH THE CAPITAL", "BRIDGE GAPS UNDER 2 KM")):
        a = s.rise(i + 0.25, 0.35)
        s.pen.plate(80 - (1 - a) * 60, 740 + i * 96, f"{i + 1}   {t}", 54, ORANGE if i == 0 else TEAL, a=a)


# ------------------------------------------------------------------ the first sixty metres
@F.scene("""
Ten metres down, and we already have one.
This is Adam's Bridge, a chain of sandbanks between India and Sri Lanka.
Temple tradition says people walked across it until a storm broke it in {1480|fourteen eighty}.
Bahrain and Denmark open at almost the same moment.
""", level=[(0, 0), (0.9, -10), (3, -10), (4, -14)], hud=True, sfx=[("whoosh", 0)])
def lanka(s):
    s.fly(LANKA, (0, cam(80.2, 8.6, 1150, 74, 0)), (1.2, cam(79.6, 9.2, 420, 52, 18)), (4, cam(79.7, 9.0, 330, 46, 34)), lit=s.lit())
    s.pin(78.6, 9.9, "INDIA", 1.0, side="t", color=TEAL)
    s.pin(80.6, 8.3, "SRI LANKA", 1.0, side="t")
    ring(s, 79.55, 9.1, 1.1, r=90)


@F.scene("""
At thirty-five metres, Britain stops being an island.
You can leave Paris, cross the floor of the North Sea, and be in London after about {340|three hundred and forty} kilometres.
This lost country has a name: {Doggerland|Dogger-land}. People lived here.
In {1931|nineteen thirty-one}, a fishing boat hauled up a lump of peat with a carved antler spearpoint inside it.
Someone lost it hunting, on a plain that is now the bottom of the sea.
""", level=[(0, -14), (1, -36), (5, -40)], hud=True, sfx=[("whoosh", 0)])
def doggerland(s):
    s.fly(NORTH_SEA, (0, cam(1.5, 52, 1500, 72, 0)), (2, cam(1.8, 50.6, 760, 50, -10)), (3, cam(3.0, 53.6, 900, 46, 6)), (5, cam(2.4, 53.6, 620, 42, 24)), lit=s.lit())
    if s.bt < 2.6:
        s.route(ROUTE["london"], s.key((1.1, 0), (1.95, 1)), w=9)
        s.pin(*PARIS, "PARIS", 0.2, side="r", end=2.4)
        s.pin(-0.12, 51.5, "LONDON", 0.5, side="l", end=2.4)
        s.big("340 KM", 200, 1.4, 2.2, size=120)
    s.big("DOGGERLAND", 230, "Dogger", 3.0, size=140, color=SAND)
    if s.bt >= 3:
        s.pin(2.05, 53.2, "SPEARPOINT, 1931", 3.4, sub="carved antler, 21 cm long", side="t")


@F.scene("""
Fifty-three metres. This is the big one.
Russia on the left, Alaska on the right. Drop the sea by fifty-three metres, and the gap between them closes.
Twenty-two countries arrive in a single step. Canada, Mexico, Brazil, all the way down to Chile.
You can now walk from Paris to New York. It's fourteen and a half thousand kilometres, through Siberia.
At twenty-five kilometres a day, that takes nineteen months.
""", level=[(0, -40), (0.45, -52), (1.45, -52), (1.95, -53), (5, -54)], hud=True, sfx=[("whoosh", 0), ("boom", 2)])
def bering(s):
    if s.bt < 3:
        s.fly(BERING, (0, cam(186, 62, 4300, 70, 0)), (1, cam(190, 65, 1900, 52, 4)), (3, cam(191.2, 65.4, 1300, 44, -10)), lit=s.lit())
        s.pin(179, 66.5, "RUSSIA", 1.05, side="t", color=TEAL)
        s.pin(199.5, 64.2, "ALASKA", 1.2, side="t", color=TEAL)
        if s.bt < 2.3:
            ring(s, 191, 65.8, 0.6, r=100)
    else:
        s.globe((3, dict(lon=60, lat=62, r=0.44)), (4.1, dict(lon=215, lat=60, r=0.46)), (5, dict(lon=262, lat=48, r=0.47)), lit=s.lit())
        s.route(ROUTE["new_york"], s.key((3.05, 0), (4.6, 1), ease=lambda x: x), w=9)
        s.pin(-74, 40.7, "NEW YORK", 4.5, side="b")
        s.big("14,500 KM", 170, 3.5, 4.0, size=120)
        s.big("19 MONTHS ON FOOT", 170, 4.2, size=120)


@F.scene("""
Sixty metres down. A hundred and fifty-six countries out of a hundred and ninety-five.
The land we've uncovered is already bigger than Antarctica, and we've used less than two percent of the water.
At this rate, we'd be done in about a minute.
We won't be.
""", level=[(0, -54), (0.8, -60), (4, -60)], hud=True, sfx=[("whoosh", 0), ("stop", 3)])
def stall(s):
    s.flat((0, dict(w=1.02, y=-0.02)), (4, dict(w=1.10, y=-0.03)), lit=s.lit(), center=150.0)
    s.big("98.4% OF THE WATER IS STILL THERE", 180, "less", 3.0, size=84)


# ------------------------------------------------------------------ over the edge
@F.scene("""
That was the continental shelf, the shallow skirt around every continent. Now we go over the edge.
Malta. Then Japan, at about a hundred and fifteen metres.
At just under three hundred, the Strait of Gibraltar closes, and the Mediterranean becomes a lake.
That has happened before. Around six million years ago it was sealed off, and most of it evaporated.
""", level=[(0, -60), (1, -90), (1.25, -96), (2, -118), (2.7, -282), (3, -286), (4, -300)], hud=True, sfx=[("whoosh", 0)])
def edge(s):
    s.fly(MED, (0, cam(15, 36, 3600, 74, 0)), (1.4, cam(14.6, 36.6, 1100, 50, 10)), (2.5, cam(-5.6, 36.0, 620, 44, -58)), (3.2, cam(-5.4, 35.9, 560, 42, -66)), (4, cam(6, 38, 2700, 58, 0)), lit=s.lit())
    s.pin(14.4, 35.9, "MALTA", 1.0, side="t", end=1.9)
    s.pin(-5.6, 35.95, "STRAIT OF GIBRALTAR", 2.15, side="t", end=3.2)


@F.scene("""
And then, nothing.
[1.6]
We pass the deepest scuba dive ever made. We pass the height of the Empire State Building.
Five hundred metres. Six hundred.
We've drained almost an Eiffel Tower of water since the last new country, and the counter hasn't moved.
""", level=[(0, -300), (1, -318), (2.0, -345), (3, -470), (4, -598), (5, -601.4)], hud=True, sfx=[("wind", 0)], gap=0.45)
def nothing(s):
    s.flat((0, dict(w=1.55, x=0.10, y=0.02)), (5, dict(w=1.30, x=-0.02, y=0.0)), lit=s.lit(), center=205.0)
    s.pen.fade(0.30)
    s.big("0 NEW COUNTRIES", 560, "counter", size=150)


@F.scene("""
Then, a little past six hundred metres, Iceland.
It opens here, on a ridge between Greenland and Iceland. The largest waterfall on Earth pours over this ridge, and nobody has ever seen it.
It drops about three and a half kilometres, and all of it is underwater. We just switched it off.
Now look at the route. {Reykjavik|Reykyavik} is {2,200|twenty-two hundred} kilometres from Paris.
On foot, it's thirteen thousand. Through Siberia, Alaska, Arctic Canada, and in by the back door.
""", level=[(0, -601.4), (0.6, -603), (5, -640)], hud=True, sfx=[("boom", 0.6)])
def iceland(s):
    if s.bt < 3:
        s.fly(DENMARK, (0, cam(-24, 65.5, 1900, 60, 0)), (1.6, cam(-26.6, 66.0, 760, 42, -30)), (3, cam(-27.2, 65.6, 520, 36, -58)), lit=s.lit())
        s.pin(-19, 64.9, "ICELAND", 0.2, side="t", end=2.0)
        s.pin(-33, 69.0, "GREENLAND", 0.9, side="t", color=TEAL, end=2.0)
        ring(s, -26.6, 66.2, 1.0, r=80)
        s.big("3.5 KM UNDERWATER DROP", 190, "drops", 2.95, size=96)
    else:
        s.globe((3, dict(lon=-10, lat=60, r=0.62)), (4.1, dict(lon=40, lat=78, r=0.52)), (5, dict(lon=-60, lat=76, r=0.52)), lit=s.lit())
        x0, y0 = s.at(*PARIS)
        s.route([PARIS, (-10, 58), (-21.9, 64.1)], s.key((3.25, 0), (3.8, 1)), color=TEAL, w=6, head=False, a=1 - smooth((s.bt - 4.0) / 0.1), dash=(18, 14))
        s.route(ROUTE["reykjavik"], s.key((4.0, 0), (4.85, 1), ease=lambda x: x), w=9)
        s.big("2,200 KM", 180, 3.4, 3.98, size=120, color=TEAL)
        s.big("13,000 KM", 180, 4.05, size=120, color=ORANGE)


@F.scene("""
The Caribbean comes up like a staircase. Cuba and the Bahamas. Grenada and Saint Vincent.
Saint Lucia. Then {Antigua|an-tee-ga}, {Dominica|dom-in-eeka} and Saint Kitts, together.
Below a thousand metres, there has never been any sunlight at all. Until now.
""", level=[(0, -640), (0.55, -722), (0.95, -760), (1.3, -910), (2, -1080), (3, -1105)], hud=True, sfx=[("whoosh", 0)])
def caribbean(s):
    s.fly(CARIB, (0, cam(-74, 21, 3000, 62, 0)), (1, cam(-66, 16, 2000, 50, 14)), (3, cam(-62.5, 14.4, 1050, 42, 40)), lit=s.lit())


@F.scene("""
Thirteen hundred metres. Australia.
Deep water between Asia and Australia is why tigers live on one side, and kangaroos on the other.
In every ice age the sea fell, by up to a hundred and thirty metres. It was never enough to close this gap.
So the first Australians can't have walked. Around fifty thousand years ago, they crossed open water, at least once for close to a hundred kilometres.
They reached country number {173|a hundred and seventy-three} with the sea still in the way.
""", level=[(0, -1105), (0.35, -1290), (0.75, -1293), (5, -1320)], hud=True, sfx=[("boom", 0.7)])
def australia(s):
    s.fly(TIMOR, (0, cam(128, -8, 3600, 64, 0)), (1, cam(128.5, -9.2, 2300, 50, -8)), (3, cam(127.5, -9.6, 1500, 42, -24)), (5, cam(130, -11, 2500, 50, 6)), lit=s.lit())
    s.pin(114, -7.4, "TIGERS", 1.3, side="t", color=TEAL, end=2.6)
    s.pin(133, -15.5, "KANGAROOS", 1.6, side="t", end=2.6)
    ring(s, 129.2, -8.5, 0.5, r=80)
    s.big("ICE AGES: ONLY 130 M LOWER", 190, "hundred", 2.98, size=96)
    s.route([(124.5, -9.6), (125.6, -11.2), (127.2, -13.2)], s.key((3.4, 0), (4.0, 1)), w=8, a=1 if s.bt < 4.9 else 0)


@F.scene("""
Fifteen hundred and seventy: Haiti and the Dominican Republic. They share an island, so they arrive together.
Twenty-two hundred: the Maldives. Twenty-five hundred: Madagascar, then the Solomon Islands.
""", level=[(0, -1320), (0.4, -1575), (1.05, -2200), (1.6, -2475), (2, -2530)], hud=True, sfx=[("whoosh", 0)])
def islands(s):
    s.globe((0, dict(lon=-66, lat=16, r=0.56)), (0.9, dict(lon=-52, lat=12, r=0.52)), (1.35, dict(lon=66, lat=-4, r=0.54)), (2, dict(lon=96, lat=-10, r=0.52)), lit=s.lit())


@F.scene("""
But our favourite spot on the whole map is here, in the Coral Sea.
At two thousand, seven hundred and seventy-seven metres, this gap closes. And four countries come through the same door.
Paris to Wellington, on foot, is twenty thousand kilometres. That's half the distance around the planet.
There are twelve countries left. If you want to guess the last one, now is the time.
""", level=[(0, -2530), (0.9, -2768), (1.45, -2778), (4, -2800)], hud=True, sfx=[("whoosh", 0), ("boom", 1.45)])
def door(s):
    if s.bt < 2:
        s.fly(CORAL, (0, cam(163, -26, 4200, 66, 0)), (1, cam(158.4, -20, 1700, 46, -10)), (2, cam(159, -20.4, 1900, 44, 14)), lit=s.lit())
        ring(s, 157.6, -19.3, 0.5, "CORAL SEA", r=90)
    else:
        s.globe((2, dict(lon=70, lat=36, r=0.47)), (3, dict(lon=150, lat=-10, r=0.50)), (4, dict(lon=200, lat=-4, r=0.54)), lit=s.lit())
        s.route(ROUTE["wellington"], s.key((2.05, 0), (2.85, 1), ease=lambda x: x), w=9, a=1 - smooth((s.bt - 3.0) / 0.2))
        s.pin(174.8, -41.3, "WELLINGTON", 2.8, side="l", end=3.0)
        s.big("20,000 KM", 170, 2.4, 3.0, size=120)
        s.big("12 LEFT. WHICH IS LAST?", 170, 3.1, size=120)


@F.scene("""
{São Tomé|Sao toe-may}. {Comoros|Commoros}. {Cabo Verde|Cah-bo vair-day}. And by now, something enormous is coming out of the water.
This is the mid-ocean ridge, the longest mountain range on Earth. Sixty-five thousand kilometres, and more than nine tenths of it is always underwater.
Walking its full length would take you seven years.
""", level=[(0, -2800), (0.25, -2895), (0.42, -3065), (0.7, -3365), (1.5, -3560), (3, -3600)], hud=True, sfx=[("whoosh", 0), ("swell", 0.6)])
def ridge(s):
    s.globe((0, dict(lon=22, lat=-6, r=0.52)), (0.6, dict(lon=-14, lat=10, r=0.52)), (1.6, dict(lon=-34, lat=14, r=0.62, roll=8)), (3, dict(lon=-20, lat=-26, r=0.72, roll=14)), lit=s.lit())
    s.big("65,000 KM OF MOUNTAINS", 170, "Sixty", size=104)


@F.scene("""
Below thirty-seven hundred metres, we pass the average depth of the ocean. Then the Titanic.
Mauritius and the Seychelles. Micronesia. {Palau|Pa-lau}. {Nauru|Na-roo}.
Something odd is happening back in Paris, too. As the water drained away, the air sank down after it.
By now, Paris has thin mountain air, like a city two and a half thousand metres up.
""", level=[(0, -3600), (0.5, -3700), (1.3, -3738), (1.75, -3892), (2, -4128), (4, -4200)], hud=True, sfx=[("whoosh", 0)])
def air(s):
    if s.bt < 2:
        s.globe((0, dict(lon=-46, lat=40, r=0.60)), (0.9, dict(lon=60, lat=-12, r=0.52)), (1.4, dict(lon=148, lat=4, r=0.54)), (2, dict(lon=166, lat=2, r=0.56)), lit=s.lit())
    else:
        s.fly(EUROPE, (2, cam(-4, 48.6, 3300, 50, 20)), (4, cam(1, 48.4, 1500, 36, 34)), lit=s.lit())
        s.pin(*PARIS, "PARIS", 2.1, side="t")
        s.big("27% LESS AIR", 190, "thin", size=110)


@F.scene("""
Four left. {Kiribati|Kirry-bass}, the Marshall Islands, Samoa, and {Tuvalu|Too-vah-loo}.
Every one of them is the tip of a volcano, standing on a plain more than four kilometres deep.
Forty-four hundred metres. {Kiribati|Kirry-bass} and the Marshalls, together.
Forty-four fifty-six. Samoa.
One left.
""", level=[(0, -4200), (1.6, -4320), (2.5, -4412), (3.4, -4457), (5, -4470)], hud=True, sfx=[("drone", 0), ("hit", 4)], gap=0.4)
def four(s):
    if s.bt < 1:
        s.globe((0, dict(lon=176, lat=2, r=0.62)), (1, dict(lon=178, lat=-2, r=0.80)), lit=s.lit())
    else:
        s.fly(PACIFIC, (1, cam(176, -5, 3300, 58, 0)), (2.6, cam(174, -1.5, 1900, 40, 10)), (3.6, cam(186, -12, 1700, 38, 8)), (5, cam(180, -9, 1500, 44, -6)), lit=s.lit())
    for lon, lat, n, t in ((173, 1.4, "KIRIBATI", "Kiribati"), (171.2, 7.1, "MARSHALL ISLANDS", "Marshall"), (-172, -13.8, "SAMOA", "Samoa"), (179.2, -8.5, "TUVALU", "Tuvalu")):
        s.pin(lon if s.bt < 1 or lon > 0 else lon + 360, lat, n, t, side="t")


@F.scene("""
The last country on Earth you can walk to is {Tuvalu|Too-vah-loo}.
To get there, the sea had to fall by about four thousand, six hundred metres. Ninety-five percent of the ocean had to go.
If you left Paris now, at twenty-five kilometres a day, you would arrive in a little over two years.
""", level=[(0, -4470), (0.9, -4614), (3, -4614)], hud=True, sfx=[("boom", 0.9), ("swell", 1)], gap=0.5)
def tuvalu(s):
    if s.bt < 2:
        s.fly(PACIFIC, (0, cam(180, -9, 1500, 44, -6)), (2, cam(179.4, -8.9, 620, 30, -40)), lit=s.lit())
        s.pin(179.2, -8.52, "FUNAFUTI", 0.3, sub="TUVALU", side="t")
    else:
        s.globe((2, dict(lon=60, lat=34, r=0.47)), (3, dict(lon=165, lat=8, r=0.50)), lit=s.lit())
        s.route(ROUTE["funafuti"], s.key((2.05, 0), (2.85, 1), ease=lambda x: x), w=9)
        s.big("18,850 KM", 170, 2.3, size=120)


@F.scene("""
You would step over the cables that carry almost all of the internet between continents.
You would pass some of the three million shipwrecks that UNESCO thinks are still down there.
And you would cross plains of mud so quiet that they grow by a few millimetres every thousand years.
""", level=[(0, -4614)], hud=dict(chips=False), sfx=[("wind", 0)])
def walk(s):
    s.fly(PACIFIC, (0, cam(174.5, -13.5, 1500, 30, 24)), (3, cam(177.5, -10.2, 1000, 24, 10)), lit=s.lit(), fog=(1.1, 2.6))
    for i, (w, n) in enumerate((("cables", "99% OF INTERCONTINENTAL DATA"), ("three", "3,000,000 SHIPWRECKS"), ("few", "A FEW MM PER 1,000 YEARS"))):
        s.big(n, 190, w, i + 0.97, size=100)


@F.scene("""
So where did we put all that water? Here.
This is ninety-five percent of the ocean, rolled into a ball. It's about {1,340|thirteen hundred and forty} kilometres across.
It would fit between Paris and Warsaw.
We think of the oceans as endless. But if the Earth were an apple, they would be thinner than the skin.
""", level=[(0, -4614)], sfx=[("swell", 0.9), ("boom", 1)], gap=0.4, music=0.9)
def ball(s):
    s.globe((0, dict(lon=10, lat=30, r=0.44, cx=0.5)), (1, dict(lon=-4, lat=24, r=0.40, cx=0.37)), (4, dict(lon=-34, lat=16, r=0.40, cx=0.37)), lit=everyone(s, 0.24))
    g = s._globe
    k = back(s.since("Here") / 0.8) * 1.0
    if k > 0:
        droplet(s, g["x"] + g["r"] + 330, g["y"] - 40, g["r"] * 670.5 / 6371 * k)
        x, y = g["x"] + g["r"] + 330, g["y"] - 40
        s.pen.text("95% OF THE OCEAN", x, y + 130, 66, WHITE, HEAD, "c", s.rise("ball", 0.4), shadow=0.8)
        s.pen.text("1,340 KM ACROSS", x, y + 186, 50, SAND, BOLD, "c", s.rise("across", 0.4), shadow=0.8)
    s.big("THINNER THAN AN APPLE'S SKIN", 190, "skin", size=96, color=TEAL)


# ------------------------------------------------------------------ the turn
@F.scene("""
Now put the water back.
[1.4]
Because {Tuvalu|Too-vah-loo}'s real problem runs the other way.
The highest point in the whole country is less than five metres above the sea.
In {2025|twenty twenty-five}, Australia offered a new visa to its people, because of the rising water. More than {8,700|eighty-seven hundred} signed up for the first draw.
The country has about ten and a half thousand.
""", level=[(0, -4614), (0.5, -4614), (1.95, 0), (6, 0)], sfx=[("rush", 0.5), ("sea", 2)], gap=0.45)
def refill(s):
    s.fly(PACIFIC, (0, cam(179.4, -8.9, 620, 30, -40)), (2, cam(179.3, -8.6, 760, 46, -20)), (6, cam(179.2, -8.4, 420, 58, 0)))
    if s.bt < 2.2:
        tape(s, 64, 210, 820, 1 - smooth((s.bt - 1.9) / 0.3))
    if s.bt >= 1.6:
        atolls(s, s.rise(1.75, 0.8))
    s.pin(179.2, -8.52, "FUNAFUTI", 2.0, side="t", end=2.98)
    if s.bt >= 2.9:
        a = s.rise("highest", 0.5) * (1 - smooth((s.bt - 3.92) / 0.08))
        s.pen.rect(0, 0, s.W, s.H, INK, 0.55 * a)
        y0, k = 860, 74.0
        s.pen.line([(300, y0), (1620, y0)], TEAL, 6, a)
        s.pen.text("SEA LEVEL TODAY", 300, y0 + 46, 34, TEAL, TEXT, a=a)
        for i, (n, h, c) in enumerate((("GIRAFFE", 5.5, SAND), ("TUVALU'S HIGHEST POINT", 4.6, ORANGE), ("DOUBLE-DECKER BUS", 4.4, SAND))):
            g = back(s.since("highest") / 0.6 - i * 0.18) * a
            cx = 520 + i * 430
            s.pen.rect(cx - 90, y0 - h * k * max(g, 0), 180, h * k * max(g, 0), c, a, 10)
            s.pen.text(f"{h} m", cx, y0 - h * k - 22, 60, WHITE, HEAD, "c", a * clamp(g))
            s.pen.text(n, cx, y0 + 96, 36, WHITE, BOLD, "c", a * clamp(g))
    if s.bt >= 4:
        s.big("8,750 REGISTERED", 460, "signed", size=150)
        s.big("OUT OF ABOUT 10,600 PEOPLE", 580, 5.05, size=84, color=ORANGE)


@F.scene("""
The sea would have to fall more than four and a half kilometres before anyone could walk to {Tuvalu|Too-vah-loo}.
It only has to rise a few metres before there is nowhere left to walk to.
[1.0]
""", level=[(0, 0)], gap=0.6, sfx=[("sea", 0)])
def turn(s):
    s.globe((0, dict(lon=179, lat=-8, r=0.62)), (2.6, dict(lon=179, lat=-8, r=0.42)))
    x, y = s.at(179.2, -8.52)
    s.pen.circle(x, y, 9, ORANGE)
    s.pen.circle(x, y, 9 + 26 * ((s.t * 0.6) % 1), ORANGE, 1 - (s.t * 0.6) % 1, stroke=4)


@F.scene("""
Coming up: we leave all the water exactly where it is. We just stop the planet from spinning, and the oceans move by themselves.
Tell us which city you'd start walking from, and we'll run the numbers for the most popular one.
And if you like maps that get pushed until they break, subscribe. This is Tilt The Map.
[7.0]
""", level=[(0, 0)], sfx=[("tilt", 0)])
def outro(s):
    s.globe((0, dict(lon=-30, lat=12, r=0.42, roll=0, cx=0.5)), (1, dict(lon=0, lat=14, r=0.40, roll=-23, cx=0.5)), (4, dict(lon=90, lat=14, r=0.36, roll=-23, cx=0.5)))
    a = s.rise(3.02, 0.6)
    s.pen.fade(0.45 * a, INK)
    for x in (110, 1210):
        s.pen.rect(x, 330, 600, 338, WHITE, 0.10 * a, 18)
        s.pen.rect(x, 330, 600, 338, WHITE, 0.55 * a, 18, stroke=3)
    s.pen.text("WATCH NEXT", 110, 300, 44, WHITE, BOLD, a=a)
    s.pen.text("MORE FROM THIS MAP", 1210, 300, 44, WHITE, BOLD, a=a)
    s.pen.text("TILT THE MAP", s.W / 2, 880, 110, WHITE, HEAD, "c", a)


for _s in F.scenes:
    _s.music = INTENSITY.get(_s.name, 1.2)
