"""Night Earth: city lights from real population data, turning gold as each time zone enters 2027."""
from __future__ import annotations

import json
import math
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from numba import njit, prange

import earth
from earth import atan2
from look import BOLD, HEAD, INK, ORANGE, SAND, TEXT, WHITE, YELLOW, clamp, out, smooth

START = datetime(2026, 12, 31, 10, tzinfo=timezone.utc)
GOLD = "#FFB347"


@lru_cache(maxsize=1)
def layers():
    w = earth.World()
    z = np.load(earth.CACHE / "zones" / "zones.npz")
    p = z["lights"]
    p = cv2.GaussianBlur(p, (0, 0), 0.9) * 0.75 + cv2.GaussianBlur(p, (0, 0), 3.0) * 1.6
    lights = np.clip((np.log10(1 + p / 900) / 2.7), 0, 1) ** 1.55
    return w.elev, w.light, z["minutes"].astype(np.int16), lights.astype(np.float32)


@lru_cache(maxsize=1)
def solar():
    """Zones as they were before railways: every longitude has its own midnight."""
    z = layers()[2]
    lon = (np.arange(z.shape[1]) + 0.5) / z.shape[1] * 360 - 180
    return np.repeat(np.round(840 - lon * 4).astype(np.int16)[None], z.shape[0], 0)


@lru_cache(maxsize=1)
def steps():
    return json.load(open(Path(__file__).parent / "data" / "midnight.json"))["steps"]


def humanity(minute):
    done = [s for s in steps() if s["minute"] <= minute]
    return done[-1]["reached"] if done else 0.0


