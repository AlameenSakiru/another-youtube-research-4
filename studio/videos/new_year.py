"""New Year's Day Lasts 50 Hours: riding one midnight around the planet."""
from film import *
from night import GOLD, calendar, fireworks, flat, globe, great_circle, hud, meridians, orbit
from sound import Score

F = Film("02-new-year-50-hours", "New Year's Day Lasts 50 Hours. Here's Why",
         music=Score(tempo=104, chords=[[45, 57, 61, 64, 71], [42, 57, 61, 64, 68], [38, 57, 62, 66, 69], [40, 56, 59, 64, 71], [45, 57, 61, 64, 68], [47, 57, 62, 66, 71], [38, 54, 57, 62, 64], [40, 56, 59, 62, 66]],
                     lead="glass", pattern=(0, 3, 1, 4, 2, 4, 1, 3), groove="four", bright=1700, seed="midnight"))
KIRI, SAMOA, AMSAM, BAKER, HAWAII = (-157.4, 1.87), (-171.76, -13.83), (-170.70, -14.28), (-176.48, 0.19), (-157.86, 21.31)


def tag(ctx, lon, lat, label, start, sub=None, side="t", end=None, **kw):
    ctx.pin(lon, lat, label, start, sub=sub, side=side, end=end, **kw)


@F.scene("""
This is one single midnight, on its way around the planet. It takes twenty-six hours.
Which means the first of January doesn't last a day. It lasts fifty hours.
We're going to ride it from the first island to the very last one, and count the people as it passes.
""", level=[(0, 250), (1.15, 1330), (2, 1500), (2.05, -8), (3, -1)], hud=hud, sfx=[("rush", 0, dict(dur=6.5)), ("whoosh", 2.02), ("clock", 2.55), ("clock", 2.7), ("clock", 2.85)], music=[(0, 2.6), (1.9, 2.4), (2.1, 0.6), (3, 0.6)])
def opening(s):
    if s.bt < 2:
        globe(s, (0, dict(lon=118, lat=20, r=0.56)), (1.15, dict(lon=-92, lat=20, r=0.56)), (2, dict(lon=-120, lat=16, r=0.58)))
        fireworks(s, 1.0)
        s.big("50 HOURS", 610, "fifty", 2.0, size=250, color=GOLD)
    else:
        globe(s, (2, dict(lon=-170, lat=6, r=0.50)), (3, dict(lon=-160, lat=2, r=0.70)))
        tag(s, *KIRI, "KIRITIMATI", 2.35, sub="KIRIBATI")


@F.scene("""
There it is. {Kiritimati|Kirris-mass Island}, in {Kiribati|Kirry-bass}. With two small neighbours, that's about twelve thousand people, alone in 2027.
It wasn't always first. Until the end of 1994, this was one of the last places on Earth to see a new year.
Then the country moved the date line around itself, and skipped a day.
Here, the {31st|thirty-first} of December, 1994, never happened.
""", level=[(0, -0.5), (0.12, 0), (4, 13)], hud=hud, sfx=[("bell", 0.12), ("firework", 0.3), ("firework", 0.5)], music=1.5)
def first(s):
    globe(s, (0, dict(lon=-162, lat=2, r=0.62)), (1, dict(lon=-160, lat=2, r=1.0)), (2, dict(lon=-172, lat=-1, r=0.72)), (4, dict(lon=-176, lat=-3, r=0.76)))
    tag(s, *KIRI, "KIRITIMATI", 0.0)
    fireworks(s, 1.4)
    if s.bt > 1.9:
        p = s.key((2.0, 0), (2.7, 1))
        old = [(180, 30), (180, 5), (180, -45)]
        new = [(180, 30), (180, 5), (182, 5), (-168 + 360, 4.8), (-149 + 360, 5.2), (-149 + 360, -12), (-155 + 360, -12.5), (-172 + 360, -9), (180, -9), (180, -45)]
        s.route(old, 1, color=WHITE, w=4, head=False, a=0.55 * (1 - p), dash=(16, 14))
        s.route(new, p, color=ORANGE, w=6, head=False)
        s.big("THE DATE LINE MOVED", 200, 2.1, 3.0, size=96)
    calendar(s, [("FRIDAY", "30", "DECEMBER 1994"), ("SATURDAY", "31", "DECEMBER 1994"), ("SUNDAY", "1", "JANUARY 1995")], 420, 3.0, gone=1, cut="never")


