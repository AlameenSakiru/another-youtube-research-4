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
from look import BOLD, HEAD, ORANGE, SAND, TEXT, WHITE, YELLOW, clamp, out, smooth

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
def steps():
    return json.load(open(Path(__file__).parent / "data" / "midnight.json"))["steps"]


def humanity(minute):
    done = [s for s in steps() if s["minute"] <= minute]
    return done[-1]["reached"] if done else 0.0


@njit(parallel=True, fastmath=True, cache=True)
def _globe_ll(W, H, cx, cy, rad, dist, M, LON, LAT, RIM):
    f = rad * math.sqrt(dist * dist - 1)
    for j in prange(H):
        for i in range(W):
            u, v = (i + 0.5 - cx) / f, (j + 0.5 - cy) / f
            n = 1.0 / math.sqrt(u * u + v * v + 1)
            dx, dy, dz = u * n, -v * n, -n
            b = dist * dz
            disc = b * b - (dist * dist - 1)
            r = math.sqrt((i + 0.5 - cx) ** 2 + (j + 0.5 - cy) ** 2) / rad
            LON[j, i], RIM[j, i] = 1e9, 0
            if disc < 0:
                if r < 1.4:
                    RIM[j, i] = math.exp(-(r - 1) * 22)
                continue
            t = -b - math.sqrt(disc)
            x, y, z = dx * t, dy * t, dist + dz * t
            gx = M[0, 0] * x + M[0, 1] * y + M[0, 2] * z
            gy = M[1, 0] * x + M[1, 1] * y + M[1, 2] * z
            gz = M[2, 0] * x + M[2, 1] * y + M[2, 2] * z
            LAT[j, i] = math.asin(max(-1.0, min(1.0, gz)))
            LON[j, i] = math.atan2(gy, gx)
            RIM[j, i] = 0.6 * math.exp(-(1 - r) * 15)


