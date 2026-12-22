"""The Mediterranean with its own sea level. Running this file rebuilds data/basin.json (areas, volumes, the years after closing Gibraltar).

ctx.level carries the story time: years since the strait closed (scenes that show the real event use explicit levels instead)."""
from __future__ import annotations

import hashlib
import json
import math
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from numba import njit, prange
from scipy import ndimage

import earth
import film
from earth import CACHE, ramp
from look import BOLD, HEAD, INK, ORANGE, SAND, TEAL, TEXT, WHITE, clamp, grade, smooth, track

HERE = Path(__file__).parent
BOX = (-14, 48, 43, 29, 7)
LAND = ramp([(0, "#6f7a55"), (300, "#8a8a62"), (1200, "#a89a72"), (2600, "#c4b594"), (4500, "#f4efe4")], 9000)
BED = ramp([(0, "#e8cb8e"), (150, "#d9ac66"), (900, "#c08446"), (2000, "#a2683c"), (3500, "#875338"), (5500, "#6b4236")], 11200)
SEA = ramp([(0, "#5fd0da"), (50, "#33abc6"), (300, "#1f86b2"), (1200, "#176a9c"), (2800, "#124f82"), (5000, "#0d3866"), (11000, "#08214a")], 11200)
SKY = np.array([9, 15, 28], np.float32)

# Water budget of today's Mediterranean in km3 a year (satellite altimetry, Ocean Surface Topography meeting 2022):
# net evaporation 1,776; rivers 504; the Atlantic 1,058; the rest, 214, comes out of the Black Sea.
NET, RIVERS, BLACK = 1776.0, 504.0, 214.0
WEST_RIVERS = 0.34                                              # share of the rivers that end in the western basin (Rhone, Ebro, Tiber ...)


def coords(r):
    H, W = r.elev.shape
    lon = (r.tx * 256 + np.arange(W) + 0.5) / r.size_px * 360 - 180
    y = (r.ty * 256 + np.arange(H) + 0.5) / r.size_px
    return lon, np.degrees(np.arctan(np.sinh(math.pi * (1 - 2 * y))))


@lru_cache(maxsize=1)
def master():
    """zone per cell (1 west, 2 east, 3 hollows below sea level that are dry land, 0 everything else), on a zoom 7 grid."""
    path = CACHE / "region" / "medzones4.npz"
    r = earth.Region(*BOX, exaggeration=14)
    lon, lat = coords(r)
    if not path.exists():
        X, Y = np.meshgrid(lon, lat)
        sea = r.elev < 0
        sea &= X > -5.61                                          # the strait
        sea &= ~((X > 26.0) & (Y > 40.0) & (X + 0.0 > 26.15))     # Dardanelles, Marmara, Black Sea
        sea &= ~((Y < 31.2) & (X > 32.2) & (X < 36))              # Suez side, Dead Sea
        # the ridge between Sicily and Tunisia, and the Strait of Messina
        px = lambda lo, la: (int(np.searchsorted(lon, lo)), int(np.searchsorted(-lat, -la)))
        cut = sea.astype(np.uint8)
        for a, b in (((12.45, 37.78), (11.02, 37.06)), ((15.60, 38.28), (15.66, 38.22))):
            cv2.line(cut, px(*a), px(*b), 0, 2)
        lab, _ = ndimage.label(cut)
        w, e = lab[px(5.0, 40.0)[::-1]], lab[px(19.0, 35.0)[::-1]]
        assert w and e and w != e, (w, e)
        z = np.where(lab == w, 1, np.where(lab == e, 2, 0)).astype(np.uint8)
        # give coast cells the zone of the nearest sea, so a falling shoreline has no gaps
        d, (iy, ix) = ndimage.distance_transform_edt(z == 0, return_indices=True)
        near = z[iy, ix]
        z = np.where((d < 60) & (X > -5.61) & ~((X > 26.15) & (Y > 40.0)), near, 0).astype(np.uint8)
        rest, _ = ndimage.label((r.elev < 0) & (z == 0))
        seas = {rest[px(*q)[::-1]] for q in ((-10, 40), (34, 43.5), (28.2, 40.8), (33.8, 28.2), (26.3, 40.5))}
        z[(rest > 0) & ~np.isin(rest, list(seas - {0}))] = 3
        z[(r.elev < 0) & (r.elev > -12) & ndimage.binary_erosion(r.ids > 0, iterations=3)] = 3   # polders: land kept dry by pumps
        np.savez_compressed(path, z=z)
    return r, lon, lat, np.load(path)["z"]


