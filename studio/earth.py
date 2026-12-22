"""The real Earth as a film set: fly over it, spin it, flatten it, drain it.

Region  a piece of real terrain in 3D (Web-Mercator tiles) with a movable camera
Globe   the whole planet as a sphere
Flat    the whole planet in the Equal Earth projection

All three share one look and take the sea level in metres (0 = today,
-600 = the sea has dropped 600 m) and a highlight strength per country.
Frames are RGBA uint8 so skia can draw straight on top of them.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
import shapefile
from numba import njit, prange

import relief
from terrain import elevation, merc

CACHE = Path(os.environ.get("ATLAS_CACHE", Path(__file__).parent / ".cache"))
GEO = CACHE / "naturalearth"
R_KM = 6371.0088


# ---------------------------------------------------------------- countries
def _read(layer):
    """Natural Earth layer (public domain), downloaded once."""
    folder = GEO / layer
    if not folder.exists():
        import io
        import zipfile

        import requests

        scale = layer.split("_")[1]
        kind = "physical" if any(k in layer for k in ("land", "coast", "river", "lake", "ocean")) else "cultural"
        if "boundary_lines" in layer:
            kind = "cultural"
        r = requests.get(f"https://naturalearth.s3.amazonaws.com/{scale}_{kind}/{layer}.zip", timeout=60)
        r.raise_for_status()
        zipfile.ZipFile(io.BytesIO(r.content)).extractall(folder)
    return shapefile.Reader(str(folder / f"{layer}.shp"))


@lru_cache(maxsize=4)
def countries(scale="50m"):
    """[{id, a2, name, rings:[lon/lat arrays]}], id starting at 1."""
    sf = _read(f"ne_{scale}_admin_0_countries")
    fields = [f[0] for f in sf.fields[1:]]
    out = []
    for sr in sf.iterShapeRecords():
        d = dict(zip(fields, sr.record))
        pts, parts = np.array(sr.shape.points), list(sr.shape.parts) + [len(sr.shape.points)]
        rings = [pts[a:b] for a, b in zip(parts, parts[1:])]
        if d["ISO_A2_EH"] == "FR":  # overseas regions would light up together with Paris
            rings = [r for r in rings if r[:, 0].mean() > -10 and r[:, 1].mean() > 38]
        out.append({"a2": d["ISO_A2_EH"], "name": d["NAME_LONG"], "at": (d["LABEL_X"], d["LABEL_Y"]), "rings": rings})
    out.sort(key=lambda c: c["name"])
    for i, c in enumerate(out):
        c["id"] = i + 1
    return out


@lru_cache(maxsize=4)
def by_code(scale="50m"):
    size = lambda c: sum(np.ptp(r[:, 0]) * np.ptp(r[:, 1]) for r in c["rings"])
    return {c["a2"]: c for c in sorted(countries(scale), key=size) if c["a2"] != "-99"}  # largest feature wins a shared code


# ---------------------------------------------------------------- colour
def ramp(stops, n):
    x = np.arange(n)
    xs = [s[0] for s in stops]
    rgb = [tuple(int(s[1][i:i + 2], 16) for i in (1, 3, 5)) for s in stops]
    return np.stack([np.interp(x, xs, [c[k] for c in rgb]) for k in range(3)], 1).astype(np.float32)


THEMES = {
    # old land stays quiet, freshly exposed seabed is the warm, bright thing
    "drain": dict(
        land=[(0, "#4d6353"), (250, "#5b6e58"), (900, "#7c7f63"), (2000, "#9a8f74"), (3500, "#bdb39d"), (5500, "#f2efe8")],
        bed=[(0, "#f0c887"), (120, "#e6ab62"), (700, "#d0874a"), (2000, "#a9683f"), (4000, "#7e4f3c"), (6500, "#533a3b"), (11000, "#2c2532")],
        sea=[(0, "#5fd0c8"), (40, "#2fa9b8"), (200, "#1c7fa3"), (1000, "#125581"), (3000, "#0b3560"), (6000, "#071f42"), (11000, "#040f26")],
        glow="#b6ec6a", sky="#060a14"),
    "night": dict(
        land=[(0, "#2a3348"), (600, "#343e56"), (2500, "#4b556f"), (5500, "#8a93a8")],
        bed=[(0, "#1a2238"), (3000, "#141b2f"), (11000, "#0b1020")],
        sea=[(0, "#16233f"), (200, "#121d37"), (3000, "#0c1429"), (11000, "#070c1b")],
        glow="#ffb347", sky="#04060d"),
    "atlas": dict(
        land=[(0, "#dfd6bd"), (400, "#e7dcc0"), (1500, "#d9c39d"), (3000, "#c4a27c"), (5500, "#f7f3ea")],
        bed=[(0, "#c98d5a"), (3000, "#96623f"), (11000, "#4b3230")],
        sea=[(0, "#7fc4c9"), (200, "#5aa9ba"), (2500, "#3b86a3"), (6000, "#2a6687"), (11000, "#1d4a69")],
        glow="#e4572e", sky="#0d1b2a"),
}


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


@njit(fastmath=True, inline="always")
def atan2(y, x):
    """Four times faster than libm and accurate to a few millionths of a degree on the ground."""
    ax, ay = abs(x), abs(y)
    swap = ay > ax
    a = (ax if swap else ay) / ((ay if swap else ax) + 1e-30)
    s = a * a
    r = a * (0.9999999842 + s * (-0.3333306678 + s * (0.1999248358 + s * (-0.1420257051 + s * (0.1063675410 + s * (-0.0749544544 + s * (0.0425876075 + s * (-0.0160050305 + s * (0.0028340643)))))))))
    if swap:
        r = 1.5707963267948966 - r
    if x < 0:
        r = 3.141592653589793 - r
    return -r if y < 0 else r


@njit(parallel=True, fastmath=True, cache=True)
def _paint(e, l, ids, fog, level, land, bed, sea, glow, power, sky, wet, foam, out):
    H, W = e.shape
    murk = np.exp(-np.arange(12000) / 5000.0).astype(np.float32)
    for y in prange(H):
        for x in range(W):
            v = e[y, x]
            if v < -20000:  # nothing there: background
                for k in range(3):
                    out[y, x, k] = np.uint8(sky[k])
                out[y, x, 3] = 255
                continue
            s = l[y, x]
            if v >= level:
                if v > 0:
                    a = land[min(int(v), land.shape[0] - 1)]
                    p = power[ids[y, x]]
                    lit = 0.30 + 0.95 * s + 0.12 * p
                    r0 = (a[0] * (1 - p) + glow[0] * p) * lit
                    r1 = (a[1] * (1 - p) + glow[1] * p) * lit
                    r2 = (a[2] * (1 - p) + glow[2] * p) * lit
                else:
                    a = bed[min(int(-v), bed.shape[0] - 1)]
                    dry = (v - level) / wet
                    dry = 1.0 if dry > 1 else dry
                    lit = (0.30 + 1.0 * s) * (0.62 + 0.38 * dry)
                    r0, r1, r2 = a[0] * lit, a[1] * lit, a[2] * lit
            else:
                d = level - v
                a = sea[min(int(d), sea.shape[0] - 1)]
                lit = 0.86 + 0.95 * (s - 0.52) * murk[min(int(d), 11999)]
                f = math.exp(-(d / foam) ** 2) * 0.55 if d < 3.2 * foam else 0.0
                r0 = a[0] * lit * (1 - f) + 236 * f
                r1 = a[1] * lit * (1 - f) + 246 * f
                r2 = a[2] * lit * (1 - f) + 240 * f
            g = fog[y, x]
            r0 = r0 * (1 - g) + sky[0] * g
            r1 = r1 * (1 - g) + sky[1] * g
            r2 = r2 * (1 - g) + sky[2] * g
            out[y, x, 0] = np.uint8(min(max(r0, 0), 255))
            out[y, x, 1] = np.uint8(min(max(r1, 0), 255))
            out[y, x, 2] = np.uint8(min(max(r2, 0), 255))
            out[y, x, 3] = 255


class _Painter:
    def __init__(self, theme):
        t = THEMES[theme] if isinstance(theme, str) else theme
        self.land, self.bed, self.sea = ramp(t["land"], 9000), ramp(t["bed"], 11200), ramp(t["sea"], 11200)
        self.glow, self.sky = np.array(rgb(t["glow"]), np.float32), np.array(rgb(t["sky"]), np.float32)

    def __call__(self, e, l, ids, fog, level, lit, wet=140.0, foam=6.0):
        power = np.zeros(256, np.float32)
        for k, v in (lit or {}).items():
            power[k] = v
        out = np.empty(e.shape + (4,), np.uint8)
        _paint(e, l, ids, fog, float(level), self.land, self.bed, self.sea, self.glow, power, self.sky, float(wet), float(foam), out)
        return out


# ---------------------------------------------------------------- 3D region
@njit(fastmath=True)
def _bil(a, x, y):
    ix, iy = int(x), int(y)
    fx, fy = x - ix, y - iy
    return (a[iy, ix] * (1 - fx) + a[iy, ix + 1] * fx) * (1 - fy) + (a[iy + 1, ix] * (1 - fx) + a[iy + 1, ix + 1] * fx) * fy


@njit(parallel=True, fastmath=True, cache=True)
def _march(h, hm, elev, light, ids, W, H, pos, R, focal, top, maxd, fog0, fog1, E, L, I, F):
    MH, MW = h.shape
    for j in prange(H):
        for i in range(W):
            u, v = (i + 0.5 - W / 2) / focal, (j + 0.5 - H / 2) / focal
            dx = R[0, 0] * u + R[0, 1] * v + R[0, 2]
            dy = R[1, 0] * u + R[1, 1] * v + R[1, 2]
            dz = R[2, 0] * u + R[2, 1] * v + R[2, 2]
            E[j, i] = -32000
            F[j, i] = 0
            if dz > -1e-4:
                continue
            n = 1.0 / math.sqrt(dx * dx + dy * dy + dz * dz)
            dx, dy, dz = dx * n, dy * n, dz * n
            hs = math.sqrt(dx * dx + dy * dy) + 1e-6
            t = max(0.0, (top - pos[2]) / dz)
            prev, hit = t, False
            for _ in range(700):
                x, y, z = pos[0] + dx * t, pos[1] + dy * t, pos[2] + dz * t
                if x < 1 or y < 1 or x >= MW - 2 or y >= MH - 2:
                    if t > maxd or z < -400:
                        break
                    t += 6.0
                    prev = t
                    continue
                g = z - hm[int(y) >> 3, int(x) >> 3]
                if g > 0:
                    prev = t
                    t += max(0.6, min(g / -dz, 7.0 / hs))
                    continue
                g = z - h[int(y), int(x)]
                if g <= 0:
                    hit = True
                    break
                prev = t
                t += max(0.6, g * 0.55)
                if t > maxd:
                    break
            if not hit:
                continue
            lo, hi = prev, t
            for _ in range(6):
                m = (lo + hi) / 2
                x, y = pos[0] + dx * m, pos[1] + dy * m
                if x < 1 or y < 1 or x >= MW - 2 or y >= MH - 2 or pos[2] + dz * m > _bil(h, x, y):
                    lo = m
                else:
                    hi = m
            x, y = pos[0] + dx * hi, pos[1] + dy * hi
            if x < 1 or y < 1 or x >= MW - 2 or y >= MH - 2:
                continue
            E[j, i], L[j, i] = _bil(elev, x, y), _bil(light, x, y)
            I[j, i] = ids[int(y + 0.5), int(x + 0.5)]
            f = (hi - fog0) / (fog1 - fog0)
            F[j, i] = 0 if f < 0 else 1 if f > 1 else f * f * (3 - 2 * f)


class Region:
    """Real terrain between two corners. Longitudes may run past 180 (e.g. 160 to 210)."""

    def __init__(self, west, north, east, south, zoom, exaggeration=14, theme="drain", smooth=0.8, scale="10m"):
        n = 2 ** zoom
        (x0, x1), (y0, y1) = merc(np.array([west, east]), np.array([north, south]))
        self.tx, self.ty = math.floor(x0 * n), max(0, math.floor(y0 * n))
        ex, ey = math.ceil(x1 * n), min(n, math.ceil(y1 * n))
        self.size_px = 256 * n
        key = hashlib.sha1(json.dumps([zoom, self.tx, self.ty, ex, ey, exaggeration, smooth, scale, 5]).encode()).hexdigest()[:16]
        path = CACHE / "region" / f"{key}.npz"
        mid = math.degrees(math.atan(math.sinh(math.pi * (1 - (self.ty + ey) / n))))
        self.mpp = 40075016.686 / self.size_px * math.cos(math.radians(mid))
        self.ex = exaggeration
        if path.exists():
            z = np.load(path)
            self.elev, self.light, self.ids = z["elev"], z["light"], z["ids"]
        else:
            e = elevation(zoom, self.tx, self.ty, ex, ey)
            if smooth:
                e = cv2.GaussianBlur(e, (0, 0), smooth)
            self.elev = e
            self.light = relief.shade(e / self.mpp * exaggeration, shadow_steps=60).astype(np.float32)
            self.ids = np.zeros(e.shape, np.uint8)
            code = {c["name"]: c["id"] for c in countries("50m")}
            for c in countries(scale):
                cid = code.get(c["name"], 0)
                for ring in c["rings"]:
                    mx, my = merc(ring[:, 0], ring[:, 1])
                    for wrap in (-1, 0, 1):
                        p = np.stack([(mx + wrap) * self.size_px - self.tx * 256, my * self.size_px - self.ty * 256], 1)
                        if p[:, 0].max() < 0 or p[:, 0].min() > e.shape[1] or p[:, 1].max() < 0 or p[:, 1].min() > e.shape[0]:
                            continue
                        cv2.fillPoly(self.ids, [np.round(p * 16).astype(np.int32)], cid, shift=4)
            path.parent.mkdir(parents=True, exist_ok=True)
            np.savez(path, elev=self.elev, light=self.light, ids=self.ids)
        self.h = (self.elev / self.mpp * exaggeration).astype(np.float32)
        H, W = (d // 8 * 8 for d in self.h.shape)
        m = self.h[:H, :W].reshape(H // 8, 8, W // 8, 8).max(axis=(1, 3))
        m = np.pad(m, ((0, 1), (0, 1)), mode="edge")
        self.hm = cv2.dilate(m, np.ones((3, 3), np.uint8)).astype(np.float32)
        self.paint = _Painter(theme)
        self._key = None

    def px(self, lon, lat):
        x, y = merc(lon, lat)
        return x * self.size_px - self.tx * 256, y * self.size_px - self.ty * 256

    def camera(self, size, lon, lat, width_km, pitch=60, yaw=0, fov=32):
        W, H = size
        focal = (H / 2) / math.tan(math.radians(fov) / 2)
        dist = focal * (width_km * 1000 / self.mpp) / W
        x, y = self.px(lon, lat)
        pos, R = relief.camera((float(x), float(y)), dist, pitch, yaw)
        return dict(size=size, pos=pos, R=R, focal=focal, dist=dist, pitch=pitch)

    def frame(self, cam, level=0.0, lit=None, fog=(1.5, 3.4), wet=None, foam=None):
        W, H = cam["size"]
        key = (W, H, tuple(np.round(cam["pos"], 3)), tuple(np.round(cam["R"].ravel(), 5)), cam["focal"])
        if key != self._key:
            self.E, self.L = np.empty((H, W), np.float32), np.zeros((H, W), np.float32)
            self.I, self.F = np.zeros((H, W), np.uint8), np.zeros((H, W), np.float32)
            _march(self.h, self.hm, self.elev, self.light, self.ids, W, H, cam["pos"], cam["R"], cam["focal"], float(self.h.max()) + 1,
                   cam["dist"] * 7, cam["dist"] * fog[0], cam["dist"] * fog[1], self.E, self.L, self.I, self.F)
            self._key = key
        depth = max(abs(level), 40)
        return self.paint(self.E, self.L, self.I, self.F, level, lit, wet or 40 + depth * 0.12, foam or 2.5 + depth * 0.012)

    def project(self, cam, lon, lat, metres=None):
        """Screen position of points on the ground (or at a given height); NaN if behind the camera."""
        lon, lat = np.atleast_1d(np.asarray(lon, float)), np.atleast_1d(np.asarray(lat, float))
        x, y = self.px(lon, lat)
        if metres is None:
            xi = np.clip(x, 0, self.elev.shape[1] - 1).astype(int)
            yi = np.clip(y, 0, self.elev.shape[0] - 1).astype(int)
            z = self.h[yi, xi]
        else:
            z = np.broadcast_to(np.asarray(metres, float) / self.mpp * self.ex, x.shape)
        p = (np.stack([x, y, z], 1) - cam["pos"]) @ cam["R"]
        W, H = cam["size"]
        with np.errstate(divide="ignore", invalid="ignore"):
            s = np.stack([cam["focal"] * p[:, 0] / p[:, 2] + W / 2, cam["focal"] * p[:, 1] / p[:, 2] + H / 2], 1)
        s[p[:, 2] <= 1] = np.nan
        return s


# ---------------------------------------------------------------- whole planet
class World:
    """Shared equirectangular textures for Globe and Flat."""

    _shared = None

    def __new__(cls):
        if cls._shared is None:
            cls._shared = super().__new__(cls)
            cls._shared._load()
        return cls._shared

    def _load(self, W=8192):
        path = CACHE / "region" / "world8192b.npz"
        H = W // 2
        if path.exists():
            z = np.load(path)
            self.elev, self.light, self.ids = z["elev"], z["light"], z["ids"]
            self._ice()
            return
        e = elevation(5)
        n = e.shape[0]
        lat = 90 - (np.arange(H) + 0.5) / H * 180
        mpp = 40075016.686 / n
        light = relief.shade(cv2.GaussianBlur(e, (0, 0), 0.7) / mpp * 22, shadow_steps=36).astype(np.float32)
        _, my = merc(0.0, lat)
        mapx = np.tile((np.arange(W, dtype=np.float32) + 0.5) / W * n - 0.5, (H, 1))
        mapy = np.tile((my * n - 0.5).astype(np.float32)[:, None], (1, W))
        self.elev = cv2.remap(e, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        self.light = cv2.remap(light, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        cap = lat > 84.5
        self.elev[cap], self.light[cap] = -3500, 0.55
        self.ids = np.zeros((H, W), np.uint8)
        for c in countries("50m"):
            for r in c["rings"]:
                p = np.stack([(r[:, 0] + 180) / 360 * W, (90 - r[:, 1]) / 180 * H], 1)
                cv2.fillPoly(self.ids, [np.round(p * 16).astype(np.int32)], c["id"], shift=4)
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savez(path, elev=self.elev, light=self.light, ids=self.ids)
        self._ice()

    def _ice(self):
        """The elevation source gives Antarctica's bedrock, much of it below sea level. Show the ice sheet instead."""
        ice = (self.ids == next(c["id"] for c in countries("50m") if c["a2"] == "AQ")).astype(np.float32)
        ice[-60:] = 1                                       # the pole itself, beyond the last polygon rows
        soft = cv2.GaussianBlur(ice, (0, 0), 2.0) * ice
        self.elev = np.where(ice > 0, np.maximum(self.elev, 900 + 4600 * soft), self.elev).astype(np.float32)
        self.light = np.where(ice > 0, 0.60 + 0.30 * (self.light - 0.55), self.light).astype(np.float32)
        self.pack = np.stack([self.elev, self.light], -1)       # neighbours in memory: far fewer cache misses


