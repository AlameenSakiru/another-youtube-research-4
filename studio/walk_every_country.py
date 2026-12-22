"""How far must the sea fall before you can walk from Paris to every capital city?

Original calculation behind the flagship video. Method: flood-fill outward from Paris over
a ~2.4 km elevation grid of the whole planet, always crossing the shallowest remaining gap
first. The deepest point you are forced to cross is the drop that capital needs.

  python walk_every_country.py   ->  data/reach.json, data/water.json, data/routes.json

Limits: gaps narrower than ~2 km (canals, rivers, Johor Strait) are not resolved and count as
bridged. Deep-ocean depths are largely satellite-derived: treat them as +/- 100-200 m. In the
first 60 m the grid is too coarse for exact straits, so published depths are used instead.
Elevation: Mapzen/Tilezen terrain tiles (ETOPO1, SRTM, GMTED2010). Capitals: Natural Earth.
"""
import json
import sys
from pathlib import Path

import numpy as np
import shapefile
from numba import njit

from terrain import elevation, merc

HERE = Path(__file__).parent / "data"
PARIS = (2.35, 48.85)
DY, DX = (-1, 1, 0, 0, -1, -1, 1, 1), (0, 0, -1, 1, -1, 1, -1, 1)

# Published depths for shallow straits: Adam's Bridge 1-10 m, Drogden sill ~8 m,
# Bering sill 53 m (Jakobsson et al. 2017; Farmer et al. 2023).
PUBLISHED = {"LK": 10, "BH": 5, "DK": 8, "ID": 30, "GB": 35, "BN": 40, "IE": 50, "TT": 55, "NL": 0}
AMERICAS = 53
NAMES = {"AE": "United Arab Emirates", "AU": "Australia", "FM": "Micronesia", "CV": "Cabo Verde", "ST": "São Tomé & Príncipe",
         "VC": "St Vincent & Grenadines", "KN": "St Kitts & Nevis", "AG": "Antigua & Barbuda", "BN": "Brunei", "TT": "Trinidad & Tobago",
         "LC": "St Lucia", "CD": "DR Congo", "CG": "Congo", "KP": "North Korea", "KR": "South Korea", "RU": "Russia", "LA": "Laos",
         "GM": "Gambia", "BA": "Bosnia & Herzegovina", "CF": "Central African Republic", "VA": "Vatican City", "CZ": "Czechia",
         "SZ": "Eswatini", "MK": "North Macedonia", "PS": "Palestine", "US": "United States", "GB": "United Kingdom", "SY": "Syria",
         "TZ": "Tanzania", "VN": "Vietnam", "MD": "Moldova", "IR": "Iran", "CI": "Côte d'Ivoire", "DO": "Dominican Republic", "SK": "Slovakia"}
CAPITALS = {"NL": ("Amsterdam", 4.90, 52.37), "JP": ("Tokyo", 139.69, 35.69), "PH": ("Manila", 120.98, 14.60), "LK": ("Colombo", 79.86, 6.93),
            "AU": ("Canberra", 149.13, -35.28), "BO": ("Sucre", -65.26, -19.04), "CL": ("Santiago", -70.65, -33.45), "NR": ("Yaren", 166.92, -0.55),
            "PS": ("Ramallah", 35.20, 31.90), "US": ("Washington, D.C.", -77.04, 38.90), "ZA": ("Pretoria", 28.19, -25.75), "GB": ("London", -0.12, 51.50),
            "GQ": ("Ciudad de la Paz", 10.82, 1.59)}      # moved from the island city of Malabo by decree, January 2026


@njit(cache=True)
def flood(e, sy, sx):
    H, W = e.shape
    cost = np.full((H, W), 32000, np.int16)
    par = np.zeros((H, W), np.uint8)
    head, nxt = np.full(12000, -1, np.int64), np.full(H * W, -1, np.int32)
    cost[sy, sx], head[0], d = 0, sy * W + sx, 0
    while d < 12000:
        k = head[d]
        if k < 0:
            d += 1
            continue
        head[d] = nxt[k]
        y, x = k // W, k % W
        for i in range(8):
            yy, xx = y + DY[i], (x + DX[i]) % W
            if yy < 0 or yy >= H or cost[yy, xx] != 32000:
                continue
            c = max(-int(e[yy, xx]), d, 0)
            cost[yy, xx], par[yy, xx] = c, i
            q = yy * W + xx
            nxt[q], head[c] = head[c], q
    return cost, par