@njit(parallel=True, fastmath=True, cache=True)
def _shade(LON, LAT, RIM, elev, hill, zone, lights, now, sunlon, sunlat, gold, out):
    H, W = LON.shape
    TH, TW = elev.shape
    ss, cs = math.sin(sunlat), math.cos(sunlat)
    for j in prange(H):
        for i in range(W):
            lon, lat = LON[j, i], LAT[j, i]
            if lon > 1e8:
                r, g, b = 5.0, 7.0, 15.0
            else:
                tx = (lon / (2 * math.pi) + 0.5) * TW - 0.5
                ty = min(max((0.5 - lat / math.pi) * TH - 0.5, 0.0), TH - 2.0)
                ix, iy = int(math.floor(tx)), int(ty)
                fx, fy = tx - ix, ty - iy
                i0, i1 = ix % TW, (ix + 1) % TW
                w00, w01, w10, w11 = (1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy
                e = elev[iy, i0] * w00 + elev[iy, i1] * w01 + elev[iy + 1, i0] * w10 + elev[iy + 1, i1] * w11
                h = hill[iy, i0] * w00 + hill[iy, i1] * w01 + hill[iy + 1, i0] * w10 + hill[iy + 1, i1] * w11
                c = lights[iy, i0] * w00 + lights[iy, i1] * w01 + lights[iy + 1, i0] * w10 + lights[iy + 1, i1] * w11
                m = zone[int(ty + 0.5), int(math.floor(tx + 0.5)) % TW]
                d = math.sin(lat) * ss + math.cos(lat) * cs * math.cos(lon - sunlon)
                d = (d + 0.10) / 0.34
                d = 0.0 if d < 0 else 1.0 if d > 1 else d * d * (3 - 2 * d)
                if e > 0:
                    s = 0.45 + 0.95 * h
                    r = (40 + 74 * d) * s
                    g = (50 + 84 * d) * s
                    b = (74 + 62 * d) * s
                    if m >= 0 and now >= m:
                        age = now - m
                        p = 0.52 + 0.40 * math.exp(-age / 26.0)
                        r = r * (1 - p) + gold[0] * p * s * 0.92
                        g = g * (1 - p) + gold[1] * p * s * 0.86
                        b = b * (1 - p) + gold[2] * p * s * 0.80
                        r += 255 * c * 0.85
                        g += 235 * c * 0.85
                        b += 190 * c * 0.85
                    else:
                        q = c * (1 - 0.75 * d)
                        r += 200 * q
                        g += 196 * q
                        b += 170 * q
                else:
                    k = math.exp(min(e, 0.0) / 2600.0)
                    s = 0.55 + 0.95 * h
                    r = (9 + 20 * k + 14 * d) * s
                    g = (20 + 44 * k + 42 * d) * s
                    b = (50 + 62 * k + 50 * d) * s
            a = RIM[j, i] * 0.8
            r = r * (1 - a) + 104 * a
            g = g * (1 - a) + 160 * a
            b = b * (1 - a) + 255 * a
            out[j, i, 0] = np.uint8(min(r, 255.0))
            out[j, i, 1] = np.uint8(min(g, 255.0))
            out[j, i, 2] = np.uint8(min(b, 255.0))
            out[j, i, 3] = 255


def sun(minute):
    """Sub-solar point on the last day of December."""
    hours = 10 + minute / 60
    return math.radians(((12 + 3 / 60 - hours) * 15 + 180) % 360 - 180), math.radians(-23.05)


def frame(LON, LAT, RIM, minute, stars=True):
    out_ = np.empty(LON.shape + (4,), np.uint8)
    e, h, z, l = layers()
    _shade(LON, LAT, RIM, e, h, z, l, float(minute), *sun(minute), np.array([255, 179, 71], np.float32), out_)
    if stars:
        H, W = LON.shape
        r = np.random.default_rng(11)
        x, y = r.integers(1, W - 1, 500), r.integers(1, H - 1, 500)
        k = (LON[y, x] > 1e8) & (RIM[y, x] < 0.05)
        out_[y[k], x[k], :3] = (r.random(500)[k, None] ** 2.2 * 180 + 35).astype(np.uint8)
    return out_


def globe(ctx, *keys):
    """Like Ctx.globe, but at night. ctx.level is minutes since the first midnight."""
    from look import track, grade
    g = ctx.film.base("globe")
    c = track(ctx.bt, list(keys))
    W, H = ctx.px
    unit = min(W, H)
    view = g.camera((W, H), c["lon"], c["lat"], c["r"] * unit, (c.get("cx", 0.5) * W, c.get("cy", 0.5) * H), roll=c.get("roll", 0.0))
    LON, LAT, RIM = (np.empty((H, W), np.float32) for _ in range(3))
    _globe_ll(W, H, view["center"][0], view["center"][1], view["rad"], view["dist"], view["M"], LON, LAT, RIM)
    ctx.img, ctx._pen = np.ascontiguousarray(grade(frame(LON, LAT, RIM, ctx.level), 0.10)), None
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
        ctx.film._bases[key] = (m, LON, np.repeat(np.radians(lat)[:, None], W, 1).astype(np.float32), np.zeros((H, W), np.float32))
    m, LON, LAT, RIM = ctx.film._bases[key]
    ctx.img, ctx._pen = np.ascontiguousarray(grade(frame(LON, LAT, RIM, ctx.level, stars=False), 0.08)), None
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
    txt = f"{round(n, -2):,}" if small else f"{share:.1f}%"
    w = p.text(txt, bx, ctx.H - 78, 104, WHITE, HEAD, a=a, shadow=0.8)
    p.text("PEOPLE ARE IN 2027" if small else "OF HUMANITY IS IN 2027", bx + w + 20, ctx.H - 78, 46, SAND, BOLD, a=a, shadow=0.8)
    p.rect(bx, by, bw, 16, WHITE, a * 0.22, 8)
    p.rect(bx, by, max(bw * share / 100, 16 if share > 0 else 0), 16, GOLD, a, 8)


def hud(ctx):
    clock(ctx)