@F.scene("""
You'd expect midnight to glide around the planet in one smooth line. And it used to.
Before the railways, every town set its own clock by the sun, so every town had its own midnight.
Now we round everything off into time zones. So midnight doesn't glide any more. It jumps, thirty-eight times.
Some of those jumps catch a handful of people. One of them catches a fifth of humanity.
""", level=[(0, 420), (1.9, 860), (1.999, 860), (2, 430), (2.5, 640), (4, 860)], sfx=[("whoosh", 0), ("hit", 2.02)], music=1.6)
def jumps(s):
    sun = s.bt < 2
    globe(s, (0, dict(lon=62, lat=22, r=0.60)), (2, dict(lon=30, lat=22, r=0.60)), (2.001, dict(lon=66, lat=22, r=0.60)), (4, dict(lon=24, lat=24, r=0.62)), by_sun=sun)
    if sun:
        lon = (840 - s.level) / 4
        s.route([(lon, 80), (lon, 0), (lon, -80)], 1, color=WHITE, w=5, head=False, a=0.9)
        s.big("MIDNIGHT, BEFORE RAILWAYS", 150, 0.2, 1.98, size=88)
    else:
        s.big("MIDNIGHT TODAY", 150, 2.02, size=88, color=GOLD)
        s.big("38 JUMPS", 950, "thirty", size=150)


@F.scene("""
Fifteen minutes later, the Chatham Islands. Yes, fifteen minutes. Their clocks run forty-five minutes ahead of the rest of New Zealand.
Then New Zealand, Tonga, and Samoa.
Samoa pulled the same trick in 2011. People went to bed on Thursday, and woke up on Saturday.
And there is no treaty that says where the date line goes. Every country simply picks its own date.
This is American Samoa, just {125|a hundred and twenty-five} kilometres away. It won't be 2027 there for another twenty-four hours. Remember this island.
""", level=[(0, 13), (0.15, 15), (0.95, 22), (1.3, 60), (5, 75)], hud=hud, sfx=[("whoosh", 0), ("bell", 1.3)], music=1.3)
def samoa(s):
    globe(s, (0, dict(lon=184, lat=-32, r=0.90)), (1, dict(lon=178, lat=-32, r=0.90)), (2, dict(lon=188, lat=-14.5, r=2.2)), (3.6, dict(lon=188, lat=-14.5, r=2.4)), (4.25, dict(lon=188.8, lat=-14.0, r=7.5)), (5, dict(lon=188.8, lat=-14.0, r=8.2)))
    tag(s, -176.5, -44, "CHATHAM ISLANDS", 0.1, end=1.0)
    fireworks(s, 1.0)
    tag(s, *SAMOA, "SAMOA", 1.55, sub="IT IS 2027", side="l", size=54)
    if 2 <= s.bt < 3.05:
        calendar(s, [("THURSDAY", "29", "DECEMBER 2011"), ("FRIDAY", "30", "DECEMBER 2011"), ("SATURDAY", "31", "DECEMBER 2011")], 150, "Thursday", gone=1, cut="woke")
    s.big("NO TREATY. EVERY COUNTRY PICKS.", 200, "treaty", 3.95, size=96)
    tag(s, *AMSAM, "AMERICAN SAMOA", 4.02, sub="24 HOURS BEHIND", side="r", color=TEAL, size=54)
    s.big("125 KM APART. 24 HOURS APART.", 200, "125", size=96)


@F.scene("""
Meanwhile, at the South Pole, somebody has a problem.
Every time zone on Earth meets at this one point. You could walk through all twenty-four hours in about ten seconds.
So the people who work here just picked one. Their supply flights come from New Zealand, so they use New Zealand time.
Which makes the bottom of the world one of the first places to reach 2027. In broad daylight.
""", level=[(0, 75), (4, 90)], sfx=[("wind", 0), ("tilt", 1)], music=1.0)
def pole(s):
    globe(s, (0, dict(lon=170, lat=-40, r=0.62)), (1, dict(lon=172, lat=-86, r=0.95)), (4, dict(lon=250, lat=-88, r=1.35)))
    meridians(s, s.rise(0.75, 0.8))
    x, y = s.at(0, -89.98)
    a = s.rise(0.8, 0.5)
    s.pen.circle(x, y, 30, ORANGE, a * 0.4, blur=14)
    s.pen.circle(x, y, 13, WHITE, a)
    s.pen.circle(x, y, 8, ORANGE, a)
    s.big("ALL 24 HOURS MEET HERE", 170, "meets", 1.98, size=96)
    s.big("USES NEW ZEALAND TIME", 170, "New", size=96, color=GOLD)