@njit(parallel=True, fastmath=True, cache=True)
def _sphere(pack, ids, W, H, cx, cy, rad, dist, M, E, L, I, F, rim):
    TH, TW = ids.shape
    f = rad * math.sqrt(dist * dist - 1)  # so the limb has radius `rad` pixels
    for j in prange(H):
        for i in range(W):
            u, v = (i + 0.5 - cx) / f, (j + 0.5 - cy) / f
            n = 1.0 / math.sqrt(u * u + v * v + 1)
            dx, dy, dz = u * n, -v * n, -n
            b = dist * dz
            disc = b * b - (dist * dist - 1)
            E[j, i], F[j, i], rim[j, i] = -32000, 0, 0
            r = math.sqrt((i + 0.5 - cx) ** 2 + (j + 0.5 - cy) ** 2) / rad
            if disc < 0:
                if r < 1.35:
                    rim[j, i] = math.exp(-(r - 1) * 26)
                continue
            t = -b - math.sqrt(disc)
            x, y, z = dx * t, dy * t, dist + dz * t
            gx = M[0, 0] * x + M[0, 1] * y + M[0, 2] * z
            gy = M[1, 0] * x + M[1, 1] * y + M[1, 2] * z
            gz = M[2, 0] * x + M[2, 1] * y + M[2, 2] * z
            lat = atan2(gz, math.sqrt(gx * gx + gy * gy))
            lon = atan2(gy, gx)
            tx = (lon / (2 * math.pi) + 0.5) * TW - 0.5
            ty = (0.5 - lat / math.pi) * TH - 0.5
            ty = min(max(ty, 0.0), TH - 2.0)
            ix, iy = int(math.floor(tx)), int(ty)
            fx, fy = tx - ix, ty - iy
            i0, i1 = ix % TW, (ix + 1) % TW
            w00, w01, w10, w11 = (1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy
            E[j, i] = pack[iy, i0, 0] * w00 + pack[iy, i1, 0] * w01 + pack[iy + 1, i0, 0] * w10 + pack[iy + 1, i1, 0] * w11
            s = pack[iy, i0, 1] * w00 + pack[iy, i1, 1] * w01 + pack[iy + 1, i0, 1] * w10 + pack[iy + 1, i1, 1] * w11
            day = 0.40 + 0.75 * max(0.0, -0.42 * x + 0.40 * y + 0.81 * z)
            L[j, i] = s * day
            I[j, i] = ids[int(ty + 0.5), int(math.floor(tx + 0.5)) % TW]
            rim[j, i] = 0.55 * math.exp(-(1 - r) * 16) if r > 0.5 else 0.0


@njit(parallel=True, fastmath=True, cache=True)
def _air(out, rim, air):
    for j in prange(out.shape[0]):
        for i in range(out.shape[1]):
            g = rim[j, i] * 0.75
            if g > 0.002:
                for k in range(3):
                    out[j, i, k] = np.uint8(min(out[j, i, k] * (1 - g) + air[k] * g, 255.0))


class Globe:
    def __init__(self, theme="drain", air="#6fb7ff"):
        self.w, self.paint, self.air = World(), _Painter(theme), np.array(rgb(air), np.float32)

    def camera(self, size, lon, lat, radius, center=None, dist=4.5, roll=0.0):
        """radius: globe radius in pixels. roll tilts the planet's axis on screen."""
        a, b, c = math.radians(lon), math.radians(lat), math.radians(roll)
        fwd = np.array([math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)])
        east = np.array([-math.sin(a), math.cos(a), 0.0])
        north = np.cross(fwd, east)
        right, up = east * math.cos(c) + north * math.sin(c), north * math.cos(c) - east * math.sin(c)
        return dict(size=size, M=np.stack([right, up, fwd], 1), rad=radius, center=center or (size[0] / 2, size[1] / 2), dist=dist)

    def frame(self, cam, level=0.0, lit=None, wet=400, foam=25, stars=True):
        W, H = cam["size"]
        E, L = np.empty((H, W), np.float32), np.zeros((H, W), np.float32)
        I, F, rim = np.zeros((H, W), np.uint8), np.empty((H, W), np.float32), np.empty((H, W), np.float32)
        _sphere(self.w.pack, self.w.ids, W, H, cam["center"][0], cam["center"][1], cam["rad"], cam["dist"], cam["M"], E, L, I, F, rim)
        out = self.paint(E, L, I, F, level, lit, wet, foam)
        if stars:
            rng = np.random.default_rng(7)
            sx, sy = rng.integers(1, W - 1, 420), rng.integers(1, H - 1, 420)
            keep = E[sy, sx] < -20000
            out[sy[keep], sx[keep], :3] = (rng.random(420)[keep, None] ** 2.2 * 190 + 30).astype(np.uint8)
        _air(out, rim, self.air)
        return out

    def project(self, cam, lon, lat):
        """Screen position; NaN for points on the far side."""
        a, b = np.radians(np.atleast_1d(np.asarray(lon, float))), np.radians(np.atleast_1d(np.asarray(lat, float)))
        g = np.stack([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)], 1) @ cam["M"]
        d, f = cam["dist"], cam["rad"] * math.sqrt(cam["dist"] ** 2 - 1)
        s = np.stack([cam["center"][0] + f * g[:, 0] / (d - g[:, 2]), cam["center"][1] - f * g[:, 1] / (d - g[:, 2])], 1)
        s[g[:, 2] < 1 / d] = np.nan
        return s