def lonlat(x, y, n):
    return round(x / n * 360 - 180, 3), round(float(np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (y + 0.5) / n))))), 3)


def main(places_shp, cache=None):
    e = np.load(cache + "world6.npy", mmap_mode="r") if cache else np.round(elevation(6)).astype(np.int16)
    n = e.shape[0]
    px, py = merc(*PARIS)
    cost, par = (np.load(cache + "cost6.npy", mmap_mode="r"), np.load(cache + "par6.npy", mmap_mode="r")) if cache else flood(e, int(py * n), int(px * n))

    groups = json.load(open(HERE / "groups.json"))
    caps = {}
    r = shapefile.Reader(places_shp)
    f = [x[0] for x in r.fields[1:]]
    for s in r.iterShapeRecords():
        d = dict(zip(f, s.record))
        a = d["ISO_A2"]
        if a in groups["all"] and d["FEATURECLA"].startswith("Admin-0 capital") and (a not in caps or d["FEATURECLA"] == "Admin-0 capital"):
            caps.setdefault(a, (d["NAME"], float(d["LONGITUDE"]), float(d["LATITUDE"])))
    caps.update(CAPITALS)

    out = []
    for a, (city, lon, lat) in caps.items():
        x, y = merc(lon, lat)
        x, y, R = int(x * n), int(y * n), 5
        w = np.asarray(cost[y - R:y + R + 1, x - R:x + R + 1])
        k = np.unravel_index(np.argmin(w), w.shape)
        drop, cy, cx = int(w.min()), y - R + k[0], x - R + k[1]
        gate = None
        while drop > 0:                               # walk the route home to the sill that set the drop
            i = par[cy, cx]
            ny, nx = cy - DY[i], (cx - DX[i]) % n
            if cost[ny, nx] < drop:
                gate = (cx, cy)
                break
            cy, cx = ny, nx
        shown = AMERICAS if a in groups["america"] else PUBLISHED.get(a, drop)
        out.append(dict(code=a, name=NAMES.get(a, groups["names"].get(a, a)), capital=city, lon=lon, lat=lat, grid_drop=drop, drop=shown,
                        gate=lonlat(*map(int, gate), n) if gate else None))
    out.sort(key=lambda c: (c["drop"], c["name"]))
    json.dump(out, open(HERE / "reach.json", "w"), ensure_ascii=False, indent=0)

    if (HERE / "water.json").exists():
        return out
    # water left and land gained at each sea level, area-weighted
    lat = np.arctan(np.sinh(np.pi * (1 - 2 * (np.arange(n) + 0.5) / n)))
    wt = np.cos(lat) ** 2
    hist = np.zeros(12001)
    for a in range(0, n, 512):
        block = np.clip(-np.asarray(e[a:a + 512]), 0, 12000)
        for j, row in enumerate(block):
            hist += np.bincount(row, minlength=12001) * wt[a + j]
    hist[0] = 0
    depth = np.arange(12001)
    # Mercator stops at 85N/S: beyond it is Arctic Ocean (north) and Antarctic ice (south)
    total = (hist * depth).sum()
    levels = list(range(0, 200, 5)) + list(range(200, 7001, 25))
    water = [round(float((hist[l:] * (depth[l:] - l)).sum() / total * 100), 2) for l in levels]
    area = 510.1e6 / (wt.sum() * n) * 1.0
    dry = [round(float(hist[:l + 1].sum() * area / 1e6), 2) for l in levels]
    json.dump(dict(level=levels, water_left_pct=water, seabed_dry_mkm2=dry), open(HERE / "water.json", "w"))
    return out


if __name__ == "__main__":
    rows = main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print(len(rows), "countries;", sum(c["drop"] == 0 for c in rows), "reachable today;", sum(c["drop"] <= 60 for c in rows), "by 60 m")
    for c in rows:
        if c["drop"] > 60:
            print(f"{c['drop']:>5} m  {c['name']} ({c['capital']}), last gap at {c['gate']}")
