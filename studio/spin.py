"""Where would the oceans go if Earth slowed down and stopped?

Earth's spin flings water towards the equator. Slow it down and that push fades with the square
of the speed. With f = the remaining share of today's speed, the sea surface shifts by

    rise = K - (1 - f^2) * w^2 p^2 / 2g + N

p   distance from the axis at that latitude (WGS84 ellipsoid), so the push is 11.0 km at the equator
N   the pull of the moved water on itself: 3 rho_w / 4 pi rho_e * integral of L / (2 sin(psi/2))
K   one number for the whole planet that keeps the amount of water the same

Assumptions: the change is slow (no tsunami) and the rock keeps its shape, equatorial bulge included.
The bulge of the rock is why the sea only moves by 11 km between equator and pole, not by the full 21.4 km
difference in radius. Elevation: Mapzen/Tilezen tiles (ETOPO1, SRTM, GMTED2010). People: Kontur 2023.

  python spin.py   ->  data/spin.npz (sea surface), data/spin.json (cities, people, land)
"""
import json
import math
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).parent
R, W0 = 6371000.0, 7.2921159e-5
A, E2 = 6378137.0, 0.00669437999
RHO = 1025.0 / 5513.0
NY, NX = 90, 180                      # cells of the self-attraction grid, 2 degrees


def pull(lat):
    """Height in metres that today's spin adds to the sea surface at this latitude (degrees)."""
    s2 = np.sin(np.radians(lat)) ** 2
    p2 = A * A * (1 - s2) / (1 - E2 * s2)
    g = 9.7803253 * (1 + 0.00193185 * s2) / np.sqrt(1 - E2 * s2)
    return W0 ** 2 * p2 / (2 * (g + 0.5 * W0 ** 2 * np.sqrt(p2) * np.cos(np.radians(lat))))


H0 = float(pull(0.0))


@lru_cache(maxsize=1)
def ground():
    """Elevation with Antarctica's ice surface approximated by a dome (the source only has bedrock)."""
    import earth
    w = earth.World()
    z = np.load(earth.CACHE / "region" / "world8192b.npz")["elev"]
    ice = w.elev != z
    H, W = z.shape
    lat = 90 - (np.arange(H) + 0.5) / H * 180
    d = np.zeros_like(z)
    # distance to the coast in km, on a polar grid so that longitudes do not stretch it
    n = 2048
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    dx, dy = (xx - n / 2) / (n / 2) * 32, (yy - n / 2) / (n / 2) * 32
    colat, lon = np.hypot(dx, dy), np.degrees(np.arctan2(dy, dx))
    m = cv2.remap(ice.astype(np.uint8), ((lon + 180) / 360 * W).astype(np.float32), ((180 - colat) / 180 * H).astype(np.float32), cv2.INTER_NEAREST, borderMode=cv2.BORDER_WRAP)
    dist = cv2.distanceTransform(m, cv2.DIST_L2, 5) * (32 / (n / 2)) * 111.2
    for y in np.flatnonzero(ice.any(1)):
        L = np.radians((np.arange(W) + 0.5) / W * 360 - 180)
        c = 90 + lat[y]
        px, py = (c * np.cos(L) / 32 + 1) * n / 2, (c * np.sin(L) / 32 + 1) * n / 2
        d[y] = dist[np.clip(py.astype(int), 0, n - 1), np.clip(px.astype(int), 0, n - 1)]
    dome = np.minimum(120 + 4.0 * np.sqrt(np.maximum(d, 0) * 1000), 3900)
    return np.where(ice, np.maximum(z, dome), z).astype(np.float32), ice