def zones(lon, lat):
    """Zone and salt share for any grid of longitudes and latitudes, packed as zone * 64 + salt * 63."""
    r, L, A, z = master()
    x = np.clip(np.searchsorted(L, lon), 0, len(L) - 1)
    y = np.clip(np.searchsorted(-A, -np.asarray(lat)), 0, len(A) - 1)
    out = z[np.ix_(y, x)].copy()
    out[(np.asarray(lat) > A[0]) | (np.asarray(lat) < A[-1])] = 0
    out[:, (np.asarray(lon) < L[0]) | (np.asarray(lon) > L[-1])] = 0
    s = flat()[np.ix_(y, x)]
    return (out * 64 + np.round(s * 63)).astype(np.uint8)


@lru_cache(maxsize=1)
def flat():
    """Where salt would settle: the smooth, deep floor."""
    r, lon, lat, z = master()
    e = cv2.GaussianBlur(r.elev, (0, 0), 3)
    gy, gx = np.gradient(e)
    slope = np.hypot(gx, gy) / r.mpp
    deep = np.where(z == 1, np.clip((-e - 1300) / 900, 0, 1), np.clip((-e - 1500) / 1100, 0, 1))
    return (np.exp(-(slope / 0.035) ** 2) * deep * (z > 0)).astype(np.float32)


