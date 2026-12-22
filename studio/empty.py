"""The planet cut into hexagons of about 36 km2 (H3 resolution 6), and what is left when the empty ones go under water.

People: Kontur Population 2023 (CC BY 4.0). Countries: Natural Earth 10m (public domain). Terrain as in earth.py.

  python3 empty.py <kontur_population_r6.gpkg>    -> cache/empty/*.npz and data/empty.json (about a minute)
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from numba import njit, prange

import earth
import film
from earth import CACHE, ramp
from look import BOLD, HEAD, INK, MIST, ORANGE, SAND, TEAL, TEXT, WHITE, YELLOW, back, clamp, grade, lerp, out, smooth, track

HERE = Path(__file__).parent
FOLDER = CACHE / "empty"
RKM = 6371.0088
LAND = ramp([(0, "#7d8f58"), (250, "#94985f"), (900, "#b09f6e"), (2200, "#c7b48c"), (4500, "#f1ebdd")], 9000)
NEW = ramp([(0, "#a5f0e6"), (12, "#6fdcd9"), (60, "#43bfcd"), (160, "#2a9fc2"), (320, "#1f86b2"), (700, "#1b78a6")], 11200)     # water that used to be land
OLD = ramp([(0, "#23628f"), (150, "#1b517f"), (1200, "#13406c"), (3500, "#0c2f58"), (6000, "#08234a"), (11000, "#061a3a")], 11200)   # the sea as it is today
PEAK = ramp([(0, "#2f6d5d"), (900, "#5f8f55"), (1900, "#c9b45a"), (2700, "#ef8f35"), (3500, "#f4532a"), (4200, "#ffd9c4"), (4700, "#ffffff")], 9000)   # height = people
GOLD = np.array([255, 196, 84], np.float32)
SKY = np.array([7, 9, 20], np.float32)


# ------------------------------------------------------------------ building the numbers
def cells_of(polygons):
    """H3 cells (resolution 6) whose centre is inside the polygons."""
    import pyarrow as pa
    import shapely
    from h3ronpy import ContainmentMode
    from h3ronpy.vector import wkb_to_cells
    wkb = [shapely.to_wkb(q) for q in polygons]
    return np.unique(np.asarray(pa.array(wkb_to_cells(pa.array(wkb, type=pa.binary()), 6, containment_mode=ContainmentMode.ContainsCentroid, compact=False, flatten=True)))).astype(np.uint64)


def pieces(rings):
    """Shapefile rings -> polygons without holes, cut in tiles of 20 degrees so the cell filler never sees a huge one."""
    import shapely
    import shapely.geometry as sg
    turn = lambda r: np.sum((r[1:, 0] - r[:-1, 0]) * (r[1:, 1] + r[:-1, 1]))
    solid = [shapely.make_valid(sg.Polygon(r)) for r in rings if len(r) > 3 and turn(r) > 0]
    holes = [shapely.make_valid(sg.Polygon(r)) for r in rings if len(r) > 3 and turn(r) <= 0]
    if holes:
        cut = shapely.union_all(holes)
        solid = [p.difference(cut) if p.intersects(cut) else p for p in solid]
    out = []
    for p in solid:
        x0, y0, x1, y1 = p.bounds
        if x1 - x0 > 30 or y1 - y0 > 30:
            out += [p.intersection(sg.box(x, y, x + 20, y + 20)) for x in np.arange(math.floor(x0 / 20) * 20, x1, 20) for y in np.arange(math.floor(y0 / 20) * 20, y1, 20)]
        else:
            out.append(p)
    flat = [g for q in out for g in (q.geoms if q.geom_type == "GeometryCollection" else [q])]
    return [g for g in flat if not g.is_empty and g.geom_type in ("Polygon", "MultiPolygon")]


def _save(path, **arrays):
    """Write a cache file in one go, so that parallel workers never read half a file."""
    tmp = path.with_name(f"{path.stem}.{os.getpid()}.tmp.npz")
    np.savez(tmp, **arrays)
    tmp.replace(path)


def build(gpkg):
    import sqlite3

    import h3
    import h3ronpy
    import h3ronpy.vector as hv
    import pyarrow as pa
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    arr = lambda x: np.asarray(pa.array(x))
    rows = sqlite3.connect(gpkg).execute("select h3, population from population").fetchall()
    H, P = np.array([int(a, 16) for a, _ in rows], np.uint64), np.array([b for _, b in rows], np.float32)
    o = np.argsort(H)
    H, P = H[o], P[o]
    C = [dict(name=c["name"], rings=c["rings"]) for c in earth.countries("10m")]
    sf = earth._read("ne_10m_admin_0_countries")                   # earth.py leaves out the parts of France overseas
    for q in sf.iterShapeRecords():
        if q.record["ISO_A2_EH"] == "FR" and q.record["NAME_LONG"] == "France":
            pts, parts = np.array(q.shape.points), list(q.shape.parts) + [len(q.shape.points)]
            C.append(dict(name="France overseas", rings=[r for a, b in zip(parts, parts[1:]) if not ((r := pts[a:b])[:, 0].mean() > -10 and r[:, 1].mean() > 38)]))
    names = [c["name"] for c in C]
    got = [cells_of(p) if (p := pieces(c["rings"])) else np.empty(0, np.uint64) for c in C]
    u, ix = np.unique(np.concatenate(got), return_index=True)
    who = np.concatenate([np.full(len(g), i, np.int16) for i, g in enumerate(got)])[ix]
    inside = np.isin(H, u, assume_unique=True)
    extra = H[~inside]                                             # shore hexagons whose centre is in the sea
    near = np.full(len(extra), -1, np.int16)
    for i, c in enumerate(extra):
        for k in (1, 2, 3, 4, 6):
            hit = [who[j] for n in h3.grid_ring(h3.int_to_str(int(c)), k) if (j := np.searchsorted(u, np.uint64(h3.str_to_int(n)))) < len(u) and u[j] == h3.str_to_int(n)]
            if hit:
                near[i] = hit[0]
                break
    cell = np.r_[u, extra]
    who, land = np.r_[who, near], np.r_[np.ones(len(u), bool), np.zeros(len(extra), bool)]
    o = np.argsort(cell)
    cell, who, land = cell[o], who[o], land[o]
    pop = np.zeros(len(cell), np.float32)
    pop[np.searchsorted(cell, H)] = P
    area = arr(h3ronpy.cells_area_km2(pa.array(cell))).astype(np.float32)
    c = hv.cells_to_coordinates(pa.array(cell))
    lat, lon = arr(c.column("lat")).astype(np.float32), arr(c.column("lng")).astype(np.float32)
    a, b = np.radians(lat.astype(float)), np.radians(lon.astype(float))
    X = np.stack([np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)], 1)
    home = pop >= 1
    far = np.zeros(len(cell), np.float32)                          # km to the nearest hexagon with (or without) people; + = nobody lives here
    far[~home] = 2 * np.arcsin(cKDTree(X[home]).query(X[~home], workers=2)[0] / 2) * RKM
    far[home] = -2 * np.arcsin(cKDTree(X[~home]).query(X[home], workers=2)[0] / 2) * RKM
    v = cell[home]                                                 # islands: inhabited hexagons that touch
    ring = pa.array(h3ronpy.grid_disk(pa.array(v), 1, flatten=False))
    src, val = np.repeat(np.arange(len(v)), np.diff(np.asarray(ring.offsets))), np.asarray(ring.values)
    j = np.searchsorted(v, val)
    j[j == len(v)] = 0
    ok = v[j] == val
    n, lab = connected_components(coo_matrix((np.ones(ok.sum(), np.int8), (src[ok], j[ok])), shape=(len(v), len(v))).tocsr(), directed=False)
    order = np.argsort(np.argsort(-np.bincount(lab, area[home])))
    isl = np.zeros(len(cell), np.int32)
    isl[home] = order[lab] + 1
    FOLDER.mkdir(parents=True, exist_ok=True)
    _save(FOLDER / "cells.npz", cell=cell, who=who, land=land, pop=pop, area=area, lat=lat, lon=lon, far=far, isl=isl)
    json.dump(names, open(FOLDER / "names.json", "w"))
    print(len(cell), "hexagons,", int(home.sum()), "with people,", n, "islands")


@lru_cache(maxsize=1)
def cells():
    z = np.load(FOLDER / "cells.npz")
    return {k: z[k] for k in z.files}


def lookup(lon, lat):
    """Index into cells() for every point (-1 = open sea)."""
    import h3ronpy.vector as hv
    import pyarrow as pa
    c = cells()["cell"]
    q = np.asarray(pa.array(hv.coordinates_to_cells(pa.array(lat.astype(np.float64)), pa.array(lon.astype(np.float64)), 6))).astype(np.uint64)
    j = np.searchsorted(c, q)
    j[j == len(c)] = 0
    return np.where(c[j] == q, j, -1).astype(np.int32)


# ------------------------------------------------------------------ textures
HOLLOWS = ((25, 28, 31, 31.6), (35.1, 30.6, 35.9, 33.2), (87.5, 42, 91, 43.6), (39.8, 11, 42.2, 15), (-117.6, 35.4, -116.0, 37.2), (6.5, 33, 9, 35), (-116.6, 32.3, -115, 33.8), (46, 45, 53, 49))   # dry land below the sea


def dry(elev, ids, lon, lat):
    """True where there is land: above the sea, or inside a country and not in open water."""
    g = (elev > 0) | ((ids > 0) & (elev > -60))
    for w, s, e, n in HOLLOWS:
        x, y = np.nonzero((lon >= w) & (lon <= e))[0], np.nonzero((lat >= s) & (lat <= n))[0]
        if len(x) and len(y):
            q = np.s_[y[0]:y[-1] + 1, x[0]:x[-1] + 1]
            g[q] |= ids[q] > 0
    return g


@lru_cache(maxsize=1)
def world():
    """(elev, light, far, people) per pixel of an 8192 x 4096 map, plus the island and country codes."""
    path = FOLDER / "world4.npz"
    w = earth.World()
    H, W = w.elev.shape
    if not path.exists():
        lon, lat = -180 + (np.arange(W) + 0.5) / W * 360, 90 - (np.arange(H) + 0.5) / H * 180
        idx = np.concatenate([lookup(np.tile(lon, 512), np.repeat(lat[i:i + 512], W)) for i in range(0, H, 512)]).reshape(H, W)
        c = cells()
        ground = dry(w.elev, w.ids, lon, lat)
        # shore pixels outside every hexagon take the nearest one
        miss = (idx < 0).astype(np.uint8)
        _, lab = cv2.distanceTransformWithLabels(miss, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        ys, xs = np.nonzero(miss == 0)
        idx = np.where(miss, idx[ys, xs][lab - 1], idx)
        far = np.where(ground, c["far"][idx], 0).astype(np.float32)
        far[ground] = cv2.GaussianBlur(np.where(ground, far, 4), (0, 0), 0.7)[ground]
        rho = c["pop"] / c["area"]
        people = np.where(rho > 0, np.maximum(np.log10(np.maximum(rho, 1e-3)) * 1000, 0), -400).astype(np.float32)[idx]
        people[~ground] = -400
        isl = np.minimum(c["isl"][idx], 255).astype(np.uint8)
        isl[~ground] = 0
        _save(path, far=far, people=people, isl=isl, ground=ground)
    z = np.load(path)
    return w, z["far"], z["people"], z["isl"], z["ground"]


@njit(fastmath=True, inline="always")
def rebuilt(elev, ground, far, front, flip, cap):
    """The new height of one spot when everything further than `front` km from people has sunk (flip = the reverse)."""
    if not ground:
        return min(elev, -1.0)
    d = (-far if flip else far) - front
    if d > 0:
        return -min(4.0 + 9.0 * d, 330.0)
    return max(min(max(elev, 6.0), 22.0 - cap * d), 3.0)


@njit(parallel=True, fastmath=True, cache=True)
def _sphere(tex, isl, W, H, cx, cy, rad, dist, M, out, I, rim):
    """Like earth._sphere, with any number of channels in the map."""
    TH, TW, N = tex.shape
    f = rad * math.sqrt(dist * dist - 1)
    for j in prange(H):
        for i in range(W):
            u, v = (i + 0.5 - cx) / f, (j + 0.5 - cy) / f
            n = 1.0 / math.sqrt(u * u + v * v + 1)
            dx, dy, dz = u * n, -v * n, -n
            b = dist * dz
            disc = b * b - (dist * dist - 1)
            out[j, i, 0], rim[j, i] = -32000, 0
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
            tx = (earth.atan2(gy, gx) / (2 * math.pi) + 0.5) * TW - 0.5
            ty = min(max((0.5 - earth.atan2(gz, math.sqrt(gx * gx + gy * gy)) / math.pi) * TH - 0.5, 0.0), TH - 2.0)
            ix, iy = int(math.floor(tx)), int(ty)
            fx, fy = tx - ix, ty - iy
            i0, i1 = ix % TW, (ix + 1) % TW
            for k in range(N):
                out[j, i, k] = (tex[iy, i0, k] * (1 - fx) + tex[iy, i1, k] * fx) * (1 - fy) + (tex[iy + 1, i0, k] * (1 - fx) + tex[iy + 1, i1, k] * fx) * fy
            out[j, i, 1] *= 0.40 + 0.75 * max(0.0, -0.42 * x + 0.40 * y + 0.81 * z)
            I[j, i] = isl[int(ty + 0.5), int(math.floor(tx + 0.5)) % TW]
            rim[j, i] = 0.55 * math.exp(-(1 - r) * 16) if r > 0.5 else 0.0


# ------------------------------------------------------------------ painting
@njit(parallel=True, fastmath=True, cache=True)
def _paint(tex, isl, fog, front, flip, cap, gold, quiet, glow, land, new, old, warm, sky, out):
    """tex = elev, light, far, people. gold = how strongly crowded places shine, quiet = how grey the empty places are, glow = strength per island code."""
    H, W = fog.shape
    for y in prange(H):
        for x in range(W):
            e = tex[y, x, 0]
            if e < -20000:
                out[y, x, 0], out[y, x, 1], out[y, x, 2], out[y, x, 3] = np.uint8(sky[0]), np.uint8(sky[1]), np.uint8(sky[2]), 255
                continue
            s, far, people = tex[y, x, 1], tex[y, x, 2], tex[y, x, 3]
            ground = e > 0 or far != 0
            if not ground:
                a = old[min(int(max(-e, 0)), 11199)]
                k = 0.88 + 0.8 * (s - 0.52) * math.exp(e / 5000.0)
                r0, r1, r2 = a[0] * k, a[1] * k, a[2] * k
            else:
                d = (-far if flip else far) - front
                if d > 0:
                    z = min(4.0 + 9.0 * d, 330.0)
                    a = new[int(z)]
                    k = 0.92 + 0.42 * (s - 0.52)
                    f = 0.55 * math.exp(-(d / 2.2) ** 2)
                    r0, r1, r2 = a[0] * k * (1 - f) + 236 * f, a[1] * k * (1 - f) + 250 * f, a[2] * k * (1 - f) + 246 * f
                else:
                    a = land[min(int(max(min(max(e, 6.0), 22.0 - cap * d), 0.0)), 8999)]
                    k = 0.30 + 1.0 * s
                    r0, r1, r2 = a[0], a[1], a[2]
                    empty = far > 0
                    q = quiet if empty != flip else 0.0
                    if q > 0:
                        m = 0.30 * r0 + 0.52 * r1 + 0.18 * r2
                        r0, r1, r2 = r0 * (1 - q) + (m * 0.50 + 18) * q, r1 * (1 - q) + (m * 0.52 + 22) * q, r2 * (1 - q) + (m * 0.58 + 34) * q
                    if gold > 0 and people > 1500:
                        w = min((people - 1500) / 2400.0, 1.0) * gold
                        r0, r1, r2 = r0 * (1 - w) + warm[0] * w, r1 * (1 - w) + warm[1] * w, r2 * (1 - w) + warm[2] * w
                        k += 0.35 * w
                    g = glow[isl[y, x]]
                    if g > 0:
                        r0, r1, r2 = r0 * (1 - g) + 182 * g, r1 * (1 - g) + 236 * g, r2 * (1 - g) + 106 * g
                        k += 0.15 * g
                    r0, r1, r2 = r0 * k, r1 * k, r2 * k
            g = fog[y, x]
            out[y, x, 0] = np.uint8(min(max(r0 * (1 - g) + sky[0] * g, 0), 255))
            out[y, x, 1] = np.uint8(min(max(r1 * (1 - g) + sky[1] * g, 0), 255))
            out[y, x, 2] = np.uint8(min(max(r2 * (1 - g) + sky[2] * g, 0), 255))
            out[y, x, 3] = 255


def paint(tex, isl, fog, front=0.0, flip=False, cap=38.0, gold=0.55, quiet=0.0, glow=None, sky=SKY):
    g = np.zeros(256, np.float32)
    for k, v in (glow or {}).items():
        g[k] = v
    img = np.empty(fog.shape + (4,), np.uint8)
    _paint(tex, isl, fog, float(front), bool(flip), float(cap), float(gold), float(quiet), g, LAND, NEW, OLD, GOLD, sky, img)
    return img


@lru_cache(maxsize=1)
def pack():
    w, far, people, isl, ground = world()
    far = np.where(ground & (far == 0), 0.01, far)                 # zero is kept for the sea
    return np.stack([np.where(ground, np.maximum(w.elev, 1), np.minimum(w.elev, -1)), w.light, np.where(ground, far, 0), people], -1).astype(np.float32), isl


# ------------------------------------------------------------------ a piece of terrain
@njit(parallel=True, fastmath=True, cache=True)
def _shape(tex, front, flip, cap, k, h, hm):
    """Heights in map pixels for this moment of the flood, and the coarse maximum the ray marcher skips with."""
    MH, MW = h.shape
    for y in prange(MH):
        for x in range(MW):
            h[y, x] = rebuilt(tex[y, x, 0], tex[y, x, 2] != 0, tex[y, x, 2], front, flip, cap) * k
    CH, CW = hm.shape
    for a in prange(CH):
        for b in range(CW):
            m = -1e9
            for y in range(max(0, a * 8 - 8), min(MH, a * 8 + 16)):
                for x in range(max(0, b * 8 - 8), min(MW, b * 8 + 16)):
                    if h[y, x] > m:
                        m = h[y, x]
            hm[a, b] = m


@njit(parallel=True, fastmath=True, cache=True)
def _march(h, hm, tex, isl, W, H, pos, R, focal, top, maxd, fog0, fog1, out, I, F):
    """earth._march, returning every channel of the map."""
    MH, MW = h.shape
    N = tex.shape[2]
    for j in prange(H):
        for i in range(W):
            u, v = (i + 0.5 - W / 2) / focal, (j + 0.5 - H / 2) / focal
            dx = R[0, 0] * u + R[0, 1] * v + R[0, 2]
            dy = R[1, 0] * u + R[1, 1] * v + R[1, 2]
            dz = R[2, 0] * u + R[2, 1] * v + R[2, 2]
            out[j, i, 0], F[j, i] = -32000, 0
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
                if x < 1 or y < 1 or x >= MW - 2 or y >= MH - 2 or pos[2] + dz * m > earth._bil(h, x, y):
                    lo = m
                else:
                    hi = m
            x, y = pos[0] + dx * hi, pos[1] + dy * hi
            if x < 1 or y < 1 or x >= MW - 2 or y >= MH - 2:
                continue
            ix, iy = int(x), int(y)
            fx, fy = x - ix, y - iy
            for k in range(N):
                out[j, i, k] = (tex[iy, ix, k] * (1 - fx) + tex[iy, ix + 1, k] * fx) * (1 - fy) + (tex[iy + 1, ix, k] * (1 - fx) + tex[iy + 1, ix + 1, k] * fx) * fy
            I[j, i] = isl[int(y + 0.5), int(x + 0.5)]
            f = (hi - fog0) / (fog1 - fog0)
            F[j, i] = 0 if f < 0 else 1 if f > 1 else f * f * (3 - 2 * f)


class Ground:
    """Real terrain with the hexagons laid over it. mode "flood" sinks the empty ones, mode "people" makes height mean people."""

    def __init__(self, spec, mode="flood"):
        a, opt = spec
        self.r = r = earth.Region(*a, **opt)
        H, W = r.elev.shape
        lon = (r.tx * 256 + np.arange(W) + 0.5) / r.size_px * 360 - 180
        y = (r.ty * 256 + np.arange(H) + 0.5) / r.size_px
        lat = np.degrees(np.arctan(np.sinh(math.pi * (1 - 2 * y))))
        path = FOLDER / f"region-{hashlib.sha1(json.dumps([a[:5], 9]).encode()).hexdigest()[:14]}.npz"
        if not path.exists():
            c = cells()
            wrap = (lon + 180) % 360 - 180
            idx = np.concatenate([lookup(np.tile(wrap, len(q)), np.repeat(q, W)) for q in np.array_split(lat, max(1, H // 256))]).reshape(H, W)
            ground = dry(r.elev, r.ids, wrap, lat)
            miss = (idx < 0).astype(np.uint8)
            if miss.any():
                _, lab = cv2.distanceTransformWithLabels(miss, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
                ys, xs = np.nonzero(miss == 0)
                idx = np.where(miss, idx[ys, xs][lab - 1], idx)
            cell = c["far"][idx]
            km = (40075.016686 / r.size_px * np.cos(np.radians(lat)))[:, None].astype(np.float32)
            home = cell <= 0
            d_out = np.minimum(cv2.distanceTransform((~home).astype(np.uint8), cv2.DIST_L2, 5) * km, np.maximum(cell, 0))
            d_in = np.minimum(cv2.distanceTransform(home.astype(np.uint8), cv2.DIST_L2, 5) * km, np.maximum(-cell, 0))
            far = np.where(home, np.minimum(-d_in, -0.02), np.maximum(d_out, 0.02))
            rho = c["pop"] / c["area"]
            people = np.where(rho > 0, np.maximum(np.log10(np.maximum(rho, 1e-3)) * 1000, 0), -400).astype(np.float32)[idx]
            isl = np.minimum(c["isl"][idx], 255).astype(np.uint8)
            _save(path, far=np.where(ground, far, 0).astype(np.float32), people=np.where(ground, people, -400).astype(np.float32), isl=np.where(ground, isl, 0).astype(np.uint8))
        z = np.load(path)
        far, self.isl, self.mode = z["far"], z["isl"], mode
        ground = far != 0
        elev = np.where(ground, np.maximum(r.elev, 1), np.minimum(r.elev, -1)).astype(np.float32)
        light, people = r.light, z["people"]
        if mode == "people":
            import relief
            soft = cv2.GaussianBlur(np.where(ground, np.maximum(people, 0), 0), (0, 0), 1.1)
            light = relief.shade(soft / r.mpp * r.ex, shadow_steps=60).astype(np.float32)
            people = np.where(ground, np.where(people < 0, -400, soft), -400)
        self.tex = np.stack([elev, light, far, people], -1).astype(np.float32)
        self.h, self.hm = np.empty((H, W), np.float32), np.empty((H // 8 + 1, W // 8 + 1), np.float32)
        r.h = self.h
        self.key = None

    def shape(self, front, flip, cap):
        if self.key != (front, flip, cap):
            _shape(self.tex, float(front), flip, float(cap), self.r.ex / self.r.mpp, self.h, self.hm)
            self.key = (front, flip, cap)

    def shape_people(self):
        if self.key != "people":
            t = self.tex.copy()
            t[..., 0], t[..., 2] = np.where(t[..., 2] != 0, np.maximum(t[..., 3], 1), t[..., 0]), np.where(t[..., 2] != 0, -1e6, 0)
            _shape(t, 0.0, False, 1.0, self.r.ex / self.r.mpp, self.h, self.hm)
            self.key = "people"

    def frame(self, cam, fog):
        W, H = cam["size"]
        out, I, F = np.empty((H, W, 4), np.float32), np.zeros((H, W), np.uint8), np.zeros((H, W), np.float32)
        _march(self.h, self.hm, self.tex, self.isl, W, H, cam["pos"], cam["R"], cam["focal"], float(self.hm.max()) + 1, cam["dist"] * 7, cam["dist"] * fog[0], cam["dist"] * fog[1], out, I, F)
        return out, I, F


_grounds = {}


def ground(spec, mode="flood"):
    key = str(spec) + mode
    if key not in _grounds:
        while len(_grounds) > 1:
            _grounds.pop(next(iter(_grounds)))
        _grounds[key] = Ground(spec, mode)
    return _grounds[key]


def _finish(ctx, img, size, vignette, project):
    if size != ctx.px:
        img = cv2.resize(img, ctx.px, interpolation=cv2.INTER_CUBIC)
    ctx.img, ctx._pen = np.ascontiguousarray(grade(np.ascontiguousarray(img), vignette)), None
    s = ctx.W / size[0]
    ctx._proj = lambda lon, lat, m=None: project(lon, lat, m) * s


def fly(ctx, spec, *keys, front=0.0, flip=False, cap=38.0, gold=0.55, quiet=0.0, glow=None, q=0.8, fog=(1.5, 3.4), vignette=0.2):
    """3D flight. front = km from the nearest person beyond which the land has already sunk (0 = everything empty is gone)."""
    g = ground(spec)
    c = dict(track(ctx.bt, list(keys)))
    w = math.exp(c.pop("lw"))
    k = q if ctx.k >= 0.6 else 1.0
    size = (round(ctx.px[0] * k), round(ctx.px[1] * k))
    v = g.r.camera(size, c["lon"], c["lat"], w, c["pitch"], c["yaw"])
    g.shape(round(float(front), 2), flip, cap)
    tex, I, F = g.frame(v, fog)
    _finish(ctx, paint(tex, I, F, front, flip, cap, gold, quiet, glow), size, vignette, lambda lon, lat, m=None: g.r.project(v, lon, lat, m))
    return g


def _globe(ctx, tex, codes, keys, painter):
    g, c = ctx.film.base("globe"), track(ctx.bt, list(keys))
    q = 0.75 if c["r"] > 1.25 and ctx.k > 0.6 else 1.0
    W, H = round(ctx.px[0] * q), round(ctx.px[1] * q)
    v = g.camera((W, H), c["lon"], c["lat"], c["r"] * min(W, H), (c.get("cx", 0.5) * W, c.get("cy", 0.5) * H), roll=c.get("roll", 0.0))
    out, I, rim = np.empty((H, W, tex.shape[2]), np.float32), np.zeros((H, W), np.uint8), np.empty((H, W), np.float32)
    _sphere(tex, codes, W, H, v["center"][0], v["center"][1], v["rad"], v["dist"], v["M"], out, I, rim)
    img = painter(out, I, np.zeros((H, W), np.float32))
    rng = np.random.default_rng(7)
    sx, sy = rng.integers(1, W - 1, 420), rng.integers(1, H - 1, 420)
    keep = out[sy, sx, 0] < -20000
    img[sy[keep], sx[keep], :3] = (rng.random(420)[keep, None] ** 2.2 * 190 + 30).astype(np.uint8)
    earth._air(img, rim, g.air)
    _finish(ctx, img, (W, H), 0.12, lambda lon, lat, m=None: g.project(v, lon, lat))
    ctx._view = v
    ctx._globe = dict(x=c.get("cx", 0.5) * ctx.W, y=c.get("cy", 0.5) * ctx.H, r=c["r"] * min(ctx.W, ctx.H))


def globe(ctx, *keys, front=0.0, flip=False, gold=0.55, quiet=0.0, glow=None):
    tex, isl = pack()
    _globe(ctx, tex, isl, keys, lambda t, i, f: paint(t, i, f, front, flip, 60.0, gold, quiet, glow))


# ------------------------------------------------------------------ mountains of people
@njit(parallel=True, fastmath=True, cache=True)
def _paint_people(tex, fog, level, mix, peak, land, new, old, sky, out):
    """tex = elev, light, far, people. The water stands at `level` = 1000 x log10(people per km2). mix 0..1 fades from the real land colours."""
    H, W = fog.shape
    for y in prange(H):
        for x in range(W):
            e = tex[y, x, 0]
            if e < -20000:
                out[y, x, 0], out[y, x, 1], out[y, x, 2], out[y, x, 3] = np.uint8(sky[0]), np.uint8(sky[1]), np.uint8(sky[2]), 255
                continue
            s, v = tex[y, x, 1], tex[y, x, 3]
            if tex[y, x, 2] == 0:
                a = old[min(int(max(-e, 0)), 11199)]
                k = 0.88 + 0.5 * (s - 0.52) * math.exp(e / 5000.0)
                r0, r1, r2 = a[0] * k, a[1] * k, a[2] * k
            elif v >= max(level, 1.0):
                a, b = peak[min(int(v), 8999)], land[min(int(max(e, 0)), 8999)]
                k = 0.34 + 1.05 * s
                f = 0.45 * math.exp(-((v - level) / 60.0) ** 2) if level > 1 else 0.0
                r0, r1, r2 = (a[0] * mix + b[0] * (1 - mix)) * k * (1 - f) + 236 * f, (a[1] * mix + b[1] * (1 - mix)) * k * (1 - f) + 250 * f, (a[2] * mix + b[2] * (1 - mix)) * k * (1 - f) + 246 * f
            else:
                a = new[int(min(max((level - max(v, -200.0)) / 7.0, 0.0), 330.0))]
                k = 0.92 + 0.30 * (s - 0.52)
                r0, r1, r2 = a[0] * k, a[1] * k, a[2] * k
            g = fog[y, x]
            out[y, x, 0] = np.uint8(min(max(r0 * (1 - g) + sky[0] * g, 0), 255))
            out[y, x, 1] = np.uint8(min(max(r1 * (1 - g) + sky[1] * g, 0), 255))
            out[y, x, 2] = np.uint8(min(max(r2 * (1 - g) + sky[2] * g, 0), 255))
            out[y, x, 3] = 255


def height(people):
    """People per km2 -> level on the people map."""
    return 1000 * math.log10(max(people, 1.0))


@lru_cache(maxsize=1)
def pack_people():
    import relief
    tex, isl = pack()
    path = FOLDER / "people4.npz"
    if not path.exists():
        up = np.maximum(tex[..., 3], 0)
        soft = cv2.GaussianBlur(up, (0, 0), 0.9)
        light = relief.shade(soft / 4892 * 60, shadow_steps=36).astype(np.float32)
        _save(path, soft=soft, light=light)
    z = np.load(path)
    land = tex[..., 2] != 0
    v = np.where(land, np.where(tex[..., 3] < 0, -400, z["soft"]), -400)
    return np.stack([tex[..., 0], np.where(land, z["light"], tex[..., 1]), tex[..., 2], v], -1).astype(np.float32), isl


def globe_people(ctx, *keys, minimum=1.0, mix=1.0):
    tex, isl = pack_people()

    def painter(t, i, f):
        img = np.empty(f.shape + (4,), np.uint8)
        _paint_people(t, f, height(minimum) if minimum > 1 else 0.0, float(mix), PEAK, LAND, NEW, OLD, SKY, img)
        return img
    _globe(ctx, tex, isl, keys, painter)


def fly_people(ctx, spec, *keys, minimum=1.0, q=0.8, fog=(1.5, 3.4), vignette=0.2):
    g = ground(spec, "people")
    c = dict(track(ctx.bt, list(keys)))
    w = math.exp(c.pop("lw"))
    k = q if ctx.k >= 0.6 else 1.0
    size = (round(ctx.px[0] * k), round(ctx.px[1] * k))
    v = g.r.camera(size, c["lon"], c["lat"], w, c["pitch"], c["yaw"])
    g.shape_people()
    tex, I, F = g.frame(v, fog)
    img = np.empty(F.shape + (4,), np.uint8)
    _paint_people(tex, F, height(minimum) if minimum > 1 else 0.0, 1.0, PEAK, LAND, NEW, OLD, SKY, img)
    _finish(ctx, img, size, vignette, lambda lon, lat, m=None: g.r.project(v, lon, lat, m))
    return g


# ------------------------------------------------------------------ the numbers on screen
def walk(a, b):
    """Shortest dry walk between two places (lon, lat) over inhabited hexagons: (km, points) or None."""
    import h3ronpy
    import pyarrow as pa
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    c = cells()
    i, j = (int(lookup(np.array([q[0]]), np.array([q[1]]))[0]) for q in (a, b))
    if c["isl"][i] != c["isl"][j] or c["isl"][i] == 0:
        return None
    k = np.nonzero(c["isl"] == c["isl"][i])[0]
    v = c["cell"][k]
    ring = pa.array(h3ronpy.grid_disk(pa.array(v), 1, flatten=False))
    src, val = np.repeat(np.arange(len(v)), np.diff(np.asarray(ring.offsets))), np.asarray(ring.values)
    d = np.searchsorted(v, val)
    d[d == len(v)] = 0
    ok = (v[d] == val) & (d != src)
    src, d = src[ok], d[ok]
    la, lo = np.radians(c["lat"][k].astype(float)), np.radians(c["lon"][k].astype(float))
    X = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], 1)
    km = 2 * np.arcsin(np.linalg.norm(X[src] - X[d], axis=1) / 2) * RKM
    s, t = int(np.searchsorted(k, i)), int(np.searchsorted(k, j))
    dist, prev = dijkstra(coo_matrix((km, (src, d)), shape=(len(v), len(v))).tocsr(), indices=s, return_predecessors=True)
    path = [t]
    while path[-1] != s:
        path.append(int(prev[path[-1]]))
    P = np.stack([c["lon"][k][path[::-1]], c["lat"][k][path[::-1]]], 1).astype(float)
    import shapely.geometry as sg
    return float(dist[t]), [[round(x, 2), round(y, 2)] for x, y in sg.LineString(P).simplify(0.08).coords]


def numbers():
    """Everything the film counts -> data/empty.json."""
    c, names = cells(), json.load(open(FOLDER / "names.json"))
    who, pop, area, far, land = c["who"], c["pop"], c["area"], c["far"], c["land"]
    code = {"France overseas": "-", **{x["name"]: x["a2"] for x in earth.countries("10m")}}
    home, rho, A = pop >= 1, pop / area, float(area[land].sum())
    front = [[k, round(1 - float(area[land & ~home & (far > k)].sum()) / A, 4)] for k in list(range(0, 41, 2)) + list(range(45, 101, 5)) + list(range(110, 301, 10)) + list(range(350, 1501, 50))]
    rows = json.load(open(HERE / "data" / "reach.json"))
    top = {}                                                       # most crowded hexagon per country
    a2 = [code[n] for n in names]
    small = {a2[i] for i in np.unique(who[who >= 0]) if area[who == i].sum() < 400}
    for i in np.unique(who[home & (who >= 0)]):
        top[a2[i]] = max(top.get(a2[i], 0), float(rho[(who == i) & home].max()))
    for r in rows:
        if r["code"] not in top or r["code"] in small:
            j = lookup(np.array([r["lon"]]), np.array([r["lat"]]))[0]
            top[r["code"]] = max(top.get(r["code"], 0), float(rho[j]) if j >= 0 else 0)
    peak = np.array([top[r["code"]] for r in rows])
    bar = []
    for d in [0] + [round(10 ** (k / 20), 2) for k in range(0, 94)]:
        m = home & (rho >= d)
        bar.append([d, round(float(area[m & land].sum()) / A, 5), round(float(pop[m].sum() / pop.sum()), 4), int((peak >= max(d, 1e-6)).sum())])
    kept, full = np.bincount(who[land], area[land] * home[land], len(names)), np.bincount(who[land], area[land], len(names))
    rank = [[a2[i], names[i], round(float(full[i])), round(float(kept[i]))] for i in np.argsort(-full) if full[i] > 1e6 and names[i] != "Antarctica"]
    share = []
    for r in rows:
        m = np.isin(who, [i for i, k in enumerate(a2) if k == r["code"]])
        if not m.any():                                            # Vatican City: smaller than its hexagon
            m[lookup(np.array([r["lon"]]), np.array([r["lat"]]))[0]] = True
        on = m & land
        lost = int((on & ~home).sum())
        share.append([r["code"], 100 if lost == 0 else min(99, round(100 * float(area[on & home].sum() / area[on].sum())))])
        assert lost or home[m].any(), r["name"]
    share.sort(key=lambda q: q[1])
    top26 = [[round(float(c["lon"][i]), 3), round(float(c["lat"][i]), 3), round(float(rho[i]))] for i in np.nonzero(rho >= 40000)[0]]
    far_walk = walk((-9.14, 38.72), (121.47, 31.23))               # Lisbon to Shanghai
    json.dump(dict(walk=dict(km=round(far_walk[0]), path=far_walk[1]), front=front, bar=bar, rank=rank, share=share, peaks=top26, islands=int(c["isl"].max()), hexagons=int(land.sum()), homes=int((land & home).sum())), open(HERE / "data" / "empty.json", "w"), separators=(",", ":"))
    return data.cache_clear()


@lru_cache(maxsize=1)
def data():
    return json.load(open(HERE / "data" / "empty.json"))


def land_left(front):
    """Share of all land that is still dry when everything further than `front` km from a person has sunk."""
    f = np.array(data()["front"])
    return float(np.interp(front, f[:, 0], f[:, 1]))


def water(u):
    """How far the flood has come when u of the way through: the front that makes the land disappear at an even pace."""
    if u >= 1:
        return 0.0
    f = np.array(data()["front"])[::-1]                            # far to near, land left falls
    end = f[-1, 1]
    return float(np.interp(-(1 - clamp(u) * (1 - end)), -f[:, 1], f[:, 0]))


def at_bar(density):
    """(land left, people left, countries left) when only places with at least this many people per km2 stay."""
    b = np.array(data()["bar"][1:])
    x = math.log10(max(density, 1.0))
    return tuple(float(np.interp(x, np.log10(b[:, 0]), b[:, k])) for k in (1, 2, 3))


@lru_cache(maxsize=8)
def hexagons(w, s, e, n):
    """Corners (count, 7, 2), people and distance of every hexagon in a box."""
    import h3
    c = cells()
    i = np.nonzero((c["lon"] > w) & (c["lon"] < e) & (c["lat"] > s) & (c["lat"] < n))[0]
    ring = []
    for q in c["cell"][i]:
        b = h3.cell_to_boundary(h3.int_to_str(int(q)))
        b = list(b)[:6] if len(b) == 6 else [b[round(k * len(b) / 6) % len(b)] for k in range(6)]
        ring.append([(x, y) for y, x in b + b[:1]])
    return np.array(ring), c["pop"][i], c["far"][i], np.stack([c["lon"][i], c["lat"][i]], 1)


def net(ctx, box, a=1.0, color=WHITE, w=2.0, keep=None):
    """Hexagon outlines lying on the ground."""
    if a <= 0:
        return
    ring, pop, far, _ = hexagons(*box)
    if keep is not None:
        ring = ring[keep(pop, far)]
    if len(ring):
        p = ctx._proj(ring[..., 0].ravel(), ring[..., 1].ravel(), None).reshape(-1, 7, 2)
        off = (np.nanmax(p[..., 0], 1) < -20) | (np.nanmin(p[..., 0], 1) > ctx.W + 20) | (np.nanmax(p[..., 1], 1) < -20) | (np.nanmin(p[..., 1], 1) > ctx.H + 20)
        p = p[~off & np.isfinite(p).all((1, 2))]
        ctx.pen.line(np.concatenate([p, np.full((len(p), 1, 2), np.nan)], 1).reshape(-1, 2), color, w, a)


def above(ctx, lon, lat, h):
    """Screen position of a point h globe radii above the ground (NaN on the far side)."""
    v = ctx._view
    a, b = math.radians(lon), math.radians(lat)
    g = np.array([math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)]) @ v["M"]
    if g[2] < 1 / v["dist"]:
        return None
    g = g * (1 + h)
    f = v["rad"] * math.sqrt(v["dist"] ** 2 - 1)
    k = ctx.W / v["size"][0]
    return (v["center"][0] + f * g[0] / (v["dist"] - g[2])) * k, (v["center"][1] - f * g[1] / (v["dist"] - g[2])) * k


def counter(ctx, share, a=1.0, label="LAND LEFT", wet=True, y=0):
    """Top left: how much land is still dry, and how many people got their feet wet."""
    p, x = ctx.pen, 64
    p.side(0, 640, 0.72 * a, 0)
    p.shade(0, 250, 0.45 * a, 0)
    p.text(label, x + 2, 72 + y, 34, WHITE, TEXT, a=a * 0.95, shadow=0.95, spacing=1.4)
    p.text(f"{share * 100:.0f}%", x, 196 + y, 150, WHITE, HEAD, a=a, shadow=0.85)
    p.rect(x + 2, 222 + y, 330, 14, WHITE, 0.25 * a, 7)
    p.rect(x + 2, 222 + y, 330 * clamp(share), 14, "#B6C46B", a, 7)
    if wet:
        p.text("PEOPLE WHO GOT WET", x + 2, 300 + y, 34, WHITE, TEXT, a=a * 0.95, shadow=0.95, spacing=1.4)
        p.text("0", x, 424 + y, 150, YELLOW, HEAD, a=a, shadow=0.85)


def raised(ctx, density, a=1.0, countries=0.0):
    """Top left: the bar of people per km2, the land above it, the people on that land."""
    p, x = ctx.pen, 64
    land, people, n = at_bar(density)
    p.side(0, 700, 0.78 * a, 0)
    p.text("ONLY PLACES WITH AT LEAST", x + 2, 72, 34, WHITE, TEXT, a=a * 0.95, shadow=0.95, spacing=1.2)
    d = density if density < 100 else round(density, -1) if density < 1000 else round(density, -2) if density < 10000 else round(density, -3)
    w = p.text(f"{d:,.0f}", x, 196, 150, ORANGE, HEAD, a=a, shadow=0.85)
    p.text("PEOPLE", x + w + 20, 142, 40, SAND, TEXT, a=a, shadow=0.95)
    p.text("PER KM²", x + w + 20, 186, 40, SAND, TEXT, a=a, shadow=0.95)
    dec = 0 if land > 0.0995 else 1 if land > 0.00095 else 3
    for i, (label, v, txt, color) in enumerate((("LAND LEFT", land, f"{land * 100:.{dec}f}%", "#B6C46B"), ("PEOPLE STILL DRY", people, f"{people * 100:.0f}%", YELLOW))):
        yy = 290 + i * 190
        p.text(label, x + 2, yy, 34, WHITE, TEXT, a=a * 0.95, shadow=0.95, spacing=1.2)
        p.text(txt, x, yy + 100, 112, WHITE, HEAD, a=a, shadow=0.85)
        p.rect(x + 2, yy + 122, 360, 14, WHITE, 0.25 * a, 7)
        p.rect(x + 2, yy + 122, max(360 * clamp(v), 3), 14, color, a, 7)
    if countries > 0:
        p.text("COUNTRIES LEFT", x + 2, 670, 34, WHITE, TEXT, a=a * countries, shadow=0.95, spacing=1.2)
        p.text(f"{n:.0f}", x, 770, 112, WHITE, HEAD, a=a * countries, shadow=0.85)


def honeycomb(ctx, sink, order, a=1.0, rows=8, unit=1e5, top=96, step=98, x0=330, cols=57):
    """The biggest countries as strips of hexagons (one = 100,000 km2). sink 0..1 floods the empty ones, order 0..1 re-sorts the strips."""
    p = ctx.pen
    R = data()["rank"]
    was = sorted(range(len(R)), key=lambda i: -R[i][2])
    now = sorted(range(len(R)), key=lambda i: -R[i][3])
    r = 13.4
    dx, dy = r * math.sqrt(3), r * 1.5
    ang = np.radians(np.arange(6) * 60 + 30)
    unit_hex = np.stack([np.cos(ang), np.sin(ang)], 1) * (r - 1.3)
    for i, (code, name, full, kept) in enumerate(R):
        u, v = was.index(i), now.index(i)
        if min(u, v) >= rows + 2:
            continue
        pos = lerp(u, v, smooth(clamp(order * 1.35 - 0.35 * v / rows)))
        y = top + pos * step
        vis = a * clamp((rows - 0.4 - pos) * 2.5) * clamp(1 + pos)
        if vis <= 0.01:
            continue
        n, k = round(full / unit), round(kept / unit)
        place = round(pos) + 1
        moved = order > 0.98 and u != v
        p.text(str(place), 92, y + 52, 62, ORANGE if v == 0 and order > 0.98 else WHITE, HEAD, "c", vis, shadow=0.6)
        p.flag(code, 140, y + 2, 92, vis)
        if moved:
            up = v < u
            p.text(f"{'+' if up else '−'}{abs(v - u)}", 284, y + 48, 46, "#8FD694" if up else ORANGE, BOLD, "c", vis, shadow=0.6)
        rng = np.random.default_rng(i + 3)
        when = np.r_[np.full(k, 9.0), rng.random(n - k)] if n > k else np.full(n, 9.0)
        live, wet = [], []
        for j in range(n):
            c, q = divmod(j, 3)
            f = clamp((sink * 1.4 - when[j]) / 0.4)
            h = unit_hex * (1 - 0.35 * f) + (x0 + c * dx + (dx / 2 if q % 2 else 0), y + 18 + q * dy + 10 * f)
            (wet if f > 0.5 else live).append(h)
        if wet:
            p.poly(wet, "#1F86B2", vis * 0.55 * (1 - 0.75 * order))
        if live:
            p.poly(live, "#C9A24B" if v == 0 and order > 0.98 else "#9DAA5E", vis)
        end = x0 + (n / 3) * dx * (1 - order) + (k / 3) * dx * order + 34
        value = lerp(full, kept, clamp(sink))
        p.text(f"{value / 1e6:.1f}M KM²", min(end, 1690), y + 50, 44, WHITE, BOLD, a=vis, shadow=0.9)


def rollcall(ctx, p0, a=1.0, cols=15, x0=52, y0=70, dx=122.0, dy=60.5):
    """All 195 countries with the share of land they keep, from most lost to nothing lost."""
    p, S = ctx.pen, data()["share"]
    for i, (code, left) in enumerate(S):
        c, r = i % cols, i // cols
        b = a * clamp(p0 * 2.2 - (c / cols + r / 13) * 0.6)
        if b <= 0:
            continue
        x, y = x0 + c * dx, y0 + r * dy + 12 * (1 - b)
        p.flag(code, x, y + 2, 51, b)
        p.text(f"{left}%", x + 57, y + 32, 30, ORANGE if left < 50 else YELLOW if left < 80 else WHITE if left < 100 else "#A9D86E", BOLD, a=b, shadow=0)


def rivers(ctx, name, a, color="#D9F6FF", w=5.0):
    """The real course of a river, drawn over the flooded land."""
    if a <= 0:
        return
    for q in json.load(open(HERE / "data" / "rivers.json"))[name]:
        q = np.array(q, float)
        s = ctx._proj(q[:, 0], q[:, 1], None)
        ctx.pen.line(s, INK, w * 2.2, a * 0.45, blur=3)
        ctx.pen.line(s, color, w, a)


def lines(ctx, L, color=WHITE, w=3.5, a=1.0):
    """Many separate lines on the ground."""
    P = np.concatenate([np.array(q, float) for q in L])
    s = ctx._proj(P[:, 0], P[:, 1], None)
    cut = np.cumsum([len(q) for q in L])[:-1]
    ctx.pen.line(np.concatenate([np.vstack([q, [[np.nan, np.nan]]]) for q in np.split(s, cut)]), color, w, a)


class Film(film.Film):
    """The usual film, but a change in this file or its numbers also redraws the scenes."""

    def signature(self, s):
        own = "".join((HERE / f).read_text() for f in ("empty.py", "data/empty.json", "data/rivers.json", "data/us_state_lines.json"))
        return hashlib.sha1((super().signature(s) + own).encode()).hexdigest()[:12]


if __name__ == "__main__":
    if len(sys.argv) > 1:
        build(sys.argv[1])
        cells.cache_clear()
    numbers()
    d = data()
    print("Lisbon to Shanghai on foot:", d["walk"]["km"], "km,", len(d["walk"]["path"]), "points")
    print(d["hexagons"], "land hexagons,", d["homes"], "with people,", d["islands"], "islands;", len(d["peaks"]), "above 40,000 per km2")
    for q in (1000, 300, 100, 30, 10, 0):
        print("front", q, "km: land left", round(land_left(q) * 100, 1), "%")
    for q in (1, 10, 100, 900, 1000, 10000, 40000):
        print("at least", q, "per km2:", [round(v, 4) for v in at_bar(q)])
    for i in sorted(d["rank"], key=lambda r: -r[3])[:12]:
        print(i, f"{i[3] / i[2]:.1%}")
