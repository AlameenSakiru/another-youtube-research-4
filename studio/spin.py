"""Where would the oceans go if Earth slowed down and stopped?

Earth's spin flings water towards the equator. Slow it down and that push fades with the square
of the speed, so the sea surface shifts by

    rise(latitude) = K - (1 - f^2) * H0 * cos^2(latitude),   H0 = w^2 R^2 / 2g = 11.0 km

where f is the remaining share of today's speed and K keeps the amount of water the same.
Assumptions: slow change (no tsunami), rock keeps its shape (it needs thousands of years to
follow), the pull of the moved water on itself is ignored (it would make every shift about a
tenth larger). Elevation: Mapzen/Tilezen tiles (ETOPO1, SRTM, GMTED2010). People: Kontur 2023.

  python spin.py   ->  data/spin.json
"""
import json
import math
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).parent
R, G, W0 = 6371000.0, 9.81, 7.2921159e-5
H0 = W0 ** 2 * R ** 2 / (2 * G)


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


@lru_cache(maxsize=1)
def bands():
    e, _ = ground()
    H, W = e.shape
    lat = np.radians(90 - (np.arange(H) + 0.5) / H * 180)
    area = np.cos(lat) * (math.pi / H) * (2 * math.pi / W) * (R / 1000) ** 2   # km2 per cell, by row
    return e[::4, ::4], lat[::4], area[::4] * 16


def water(lift):
    e, lat, area = bands()
    return float((np.maximum(lift[:, None] - e, 0).sum(1) * area).sum() / 1000)   # km3


@lru_cache(maxsize=512)
def K(s):
    """Rise at the poles when s = 1 - f^2 of the spin's push is gone (volume conserved)."""
    _, lat, _ = bands()
    v0, lo, hi = water(np.zeros(len(lat))), 0.0, H0
    for _ in range(26):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if water(m - s * H0 * np.cos(lat) ** 2) > v0 else (m, hi)
    return (lo + hi) / 2


@lru_cache(maxsize=1)
def table():
    s = np.linspace(0, 1, 41) ** 1.5
    return s, np.array([K(float(x)) for x in s])


def rise(lat, s):
    """Sea level change in metres at latitude (degrees)."""
    return np.interp(s, *table()) - s * H0 * np.cos(np.radians(lat)) ** 2


def push(day_hours):
    """Share of the spin's push that is gone when a day lasts this many hours."""
    return 1 - (24.0 / day_hours) ** 2 if math.isfinite(day_hours) else 1.0


if __name__ == "__main__":
    import earth
    e, ice = ground()
    H, W = e.shape
    lat = 90 - (np.arange(H) + 0.5) / H * 180
    area = np.cos(np.radians(lat)) * (math.pi / H) * (2 * math.pi / W) * (R / 1000) ** 2
    pop = np.load(earth.CACHE / "zones" / "zones.npz")["lights"].astype(np.float64)
    print("H0", round(H0), "m; ocean", round(water(np.zeros(len(bands()[1]))) / 1e6), "million km3; K(stopped)", round(K(1.0)), "m; equator", round(rise(0, 1.0)), "m")
    caps = json.load(open(HERE / "data" / "reach.json"))
    out = dict(H0=round(H0, 1), s=[], K=[], stages=[], capitals=[])
    s, k = table()
    out["s"], out["K"] = [round(float(x), 6) for x in s], [round(float(x), 1) for x in k]
    for day in (24 + 1 / 60, 24.25, 24.5, 25, 26, 28, 30, 36, 48, 72, 240, math.inf):
        q = push(day)
        r = rise(lat, q)[:, None]
        wet, dry = (e > 0) & (r > e), (e <= 0) & (r < e)
        out["stages"].append(dict(day=day if math.isfinite(day) else None, push_gone=round(q, 4), pole=round(float(rise(90, q)), 1), lat60=round(float(rise(60, q)), 1), equator=round(float(rise(0, q)), 1),
                                  people_flooded_m=round(float(pop[wet].sum() / 1e6), 1), land_lost_mkm2=round(float((wet * area[:, None]).sum() / 1e6), 2), land_gained_mkm2=round(float((dry * area[:, None]).sum() / 1e6), 2),
                                  zero_lat=round(math.degrees(math.acos(math.sqrt(min(float(np.interp(q, s, k)) / (q * H0), 1)))), 1)))
        print(out["stages"][-1])
    for c in caps:
        y, x = min(int((90 - c["lat"]) / 180 * H), H - 1), int((c["lon"] + 180) / 360 * W) % W
        h = float(max(np.median(e[y - 1:y + 2, x - 1:x + 2]), 2))
        qs = np.linspace(0, 1, 2001)
        r = np.array([rise(c["lat"], q) for q in qs])
        hit = np.flatnonzero(r > h)
        out["capitals"].append(dict(code=c["code"], capital=c["capital"], lat=c["lat"], lon=c["lon"], height=round(h), floods_at=round(float(qs[hit[0]]), 4) if len(hit) else None, final=round(float(r[-1]))))
    out["people"] = []
    for q in s:                                             # people whose homes are below the new sea, in millions
        r = rise(lat, float(q))[:, None]
        out["people"].append(round(float(pop[(e > 0) & (r > e)].sum() / 1e6), 1))
    w = [c for c in out["capitals"] if c["floods_at"] is not None]
    print(len(w), "of", len(caps), "capitals end up underwater")
    json.dump(out, open(HERE / "data" / "spin.json", "w"), ensure_ascii=False, indent=0)
    for c in sorted(w, key=lambda c: c["floods_at"])[:14]:
        d = 24 / math.sqrt(1 - c["floods_at"]) if c["floods_at"] < 1 else math.inf
        print(f"  {c['capital']:14s} height {c['height']:5d} m, floods when the day is {int(d)}h{(d % 1) * 60:04.1f}m, finally {c['final']} m deep")
