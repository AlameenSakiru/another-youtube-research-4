"""The planet with its spin turned down: the sea surface changes shape. ctx.level = share of today's speed (1 .. 0)."""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from numba import njit, prange

import earth
import spin
from earth import atan2, ramp
from look import BOLD, HEAD, INK, ORANGE, SAND, TEAL, TEXT, WHITE, clamp, grade, smooth, track

LAND = ramp([(0, "#5d6b4e"), (400, "#73795a"), (1500, "#958a68"), (3000, "#b7a68a"), (5500, "#f4f0e6")], 9000)
BED = ramp([(0, "#ffe2a0"), (300, "#f7c56f"), (1500, "#e39a4e"), (3500, "#b86b3d"), (5000, "#8a4d3a"), (7500, "#5a3638"), (11000, "#2c2532")], 11200)
SEA = ramp([(0, "#63d2dc"), (60, "#35a9c4"), (400, "#1f7fae"), (2000, "#175c96"), (5000, "#12407a"), (9000, "#0c2c5c"), (18000, "#071a3c")], 18000)
DROWN = ramp([(0, "#a9e6da"), (60, "#7fcfd2"), (600, "#6aaecb"), (2500, "#5f8fbd"), (6000, "#56749f"), (18000, "#3e567d")], 18000)
MURK = np.exp(-np.arange(18000) / 6000.0).astype(np.float32)


@lru_cache(maxsize=1)
def pack():
    e, _ = spin.ground()
    return np.stack([e, earth.World().light], -1).astype(np.float32)


@lru_cache(maxsize=1)
def data():
    return json.load(open(Path(__file__).parent / "data" / "spin.json"))