@F.scene("""
Australia needs five separate midnights to get everybody in.
Six, if you count a few roadhouses in the desert that invented a time zone of their own.
Five hours gone. Japan and Korea have joined. And only three percent of humanity is in 2027.
""", level=[(0, 75), (0.3, 180), (0.95, 272), (1.6, 318), (3, 338)], hud=hud, sfx=[("whoosh", 0)], music=1.7)
def australia(s):
    globe(s, (0, dict(lon=160, lat=-24, r=0.62)), (1, dict(lon=136, lat=-26, r=1.05)), (1.9, dict(lon=132, lat=-24, r=1.0)), (2.4, dict(lon=136, lat=20, r=0.66)), (3, dict(lon=130, lat=26, r=0.62)))
    fireworks(s, 1.1)
    tag(s, 128.9, -31.7, "EUCLA", 1.15, sub="UTC +8:45", end=1.95)
    s.big("3.3%", 560, "three", size=240, color=GOLD, x=1500)


@F.scene("""
That is about to change.
China is five time zones wide, and runs on a single clock. So in one stroke, a fifth of humanity crosses over.
In the far west of China, the sun says it's only about nine in the evening.
And at this border, with Afghanistan, a single step moves the clock by three and a half hours. No other border between two countries has a bigger jump.
""", level=[(0, 338), (0.9, 358), (1.45, 360), (4, 372)], hud=hud, sfx=[("boom", 1.45), ("whoosh", 2)], music=2.2)
def china(s):
    globe(s, (0, dict(lon=118, lat=28, r=0.66)), (1.4, dict(lon=108, lat=30, r=0.80)), (2, dict(lon=104, lat=30, r=0.84)), (2.9, dict(lon=80, lat=38, r=1.5)), (4, dict(lon=74.8, lat=37.2, r=3.2)))
    fireworks(s, 1.2)
    s.big("+20.7%", 620, "fifth", 1.98, size=210, color=GOLD, x=1500)
    tag(s, 75.99, 39.47, "KASHGAR", 2.1, sub="SOLAR TIME: ABOUT 9 PM", end=3.0)
    tag(s, 74.58, 37.03, "CHINA / AFGHANISTAN", 3.1, sub="3 H 30 MIN APART", side="t")


@F.scene("""
Now watch the number at the bottom.
Thailand. Vietnam. Bangladesh. Nepal, which is fifteen minutes ahead of India. And then India.
Another eighteen percent, all at once. And that's the tipping point.
It's half past six in the evening in London, still 2026. And most people on Earth are already in 2027.
""", level=[(0, 372), (0.3, 420), (1.0, 480), (1.6, 495), (1.93, 508), (1.97, 510), (4, 520)], hud=hud, sfx=[("whoosh", 0), ("boom", 1.97), ("firework", 2.2)], music=[(0, 1.6), (1.9, 2.4), (4, 2.4)])
def india(s):
    globe(s, (0, dict(lon=98, lat=22, r=0.70)), (1.8, dict(lon=82, lat=22, r=0.86)), (3, dict(lon=78, lat=20, r=0.80)), (4, dict(lon=60, lat=22, r=0.50)))
    fireworks(s, 1.2)
    s.big("HALF OF HUMANITY", 250, "tipping", size=150, color=GOLD, x=1240)
    s.big("IS NOW IN 2027", 360, "tipping", size=92, x=1240)