@njit(fastmath=True, inline="always")
def _pixel(pack, tx, ty, d, now, age, murk, a):
    """Colour of one spot: tx, ty in texture pixels, d = daylight 0..1, a = atmosphere 0..1."""
    TH, TW = pack.shape[:2]
    ty = min(max(ty, 0.0), TH - 2.0)
    ix, iy = int(math.floor(tx)), int(ty)
    fx, fy = tx - ix, ty - iy
    i0, i1 = ix % TW, (ix + 1) % TW
    w00, w01, w10, w11 = (1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy
    A, B, C, D = pack[iy, i0], pack[iy, i1], pack[iy + 1, i0], pack[iy + 1, i1]
    e = A[0] * w00 + B[0] * w01 + C[0] * w10 + D[0] * w11
    h = A[1] * w00 + B[1] * w01 + C[1] * w10 + D[1] * w11
    if e > 0:
        c = A[2] * w00 + B[2] * w01 + C[2] * w10 + D[2] * w11
        m = pack[int(ty + 0.5), int(math.floor(tx + 0.5)) % TW, 3]
        s = 0.45 + 0.95 * h
        r, g, b = (40 + 74 * d) * s, (50 + 84 * d) * s, (74 + 62 * d) * s
        if 0 <= m <= now:
            p = age[int(m)]
            r = r * (1 - p) + 255 * p * s * 0.92 + 217 * c
            g = g * (1 - p) + 179 * p * s * 0.86 + 200 * c
            b = b * (1 - p) + 71 * p * s * 0.80 + 162 * c
        else:
            q = c * (1 - 0.75 * d)
            r, g, b = r + 200 * q, g + 196 * q, b + 170 * q
    else:
        k = murk[min(int(-e), 11999)]
        s = 0.55 + 0.95 * h
        r, g, b = (9 + 20 * k + 14 * d) * s, (20 + 44 * k + 42 * d) * s, (50 + 62 * k + 50 * d) * s
    r, g, b = r * (1 - a) + 104 * a, g * (1 - a) + 160 * a, b * (1 - a) + 255 * a
    return min(r, 255.0), min(g, 255.0), min(b, 255.0)


@njit(parallel=True, fastmath=True, cache=True)
def _globe(pack, W, H, cx, cy, rad, dist, M, S, now, age, murk, out):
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
                a = 0.8 * math.exp(-(q - 1) * 22) if q < 1.4 else 0.0
                out[j, i, 0], out[j, i, 1], out[j, i, 2] = np.uint8(5 * (1 - a) + 104 * a), np.uint8(7 * (1 - a) + 160 * a), np.uint8(15 * (1 - a) + 255 * a)
                continue
            t = -b - math.sqrt(disc)
            x, y, z = dx * t, dy * t, dist + dz * t
            gx = M[0, 0] * x + M[0, 1] * y + M[0, 2] * z
            gy = M[1, 0] * x + M[1, 1] * y + M[1, 2] * z
            gz = M[2, 0] * x + M[2, 1] * y + M[2, 2] * z
            d = (gx * S[0] + gy * S[1] + gz * S[2] + 0.10) / 0.34
            d = 0.0 if d < 0 else 1.0 if d > 1 else d * d * (3 - 2 * d)
            tx = (atan2(gy, gx) / 6.283185307179586 + 0.5) * TW - 0.5
            ty = (0.5 - atan2(gz, math.sqrt(gx * gx + gy * gy)) / math.pi) * TH - 0.5
            r, g, b = _pixel(pack, tx, ty, d, now, age, murk, 0.48 * math.exp(-(1 - q) * 15) if q > 0.55 else 0.0)
            out[j, i, 0], out[j, i, 1], out[j, i, 2] = np.uint8(r), np.uint8(g), np.uint8(b)


@njit(parallel=True, fastmath=True, cache=True)
def _flat(pack, LON, LAT, S, now, age, murk, out):
    TH, TW = pack.shape[:2]
    for j in prange(LON.shape[0]):
        sb, cb = math.sin(LAT[j]), math.cos(LAT[j])
        for i in range(LON.shape[1]):
            out[j, i, 0], out[j, i, 1], out[j, i, 2], out[j, i, 3] = 5, 7, 15, 255
            lon = LON[j, i]
            if lon > 1e8:
                continue
            d = (cb * (math.cos(lon) * S[0] + math.sin(lon) * S[1]) + sb * S[2] + 0.10) / 0.34
            d = 0.0 if d < 0 else 1.0 if d > 1 else d * d * (3 - 2 * d)
            r, g, b = _pixel(pack, (lon / 6.283185307179586 + 0.5) * TW - 0.5, (0.5 - LAT[j] / math.pi) * TH - 0.5, d, now, age, murk, 0.0)
            out[j, i, 0], out[j, i, 1], out[j, i, 2] = np.uint8(r), np.uint8(g), np.uint8(b)


@lru_cache(maxsize=2)
def packed(by_sun=False):
    e, h, z, l = layers()
    return np.stack([e, h, l, (solar() if by_sun else z).astype(np.float32)], -1).astype(np.float32)


MURK = np.exp(-np.arange(12000) / 2600.0).astype(np.float32)


def ages(minute):
    """How bright each zone glows: a flash when its clocks strike twelve, then a steady gold."""
    m = np.arange(1700, dtype=np.float32)
    return np.where(m <= minute, 0.52 + 0.40 * np.exp(-np.maximum(minute - m, 0) / 26.0), 0).astype(np.float32)


def sun(minute):
    """Sub-solar point on the last day of December."""
    hours = 10 + minute / 60
    return math.radians(((12 + 3 / 60 - hours) * 15 + 180) % 360 - 180), math.radians(-23.05)


def sunward(minute):
    lon, lat = sun(minute)
    return np.array([math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)])


def globe_frame(size, view, minute, by_sun=False):
    W, H = size
    img = np.empty((H, W, 4), np.uint8)
    _globe(packed(by_sun), W, H, float(view["center"][0]), float(view["center"][1]), float(view["rad"]), float(view["dist"]), view["M"], sunward(minute), float(minute), ages(minute), MURK, img)
    r = np.random.default_rng(11)
    x, y = r.integers(1, W - 1, 500), r.integers(1, H - 1, 500)
    far = np.hypot(x - view["center"][0], y - view["center"][1]) > view["rad"] * 1.15
    img[y[far], x[far], :3] = (r.random(500)[far, None] ** 2.2 * 180 + 35).astype(np.uint8)
    return img


