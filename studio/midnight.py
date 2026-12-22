"""When does each place on Earth reach 1 January 2027, and how much of humanity is there by then?

Zone borders: tzfpy (timezone-boundary-builder, OpenStreetMap, ODbL). Clock rules: IANA tz database.
People: Kontur Population 2023 (CC BY 4.0), scaled as shares so growth since then barely matters.

  python midnight.py zones <part> <parts>     rasterise zone borders (run parts in parallel)
  python midnight.py people <kontur r6 .gpkg>  -> data/midnight.json + cache/zones.npz
"""
import json
import os
import sqlite3
import struct
import sys
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import tzfpy

CACHE = Path(os.environ.get("ATLAS_CACHE", Path(__file__).parent / ".cache")) / "zones"
W, H = 8192, 4096
START = datetime(2026, 12, 31, 10, tzinfo=timezone.utc)      # midnight in Kiritimati


@lru_cache(maxsize=None)
def minutes(tz):
    """Minutes after START at which this zone's clocks strike midnight into 2027."""
    try:
        off = datetime(2026, 12, 31, 23, 59, tzinfo=ZoneInfo(tz)).utcoffset()
    except Exception:
        return None
    return round((datetime(2027, 1, 1, tzinfo=timezone.utc) - off - START) / timedelta(minutes=1))


def zones(part, parts):
    import earth
    e = earth.World().elev
    out = np.full((H // parts, W), -1, np.int16)
    y0 = part * (H // parts)
    for y in range(H // parts):
        lat = 90 - (y + y0 + 0.5) / H * 180
        for x in np.flatnonzero(e[y + y0] > -60):
            m = minutes(tzfpy.get_tz((x + 0.5) / W * 360 - 180, lat) or "")
            if m is not None:
                out[y, x] = m
    CACHE.mkdir(parents=True, exist_ok=True)
    np.save(CACHE / f"part{part}.npy", out)


def people(gpkg):
    parts = sorted(CACHE.glob("part*.npy"), key=lambda p: int(p.stem[4:]))
    grid = np.vstack([np.load(p) for p in parts])
    db = sqlite3.connect(gpkg)
    table = db.execute("select table_name from gpkg_contents").fetchone()[0]
    geom = db.execute("select column_name from gpkg_geometry_columns").fetchone()[0]
    count, places, lights, missing = {}, {}, np.zeros((H, W), np.float32), 0.0
    for blob, pop in db.execute(f'select "{geom}", population from "{table}"'):
        env = struct.unpack("<4d", blob[8:40])            # bounding box, web-mercator metres
        x, y = (env[0] + env[1]) / 2, (env[2] + env[3]) / 2
        lon, lat = x / 20037508.34 * 180, float(np.degrees(np.arctan(np.sinh(y / 6378137))))
        tz = tzfpy.get_tz(lon, lat)
        m = minutes(tz) if tz else None
        if m is None:
            missing += pop
            continue
        count[m] = count.get(m, 0) + pop
        places.setdefault(m, {}).setdefault(tz, 0)
        places[m][tz] += pop
        px, py = int((lon + 180) / 360 * W) % W, min(int((90 - lat) / 180 * H), H - 1)
        lights[py, px] += pop
    total, run, rows = sum(count.values()), 0, []
    for m in sorted(count):
        run += count[m]
        big = sorted(places[m].items(), key=lambda kv: -kv[1])[:6]
        rows.append(dict(minute=m, offset=round(14 - m / 60, 2), people=round(count[m]), share=round(count[m] / total * 100, 4), reached=round(run / total * 100, 4), zones=[z for z, _ in big]))
    json.dump(dict(total=round(total), unassigned=round(missing), steps=rows), open(Path(__file__).parent / "data" / "midnight.json", "w"), indent=0)
    np.savez_compressed(CACHE / "zones.npz", minutes=grid, lights=lights)
    print("total people", round(total / 1e9, 3), "bn; unassigned", round(missing / 1e6, 2), "m;", len(rows), "different midnights")
    for r in rows:
        print(f"+{r['minute'] // 60:02d}:{r['minute'] % 60:02d}  UTC{r['offset']:+g}  {r['share']:8.3f}%  total {r['reached']:8.3f}%  {', '.join(z.split('/')[-1] for z in r['zones'][:4])}")


if __name__ == "__main__":
    if sys.argv[1] == "zones":
        zones(int(sys.argv[2]), int(sys.argv[3]))
    else:
        people(sys.argv[2])