@F.scene("""
Russia has been doing this all day, by the way.
It started on the Pacific coast at hour two. It finishes in Kaliningrad at hour twelve. Eleven midnights, one country.
But that isn't the record. The record belongs to France, with twelve, thanks to its islands.
It starts in {Wallis|Wallis} and {Futuna|Foo-too-na} at hour two, and it isn't finished until Tahiti, twenty-two hours later.
""", level=[(0, 520), (0.9, 540), (2, 720), (4, 722)], hud=hud, sfx=[("whoosh", 0)], music=1.8)
def russia(s):
    if s.bt < 2:
        globe(s, (0, dict(lon=95, lat=52, r=0.64)), (1, dict(lon=90, lat=58, r=0.80)), (2, dict(lon=60, lat=52, r=0.70)))
        fireworks(s, 1.0)
        s.big("RUSSIA: 11 MIDNIGHTS", 190, "Eleven", 1.98, size=120)
        return
    flat(s, center=20.0, w=1.02, y=0.055)
    s.pen.shade(0, 240, 0.55, 0)
    s.big("FRANCE: 12 MIDNIGHTS", 128, "record#2", size=120, color=GOLD)
    for i, (lon, lat, h) in enumerate(((-176.2, -13.3, "2"), (166.4, -22.3, "3"), (69.5, -49.3, "9"), (55.5, -21.1, "10"), (45.2, -12.8, "11"), (2.35, 48.85, "13"), (-52.3, 4.9, "17"), (-61, 14.6, "18"), (-109.2, 10.3, "22"), (-134.9, -23.1, "23"), (-139.5, -9.4, "23½"), (-149.5, -17.6, "24"))):
        a = back(s.since("twelve") / 0.35 - i * 0.22)
        if a > 0:
            x, y = s.at(lon, lat)
            s.pen.circle(x, y, 30 * a, ORANGE, 0.95)
            s.pen.text(h, x, y + 12, 34 if len(h) < 3 else 26, WHITE, HEAD, "c", clamp(a), shadow=0)
    s.pen.text("NUMBERS = HOURS SINCE THE FIRST MIDNIGHT", 960, 184, 32, SAND, TEXT, "c", s.rise("twelve", 0.6), shadow=0.9)


@F.scene("""
Dubai, Moscow, Istanbul, Cairo. Though some of the places midnight has just passed don't agree that it's 2027 at all.
In Thailand, it has just become the year {2570|twenty-five seventy}. In Iran, it's {1405|fourteen oh five}, and nothing changes until March.
And in Ethiopia, it's {2019|twenty nineteen}. It will stay {2019|twenty nineteen} until September.
""", level=[(0, 722), (3, 724)], hud=hud, sfx=[("whoosh", 0), ("hit", 2)], music=1.5)
def calendars(s):
    globe(s, (0, dict(lon=40, lat=16, r=0.62)), (0.9, dict(lon=84, lat=18, r=0.78)), (1.5, dict(lon=62, lat=26, r=0.86)), (2, dict(lon=44, lat=12, r=1.0)), (3, dict(lon=41, lat=10, r=1.15)))
    tag(s, 100.5, 14, "2570", 1.05, sub="THAILAND", size=110, side="t", end=1.8)
    tag(s, 53.7, 32.4, "1405", "1405", sub="IRAN", size=110, side="t", end=2.05)
    tag(s, 39.5, 9, "2019", "2019", sub="ETHIOPIA", size=150, side="t")


@F.scene("""
Here's an odd one. Spain gets the new year a full hour before London.
But almost all of Spain is further west than London. Its clocks have been on Central European Time since 1940, and nobody ever moved them back.
And when the fireworks finally start over the Thames, {83|eighty-three} percent of humanity is already there. London is late to its own party.
""", level=[(0, 722), (0.4, 780), (1.9, 800), (2.15, 840), (3, 846)], hud=hud, sfx=[("whoosh", 0), ("bell", 0.4), ("firework", 2.2), ("firework", 2.5)], music=1.8)
def europe(s):
    globe(s, (0, dict(lon=8, lat=42, r=1.0)), (1, dict(lon=0, lat=45, r=1.6)), (2, dict(lon=-1, lat=46, r=1.7)), (3, dict(lon=-6, lat=46, r=0.9)))
    fireworks(s, 1.2)
    if 0.9 < s.bt < 2.05:
        a = s.window(1.0, 2.0)
        s.route([(-0.12, 60), (-0.12, 34)], s.key((1.0, 0), (1.3, 1)), color=TEAL, w=5, head=False, a=a, dash=(18, 14))
        x, y = s.at(-0.12, 57)
        s.pen.text("LONDON'S LINE", x + 24, y, 40, TEAL, BOLD, a=a, shadow=0.95)
    tag(s, -3.7, 40.4, "MADRID", 0.5, sub="2027", side="l", end=2.0)
    tag(s, -0.12, 51.5, "LONDON", 0.6, side="r")