@njit(fastmath=True, inline="always")
def _spot(pack, lift, tx, ty, land, bed, sea, drown, murk):
    TH, TW = pack.shape[:2]
    ty = min(max(ty, 0.0), TH - 2.0)
    ix, iy = int(math.floor(tx)), int(ty)
    fx, fy = tx - ix, ty - iy
    i0, i1 = ix % TW, (ix + 1) % TW
    w00, w01, w10, w11 = (1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy
    A, B, C, D = pack[iy, i0], pack[iy, i1], pack[iy + 1, i0], pack[iy + 1, i1]
    e = A[0] * w00 + B[0] * w01 + C[0] * w10 + D[0] * w11
    s = A[1] * w00 + B[1] * w01 + C[1] * w10 + D[1] * w11
    LH, LW = lift.shape
    ly = min(max((ty + 0.5) * LH / TH - 0.5, 0.0), LH - 1.001)
    lx = (tx + 0.5) * LW / TW - 0.5
    jy, jx = int(ly), int(math.floor(lx))
    gy, gx = ly - jy, lx - jx
    j0, j1 = jx % LW, (jx + 1) % LW
    v = e - ((lift[jy, j0] * (1 - gx) + lift[jy, j1] * gx) * (1 - gy) + (lift[jy + 1, j0] * (1 - gx) + lift[jy + 1, j1] * gx) * gy)
    if v >= 0:
        if e > 0:
            c, k = land[min(int(e), 8999)], 0.32 + 1.0 * s
        else:
            c, k = bed[min(int(-e), 11199)], (0.32 + 1.0 * s) * (0.70 + 0.30 * min(v / 300.0, 1.0))
        return c[0] * k, c[1] * k, c[2] * k
    d = -v
    i = min(int(d), 17999)
    if e > 0:
        c, k = drown[i], 0.62 + 0.72 * s
    else:
        c, k = sea[i], 0.86 + 0.95 * (s - 0.52) * murk[i]
    f = math.exp(-(d / 14.0) ** 2) * 0.55 if d < 45 else 0.0
    return c[0] * k * (1 - f) + 236 * f, c[1] * k * (1 - f) + 246 * f, c[2] * k * (1 - f) + 240 * f


@njit(parallel=True, fastmath=True, cache=True)
def _globe(pack, lift, W, H, cx, cy, rad, dist, M, S, night, land, bed, sea, drown, murk, out):
    TH, TW = pack.shape[:2]
    f = rad * math.sqrt(dist * dist - 1)
    for j in prange(H):
        for i in range(W):
            u, v = (i + 0.5 - cx) / f, (j + 0.5 - cy) / f
            n = 1.0 / math.sqrt(u * u + v * v + 1)
            dx, dy, dz = u * n, -v * n, -n
            b = dist * dz
            disc = b * b - (dist * dist - 1)
            q = math.sqrt((i + 0.5 - cx) ** 2 + (j + 0.5 - cy) ** 2) / rad
            out[j, i, 3] = 255
            if disc < 0:
                a = 0.75 * math.exp(-(q - 1) * 26) if q < 1.35 else 0.0
                out[j, i, 0], out[j, i, 1], out[j, i, 2] = np.uint8(7 * (1 - a) + 111 * a), np.uint8(9 * (1 - a) + 183 * a), np.uint8(20 * (1 - a) + 255 * a)
                continue
            t = -b - math.sqrt(disc)
            x, y, z = dx * t, dy * t, dist + dz * t
            gx = M[0, 0] * x + M[0, 1] * y + M[0, 2] * z
            gy = M[1, 0] * x + M[1, 1] * y + M[1, 2] * z
            gz = M[2, 0] * x + M[2, 1] * y + M[2, 2] * z
            tx = (atan2(gy, gx) / 6.283185307179586 + 0.5) * TW - 0.5
            ty = (0.5 - atan2(gz, math.sqrt(gx * gx + gy * gy)) / math.pi) * TH - 0.5
            r, g, b = _spot(pack, lift, tx, ty, land, bed, sea, drown, murk)
            day = 0.42 + 0.75 * max(0.0, -0.42 * x + 0.40 * y + 0.81 * z)
            if night > 0:
                d = (gx * S[0] + gy * S[1] + gz * S[2] + 0.12) / 0.36
                d = 0.0 if d < 0 else 1.0 if d > 1 else d * d * (3 - 2 * d)
                day *= 1 - night * (1 - d) * 0.93
            a = 0.42 * math.exp(-(1 - q) * 16) if q > 0.5 else 0.0
            out[j, i, 0] = np.uint8(min(r * day * (1 - a) + 111 * a, 255.0))
            out[j, i, 1] = np.uint8(min(g * day * (1 - a) + 183 * a, 255.0))
            out[j, i, 2] = np.uint8(min(b * day * (1 - a) + 255 * a, 255.0))


@njit(parallel=True, fastmath=True, cache=True)
def _flat(pack, lift, LON, LAT, land, bed, sea, drown, murk, out):
    TH, TW = pack.shape[:2]
    for j in prange(LON.shape[0]):
        ty = (0.5 - LAT[j] / math.pi) * TH - 0.5
        for i in range(LON.shape[1]):
            out[j, i, 0], out[j, i, 1], out[j, i, 2], out[j, i, 3] = 7, 9, 20, 255
            if LON[j, i] > 1e8:
                continue
            r, g, b = _spot(pack, lift, (LON[j, i] / 6.283185307179586 + 0.5) * TW - 0.5, ty, land, bed, sea, drown, murk)
            out[j, i, 0], out[j, i, 1], out[j, i, 2] = np.uint8(min(r, 255.0)), np.uint8(min(g, 255.0)), np.uint8(min(b, 255.0))


def gone(f):
    """Share of the spin's push that has faded at speed f."""
    return 1 - f * f


@lru_cache(maxsize=4)
def lift(f):
    """How far the sea surface has moved, in metres, on a half-degree grid."""
    return spin.surface(gone(f), (360, 720)).astype(np.float32)


def rise(lon, lat, f):
    return float(spin.rise(lon, lat, gone(f)))


def globe(ctx, *keys, night=0.0, sunlon=0.0):
    g, c = ctx.film.base("globe"), track(ctx.bt, list(keys))
    q = 0.75 if c["r"] > 1.25 and ctx.k > 0.6 else 1.0
    W, H = round(ctx.px[0] * q), round(ctx.px[1] * q)
    unit = min(W, H)
    v = g.camera((W, H), c["lon"], c["lat"], c["r"] * unit, (c.get("cx", 0.5) * W, c.get("cy", 0.5) * H), roll=c.get("roll", 0.0))
    img = np.empty((H, W, 4), np.uint8)
    a = math.radians(sunlon)
    _globe(pack(), lift(ctx.level), W, H, float(v["center"][0]), float(v["center"][1]), float(v["rad"]), float(v["dist"]), v["M"], np.array([math.cos(a), math.sin(a), 0.0]), float(night), LAND, BED, SEA, DROWN, MURK, img)
    r = np.random.default_rng(5)
    x, y = r.integers(1, W - 1, 460), r.integers(1, H - 1, 460)
    far = np.hypot(x - v["center"][0], y - v["center"][1]) > v["rad"] * 1.12
    img[y[far], x[far], :3] = (r.random(460)[far, None] ** 2.2 * 185 + 32).astype(np.uint8)
    if q != 1.0:
        img = cv2.resize(img, ctx.px, interpolation=cv2.INTER_CUBIC)
    ctx.img, ctx._pen = grade(np.ascontiguousarray(img), 0.12), None
    s = ctx.W / W
    ctx._proj = lambda lon, lat, m=None: g.project(v, lon, lat) * s
    ctx._globe = dict(x=c.get("cx", 0.5) * ctx.W, y=c.get("cy", 0.5) * ctx.H, r=c["r"] * min(ctx.W, ctx.H))


def flat(ctx, center=20.0, w=1.0, y=0.0):
    key = ("stillflat", ctx.px, center, w, y)
    if key not in ctx.film._bases:
        m = ctx.film.base("flat", ctx.px, center=center, width=round(ctx.px[0] * w, 1), offset=(0, round(y * ctx.px[1], 1)))
        W, H = ctx.px
        lt = np.linspace(-90, 90, 3601)
        yt, half = earth.equal_earth(0.0, lt)[1], earth.equal_earth(180.0, lt)[0]
        yy = (m.oy - (np.arange(H) + 0.5)) / m.k
        lat = np.interp(yy, yt, lt)
        lon = ((np.arange(W) + 0.5) - m.ox)[None] / m.k / np.interp(lat, lt, half)[:, None] * 180
        off = (np.abs(lon) > 180) | (np.abs(yy)[:, None] > yt[-1])
        LON = np.radians((lon + center + 180) % 360 - 180).astype(np.float32)
        LON[off] = 1e9
        ctx.film._bases[key] = (m, LON, np.radians(lat).astype(np.float32))
    m, LON, LAT = ctx.film._bases[key]
    img = np.empty(LON.shape + (4,), np.uint8)
    _flat(pack(), lift(ctx.level), LON, LAT, LAND, BED, SEA, DROWN, MURK, img)
    ctx.img, ctx._pen = grade(img, 0.10), None
    s = ctx.W / ctx.px[0]
    ctx._proj = lambda lon, lat, mm=None: m.project(lon, lat) * s


def clock(f):
    """How long a day lasts at speed f."""
    if f < 0.0028:
        return "1 YEAR"
    h = 24 / f
    if h >= 100:
        return f"{h / 24:,.0f} DAYS"
    t = round(h * 3600)
    return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}" if h < 24.75 else f"{t // 3600} H {t % 3600 // 60:02d}"


@lru_cache(maxsize=1)
def _capitals():
    c = data()["capitals"]
    return tuple(np.array([x[k] for x in c], float) for k in ("lon", "lat", "height"))


def drowned(f):
    lon, lat, h = _capitals()
    return int((spin.rise(lon, lat, gone(f)) > h).sum())


def people(f):
    return float(np.interp(gone(f), data()["s"], data()["people"]))


def hud(ctx, a=1.0):
    p, f, tall = ctx.pen, ctx.level, ctx.film.tall
    x = 64
    if not tall:
        p.shade(0, 230, 0.55 * a, 0)
        p.shade(ctx.H - 230, ctx.H, 0, 0.66 * a)
    y, big = (132, 112) if not tall else (372, 132)
    p.text("ONE DAY LASTS", x + 2, y - big * 0.80, 26 if not tall else 32, WHITE, TEXT, a=a * 0.95, shadow=0.95, spacing=1.2)
    p.text(clock(f), x, y, big, WHITE if f > 0.99999 else ORANGE, HEAD, a=a, shadow=0.8)
    p.text(f"SPINNING AT {f * 100:.2f}% SPEED" if f > 0.985 else f"SPINNING AT {f * 100:.0f}% SPEED" if f > 0.0028 else "NOT SPINNING", x + 2, y + (42 if not tall else 50), 30 if not tall else 36, SAND, TEXT, a=a, shadow=0.95)
    if tall:
        return
    n, m = drowned(f), people(f)
    p.text("CAPITALS UNDERWATER", x + 2, ctx.H - 172, 30, SAND, TEXT, a=a, shadow=0.95, spacing=1.0)
    w = p.text(str(n), x, ctx.H - 78, 104, WHITE, HEAD, a=a, shadow=0.8)
    p.text("/ 195", x + w + 14, ctx.H - 78, 52, SAND, BOLD, a=a, shadow=0.8)
    t = "0" if m < 0.05 else f"{m / 1000:.2f} BILLION" if m >= 995 else f"{m:.0f} MILLION"
    p.text("PEOPLE WHO HAVE TO MOVE", ctx.W - 64, ctx.H - 172, 30, SAND, TEXT, "r", a, shadow=0.95, spacing=1.0)
    p.text(t, ctx.W - 64, ctx.H - 78, 104, WHITE, HEAD, "r", a, shadow=0.8)
    p.rect(64, ctx.H - 56, ctx.W - 128, 16, WHITE, a * 0.22, 8)
    p.rect(64, ctx.H - 56, max((ctx.W - 128) * f, 1), 16, ORANGE, a, 8)


def city(ctx, lon, lat, name, start, end=None, side="r", ground=0.0, mode="sea", size=50):
    """Pin with a live reading: how far the sea has risen or fallen there, or the city's new height."""
    r = rise(lon, lat, ctx.level)
    if mode == "sea":
        sub = f"SEA {'+' if r >= 0 else '−'}{abs(r):,.0f} m"
    else:
        h = ground - r
        sub = f"{h:,.0f} m ABOVE THE SEA" if h >= 0 else f"{-h:,.0f} m UNDERWATER"
    ctx.pin(lon, lat, name, start, sub=sub, end=end, side=side, size=size, color=TEAL if (r > 0 if mode == "sea" else ground < r) else ORANGE)