def globe(ctx, *keys, by_sun=False):
    """Like Ctx.globe, but at night. ctx.level is minutes since the first midnight."""
    from look import track, grade
    g = ctx.film.base("globe")
    c = track(ctx.bt, list(keys))
    q = 0.75 if c["r"] > 1.25 and ctx.k > 0.6 else 1.0       # closer than the map's own detail: no need for every pixel
    W, H = round(ctx.px[0] * q), round(ctx.px[1] * q)
    unit = min(W, H)
    view = g.camera((W, H), c["lon"], c["lat"], c["r"] * unit, (c.get("cx", 0.5) * W, c.get("cy", 0.5) * H), roll=c.get("roll", 0.0))
    img = globe_frame((W, H), view, ctx.level, by_sun)
    if q != 1.0:
        img = cv2.resize(img, ctx.px, interpolation=cv2.INTER_CUBIC)
    ctx.img, ctx._pen = grade(np.ascontiguousarray(img), 0.10), None
    s = ctx.W / W
    ctx._proj = lambda lon, lat, m=None: g.project(view, lon, lat) * s


def flat(ctx, center=-150.0 + 180, w=1.0, y=0.0):
    """Whole world at once, equal areas."""
    from look import grade
    key = ("nightflat", ctx.px, center, w, y)
    if key not in ctx.film._bases:
        m = ctx.film.base("flat", ctx.px, center=center, width=round(ctx.px[0] * w, 1), offset=(0, round(y * ctx.px[1], 1)))
        W, H = ctx.px
        lat_t = np.linspace(-90, 90, 3601)
        yt, half = earth.equal_earth(0.0, lat_t)[1], earth.equal_earth(180.0, lat_t)[0]
        yy = (m.oy - (np.arange(H) + 0.5)) / m.k
        lat, hw = np.interp(yy, yt, lat_t), None
        hw = np.interp(lat, lat_t, half)
        lon = ((np.arange(W) + 0.5) - m.ox)[None] / m.k / hw[:, None] * 180
        off = (np.abs(lon) > 180) | (np.abs(yy)[:, None] > yt[-1])
        LON = np.radians((lon + center + 180) % 360 - 180).astype(np.float32)
        LON[off] = 1e9
        ctx.film._bases[key] = (m, LON, np.radians(lat).astype(np.float32))
    m, LON, LAT = ctx.film._bases[key]
    img = np.empty(LON.shape + (4,), np.uint8)
    _flat(packed(), LON, LAT, sunward(ctx.level), float(ctx.level), ages(ctx.level), MURK, img)
    ctx.img, ctx._pen = grade(img, 0.08), None
    s = ctx.W / ctx.px[0]
    ctx._proj = lambda lon, lat, mm=None: m.project(lon, lat) * s


CITIES = [("KIRITIMATI", -157.4, 1.9, 0), ("AUCKLAND", 174.76, -36.85, 60), ("APIA", -171.8, -13.8, 60), ("SUVA", 178.4, -18.1, 120), ("SYDNEY", 151.2, -33.9, 180), ("MELBOURNE", 145, -37.8, 180),
          ("ADELAIDE", 138.6, -34.9, 210), ("BRISBANE", 153, -27.5, 240), ("DARWIN", 130.8, -12.5, 270), ("TOKYO", 139.7, 35.7, 300), ("SEOUL", 127, 37.6, 300), ("PERTH", 115.9, -32, 360),
          ("BEIJING", 116.4, 39.9, 360), ("SHANGHAI", 121.5, 31.2, 360), ("MANILA", 121, 14.6, 360), ("SINGAPORE", 103.8, 1.35, 360), ("BANGKOK", 100.5, 13.75, 420), ("JAKARTA", 106.8, -6.2, 420),
          ("DHAKA", 90.4, 23.8, 480), ("DELHI", 77.2, 28.6, 510), ("MUMBAI", 72.9, 19, 510), ("KARACHI", 67, 24.9, 540), ("DUBAI", 55.3, 25.2, 600), ("TEHRAN", 51.4, 35.7, 630), ("MOSCOW", 37.6, 55.8, 660),
          ("ISTANBUL", 29, 41, 660), ("NAIROBI", 36.8, -1.3, 660), ("CAIRO", 31.2, 30, 720), ("JOHANNESBURG", 28, -26.2, 720), ("ATHENS", 23.7, 38, 720), ("PARIS", 2.35, 48.9, 780), ("BERLIN", 13.4, 52.5, 780),
          ("LAGOS", 3.4, 6.5, 780), ("MADRID", -3.7, 40.4, 780), ("LONDON", -0.12, 51.5, 840), ("ACCRA", -0.2, 5.6, 840), ("RIO", -43.2, -22.9, 1020), ("BUENOS AIRES", -58.4, -34.6, 1020),
          ("CARACAS", -66.9, 10.5, 1080), ("NEW YORK", -74, 40.7, 1140), ("LIMA", -77, -12, 1140), ("CHICAGO", -87.6, 41.9, 1200), ("MEXICO CITY", -99.1, 19.4, 1200), ("DENVER", -105, 39.7, 1260),
          ("VANCOUVER", -123.1, 49.3, 1260), ("LOS ANGELES", -118.2, 34.1, 1320), ("SEATTLE", -122.3, 47.6, 1320), ("ANCHORAGE", -149.9, 61.2, 1380), ("HONOLULU", -157.9, 21.3, 1440), ("PAGO PAGO", -170.7, -14.3, 1500)]