@F.scene("""
Someone else runs on London's winter clock, by the way: the crew of the International Space Station.
They circle the Earth about sixteen times a day. So while midnight makes its one slow lap, they fly in and out of 2027, again and again.
""", level=[(0, 846), (2, 850)], hud=hud, sfx=[("whoosh", 0)], music=1.4)
def station(s):
    globe(s, (0, dict(lon=-6, lat=30, r=0.62)), (2, dict(lon=70, lat=22, r=0.54)))
    path = orbit(-62, 1.35)
    s.route(path, s.key((0.25, 0), (2, 1), ease=lambda x: x), color=TEAL, w=6)
    s.big("SPACE STATION TIME = UTC", 170, "Space", 1.0, size=88)
    s.big("ABOUT 16 LAPS A DAY", 170, "sixteen", size=88)


@F.scene("""
Which raises a question. Could you chase midnight, and make New Year's Eve last all day?
At the equator, midnight moves west at almost {1,700|seventeen hundred} kilometres an hour. No airliner flying today can keep up.
But the planet gets narrower as you go north. Over Oslo, midnight only does about {830|eight hundred and thirty}.
That's slower than a normal jet. Take off at midnight, fly due west, and it stays midnight, all the way to the date line.
""", level=[(0, 850), (4, 852)], sfx=[("tilt", 0), ("hit", 1.3), ("hit", 2.6)], music=1.7)
def chase(s):
    globe(s, (0, dict(lon=-14, lat=16, r=0.62)), (1, dict(lon=-34, lat=2, r=0.62)), (1.9, dict(lon=-34, lat=4, r=0.62)), (2.4, dict(lon=-40, lat=42, r=0.74)), (4, dict(lon=-86, lat=58, r=0.72)))
    for lat, w, e, c, t, y in ((0, 1, 2.3, TEAL, "1,670 KM/H", 0), (59.9, "Oslo", 9, ORANGE, "835 KM/H", 0)):
        p = s.key((1.05 if lat == 0 else 2.35, 0), (2.0 if lat == 0 else 3.9, 1), ease=lambda x: x)
        a = 1 - smooth((s.bt - e) / 0.2)
        span = 62 if lat == 0 else 150
        s.route([(10 - i * span / 40, lat) for i in range(41)], p, color=c, w=9, a=a)
        if p > 0.05:
            x, yy = s.at(10 - span * p * 0.5, lat)
            if x == x:
                s.pen.text(t, x, yy - 34, 72, WHITE, HEAD, "c", a * clamp(p * 6), shadow=0.95)
    s.big("A NORMAL JET: 900 KM/H", 170, "slower", size=104)


@F.scene("""
Then midnight goes quiet. For almost three hours it crosses the Atlantic, and next to nobody joins.
Cape Verde. The Azores. Most of Greenland. One person in ten thousand.
And then Brazil, Argentina and Chile, together.
""", level=[(0, 846), (0.95, 985), (1.9, 1008), (2.15, 1020), (3, 1035)], hud=hud, sfx=[("wind", 0), ("bell", 2.15)], music=[(0, 0.4), (1.95, 0.4), (2.2, 2.0), (3, 2.0)])
def atlantic(s):
    globe(s, (0, dict(lon=-22, lat=30, r=0.60)), (1, dict(lon=-32, lat=34, r=0.62)), (2, dict(lon=-44, lat=4, r=0.62)), (3, dict(lon=-58, lat=-16, r=0.70)))
    fireworks(s, 1.2)


@F.scene("""
Hour nineteen. New York. When the ball drops in Times Square, more than nine out of ten people on Earth have already had their new year.
And there's something new on the west coast this time. In 2026, Vancouver stopped changing its clocks.
So for the first time, it gets midnight a full hour before Seattle, two hundred kilometres away.
By the time the countdown gets to Los Angeles, ninety-nine out of every hundred people on Earth are already in 2027.
""", level=[(0, 1035), (0.18, 1140), (1.0, 1150), (1.9, 1250), (2.2, 1261), (3, 1300), (3.35, 1320), (4, 1330)], hud=hud, sfx=[("firework", 0.25), ("whoosh", 1), ("bell", 2.2)], music=2.0)
def americas(s):
    globe(s, (0, dict(lon=-72, lat=30, r=0.72)), (0.9, dict(lon=-78, lat=36, r=0.86)), (1.6, dict(lon=-118, lat=44, r=1.1)), (2.8, dict(lon=-122.5, lat=48.4, r=3.0)), (3.5, dict(lon=-118, lat=36, r=1.3)), (4, dict(lon=-119, lat=35, r=1.2)))
    fireworks(s, 1.2)
    tag(s, -74, 40.7, "NEW YORK", 0.05, side="r", end=1.2)
    s.big("91.6% WERE ALREADY THERE", 230, "nine", 1.0, size=110, color=GOLD)
    tag(s, -123.12, 49.28, "VANCOUVER", 2.1, sub="2027", side="t", end=3.0)
    tag(s, -122.33, 47.61, "SEATTLE", 2.3, sub="STILL 2026", side="b", color=TEAL, end=3.0)
    tag(s, -118.24, 34.05, "LOS ANGELES", 3.3, side="r")