@lru_cache(maxsize=2)
def bands(q=8):
    """Elevation on a coarser grid (area means), latitudes, km2 per cell."""
    e, _ = ground()
    H, W = e.shape
    e = cv2.resize(e, (W // q, H // q), interpolation=cv2.INTER_AREA)
    H, W = e.shape
    lat = 90 - (np.arange(H) + 0.5) / H * 180
    area = np.cos(np.radians(lat)) * (math.pi / H) * (2 * math.pi / W) * (R / 1000) ** 2
    return e, lat, area.astype(np.float64)


@lru_cache(maxsize=1)
def kernel():
    """Pull of a 2-degree cell of water on every other latitude row, as a spectrum in longitude."""
    la = np.radians(90 - (np.arange(NY) + 0.5) / NY * 180)
    dl = 2 * np.pi * np.arange(NX) / NX
    c = np.sin(la)[:, None, None] * np.sin(la)[None, :, None] + np.cos(la)[:, None, None] * np.cos(la)[None, :, None] * np.cos(dl)
    half = np.sqrt(np.clip((1 - c) / 2, 0, 1))
    dO = np.cos(la) * (np.pi / NY) * (2 * np.pi / NX)
    k = dO[None, :, None] / (2 * np.maximum(half, 1e-9))
    i = np.arange(NY)
    k[i, i, 0] = 2 * np.sqrt(np.pi * dO)                    # the cell itself, as a disc
    return np.fft.rfft(k * 3 * RHO / (4 * np.pi), axis=2)


def attraction(load):
    """Sea surface change in metres caused by moved water (metres of water on the 2-degree grid)."""
    return np.fft.irfft((kernel() * np.fft.rfft(load, axis=1)[None]).sum(1), NX, axis=1)


def widen(n, shape):
    """2-degree grid -> finer grid, wrapping around the date line."""
    H, W = shape
    p = np.pad(np.pad(n, ((0, 0), (2, 2)), "wrap"), ((2, 2), (0, 0)), "edge").astype(np.float32)
    kx, ky = W // NX, H // NY
    if W % NX or H % NY:
        y = ((np.arange(H) + 0.5) / H * NY - 0.5 + 2).astype(np.float32)
        x = ((np.arange(W) + 0.5) / W * NX - 0.5 + 2).astype(np.float32)
        return cv2.remap(p, *np.meshgrid(x, y), cv2.INTER_LINEAR)
    return cv2.resize(p, None, fx=kx, fy=ky, interpolation=cv2.INTER_LINEAR)[2 * ky:-2 * ky, 2 * kx:-2 * kx]


def solve(s, rounds=5):
    """Rise on the 2-degree grid without the pull term, i.e. K + N, when a share s of the push is gone."""
    e, lat, area = bands()
    was, base, n = np.maximum(-e, 0), (-s * pull(lat))[:, None].astype(np.float32), np.zeros((NY, NX))
    vol = float((was.sum(1) * area).sum())
    k = s * 6800
    for r in range(rounds):
        shape = base + widen(n, e.shape) - e
        for _ in range(9):                                   # Newton: water volume grows by the wet area
            wet = shape + k
            v = float((np.maximum(wet, 0).sum(1) * area).sum())
            k += (vol - v) / float(((wet > 0).sum(1) * area).sum())
        load = np.maximum(shape + k, 0) - was
        w = (load * area[:, None]).astype(np.float64)
        y, x = (np.arange(e.shape[0]) * NY // e.shape[0]), (np.arange(e.shape[1]) * NX // e.shape[1])
        L = np.zeros((NY, NX))
        np.add.at(L, (y[:, None], x[None, :]), w)
        cell = np.zeros(NY)
        np.add.at(cell, y, area * e.shape[1] / NX)
        n = attraction(L / cell[:, None])
    return (n + k).astype(np.float32)


@lru_cache(maxsize=1)
def table():
    d = np.load(HERE / "data" / "spin.npz")
    return d["s"], d["kn"].astype(np.float32)


def grid(s):
    """K + N on the 2-degree grid."""
    S, T = table()
    i = int(np.clip(np.searchsorted(S, s) - 1, 0, len(S) - 2))
    u = float(np.clip((s - S[i]) / (S[i + 1] - S[i]), 0, 1))
    return T[i] * (1 - u) + T[i + 1] * u


def rise(lon, lat, s):
    """Sea level change in metres at a place."""
    g = grid(s)
    y, x = np.clip((90 - np.asarray(lat, float)) / 180 * NY - 0.5, 0, NY - 1.001), (np.asarray(lon, float) + 180) / 360 * NX - 0.5
    j, i = np.floor(y).astype(int), np.floor(x).astype(int)
    v, u = y - j, x - i
    a = (g[j, i % NX] * (1 - u) + g[j, (i + 1) % NX] * u) * (1 - v) + (g[j + 1, i % NX] * (1 - u) + g[j + 1, (i + 1) % NX] * u) * v
    return a - s * pull(lat)


def surface(s, shape):
    """Sea level change for a whole grid of cells."""
    lat = 90 - (np.arange(shape[0]) + 0.5) / shape[0] * 180
    return widen(grid(s), shape) - (s * pull(lat))[:, None].astype(np.float32)


def push(day_hours):
    """Share of the spin's push that is gone when a day lasts this many hours."""
    return 1 - (24.0 / day_hours) ** 2 if math.isfinite(day_hours) else 1.0


def height(lon, lat, z=11, km=1.5):
    """Typical elevation of a city centre: median of the terrain within a radius."""
    from terrain import _tile, merc
    x, y = merc(lon, lat)
    px, py = float(x) * 2 ** z * 256, float(y) * 2 ** z * 256
    n = int(np.ceil(km * 1000 / (156543.034 * math.cos(math.radians(lat)) / 2 ** z)))
    tx, ty = range(int((px - n) // 256), int((px + n) // 256) + 1), range(int((py - n) // 256), int((py + n) // 256) + 1)
    m = np.vstack([np.hstack([_tile(z, i, j) for i in tx]) for j in ty])
    cx, cy = px - tx[0] * 256, py - ty[0] * 256
    yy, xx = np.ogrid[:m.shape[0], :m.shape[1]]
    v = m[(xx - cx) ** 2 + (yy - cy) ** 2 <= n * n]
    return float(np.median(v[v > 0.5])) if (v > 0.5).any() else 0.5


def counts(s):
    """People below the new sea (millions), land lost and gained (million km2) when a share s of the push is gone."""
    import earth
    e, _ = ground()
    pop = np.load(earth.CACHE / "zones" / "zones.npz")["lights"]
    H, W = e.shape
    area = np.cos(np.radians(90 - (np.arange(H) + 0.5) / H * 180)) * (math.pi / H) * (2 * math.pi / W) * (R / 1000) ** 2
    r = surface(s, e.shape)
    wet, dry = (e > 0) & (r > e), (e <= 0) & (r < e)
    return [round(float((pop * wet).sum(dtype=np.float64) / 1e6), 1), round(float((wet.sum(1) * area).sum() / 1e6), 2), round(float((dry.sum(1) * area).sum() / 1e6), 2)]


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
    s = np.linspace(0, 1, 49) ** 2
    with ProcessPoolExecutor(4) as ex:
        kn = np.stack(list(ex.map(solve, s)))
        np.savez_compressed(HERE / "data" / "spin.npz", s=s, kn=kn.astype(np.float32).round(1))
    with ProcessPoolExecutor(3) as ex:
        counted = np.array(list(ex.map(counts, s)))
    caps = [dict(code=c["code"], capital=c["capital"], lon=c["lon"], lat=c["lat"]) for c in json.load(open(HERE / "data" / "reach.json"))]
    with ThreadPoolExecutor(12) as ex:
        hs = list(ex.map(lambda c: height(c["lon"], c["lat"]), caps))
    q = np.linspace(0, 1, 1001) ** 2
    G = np.stack([rise(np.array([c["lon"] for c in caps]), np.array([c["lat"] for c in caps]), x) for x in q])
    for i, (c, h) in enumerate(zip(caps, hs)):
        c["height"], c["final"] = round(h, 1), round(float(G[-1, i]) - h)
        hit = np.flatnonzero(G[:, i] > h)
        c["floods_at"] = round(float(q[hit[0]]), 6) if len(hit) else None
    out = dict(s=[round(float(x), 6) for x in s], people=counted[:, 0].tolist(), land_lost=counted[:, 1].tolist(), land_gained=counted[:, 2].tolist(), capitals=caps)
    json.dump(out, open(HERE / "data" / "spin.json", "w"), ensure_ascii=False, indent=0)
    print("pull at the equator", round(H0), "m; sea when stopped: pole", round(float(rise(0, 89.9, 1.0))), "equator", round(float(np.mean(rise(np.arange(-180, 180, 5), np.zeros(72), 1.0)))))
    print("people", out["people"][-1], "million, land lost", out["land_lost"][-1], "gained", out["land_gained"][-1], "million km2")
    print(sum(c["final"] > 0 for c in caps), "capitals underwater at the end:", ", ".join(c["capital"] for c in sorted(caps, key=lambda c: -c["final"]) if c["final"] > 0))
