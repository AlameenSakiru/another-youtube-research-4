"""Tilt The Map: colours, type and drawing helpers shared by every video, Short and thumbnail."""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
import skia

HERE = Path(__file__).parent
INK, SAND, ORANGE, TEAL = "#0B1320", "#E9D8B4", "#FF5A1F", "#19B5C9"
WHITE, YELLOW, MIST = "#FFFFFF", "#FFD166", "#9FB0C3"
HEAD, BOLD, TEXT, SMALL = ("barlow-condensed", 800), ("barlow-condensed", 700), ("barlow-condensed", 600), ("inter", 500)


# ---------------------------------------------------------------- motion
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def smooth(x):
    x = clamp(x)
    return x * x * x * (x * (6 * x - 15) + 10)


def out(x):
    return 1 - (1 - clamp(x)) ** 3


def back(x, s=1.4):
    """Ease out with a small overshoot."""
    x = clamp(x) - 1
    return x * x * ((s + 1) * x + s) + 1


def lerp(a, b, t):
    if isinstance(a, dict):
        return {k: lerp(a[k], b.get(k, a[k]), t) for k in a}
    if isinstance(a, (tuple, list)):
        return tuple(lerp(x, y, t) for x, y in zip(a, b))
    return a + (b - a) * t


def track(x, keys, ease=smooth):
    """Value at x for [(x0, v0), (x1, v1), ...], eased between neighbours."""
    if x <= keys[0][0]:
        return keys[0][1]
    for (x0, v0), (x1, v1) in zip(keys, keys[1:]):
        if x < x1:
            return lerp(v0, v1, ease((x - x0) / max(x1 - x0, 1e-6)))
    return keys[-1][1]


# ---------------------------------------------------------------- type
def argb(h, a=1.0):
    return skia.Color4f(int(h[1:3], 16) / 255, int(h[3:5], 16) / 255, int(h[5:7], 16) / 255, clamp(a))


@lru_cache(maxsize=None)
def face(family, weight, sub="latin"):
    t = skia.Typeface.MakeFromFile(str(HERE / "fonts" / f"{family}-{sub}-{weight}.ttf"))
    assert t, (family, weight, sub)
    return t


@lru_cache(maxsize=4096)
def font(style, size, sub="latin"):
    f = skia.Font(face(*style, sub), size)
    f.setSubpixel(True)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    return f


@lru_cache(maxsize=8192)
def runs(text, style, size):
    """Split into runs so accented letters outside basic Latin use the extended face."""
    base, parts = face(*style), []
    for ch in text:
        sub = "latin" if ch == " " or base.unicharToGlyph(ord(ch)) else "latin-ext"
        if parts and parts[-1][1] == sub:
            parts[-1][0] += ch
        else:
            parts.append([ch, sub])
    return [(s, font(style, size, sub), font(style, size, sub).measureText(s)) for s, sub in parts]


def width(text, style, size, track_px=0.0):
    return sum(w for *_, w in runs(text, style, size)) + track_px * len(text)