@F.scene("""
Exactly twenty-four hours after we started: Hawaii.
Now look straight south. That's {Kiritimati|Kirris-mass Island}, where all of this began.
The two are almost on the same line of longitude. Same sun, same time of day, and one full day apart.
""", level=[(0, 1300), (0.35, 1439.5), (0.5, 1440), (3, 1446)], hud=hud, sfx=[("bell", 0.5)], music=1.5)
def hawaii(s):
    globe(s, (0, dict(lon=-146, lat=24, r=0.70)), (1, dict(lon=-157.6, lat=8, r=1.20)), (3, dict(lon=-157.6, lat=8.4, r=1.36)))
    fireworks(s, 1.2)
    tag(s, *HAWAII, "HONOLULU", 0.3, sub="FRI 1 JAN, 00:00", side="t")
    tag(s, *KIRI, "KIRITIMATI", 1.05, sub="SAT 2 JAN, 00:00", side="r", color=GOLD)
    s.route([HAWAII, KIRI], s.key((1.1, 0), (1.7, 1)), color=WHITE, w=4, head=False, a=0.8, dash=(16, 14))


@F.scene("""
That gap has done strange things to people. At the end of {2017|twenty seventeen}, a Hawaiian Airlines flight was stuck in Auckland for ten minutes.
It should have left just before midnight. Instead, it took off at five past twelve, on the first of January, {2018|twenty eighteen}.
Eight hours later, it landed in Honolulu. Local time: a quarter past ten in the morning, on the thirty-first of December, {2017|twenty seventeen}.
Everybody on board got their new year back.
""", level=[(0, 1446)], sfx=[("whoosh", 0), ("hit", 1.6), ("hit", 2.5)], music=1.6)
def plane(s):
    globe(s, (0, dict(lon=-172, lat=-18, r=0.60)), (1.4, dict(lon=-176, lat=-20, r=0.64)), (4, dict(lon=-172, lat=-19, r=0.62)))
    akl = (174.78, -37.0)
    s.route([(180, 30), (180, -60)], 1, color=WHITE, w=3, head=False, a=0.35, dash=(14, 14))
    s.route(great_circle(akl, HAWAII), s.key((1.55, 0), (2.7, 1)), w=8)
    tag(s, *akl, "AUCKLAND", 0.4, sub="1 JAN 2018, 00:05" if s.bt > 1.5 else None, side="l")
    tag(s, *HAWAII, "HONOLULU", 2.1, sub="31 DEC 2017, 10:16", side="t", color=GOLD)
    s.big("2018 › 2017", 600, "landed", size=150, color=GOLD, x=1500)


@F.scene("""
Hour twenty-five. Remember this one? American Samoa. With its neighbour {Niue|New-ay}, the last people on Earth to reach 2027.
So you could celebrate in Samoa, take a short flight, and do the whole thing again the next night.
Hour twenty-six. Baker Island. Nobody lives here. This is the last midnight on the planet.
""", level=[(0, 1446), (0.25, 1500), (1.9, 1505), (2.3, 1560), (3, 1561)], hud=hud, sfx=[("bell", 0.25), ("whoosh", 2), ("boom", 2.3)], music=[(0, 1.4), (1.95, 1.4), (2.3, 0.3), (3, 0.3)])
def last(s):
    globe(s, (0, dict(lon=-171, lat=-13, r=2.2)), (0.9, dict(lon=-171.2, lat=-14.1, r=4.6)), (1.9, dict(lon=-171.2, lat=-14.1, r=4.8)), (2.3, dict(lon=-176, lat=0, r=1.4)), (3, dict(lon=-176, lat=0, r=0.8)))
    fireworks(s, 1.3)
    tag(s, *AMSAM, "AMERICAN SAMOA", 0.2, side="r", end=2.0)
    tag(s, *SAMOA, "SAMOA", 1.05, side="l", color=TEAL, end=2.0)
    if 1.1 < s.bt < 2.0:
        s.route([SAMOA, AMSAM], s.key((1.3, 0), (1.8, 1)), w=6)
    tag(s, *BAKER, "BAKER ISLAND", 2.1, sub="POPULATION 0", side="t")


