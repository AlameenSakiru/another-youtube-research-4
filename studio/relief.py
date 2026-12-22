"""Shaded relief that looks like a lit physical model, and a 3D camera over it.

shade()      turns elevation into a clay-like relief (key light, cast shadows,
             ambient occlusion) once per map.
fly()        ray-marches that surface for one camera position, per frame.
"""
import math

import cv2
import numpy as np
from numba import njit, prange


@njit(parallel=True, fastmath=True, cache=True)
def _shadow(h, dx, dy, tan_alt, steps):
    """0..1 light reaching each cell along one sun direction (soft edge)."""
    H, W = h.shape
    out = np.ones((H, W), np.float32)
    for y in prange(H):
        for x in range(W):
            base = h[y, x]
            worst = 0.0
            fx, fy = float(x), float(y)
            for s in range(1, steps):
                fx += dx
                fy += dy
                ix, iy = int(fx), int(fy)
                if ix < 0 or iy < 0 or ix >= W or iy >= H:
                    break
                over = h[iy, ix] - base - s * tan_alt
                if over > worst:
                    worst = over
            out[y, x] = 1.0 / (1.0 + worst * 1.6)
    return out


def shade(height, azimuth=315, altitude=38, shadow_steps=90):
    """height: relief in pixel units (already exaggerated). Returns 0..1 light."""
    h = height.astype(np.float32)
    gy, gx = np.gradient(h)
    n = np.dstack([-gx, -gy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    az, alt = math.radians(azimuth), math.radians(altitude)
    sun = np.array([math.sin(az) * math.cos(alt), -math.cos(az) * math.cos(alt), math.sin(alt)], np.float32)
    key = np.clip(n @ sun, 0, 1)
    cast = _shadow(h, math.sin(az), -math.cos(az), math.tan(alt), shadow_steps)
    ao = np.zeros_like(h)
    for r in (2, 6, 18, 48):  # hollows darker, ridges lighter, at several scales
        ao += np.clip((h - cv2.GaussianBlur(h, (0, 0), r)) / (r * 0.9), -1, 1)
    ao = np.clip(0.5 + ao * 0.16, 0, 1)
    fill = np.clip(n[..., 2], 0, 1)
    return np.clip(0.60 * key * cast + 0.22 * fill * ao + 0.30 * ao, 0, 1.15)


@njit(fastmath=True)
def _sample(h, x, y):
    H, W = h.shape
    if x < 0 or y < 0 or x >= W - 1 or y >= H - 1:
        return 0.0
    ix, iy = int(x), int(y)
    fx, fy = x - ix, y - iy
    a = h[iy, ix] * (1 - fx) + h[iy, ix + 1] * fx
    b = h[iy + 1, ix] * (1 - fx) + h[iy + 1, ix + 1] * fx
    return a * (1 - fy) + b * fy


@njit(parallel=True, fastmath=True, cache=True)
def _march(h, hmax, W, H, cx, cy, cz, R, focal, maxd):
    """Per-pixel hit position on the heightfield (map x, map y, distance)."""
    out = np.full((H, W, 3), -1.0, np.float32)
    for j in prange(H):
        for i in range(W):
            u, v = (i - W / 2) / focal, (j - H / 2) / focal
            dx = R[0, 0] * u + R[0, 1] * v + R[0, 2]
            dy = R[1, 0] * u + R[1, 1] * v + R[1, 2]
            dz = R[2, 0] * u + R[2, 1] * v + R[2, 2]
            if dz > -1e-4:
                continue
            n = math.sqrt(dx * dx + dy * dy + dz * dz)
            dx, dy, dz = dx / n, dy / n, dz / n
            t = max(0.0, (hmax - cz) / dz)
            prev = t
            hit = False
            for _ in range(420):
                x, y, z = cx + dx * t, cy + dy * t, cz + dz * t
                gap = z - _sample(h, x, y)
                if gap <= 0:
                    hit = True
                    break
                prev = t
                t += max(0.35, gap * 0.45)
                if t > maxd:
                    break
            if hit:
                lo, hi = prev, t
                for _ in range(7):
                    m = (lo + hi) / 2
                    if cz + dz * m - _sample(h, cx + dx * m, cy + dy * m) <= 0:
                        hi = m
                    else:
                        lo = m
                t = hi
                out[j, i, 0], out[j, i, 1], out[j, i, 2] = cx + dx * t, cy + dy * t, t
    return out


def camera(target, distance, pitch, yaw):
    """Camera looking at `target` (map px) from `distance`; pitch 90 = straight down."""
    p, w = math.radians(pitch), math.radians(yaw)
    fwd = np.array([math.sin(w) * math.cos(p), -math.cos(w) * math.cos(p), -math.sin(p)])
    right = np.array([math.cos(w), math.sin(w), 0.0])
    down = np.cross(right, fwd)
    pos = np.array([target[0], target[1], 0.0]) - fwd * distance
    return pos, np.stack([right, down, fwd], axis=1)


def fly(height, colour, size, target, distance, pitch=52, yaw=0, fov=38, sky=(12, 9, 7), fog=None):
    """Render one frame. colour is uint8 BGR, same grid as height."""
    W, H = size
    pos, R = camera(target, distance, pitch, yaw)
    focal = (H / 2) / math.tan(math.radians(fov) / 2)
    maxd = distance * 6
    hit = _march(height, float(height.max()), W, H, pos[0], pos[1], pos[2], R, focal, maxd)
    frame = cv2.remap(colour, hit[..., 0], hit[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=sky)
    frame[hit[..., 2] < 0] = sky
    if fog:
        d = np.clip((hit[..., 2] / distance - fog[0]) / (fog[1] - fog[0]), 0, 1)[..., None]
        d[hit[..., 2] < 0] = 1
        frame = (frame * (1 - d) + np.array(sky) * d).astype(np.uint8)
    return frame