@lru_cache(maxsize=1)
def _flags():
    meta = json.load(open(HERE / "flags" / "sheet.json"))
    im = cv2.cvtColor(cv2.imread(str(HERE / "flags" / "sheet.png")), cv2.COLOR_BGR2RGBA)
    (w, h), n = meta["size"], meta["columns"]
    return {c: skia.Image.fromarray(im[i // n * h:i // n * h + h, i % n * w:i % n * w + w].copy(order="C"), colorType=skia.kRGBA_8888_ColorType)
            for i, c in enumerate(meta["codes"])}


class Pen:
    """A skia canvas with the brand's drawing vocabulary. Coordinates are in the film's full size."""

    def __init__(self, frame, W, H):
        self.surface = skia.Surface(frame, colorType=skia.kRGBA_8888_ColorType)
        self.c, self.W, self.H = self.surface.getCanvas(), W, H
        self.c.scale(frame.shape[1] / W, frame.shape[0] / H)

    def paint(self, color, a=1.0, stroke=0.0, blur=0.0, cap=True):
        p = skia.Paint(argb(color, a))
        p.setAntiAlias(True)
        if stroke:
            p.setStyle(skia.Paint.kStroke_Style)
            p.setStrokeWidth(stroke)
            if cap:
                p.setStrokeCap(skia.Paint.kRound_Cap)
                p.setStrokeJoin(skia.Paint.kRound_Join)
        if blur:
            p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        return p

    def rect(self, x, y, w, h, color, a=1.0, r=0.0, stroke=0.0, blur=0.0):
        self.c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, self.paint(color, a, stroke, blur, cap=False))

    def circle(self, x, y, r, color, a=1.0, stroke=0.0, blur=0.0):
        self.c.drawCircle(x, y, r, self.paint(color, a, stroke, blur))

    def line(self, pts, color, w=4.0, a=1.0, blur=0.0, dash=None, close=False):
        p = skia.Path()
        pen_up = True
        for x, y in np.asarray(pts, float):
            if not (math.isfinite(x) and math.isfinite(y)):
                pen_up = True
                continue
            (p.moveTo if pen_up else p.lineTo)(float(x), float(y))
            pen_up = False
        if close:
            p.close()
        q = self.paint(color, a, w, blur)
        if dash:
            q.setPathEffect(skia.DashPathEffect.Make(list(dash), 0))
        self.c.drawPath(p, q)

    def poly(self, rings, color, a=1.0, stroke=0.0):
        p = skia.Path()
        for ring in rings:
            r = np.asarray(ring, float)
            if len(r) < 3 or not np.isfinite(r).all():
                continue
            p.addPoly([skia.Point(float(x), float(y)) for x, y in r], True)
        p.setFillType(skia.PathFillType.kEvenOdd)
        self.c.drawPath(p, self.paint(color, a, stroke))

    def text(self, s, x, y, size, color=WHITE, style=BOLD, align="l", a=1.0, shadow=0.55, outline=0.0, spacing=0.0):
        """y is the baseline. shadow = strength of the soft dark halo; outline = px of dark stroke."""
        if a <= 0.003 or not s:
            return 0
        rs = runs(s, style, size)
        w = sum(r[2] for r in rs) + spacing * len(s)
        x -= w * {"l": 0, "c": 0.5, "r": 1}[align]
        passes = []
        if shadow:
            passes.append((self.paint(INK, a * shadow, blur=size * 0.10 + 2), size * 0.02 + 1))
        if outline:
            passes.append((self.paint(INK, a, outline), 0))
        passes.append((self.paint(color, a), 0))
        for p, dy in passes:
            cx = x
            for t, f, tw in rs:
                if spacing:
                    for ch in t:
                        self.c.drawString(ch, cx, y + dy, f, p)
                        cx += f.measureText(ch) + spacing
                else:
                    self.c.drawString(t, cx, y + dy, f, p)
                    cx += tw
        return w

    def flag(self, code, x, y, w, a=1.0, border=True):
        im = _flags().get(code)
        if im is None or a <= 0.003:
            return
        h = w * 0.75
        r = skia.Rect.MakeXYWH(x, y, w, h)
        self.c.save()
        self.c.clipRRect(skia.RRect.MakeRectXY(r, w * 0.07, w * 0.07), doAntiAlias=True)
        self.c.drawImageRect(im, r, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(argb(WHITE, a)))
        self.c.restore()
        if border:
            self.rect(x, y, w, h, WHITE, a * 0.55, w * 0.07, stroke=max(1.0, w * 0.018))

    def image(self, im, x, y, w=None, h=None, a=1.0, r=0.0):
        w, h = w or im.width(), h or im.height()
        rr = skia.Rect.MakeXYWH(x, y, w, h)
        self.c.save()
        if r:
            self.c.clipRRect(skia.RRect.MakeRectXY(rr, r, r), doAntiAlias=True)
        self.c.drawImageRect(im, rr, skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint(argb(WHITE, a)))
        self.c.restore()

    def shade(self, y0, y1, a0, a1, color=INK):
        """Vertical gradient that keeps text readable over a bright map."""
        p = skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, y0), skia.Point(0, y1)], [argb(color, a0).toColor(), argb(color, a1).toColor()]))
        self.c.drawRect(skia.Rect.MakeLTRB(0, min(y0, y1), self.W, max(y0, y1)), p)

    def side(self, x0, x1, a0, a1, color=INK):
        p = skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(x0, 0), skia.Point(x1, 0)], [argb(color, a0).toColor(), argb(color, a1).toColor()]))
        self.c.drawRect(skia.Rect.MakeLTRB(min(x0, x1), 0, max(x0, x1), self.H), p)

    def fade(self, a, color="#000000"):
        if a > 0.003:
            self.rect(0, 0, self.W, self.H, color, a)

    # ------------------------------------------------------------ brand parts
    def pin(self, x, y, label, sub=None, size=44, color=ORANGE, a=1.0, side="r", p=1.0):
        """Dot with a leader line and a label. p animates it in."""
        if a <= 0 or p <= 0 or not (math.isfinite(x) and math.isfinite(y)):
            return
        k = back(p)
        self.circle(x, y, 26 * k * (1 + 0.0 * p), color, a * 0.25)
        self.circle(x, y, 10 * k, color, a)
        self.circle(x, y, 10 * k, WHITE, a, stroke=3)
        s = {"r": 1, "l": -1}.get(side, 1)
        if side in "rl":
            self.text(label, x + s * 30, y + size * 0.34, size, WHITE, BOLD, "l" if s > 0 else "r", a * out(p * 1.4), shadow=0.9)
            if sub:
                self.text(sub, x + s * 30, y + size * 0.34 + size * 0.72, size * 0.6, SAND, TEXT, "l" if s > 0 else "r", a * out(p * 1.4 - 0.3), shadow=0.9)
        else:
            dy = -34 if side == "t" else 34 + size * 0.7
            self.text(label, x, y + dy, size, WHITE, BOLD, "c", a * out(p * 1.4), shadow=0.9)
            if sub:
                self.text(sub, x, y + dy + (size * 0.72 if side == "b" else -size * 0.95), size * 0.6, SAND, TEXT, "c", a * out(p * 1.4 - 0.3), shadow=0.9)

    def plate(self, x, y, text, size=40, bg=ORANGE, fg=WHITE, a=1.0, align="l", pad=(18, 10), style=BOLD, r=8):
        w = width(text, style, size)
        x -= (w + 2 * pad[0]) * {"l": 0, "c": 0.5, "r": 1}[align]
        self.rect(x, y, w + 2 * pad[0], size * 0.80 + 2 * pad[1], bg, a, r)
        self.text(text, x + pad[0], y + pad[1] + size * 0.74, size, fg, style, a=a, shadow=0)
        return w + 2 * pad[0]


def grade(frame, vignette=0.20):
    """Gentle darkening towards the corners, computed once per size."""
    H, W = frame.shape[:2]
    frame[..., :3] = cv2.multiply(frame[..., :3], _vignette(W, H, vignette), scale=1 / 255)
    return frame


@lru_cache(maxsize=8)
def _vignette(W, H, k):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot((x / W - 0.5) * 1.15, (y / H - 0.5) * 1.05)
    m = 1 - k * np.clip((d - 0.32) / 0.42, 0, 1) ** 1.6
    return np.repeat((m * 255).astype(np.uint8)[..., None], 3, 2).copy(order="C")
