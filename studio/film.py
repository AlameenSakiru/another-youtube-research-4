"""Timeline engine: narration drives time, scenes draw frames, everything stays in sync.

A film is a list of scenes. Each scene has narration (one line = one beat) and a draw
function. Animations are keyed in "beat time": 0 = first beat starts, 1 = second beat
starts, 1.5 = halfway through the second beat. Swap the voice and the whole film re-times.

  [0.8]            a silent beat of 0.8 s
  {Funafuti|foona-footy}   shown as Funafuti, spoken as foona-footy
"""
from __future__ import annotations

import hashlib
import inspect
import json
import math
import os
import re
import subprocess
import sys
import time
from functools import cached_property
from pathlib import Path

import cv2
import numpy as np

import look
from look import INK, MIST, ORANGE, SAND, TEAL, WHITE, YELLOW, BOLD, HEAD, SMALL, TEXT, Pen, back, clamp, lerp, out, smooth, track

HERE = Path(__file__).parent
WORK = Path(os.environ.get("TILT_WORK", HERE.parent / "build"))


def shown(s):
    return re.sub(r"\{([^|}]*)\|[^}]*\}", r"\1", s).replace("*", "")


def spoken(s):
    return re.sub(r"\{[^|}]*\|([^}]*)\}", r"\1", s).replace("*", "")


def cam(lon, lat, width, pitch=60.0, yaw=0.0, **kw):
    return dict(lon=lon, lat=lat, lw=math.log(width), pitch=pitch, yaw=yaw, **kw)


class Scene:
    def __init__(self, name, text, fn, dur=None, lead=0.0, tail=0.35, gap=0.26, level=None, hud=None, sfx=(), cut="cut", captions=True, music=None):
        self.name, self.fn, self.fixed, self.lead, self.tail, self.gap = name, fn, dur, lead, tail, gap
        self.lines = [l.strip() for l in text.strip().splitlines() if l.strip()]
        self.level_keys, self.hud, self.sfx, self.cut, self.captions, self.music = level, hud, sfx, cut, captions, music

    def bt(self, t):
        """Seconds since scene start -> beat time."""
        b = self.b
        if t <= b[0]:
            return (t - b[0]) / max(b[0], 1e-6) if b[0] > 0 else 0.0
        for i in range(len(b) - 1):
            if t < b[i + 1]:
                return i + (t - b[i]) / (b[i + 1] - b[i])
        return len(b) - 1 + clamp((t - b[-1]) / max(self.dur - b[-1], 1e-6))

    def sec(self, x):
        """Beat time, or a spoken word, -> seconds since scene start. 'word#2' = second use."""
        if isinstance(x, str):
            w, _, n = x.partition("#")
            hits = [t0 for word, t0, *_ in self.words if re.sub(r"\W", "", word).lower().startswith(w.lower())]
            assert hits, f"{self.name}: '{w}' is not in the narration"
            return hits[int(n or 1) - 1]
        b = self.b + [self.dur]
        i = int(clamp(math.floor(x), 0, len(b) - 2))
        return b[i] + (x - i) * (b[i + 1] - b[i])

    def level(self, t):
        return track(self.bt(t), self.level_keys) if self.level_keys else None