def calendar(ctx, days, y, start, gone=None, cut=None, w=300):
    """Calendar pages in a row; page number `gone` is crossed out and falls away."""
    p, n = ctx.pen, len(days)
    for i, (top, big, below) in enumerate(days):
        a = ctx.rise(start, 0.35)
        x, dy, fade = ctx.W / 2 + (i - (n - 1) / 2) * (w + 34) - w / 2, (1 - a) * 40, a
        if i == gone and cut is not None:
            u = clamp((ctx.since(cut) - 0.35) / 0.7)
            dy, fade = dy + 420 * u * u, a * (1 - u)
        p.rect(x + 6, y + dy + 10, w, w * 0.92, INK, fade * 0.5, 16, blur=12)
        p.rect(x, y + dy, w, w * 0.92, WHITE, fade, 16)
        p.rect(x, y + dy, w, w * 0.26, ORANGE if i != gone else "#8894A6", fade, 16)
        p.rect(x, y + dy + w * 0.16, w, w * 0.10, ORANGE if i != gone else "#8894A6", fade)
        p.text(top, x + w / 2, y + dy + w * 0.20, w * 0.17, WHITE, BOLD, "c", fade, shadow=0)
        p.text(big, x + w / 2, y + dy + w * 0.70, w * 0.50, "#0B1320", HEAD, "c", fade, shadow=0)
        p.text(below, x + w / 2, y + dy + w * 0.86, w * 0.115, "#5A6678", TEXT, "c", fade, shadow=0)
        if i == gone and cut is not None:
            g = clamp(ctx.since(cut) / 0.3)
            if g > 0:
                p.line([(x + 24, y + dy + w * 0.84), (x + 24 + (w - 48) * g, y + dy + w * 0.84 - (w * 0.52) * g)], ORANGE, 16, fade)


def meridians(ctx, a=1.0, top=-62):
    """24 hour lines running into the South Pole."""
    lat = np.linspace(top, -89.9, 24)
    for i in range(24):
        ctx.pen.line(ctx._proj(np.full(24, i * 15.0 - 180), lat, None), WHITE, 3, a * 0.55)


def great_circle(a, b, n=80):
    """Points along the shortest path between two (lon, lat) pairs."""
    v = lambda p: np.array([math.cos(math.radians(p[1])) * math.cos(math.radians(p[0])), math.cos(math.radians(p[1])) * math.sin(math.radians(p[0])), math.sin(math.radians(p[1]))])
    p, q = v(a), v(b)
    w = math.acos(float(np.clip(p @ q, -1, 1)))
    t = np.linspace(0, 1, n)[:, None]
    r = (np.sin((1 - t) * w) * p + np.sin(t * w) * q) / math.sin(w)
    return np.stack([np.degrees(np.unwrap(np.arctan2(r[:, 1], r[:, 0]))), np.degrees(np.arcsin(r[:, 2]))], 1)