_A = (1.340264, -0.081106, 0.000893, 0.003796)


def equal_earth(lon, lat):
    """Equal Earth projection, x in [-2.7066, 2.7066], y in [-1.3173, 1.3173]."""
    t = np.arcsin(math.sqrt(3) / 2 * np.sin(np.radians(lat)))
    t2, t6 = t * t, t ** 6
    d = 9 * _A[3] * t6 * t2 + 7 * _A[2] * t6 + 3 * _A[1] * t2 + _A[0]
    return 2 * math.sqrt(3) * np.radians(lon) * np.cos(t) / (3 * d), t * (_A[3] * t6 * t2 + _A[2] * t6 + _A[1] * t2 + _A[0])


class Flat:
    """Whole world, areas true to scale. center = longitude in the middle."""

    def __init__(self, size, theme="drain", center=11.0, width=None, offset=(0, 0)):
        self.w, self.paint, self.size, self.c = World(), _Painter(theme), size, center
        W, H = size
        self.k = (width or W * 0.98) / (2 * 2.7066)
        self.ox, self.oy = W / 2 + offset[0], H / 2 + offset[1]
        lat_t = np.linspace(-90, 90, 3601)
        y_t = equal_earth(0.0, lat_t)[1]
        half = equal_earth(180.0, lat_t)[0]
        yy = (self.oy - (np.arange(H) + 0.5)) / self.k
        lat = np.interp(yy, y_t, lat_t)
        hw = np.interp(lat, lat_t, half)
        xx = ((np.arange(W) + 0.5) - self.ox) / self.k
        lon = xx[None, :] / hw[:, None] * 180
        TW, TH = self.w.elev.shape[1], self.w.elev.shape[0]
        mx = (((lon + center + 180) / 360) % 1.0 * TW - 0.5).astype(np.float32)
        my = np.repeat(((90 - lat) / 180 * TH - 0.5).astype(np.float32)[:, None], W, 1)
        self.E = cv2.remap(self.w.elev, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        self.L = cv2.remap(self.w.light, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        self.I = cv2.remap(self.w.ids, mx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_WRAP)
        off = (np.abs(lon) > 180) | (np.abs(yy)[:, None] > y_t[-1])
        self.E[off] = -32000
        self.F = np.zeros((H, W), np.float32)

    def frame(self, level=0.0, lit=None, wet=300, foam=18):
        return self.paint(self.E, self.L, self.I, self.F, level, lit, wet, foam)

    def project(self, lon, lat):
        lon = (np.atleast_1d(np.asarray(lon, float)) - self.c + 180) % 360 - 180
        x, y = equal_earth(lon, np.atleast_1d(np.asarray(lat, float)))
        return np.stack([self.ox + x * self.k, self.oy - y * self.k], 1)