@F.scene("""
So here's the answer. On {Kiritimati|Kirris-mass Island}, the first of January starts at hour zero, and ends at hour twenty-four.
On Baker Island, it doesn't even start until hour twenty-six. And then it has to last a full day.
Twenty-six, plus twenty-four. Fifty hours.
""", level=[(0, 1561)], sfx=[("tilt", 0), ("hit", 2)], music=1.2)
def fifty(s):
    globe(s, (0, dict(lon=-176, lat=0, r=1.1)), (3, dict(lon=-166, lat=4, r=1.3)))
    p = s.pen
    p.fade(0.74 * s.rise(0, 0.5), INK)
    x0, x1 = 330, 1790
    X = lambda h: x0 + (x1 - x0) * h / 50
    a = s.rise(0.1, 0.5)
    for h in range(0, 51, 10):
        p.line([(X(h), 290), (X(h), 730)], WHITE, 2, 0.22 * a)
        p.text(str(h), X(h), 776, 40, WHITE, TEXT, "c", 0.8 * a)
    p.text("HOURS SINCE THE FIRST MIDNIGHT", X(25), 824, 32, SAND, TEXT, "c", 0.9 * a, spacing=1.2)
    for y, n, h0, start in ((335, "KIRITIMATI", 0, 0.12), (470, "LONDON", 14, 0.55), (605, "BAKER ISLAND", 26, 1.15)):
        g = s.key((start, 0), (start + 0.35, 1))
        p.text(n, x0 - 24, y + 62, 44, WHITE, BOLD, "r", a)
        p.rect(X(h0), y, (X(h0 + 24) - X(h0)) * g, 90, GOLD if n != "LONDON" else TEAL, a, 12)
        if g > 0.9:
            p.text("1 JANUARY", X(h0 + 12), y + 62, 48, INK, HEAD, "c", (g - 0.9) * 10, shadow=0)
    g = s.key((2.0, 0), (2.4, 1))
    if g > 0:
        p.line([(X(0), 250), (X(50 * g), 250)], ORANGE, 14)
    s.big("50 HOURS", 210, "Fifty", size=130, color=ORANGE)


@F.scene("""
And one last thing, hiding in the same map. On the thirty-first, for two hours, three different dates exist on Earth at once.
It's Friday on {Kiritimati|Kirris-mass Island}, Thursday in London, and still Wednesday on Baker Island.
So when does 2027 reach you? Tell us where you'll be at midnight, and we'll find out who's last.
Subscribe if you like maps that get pushed until they break. This is Tilt The Map.
[7.0]
""", level=[(0, 60), (2, 60), (5, 60)], sfx=[("tilt", 0)], music=1.6)
def outro(s):
    if s.bt < 2:
        flat(s, center=-30.0, w=1.04, y=0.05)
        for (lon, lat), n, d, w, c in ((KIRI, "KIRITIMATI", "FRIDAY 1 JAN", "Friday", GOLD), ((-0.12, 51.5), "LONDON", "THURSDAY 31 DEC", "Thursday", ORANGE), (BAKER, "BAKER ISLAND", "WEDNESDAY 30 DEC", "Wednesday", TEAL)):
            tag(s, lon, lat, n, w, sub=d, side="r" if n != "BAKER ISLAND" else "b", color=c, size=54)
        s.pen.shade(0, 260, 0.6, 0)
        s.big("THREE DATES AT ONCE", 170, "three", 2.0, size=120)
    else:
        globe(s, (2, dict(lon=-120, lat=20, r=0.46)), (5, dict(lon=-20, lat=20, r=0.38)))
    a = s.rise(4.02, 0.6)
    s.pen.fade(0.45 * a, INK)
    for x, t in ((110, "WATCH NEXT"), (1210, "MORE FROM THIS MAP")):
        s.pen.rect(x, 330, 600, 338, WHITE, 0.10 * a, 18)
        s.pen.rect(x, 330, 600, 338, WHITE, 0.55 * a, 18, stroke=3)
        s.pen.text(t, x, 300, 44, WHITE, BOLD, a=a)
    s.pen.text("TILT THE MAP", s.W / 2, 880, 110, WHITE, HEAD, "c", a)
