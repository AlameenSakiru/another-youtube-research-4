"""The planet cut into hexagons of about 36 km2 (H3 resolution 6), and what is left when the empty ones go under water.

People: Kontur Population 2023 (CC BY 4.0). Countries: Natural Earth 10m (public domain). Terrain as in earth.py.

  python3 empty.py <kontur_population_r6.gpkg>    -> cache/empty/*.npz and data/empty.json (about a minute)
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from numba import njit, prange

import earth
import film
from earth import CACHE, ramp
from look import BOLD, HEAD, INK, ORANGE, SAND, TEAL, TEXT, WHITE, clamp, grade, smooth, track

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
    C = earth.countries("10m")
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
    np.savez(FOLDER / "cells.npz", cell=cell, who=who, land=land, pop=pop, area=area, lat=lat, lon=lon, far=far, isl=isl)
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
    path = FOLDER / "world3.npz"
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
        np.savez(path, far=far, people=people, isl=isl, ground=ground)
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
        path = FOLDER / f"region-{hashlib.sha1(json.dumps([a[:5], 8]).encode()).hexdigest()[:14]}.npz"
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
            np.savez(path, far=np.where(ground, far, 0).astype(np.float32), people=np.where(ground, people, -400).astype(np.float32), isl=np.where(ground, isl, 0).astype(np.uint8))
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
    path = FOLDER / "people3.npz"
    if not path.exists():
        up = np.maximum(tex[..., 3], 0)
        soft = cv2.GaussianBlur(up, (0, 0), 0.9)
        light = relief.shade(soft / 4892 * 60, shadow_steps=36).astype(np.float32)
        np.savez(path, soft=soft, light=light)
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