# ------------------------------------------------------------------ the years after closing the strait
def hypsometry():
    r, lon, lat, z = master()
    cell = (r.mpp / 1000 * np.cos(np.radians(lat)) / math.cos(math.radians(lat[len(lat) // 2]))) ** 2
    cell = cell[:, None] * np.ones(len(lon))
    levels = np.arange(0, -5201, -10.0)
    out = []
    for k in (1, 2):
        m = (z == k) & (r.elev < 0)
        e, a = r.elev[m], cell[m]
        o = np.argsort(e)
        e, a = e[o], np.cumsum(a[o])
        area = np.array([a[np.searchsorted(e, L) - 1] if e[0] < L else 0.0 for L in levels])
        vol = np.r_[0, -np.cumsum((area[1:] + area[:-1]) / 2 * 10 / 1000)]
        out.append((area, vol - vol[-1]))
    return levels, out


def build(sill=-430.0):
    levels, ((aw, vw), (ae, ve)) = hypsometry()
    A0, V0 = aw[0] + ae[0], vw[0] + ve[0]
    e = NET / A0                                                   # km a year, the same everywhere
    f = 1.0
    rows, t, L = [], 0.0, 0.0
    at = lambda a, x: float(np.interp(-x, -levels, a))
    lw = le = 0.0
    dt = 0.5
    while t <= 12000:
        if abs(t - round(t)) < 1e-9 and (t < 200 or round(t) % 10 == 0):
            rows.append([round(t), round(lw, 2), round(le, 2), round((at(vw, lw) + at(ve, le)) / V0, 4)])
        if lw > sill:                                              # still one sea
            a = at(aw, lw) + at(ae, le)
            lw = le = lw + (RIVERS + BLACK - e * a) / a * 1000 * dt
        else:
            a, b = max(at(aw, lw), 1.0), max(at(ae, le), 1.0)
            lw += (RIVERS * WEST_RIVERS - e * a) / a * 1000 * dt
            le += (RIVERS * (1 - WEST_RIVERS) + BLACK - e * b) / b * 1000 * dt
        t += dt
    lost = V0 * (1 - np.array(rows)[:, 3])
    d = dict(area=round(A0), volume=round(V0), sill=sill, columns=["year", "west", "east", "left"], rows=rows, other_oceans=361e6 - A0)
    json.dump(d, open(HERE / "data" / "basin.json", "w"), separators=(",", ":"))
    print(f"area {A0 / 1e6:.2f}M km2 (west {aw[0] / 1e6:.2f}, east {ae[0] / 1e6:.2f}), volume {V0 / 1e6:.2f}M km3, mean depth {V0 / A0 * 1000:.0f} m")
    for y in (1, 5, 10, 50, 80, 100, 200, 250, 500, 800, 900, 1000, 1100, 1200, 1500, 2000, 3000, 4000, 5000, 8000, 12000):
        q = next(x for x in rows if x[0] == y)
        print(y, q[1:], f"other oceans +{V0 * (1 - q[3]) / (361e6 - A0) * 1000:.2f} m")
    return d


@lru_cache(maxsize=1)
def data():
    d = json.load(open(HERE / "data" / "basin.json"))
    d["t"] = np.array(d["rows"])
    return d


def levels_at(year):
    t = data()["t"]
    return float(np.interp(year, t[:, 0], t[:, 1])), float(np.interp(year, t[:, 0], t[:, 2]))


def left(year):
    t = data()["t"]
    return float(np.interp(year, t[:, 0], t[:, 3]))


def elsewhere(year):
    """How much higher every other ocean stands, in metres."""
    d = data()
    return d["volume"] * (1 - left(year)) / d["other_oceans"] * 1000


# ------------------------------------------------------------------ pictures
@njit(parallel=True, fastmath=True, cache=True)
def _paint(e, l, code, fog, west, east, salt, land, bed, sea, sky, wet, foam, out):
    H, W = e.shape
    for y in prange(H):
        for x in range(W):
            v = e[y, x]
            if v < -20000:
                out[y, x, 0], out[y, x, 1], out[y, x, 2], out[y, x, 3] = np.uint8(sky[0]), np.uint8(sky[1]), np.uint8(sky[2]), 255
                continue
            z = code[y, x] >> 6
            if z == 3 and v < 1:
                v = 1.0
            level = west if z == 1 else east if z == 2 else 0.0
            s = l[y, x]
            if v >= level:
                if v > 0:
                    a, k = land[min(int(v), 8999)], 0.30 + 1.0 * s
                    r0, r1, r2 = a[0] * k, a[1] * k, a[2] * k
                else:
                    a = bed[min(int(-v), 11199)]
                    q = salt * (code[y, x] & 63) / 63.0
                    dry = min((v - level) / wet, 1.0)
                    k = (0.30 + 1.0 * s) * (0.66 + 0.34 * dry)
                    r0, r1, r2 = (a[0] * (1 - q) + 238 * q) * k, (a[1] * (1 - q) + 234 * q) * k, (a[2] * (1 - q) + 226 * q) * k
            else:
                d = level - v
                a = sea[min(int(d), 11199)]
                k = 0.86 + 0.95 * (s - 0.52) * math.exp(-d / 5000.0)
                f = math.exp(-(d / foam) ** 2) * 0.55 if d < 3.2 * foam else 0.0
                r0, r1, r2 = a[0] * k * (1 - f) + 236 * f, a[1] * k * (1 - f) + 246 * f, a[2] * k * (1 - f) + 240 * f
            g = fog[y, x]
            out[y, x, 0] = np.uint8(min(max(r0 * (1 - g) + sky[0] * g, 0), 255))
            out[y, x, 1] = np.uint8(min(max(r1 * (1 - g) + sky[1] * g, 0), 255))
            out[y, x, 2] = np.uint8(min(max(r2 * (1 - g) + sky[2] * g, 0), 255))
            out[y, x, 3] = 255


_regions = {}


def region(spec):
    key = str(spec)
    if key not in _regions:
        a, opt = spec
        r = earth.Region(*a, **opt)
        r.ids = zones(*coords(r))
        if len(_regions) > 2:
            _regions.pop(next(iter(_regions)))
        _regions[key] = r
    return _regions[key]


def fly(ctx, spec, *keys, levels=None, salt=0.0, q=0.8, fog=(1.5, 3.4), vignette=0.2, wet=None, foam=None):
    r = region(spec)
    c = dict(track(ctx.bt, list(keys)))
    w = math.exp(c.pop("lw"))
    k = q if ctx.k >= 0.6 else 1.0
    size = (round(ctx.px[0] * k), round(ctx.px[1] * k))
    v = r.camera(size, c["lon"], c["lat"], w, c["pitch"], c["yaw"])
    r.frame(v, 0.0, None, fog=fog)                                 # marches the rays and keeps E, L, I, F
    lw, le = levels if levels is not None else levels_at(ctx.level)
    depth = max(-min(lw, le), 40)
    img = np.empty(r.E.shape + (4,), np.uint8)
    _paint(r.E, r.L, r.I, r.F, lw, le, salt, LAND, BED, SEA, SKY, wet or 40 + depth * 0.12, foam or 2.5 + depth * 0.012, img)
    if size != ctx.px:
        img = cv2.resize(img, ctx.px, interpolation=cv2.INTER_CUBIC)
    ctx.img, ctx._pen = np.ascontiguousarray(grade(np.ascontiguousarray(img), vignette)), None
    s = ctx.W / size[0]
    ctx._proj = lambda lon, lat, m=None: r.project(v, lon, lat, m) * s


@lru_cache(maxsize=1)
def world():
    w = earth.World()
    H, W = w.elev.shape
    return zones(-180 + (np.arange(W) + 0.5) / W * 360, 90 - (np.arange(H) + 0.5) / H * 180)


def globe(ctx, *keys, levels=None, salt=0.0):
    g, c = ctx.film.base("globe"), track(ctx.bt, list(keys))
    q = 0.75 if c["r"] > 1.25 and ctx.k > 0.6 else 1.0
    W, H = round(ctx.px[0] * q), round(ctx.px[1] * q)
    v = g.camera((W, H), c["lon"], c["lat"], c["r"] * min(W, H), (c.get("cx", 0.5) * W, c.get("cy", 0.5) * H), roll=c.get("roll", 0.0))
    E, L = np.empty((H, W), np.float32), np.zeros((H, W), np.float32)
    I, F, rim = np.zeros((H, W), np.uint8), np.empty((H, W), np.float32), np.empty((H, W), np.float32)
    earth._sphere(g.w.pack, world(), W, H, v["center"][0], v["center"][1], v["rad"], v["dist"], v["M"], E, L, I, F, rim)
    lw, le = levels if levels is not None else levels_at(ctx.level)
    img = np.empty((H, W, 4), np.uint8)
    _paint(E, L, I, F, lw, le, salt, LAND, BED, SEA, np.array([7, 9, 20], np.float32), 200.0, 22.0, img)
    rng = np.random.default_rng(7)
    sx, sy = rng.integers(1, W - 1, 420), rng.integers(1, H - 1, 420)
    keep = E[sy, sx] < -20000
    img[sy[keep], sx[keep], :3] = (rng.random(420)[keep, None] ** 2.2 * 190 + 30).astype(np.uint8)
    earth._air(img, rim, g.air)
    if q != 1.0:
        img = cv2.resize(img, ctx.px, interpolation=cv2.INTER_CUBIC)
    ctx.img, ctx._pen = np.ascontiguousarray(grade(np.ascontiguousarray(img), 0.12)), None
    s = ctx.W / W
    ctx._proj = lambda lon, lat, m=None: g.project(v, lon, lat) * s
    ctx._globe = dict(x=c.get("cx", 0.5) * ctx.W, y=c.get("cy", 0.5) * ctx.H, r=c["r"] * min(ctx.W, ctx.H))


# ------------------------------------------------------------------ the flood
FLOW = 1e8                                                       # m3 a second, the peak in Garcia-Castellanos and others, Nature 2009
START = (-850.0, -1900.0)                                        # how far each half had fallen, Aloisi and others, Nature Communications 2024


@lru_cache(maxsize=1)
def flood():
    """(day, west, east) if the peak flow ran the whole time: the west fills first, spills east at the sill, then both rise together."""
    levels, ((aw, vw), (ae, ve)) = hypsometry()
    q = FLOW * 86400 / 1e9
    L, sill = levels[::-1], data()["sill"]
    W, E = np.maximum.accumulate(vw[::-1]) + np.arange(len(L)) * 1e-6, np.maximum.accumulate(ve[::-1]) + np.arange(len(L)) * 1e-6
    at = lambda V, x: float(np.interp(x, L, V))
    w, e, rows, day = at(W, START[0]), at(E, START[1]), [], 0.0
    while day < 400:
        lw, le = float(np.interp(w, W, L)), float(np.interp(e, E, L))
        rows.append((day, lw, le))
        if lw >= -0.01 and le >= -0.01:
            break
        if lw < sill:
            w += q / 4
        elif le < sill - 0.01:
            e += q / 4
        else:
            V = np.interp(w + e + q / 4, W + E, L)
            w, e = at(W, V), at(E, V)
        day += 0.25
    return np.array(rows)


def flood_at(day):
    f = floods()
    return float(np.interp(day, f[:, 0], f[:, 1])), float(np.interp(day, f[:, 0], f[:, 2]))


@lru_cache(maxsize=1)
def floods():
    return np.array(data()["flood"])


def share(lw, le):
    """Share of today's water for any pair of levels."""
    h = np.array(data()["volume_at"])
    return float((np.interp(-lw, h[:, 0], h[:, 1]) + np.interp(-le, h[:, 0], h[:, 2])) / (h[0, 1] + h[0, 2]))


class Film(film.Film):
    """The usual film, but a change in this file or its numbers also redraws the scenes."""

    def signature(self, s):
        own = (HERE / "basin.py").read_text() + (HERE / "data" / "basin.json").read_text()
        return hashlib.sha1((super().signature(s) + own).encode()).hexdigest()[:12]


def clock(ctx, word="YEAR", a=1.0, others=False, value=None, levels=None):
    """Years since the gap closed (or days since it broke), the two sea levels, and a tank that shows how much water is left."""
    p, t = ctx.pen, ctx.level if value is None else value
    lw, le = levels or (levels_at(t) if word == "YEAR" else flood_at(t))
    x = 64
    p.side(0, 640, 0.78 * a, 0)
    p.shade(0, 230, 0.55 * a, 0)
    p.text("SINCE GIBRALTAR CLOSED" if word == "YEAR" else "SINCE THE ATLANTIC BROKE IN", x + 2, 64, 32, WHITE, TEXT, a=a * 0.95, shadow=0.95, spacing=1.2)
    w = p.text(word, x, 166, 60, SAND, HEAD, a=a, shadow=0.9)
    p.text(f"{max(t, 0):,.0f}", x + w + 18, 166, 124, WHITE, HEAD, a=a, shadow=0.85)
    top, h, tw = 250, 420, 84
    k = share(lw, le)
    p.rect(x, top, tw, h, INK, 0.55 * a, 14)
    y = top + 6 + (h - 12) * (1 - k)
    xs = np.linspace(x + 6, x + tw - 6, 24)
    surf = [(q, y + 3.5 * math.sin(q / 9 + ctx.t * 3.0)) for q in xs]
    p.poly([surf + [(x + tw - 6, top + h - 6), (x + 6, top + h - 6)]], "#2FA6C9", 0.95 * a)
    p.line(surf, "#BDF0F7", 4, a)
    p.rect(x, top, tw, h, WHITE, 0.85 * a, 14, stroke=4)
    p.text(f"{k * 100:.0f}%", x + tw + 22, top + 50, 66, WHITE, HEAD, a=a, shadow=0.9)
    p.text("OF THE WATER LEFT", x + tw + 22, top + 88, 34, SAND, TEXT, a=a, shadow=0.95)
    m = lambda v: f"−{abs(v):,.0f} m" if abs(v) >= 9.5 else f"−{abs(v):.1f} m" if abs(v) > 0.05 else "0 m"
    if abs(lw - le) < 1.0:
        p.text(m(lw), x + tw + 22, top + 168, 58, ORANGE, HEAD, a=a, shadow=0.9)
        p.text("SEA LEVEL", x + tw + 22, top + 206, 34, SAND, TEXT, a=a, shadow=0.95)
    else:
        for i, (n, v) in enumerate((("WEST", lw), ("EAST", le))):
            p.text(m(v), x + tw + 22, top + 168 + i * 112, 60, ORANGE, HEAD, a=a, shadow=0.9)
            p.text(n, x + tw + 22, top + 204 + i * 112, 34, SAND, TEXT, a=a, shadow=0.95)
    if others:
        b = a if others is True else others
        p.text("EVERY OTHER OCEAN", ctx.W - 64, 64, 32, WHITE, TEXT, "r", b * 0.95, shadow=0.95, spacing=1.2)
        p.text(f"+{elsewhere(t):.1f} m", ctx.W - 64, 166, 124, TEAL, HEAD, "r", b, shadow=0.85)


if __name__ == "__main__":
    d = build()
    data.cache_clear()
    f = flood()
    lv, ((aw, vw), (ae, ve)) = hypsometry()
    d["flood"] = [[round(float(v), 2) for v in r] for r in f[::4]] + [[round(float(v), 2) for v in f[-1]]]
    d["volume_at"] = [[float(-a), round(float(b)), round(float(c))] for a, b, c in zip(lv, vw, ve)]
    d["area_at"] = [[float(-a), round(float(b)), round(float(c))] for a, b, c in zip(lv, aw, ae)]
    json.dump(d, open(HERE / "data" / "basin.json", "w"), separators=(",", ":"))
    for day in (0, 5, 10, 20, 30, 60, 100, 150, 177, 200, 250, 279):
        i = min(int(day * 4), len(f) - 1)
        print("day", day, np.round(f[i], 1).tolist())
    print("back to today on day", f[-1, 0])