def orbit(lon0=-20.0, turns=1.6, n=400):
    """Ground track of the space station: 51.6 degrees inclination, 92.9 minutes a lap."""
    u = np.linspace(0, turns * 2 * math.pi, n)
    i = math.radians(51.64)
    lat = np.degrees(np.arcsin(math.sin(i) * np.sin(u)))
    lon = np.degrees(np.unwrap(np.arctan2(math.cos(i) * np.sin(u), np.cos(u)))) - u / (2 * math.pi) * 92.9 / 4 + lon0
    return np.stack([lon, lat], 1)


def fireworks(ctx, k=1.0):
    """Little bursts over the big cities as their clocks strike twelve."""
    s = ctx.s
    if not s.level_keys:
        return
    for n, lon, lat, m in CITIES:
        if not 0 <= ctx.level - m < 240:
            continue
        lo, hi = 0.0, ctx.t                       # when did this scene's clock pass m?
        if s.level(0) >= m:
            continue
        for _ in range(22):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if s.level(mid) < m else (lo, mid)
        for q in range(3):
            u = (ctx.t - hi - q * 0.32) / 1.15
            if not 0 < u < 1:
                continue
            x, y = ctx.at(lon, lat)
            if x != x:
                continue
            r = np.random.default_rng(int(abs(lon * 97)) + q)
            ox, oy = r.normal(size=2) * 26 * k
            col = (YELLOW, WHITE, ORANGE)[q]
            for a in np.linspace(0, 2 * math.pi, 13)[:-1] + r.random():
                d0, d1 = 70 * k * out(u) * (0.35 + 0.65 * u), 70 * k * out(u)
                ctx.pen.line([(x + ox + math.cos(a) * d0, y + oy + math.sin(a) * d0), (x + ox + math.cos(a) * d1, y + oy + math.sin(a) * d1 + 16 * u * u)], col, 4 * k * (1 - u) + 1, (1 - u) ** 1.2)


def clock(ctx, a=1.0):
    """Hours since the first midnight, world time, and how many people are already in 2027."""
    p, m, tall = ctx.pen, ctx.level, ctx.film.tall
    now = START + timedelta(minutes=round(m))
    share = humanity(m)
    x = 64 if not tall else 60
    if not tall:
        p.shade(0, 230, 0.55 * a, 0)
        p.shade(ctx.H - 240, ctx.H, 0, 0.70 * a)
    y = 132 if not tall else 372
    big = 112 if not tall else 128
    t = f"{'+' if m >= 0 else '−'}{abs(int(round(m))) // 60:02d}:{abs(int(round(m))) % 60:02d}"
    p.text("SINCE THE FIRST MIDNIGHT", x + 2, y - big * 0.80, 26 if not tall else 32, WHITE, TEXT, a=a * 0.95, shadow=0.95, spacing=1.2)
    w = p.text(t, x, y, big, GOLD if m >= 0 else WHITE, HEAD, a=a, shadow=0.8)
    p.text(now.strftime("%H:%M in London, %-d %b").upper(), x + 2, y + (42 if not tall else 50), 30 if not tall else 36, SAND, TEXT, a=a, shadow=0.95)
    if tall:
        return
    bx, by, bw = 64, ctx.H - 56, ctx.W - 128
    n = sum(q["people"] for q in steps() if q["minute"] <= m)
    small = share < 0.05
    txt = f"{round(n, -2):,}" if small else f"{share:.1f}%" if share < 99.9 else "100%" if m >= 1500 else f"{math.floor(share * 1000) / 1000:.3f}%"
    p.text(txt, bx, ctx.H - 78, 104, WHITE, HEAD, a=a, shadow=0.8)
    p.text("PEOPLE ARE IN 2027" if small else "OF HUMANITY IS IN 2027", bx + 2, ctx.H - 172, 30, SAND, TEXT, a=a, shadow=0.95, spacing=1.0)
    p.rect(bx, by, bw, 16, WHITE, a * 0.22, 8)
    p.rect(bx, by, max(bw * share / 100, 16 if share > 0 else 0), 16, GOLD, a, 8)


def hud(ctx):
    clock(ctx)
