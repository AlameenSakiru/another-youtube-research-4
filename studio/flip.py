"""The planet laid over its own other side: which land has land on the opposite end of a straight tunnel?"""
from __future__ import annotations

import math
from functools import lru_cache

import cv2
import numpy as np
from numba import njit, prange

import earth
from earth import atan2
from look import grade, track


@lru_cache(maxsize=1)
def pack():
    w = earth.World()
    land = (w.ids > 0).astype(np.float32)
    land = cv2.GaussianBlur(land, (0, 0), 0.8)
    return np.stack([w.light, land, np.roll(land[::-1], land.shape[1] // 2, axis=1)], -1).astype(np.float32)


@njit(parallel=True, fastmath=True, cache=True)
def _globe(pack, W, H, cx, cy, rad, dist, M, show, out):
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
            ty = min(max((0.5 - atan2(gz, math.sqrt(gx * gx + gy * gy)) / math.pi) * TH - 0.5, 0.0), TH - 2.0)
            ix, iy = int(math.floor(tx)), int(ty)
            fx, fy = tx - ix, ty - iy
            A, B, C, D = pack[iy, ix % TW], pack[iy, (ix + 1) % TW], pack[iy + 1, ix % TW], pack[iy + 1, (ix + 1) % TW]
            w0, w1, w2, w3 = (1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy
            h = A[0] * w0 + B[0] * w1 + C[0] * w2 + D[0] * w3
            here = A[1] * w0 + B[1] * w1 + C[1] * w2 + D[1] * w3
            there = (A[2] * w0 + B[2] * w1 + C[2] * w2 + D[2] * w3) * show
            s = 0.55 + 0.85 * h
            r, g, b = 14 * (1 - here) + 116 * here, 58 * (1 - here) + 128 * here, 104 * (1 - here) + 96 * here
            both, ghost = here * there, (1 - here) * there
            r = r * (1 - ghost * 0.62 - both) + 25 * ghost * 0.62 + 255 * both
            g = g * (1 - ghost * 0.62 - both) + 181 * ghost * 0.62 + 90 * both
            b = b * (1 - ghost * 0.62 - both) + 201 * ghost * 0.62 + 31 * both
            k = s * (0.45 + 0.72 * max(0.0, -0.42 * x + 0.40 * y + 0.81 * z))
            a = 0.42 * math.exp(-(1 - q) * 16) if q > 0.5 else 0.0
            out[j, i, 0] = np.uint8(min(r * k * (1 - a) + 111 * a, 255.0))
            out[j, i, 1] = np.uint8(min(g * k * (1 - a) + 183 * a, 255.0))
            out[j, i, 2] = np.uint8(min(b * k * (1 - a) + 255 * a, 255.0))


def globe(ctx, *keys, show=1.0):
    g, c = ctx.film.base("globe"), track(ctx.bt, list(keys))
    q = 0.75 if c["r"] > 1.25 and ctx.k > 0.6 else 1.0
    W, H = round(ctx.px[0] * q), round(ctx.px[1] * q)
    v = g.camera((W, H), c["lon"], c["lat"], c["r"] * min(W, H), (c.get("cx", 0.5) * W, c.get("cy", 0.5) * H), roll=c.get("roll", 0.0))
    img = np.empty((H, W, 4), np.uint8)
    _globe(pack(), W, H, float(v["center"][0]), float(v["center"][1]), float(v["rad"]), float(v["dist"]), v["M"], float(show), img)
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