class Film:
    def __init__(self, slug, title="", size=(1920, 1080), fps=24, voice=None, captions=False, count_start=None, theme="drain", music=None, bg=INK):
        self.slug, self.title, self.size, self.fps, self.theme, self.captions, self.music, self.bg = slug, title, size, fps, theme, captions, music, bg
        self.scenes, self.voice, self.count_start, self._bases = [], voice, count_start, {}
        self.dir = WORK / slug
        self.sub = (1010, 1050)                                # centre and width of the burned-in subtitles
        self.tall = size[1] > size[0]

    def scene(self, text="[1]", **kw):
        def add(fn):
            self.scenes.append(Scene(fn.__name__, text, fn, **kw))
            return fn
        return add

    # ------------------------------------------------------------ timing
    @cached_property
    def timeline(self):
        t0, n = 0.0, 0
        for s in self.scenes:
            s.b, s.e, s.words, s.clips, t = [], [], [], [], s.lead
            for i, line in enumerate(s.lines):
                m = re.fullmatch(r"\[([\d.]+)\]", line)
                if m:
                    s.b.append(t)
                    t += float(m[1])
                    s.e.append(t)
                    continue
                clip = self.voice.say(spoken(line))
                s.b.append(t)
                s.clips.append((t, clip))
                names = shown(line).split()
                marks = clip.words if len(clip.words) == len(names) else [clip.words[min(int(k * len(clip.words) / len(names)), len(clip.words) - 1)] for k in range(len(names))]
                s.words += [(w, t + a, t + b, i) for w, (a, b) in zip(names, marks)]
                t += clip.dur
                s.e.append(t)
                if i < len(s.lines) - 1:
                    t += s.gap
            s.dur = max(t + s.tail, s.fixed or 0)
            f = round(s.dur * self.fps)
            s.dur, s.f0, s.f1, s.start = f / self.fps, n, n + f, n / self.fps
            n += f
        self.frames = n
        self.dur = n / self.fps
        return self.scenes

    @cached_property
    def crossings(self):
        """When each country is reached, in film seconds."""
        self.timeline
        rows = json.load(open(HERE / "data" / "reach.json"))
        out_, todo = {}, [r for r in rows if r["drop"] > 0]
        land = json.load(open(HERE / "data" / "territories.json"))   # not counted, but lit with the land they join
        self.territories, rest = {}, sorted((r for r in land if r["drop"] > 0), key=lambda r: r["drop"])
        if self.count_start:
            name, a, b = self.count_start
            s = next(s for s in self.scenes if s.name == name)
            near = sorted((r for r in rows if r["drop"] == 0), key=lambda r: math.hypot((r["lon"] - 2.35) * 0.7, r["lat"] - 48.85))
            for i, r in enumerate(near):
                out_[r["code"]] = s.start + lerp(s.sec(a), s.sec(b), (i / max(len(near) - 1, 1)) ** 0.8)
            self.territories = {r["name"]: s.start + s.sec(b) for r in land if r["drop"] <= 0}
        for s in self.scenes:
            if not (s.hud and s.level_keys) or callable(s.hud):
                continue
            for f in range(s.f1 - s.f0):
                lv = s.level(f / self.fps)
                while todo and lv <= -todo[0]["drop"] + 1e-6:
                    out_[todo.pop(0)["code"]] = s.start + f / self.fps
                while rest and lv <= -rest[0]["drop"] + 1e-6:
                    self.territories[rest.pop(0)["name"]] = s.start + f / self.fps
        self.rows = rows
        return out_

    # ------------------------------------------------------------ earth
    def base(self, kind, *a, **kw):
        key = (kind, a, tuple(sorted(kw.items())))
        if key not in self._bases:
            import earth
            kw = {"theme": self.theme, **kw}
            self._bases[key] = {"region": earth.Region, "globe": earth.Globe, "flat": earth.Flat}[kind](*a, **kw)
        return self._bases[key]

    # ------------------------------------------------------------ frames
    def at(self, t):
        for s in self.timeline:
            if t < s.start + s.dur - 1e-9:
                return s
        return self.scenes[-1]

    def frame(self, t, k=1.0):
        s = self.at(t)
        ctx = Ctx(self, s, t - s.start, k)
        s.fn(ctx)
        ctx.finish()
        return ctx.img

    def signature(self, s):
        """Changes whenever anything that affects this scene's pictures changes."""
        eng = "".join((HERE / f).read_text() for f in ("earth.py", "relief.py", "look.py", "film.py") + tuple(f for f in ("night.py", "still.py", "flip.py") if f[:-3] in sys.modules))
        mod = sys.modules[s.fn.__module__]
        shared = "".join(inspect.getsource(v) for k, v in sorted(vars(mod).items()) if inspect.isfunction(v) and v.__module__ == mod.__name__ and k not in {x.name for x in self.scenes})
        parts = [eng, shared, inspect.getsource(s.fn), str(s.lines), str(s.b), str(s.e), str(s.dur), str(s.start), str(s.level_keys), getattr(s.hud, "__name__", str(s.hud)), str(self.size), str(self.fps), str(self.captions)]
        if s.hud and not callable(s.hud):
            parts.append(json.dumps(self.crossings, sort_keys=True))
        return hashlib.sha1("|".join(parts).encode()).hexdigest()[:12]

    def chunks(self, seconds=8.0):
        out_ = []
        for s in self.timeline:
            n = max(1, math.ceil((s.f1 - s.f0) / (seconds * self.fps)))
            sig = self.signature(s)
            edges = np.linspace(s.f0, s.f1, n + 1).round().astype(int)
            out_ += [(int(a), int(b), f"{s.name}-{sig}-{i:02d}") for i, (a, b) in enumerate(zip(edges, edges[1:])) if b > a]
        return out_

    def render_chunk(self, a, b, path, k=1.0, crf=20):
        W, H = round(self.size[0] * k), round(self.size[1] * k)
        tmp = path.with_suffix(".part.mp4")
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(self.fps), "-i", "-",
                               "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-maxrate", "24M", "-bufsize", "48M", "-threads", "1",
                               "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-g", str(self.fps), str(tmp)], stdin=subprocess.PIPE)
        for i in range(a, b):
            ff.stdin.write(self.frame(i / self.fps, k).tobytes())
        ff.stdin.close()
        assert ff.wait() == 0
        tmp.rename(path)

    def sheet(self, path, every=None, count=24, cols=4, w=480, t0=0.0, t1=None):
        """Contact sheet for checking the look quickly."""
        self.timeline
        t1 = t1 or self.dur
        ts = np.arange(t0, t1, every) if every else np.linspace(t0, t1 - 0.05, count)
        k = w / self.size[0]
        im = [cv2.cvtColor(self.frame(float(t), k), cv2.COLOR_RGBA2BGR) for t in ts]
        for i, t in enumerate(ts):
            cv2.putText(im[i], f"{int(t // 60)}:{t % 60:04.1f} {self.at(float(t)).name}", (6, im[i].shape[0] - 7), 0, 0.42, (255, 255, 255), 1, cv2.LINE_AA)
        while len(im) % cols:
            im.append(np.zeros_like(im[0]))
        cv2.imwrite(str(path), np.vstack([np.hstack(im[i:i + cols]) for i in range(0, len(im), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 86])

    # ------------------------------------------------------------ text files
    def srt(self, path):
        def ts(t):
            return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(t % 1 * 1000):03d}"
        cues = []
        for s in self.timeline:
            for i in range(len(s.lines)):
                ws = [w for w in s.words if w[3] == i]
                while ws:
                    n, chars = 0, 0
                    while n < len(ws) and chars + len(ws[n][0]) + 1 <= 74:
                        chars += len(ws[n][0]) + 1
                        n += 1
                        if n > 5 and ws[n - 1][0][-1] in ".?!:;":
                            break
                    if 0 < len(ws) - n <= 2 and chars < 60:
                        n = len(ws)
                    g, ws = ws[:n], ws[n:]
                    cues.append((s.start + g[0][1], s.start + g[-1][2] + 0.12, " ".join(w[0] for w in g)))
        rows = []
        for i, (a, b, txt) in enumerate(cues):
            if i + 1 < len(cues):
                b = min(b, cues[i + 1][0] - 0.02)
            if len(txt) > 42:
                cut = min((m.start() for m in re.finditer(" ", txt)), key=lambda p: abs(p - len(txt) / 2))
                txt = txt[:cut] + "\n" + txt[cut + 1:]
            rows.append(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{txt}\n")
        Path(path).write_text("\n".join(rows), encoding="utf-8")


class Ctx:
    """Everything a scene function needs to draw one frame."""

    def __init__(self, film, scene, t, k):
        self.film, self.s, self.t, self.k = film, scene, t, k
        self.W, self.H = film.size
        self.px = (round(self.W * k), round(self.H * k))
        self.bt, self.dur, self.T = scene.bt(t), scene.dur, scene.start + t
        self.level = scene.level(t) or 0.0
        self.img, self._pen, self._proj = None, None, None

    # timing helpers
    def since(self, x):
        return self.t - self.s.sec(x)

    def rise(self, x, d=0.5, ease=out):
        return ease(self.since(x) / d)

    def window(self, a, b, d=0.35):
        """1 between a and b, fading at both ends."""
        return min(self.rise(a, d), 1 - smooth((self.t - self.s.sec(b)) / d))

    def on(self, word):
        """Beat time of a spoken word, for camera keys."""
        return self.s.bt(self.s.sec(word))

    def key(self, *pairs, ease=smooth):
        return track(self.bt, [(x if not isinstance(x, str) else self.s.bt(self.s.sec(x)), v) for x, v in pairs], ease)

    # pictures
    @property
    def pen(self):
        if self._pen is None:
            if self.img is None:
                self.blank()
            self._pen = Pen(self.img, self.W, self.H)
        return self._pen

    def blank(self, color=None):
        c = look.argb(color or self.film.bg)
        self.img = np.empty((self.px[1], self.px[0], 4), np.uint8)
        self.img[:] = [round(c.fR * 255), round(c.fG * 255), round(c.fB * 255), 255]
        self._pen = None

    def lit(self, settle=0.40, flash=0.95):
        """Highlight strength per country from the reach times."""
        import earth
        ids, d = earth.by_code(), {}
        when = {ids[c]["id"]: t for c, t in self.film.crossings.items() if c in ids}
        when.update({c["id"]: self.film.territories[c["name"]] for c in earth.countries() if c["name"] in self.film.territories})
        for i, t in when.items():
            if self.T >= t:
                u = self.T - t
                d[i] = clamp(u / 0.35) * (settle + (flash - settle) * math.exp(-max(u - 0.5, 0) / 0.9))
        return d

    def fly(self, region, *keys, q=0.8, lit=None, vignette=0.2, fog=(1.5, 3.4), fov=32, linear=False, **kw):
        """3D terrain. region = positional args for earth.Region plus options in a dict."""
        a, opt = region
        r = self.film.base("region", *a, **opt)
        c = dict(track(self.bt, list(keys), (lambda x: clamp(x)) if linear else smooth))
        w = math.exp(c.pop("lw"))
        k = q if self.k >= 0.6 else 1.0
        size = (round(self.px[0] * k), round(self.px[1] * k))
        view = r.camera(size, c["lon"], c["lat"], w, c["pitch"], c["yaw"], fov)
        f = r.frame(view, self.level, lit, fog=fog, **kw)
        if size != self.px:
            f = cv2.resize(f, self.px, interpolation=cv2.INTER_CUBIC)
        self.img, self._pen = np.ascontiguousarray(look.grade(f, vignette)), None
        s = self.W / size[0]
        self._proj = lambda lon, lat, m=None: r.project(view, lon, lat, m) * s
        self._wide = w
        return r

    def globe(self, *keys, lit=None, vignette=0.12, center=None, **kw):
        """Whole planet. keys: (beat, dict(lon, lat, r, roll)); r = radius as a share of the frame height."""
        g = self.film.base("globe")
        c = track(self.bt, list(keys))
        q = 0.75 if c["r"] > 1.25 and self.k > 0.6 else 1.0
        size = (round(self.px[0] * q), round(self.px[1] * q))
        cx, cy = center or (0.5, 0.5)
        cx, cy = c.get("cx", cx), c.get("cy", cy)
        unit = min(size)
        view = g.camera(size, c["lon"], c["lat"], c["r"] * unit, (cx * size[0], cy * size[1]), roll=c.get("roll", 0.0))
        f = g.frame(view, self.level, lit, **kw)
        if q != 1.0:
            f = cv2.resize(f, self.px, interpolation=cv2.INTER_CUBIC)
        self.img, self._pen = np.ascontiguousarray(look.grade(f, vignette)), None
        s = self.W / size[0]
        self._proj = lambda lon, lat, m=None: g.project(view, lon, lat) * s
        self._globe = dict(x=cx * self.W, y=cy * self.H, r=c["r"] * min(self.W, self.H))
        return g

    def flat(self, *keys, lit=None, vignette=0.12, center=11.0, **kw):
        """Whole world, equal areas. keys: (beat, dict(w=map width / frame width, x=, y= offsets in frame widths))."""
        c = track(self.bt, list(keys) or [(0, dict(w=0.98, x=0.0, y=0.0))])
        W = self.px[0]
        m = self.film.base("flat", self.px, center=round(c.get("lon", center), 2), width=round(W * c["w"], 1), offset=(round(c.get("x", 0) * W, 1), round(c.get("y", 0) * W, 1)))
        if len(self.film._bases) > 14:
            self.film._bases = {k: v for k, v in self.film._bases.items() if k[0] != "flat"}
        self.img, self._pen = np.ascontiguousarray(look.grade(m.frame(self.level, lit, **kw), vignette)), None
        s = self.W / W
        self._proj = lambda lon, lat, mm=None: m.project(lon, lat) * s
        return m

    def at(self, lon, lat, metres=None):
        p = self._proj(lon, lat, metres)
        return p if len(p) > 1 else tuple(p[0])

    def pin(self, lon, lat, label, start, sub=None, end=None, **kw):
        a = 1 - smooth(self.since(end) / 0.3) if end is not None else 1.0
        x, y = self.at(lon, lat)
        self.pen.pin(x, y, label, sub, a=a, p=clamp(self.since(start) / 0.45), **kw)

    def route(self, pts, p, color=ORANGE, w=7.0, head=True, a=1.0, dash=None):
        """Glowing path over the ground, drawn up to fraction p."""
        if p <= 0:
            return
        P = np.asarray(pts, float)
        lon = np.unwrap(P[:, 0], period=360)
        d = np.r_[0, np.cumsum(np.hypot(np.diff(lon) * np.cos(np.radians(P[1:, 1])), np.diff(P[:, 1])))]
        n = max(2, int(400 * p))
        u = np.linspace(0, d[-1] * clamp(p), n)
        s = self._proj(np.interp(u, d, lon), np.interp(u, d, P[:, 1]), None)
        jump = np.r_[False, np.hypot(*np.diff(s, axis=0).T) > self.W * 0.25]
        s[jump] = np.nan
        self.pen.line(s, color, w * 2.6, a * 0.35, blur=w * 1.3)
        self.pen.line(s, color, w, a, dash=dash)
        self.pen.line(s, WHITE, w * 0.32, a * 0.9, dash=dash)
        x, y = s[-1]
        if head and math.isfinite(x) and math.isfinite(y):
            pulse = 1 + 0.12 * math.sin(self.t * 7)
            self.pen.circle(x, y, w * 2.4 * pulse, color, a * 0.45, blur=w)
            self.pen.circle(x, y, w * 1.35, WHITE, a)
            self.pen.circle(x, y, w * 0.8, color, a)

    # overlays
    def low(self, y):
        """Words near the bottom of a wide film move up when the narration is burned in there."""
        return y - 160 if y > 800 and self.film.captions and not self.film.tall else y

    def big(self, text, y, start, end=None, size=150, color=WHITE, x=None, align="c", style=HEAD, sub=None):
        a = self.rise(start, 0.28) * (1 - smooth(self.since(end) / 0.25) if end is not None else 1)
        if a <= 0:
            return
        x, y = self.W / 2 if x is None else x, self.low(y)
        self.pen.text(text, x, y + (1 - self.rise(start, 0.4)) * 26, size, color, style, align, a, shadow=0.8)
        if sub:
            self.pen.text(sub, x, y + size * 0.42 + 10, size * 0.34, SAND, TEXT, align, a * self.rise(start, 0.7), shadow=0.9)

    def source(self, text, a=1.0):
        self.pen.text(text, self.W - 40 if not self.film.tall else 60, 44 if not self.film.tall else self.H - 60, 22, WHITE, SMALL, "r" if not self.film.tall else "l", 0.6 * a, shadow=0.8)

    def finish(self):
        s, f = self.s, self.film
        if self.img is None:
            self.blank()
        if callable(s.hud):
            s.hud(self)
        elif s.hud:
            (hud_tall if f.tall else hud_wide)(self, s.hud if isinstance(s.hud, dict) else {})
        if f.captions and s.captions:
            captions(self) if f.tall else subtitles(self)
        if s.cut == "dip":
            self.pen.fade(1 - smooth(self.t / 0.35))
        if s is f.scenes[-1]:
            self.pen.fade(smooth(1 - (self.dur - self.t) / 0.5) if not f.tall else 0)
        self._pen = None


# ---------------------------------------------------------------- telemetry
MARKS = [(130, "ICE AGE SEA LEVEL"), (200, "SUNLIGHT RUNS OUT"), (285, "GIBRALTAR CLOSES"), (332, "DEEPEST SCUBA DIVE"), (443, "EMPIRE STATE BUILDING"), (828, "BURJ KHALIFA"),
         (1000, "TOTAL DARKNESS"), (1642, "DEPTH OF LAKE BAIKAL"), (2500, "MID-OCEAN RIDGES"), (3800, "TITANIC")]


def fmt(n):
    return f"{n:,.0f}"


def reached(ctx):
    return sum(ctx.T >= t for t in ctx.film.crossings.values())


def tape(ctx, x, y0, y1, a=1.0, size=1.0, marks=True):
    """Altimeter-style ruler that scrolls as the sea falls."""
    p, lv = ctx.pen, 0.0 - ctx.level
    cy = y0 + (y1 - y0) * 0.42
    ppm = 640 / (64 + 0.95 * lv) * size
    step = next(s for s in (5, 10, 20, 50, 100, 200, 500, 1000, 2000) if s * ppm >= 62 * size)
    p.line([(x, y0), (x, y1)], WHITE, 3, a * 0.5)
    lo, hi = lv - (cy - y0) / ppm, lv + (y1 - cy) / ppm
    m = math.ceil(lo / (step / 5)) * (step / 5)
    while m <= hi:
        y = cy + (m - lv) * ppm
        edge = clamp(min(y - y0, y1 - y) / 60) * a
        major = abs(m / step - round(m / step)) < 1e-6
        if m >= 0:
            p.line([(x, y), (x + (26 if major else 12) * size, y)], WHITE, 3 if major else 2, edge * (0.95 if major else 0.45))
            if major and (y - cy > 50 * size or cy - y > 92 * size):
                p.text("TODAY" if m == 0 else f"−{fmt(m)}", x + 36 * size, y + 10 * size, 30 * size, SAND if m == 0 else WHITE, TEXT, a=edge * 0.9, shadow=0.9)
        m += step / 5
    if marks:
        for d, name in MARKS:
            y = cy + (d - lv) * ppm
            if y0 + 20 < y < y1 - 10 and (y - cy > 52 * size or cy - y > 92 * size) and abs(d / step - round(d / step)) * step * ppm > 26 * size:
                p.text(name, x + 36 * size, y + 8 * size, 22 * size, TEAL, TEXT, a=clamp(min(y - y0, y1 - y) / 60) * a, shadow=0.95)
    if lo < 0:
        p.line([(x, cy - lv * ppm), (x, y0)], SAND, 5, a * 0.0)
    w = max(178 * size, look.width(f"−{fmt(lv)} m", HEAD, 62 * size) + 44 * size)
    p.rect(x + 4, cy - 38 * size, w, 76 * size, ORANGE, a, 8 * size)
    p.text(f"{'−' if lv >= 0.5 else ''}{fmt(lv)} m", x + 24 * size, cy + 22 * size, 62 * size, WHITE, HEAD, a=a, shadow=0)
    p.text("SEA LEVEL", x + 6, cy - 50 * size, 24 * size, WHITE, TEXT, a=a * 0.95, shadow=0.95, spacing=1.2)


def ticks(ctx, x, y, w, h, a=1.0):
    """195 ticks, one per country, lit in the order they are reached."""
    p, n = ctx.pen, len(ctx.film.rows)
    order = sorted(ctx.film.crossings.values())
    dx = w / n
    for i in range(n):
        u = ctx.T - order[i] if i < len(order) else -1
        on = u >= 0
        grow = math.exp(-u / 0.35) * h * 0.9 if on else 0
        p.rect(x + i * dx, y - grow, max(dx - 2.2, 1.4), h + grow, ORANGE if on else WHITE, a * (1 if on else 0.24))


def chips(ctx, x, y, size=1.0, hold=3.0, align="r", rows=6):
    """Flags slide in as each country is reached; big groups become a flag wall."""
    p, now = ctx.pen, ctx.T
    recent = [(t, r) for r in ctx.film.rows if (t := ctx.film.crossings.get(r["code"])) is not None and r["drop"] > 0 and 0 <= now - t < hold]
    if not recent:
        return
    recent.sort(key=lambda z: (z[0], z[1]["name"]))
    if len(recent) > 7:
        cols, fw = (6, 92 * size)
        for i, (t, r) in enumerate(recent):
            u = now - t - (i % 40) * 0.02
            a = back(u / 0.3) * (1 - smooth((now - t - hold + 0.4) / 0.4))
            cx = (x - (cols - i % cols) * (fw + 12)) if align == "r" else x + (i % cols) * (fw + 12)
            p.flag(r["code"], cx + fw * (1 - clamp(a)) / 2, y + (i // cols) * (fw * 0.75 + 12), fw * max(clamp(a), 0.01), clamp(a))
        return
    for i, (t, r) in enumerate(recent):
        u = now - t
        a = out(u / 0.3) * (1 - smooth((u - hold + 0.4) / 0.4))
        dx = (1 - out(u / 0.4)) * 90
        yy = y + i * 92 * size
        name, fw = r["name"], 88 * size
        tw = look.width(name, BOLD, 46 * size)
        w = fw + tw + 54 * size
        x0 = x - w + dx if align == "r" else x - dx
        p.rect(x0, yy, w, 80 * size, INK, a * 0.80, 10 * size)
        p.flag(r["code"], x0 + 7 * size, yy + 7 * size, fw, a)
        p.text(name, x0 + fw + 26 * size, yy + 55 * size, 46 * size, WHITE, BOLD, a=a, shadow=0)


def hud_wide(ctx, o):
    p, a = ctx.pen, o.get("a", 1.0)
    if callable(a):
        a = a(ctx)
    if a <= 0:
        return
    p.side(0, 520, 0.50 * a, 0)
    p.shade(ctx.H - 230, ctx.H, 0, 0.62 * a)
    if o.get("tape", True):
        tape(ctx, 64, 210, 820, a)
    if o.get("chips", True):
        chips(ctx, ctx.W - 60, 96)
    if o.get("count", True):
        n = reached(ctx)
        w = p.text(str(n), 64, ctx.H - 74, 118, WHITE, HEAD, a=a, shadow=0.8)
        p.text(f"/ {len(ctx.film.rows)}", 64 + w + 14, ctx.H - 74, 58, SAND, BOLD, a=a, shadow=0.8)
        p.text("CAPITALS WITHIN WALKING DISTANCE", 66, ctx.H - 180, 26, WHITE, TEXT, a=a * 0.95, shadow=0.95, spacing=1.2)
        ticks(ctx, 64, ctx.H - 50, ctx.W - 128, 16, a)


def hud_tall(ctx, o):
    p, a = ctx.pen, o.get("a", 1.0)
    if callable(a):
        a = a(ctx)
    if a <= 0:
        return
    if o.get("tape", True):
        p.side(0, 420, 0.42 * a, 0)
        tape(ctx, 60, 430, 1130, a, 1.12, marks=o.get("marks", False))
    if o.get("chips", True):
        chips(ctx, ctx.W - 70, 470, 0.95)
    if o.get("count", False):
        n = reached(ctx)
        w = p.text(str(n), 60, 372, 130, WHITE, HEAD, a=a, shadow=0.9)
        p.text(f"/ {len(ctx.film.rows)} capitals", 60 + w + 16, 372, 58, SAND, BOLD, a=a, shadow=0.9)


# ---------------------------------------------------------------- words on screen
def _groups(words, limit=17, most=4):
    g, chars = [], 0
    for w in words:
        if g and (chars + len(w[0]) > limit or len(g) >= most or w[3] != g[-1][3] or g[-1][0][-1] in ".?!:;,"):
            yield g
            g, chars = [], 0
        g.append(w)
        chars += len(w[0]) + 1
    if g:
        yield g


def captions(ctx, y=1392, size=92):
    """Shorts: two to four words at a time, the spoken word in yellow."""
    gs = list(_groups(ctx.s.words))
    for i, g in enumerate(gs):
        end = gs[i + 1][0][1] if i + 1 < len(gs) and gs[i + 1][0][1] - g[-1][2] < 0.5 else g[-1][2] + 0.25
        if not g[0][1] - 0.04 <= ctx.t < end:
            continue
        words = [w[0].upper() for w in g]
        sp = size * 0.24
        ws = [look.width(w, HEAD, size) for w in words]
        k = min(1.0, 850 / (sum(ws) + sp * (len(ws) - 1)))
        sz, sp, ws = size * k, sp * k, [w * k for w in ws]
        x = 60 + (880 - sum(ws) - sp * (len(ws) - 1)) / 2 + 10
        pop = 0.94 + 0.06 * back((ctx.t - g[0][1] + 0.04) / 0.14)
        for j, (w, wd) in enumerate(zip(words, ws)):
            nxt = g[j + 1][1] if j + 1 < len(g) else end
            on = g[j][1] - 0.03 <= ctx.t < nxt - 0.03
            ctx.pen.text(w, x + wd * (1 - pop) / 2, y, sz * pop, YELLOW if on else WHITE, HEAD, shadow=0.7, outline=15 * k)
            x += wd + sp
        return


def subtitles(ctx, y=968, size=46):
    """Long videos without a voice track: the narration as two clean lines."""
    for i in range(len(ctx.s.lines)):
        ws = [w for w in ctx.s.words if w[3] == i]
        if not ws or not ctx.s.b[i] - 0.05 <= ctx.t < ctx.s.e[i] + 0.2:
            continue
        lines, cur = [], []
        for w in ws:
            if cur and look.width(" ".join(x[0] for x in cur + [w]), TEXT, size) > ctx.film.sub[1]:
                lines.append(cur)
                cur = []
            cur.append(w)
        lines.append(cur)
        pages = [lines[j:j + 2] for j in range(0, len(lines), 2)]
        for j, pg in enumerate(pages):
            t0, t1 = pg[0][0][1], pages[j + 1][0][0][1] if j + 1 < len(pages) else ctx.s.e[i] + 0.2
            if t0 - 0.05 <= ctx.t < t1:
                for q, ln in enumerate(pg):
                    ctx.pen.text(" ".join(w[0] for w in ln), ctx.film.sub[0], y - (len(pg) - 1 - q) * size * 1.14, size, WHITE, TEXT, "c", out((ctx.t - t0 + 0.05) / 0.2), shadow=0.9, outline=7)
        return
