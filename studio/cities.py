"""Answers for the comments: python3 cities.py [names ...]
Without names it rebuilds data/cities.json (every town over 100,000 people and every capital)."""
import json
import math
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

import spin

HERE = Path(__file__).parent
FILE = HERE / "data" / "cities.json"


def plain(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c))


def build(shp):
    import shapefile
    from datetime import datetime, timedelta, timezone
    from zoneinfo import ZoneInfo

    import tzfpy
    steps = json.load(open(HERE / "data" / "midnight.json"))["steps"]
    first = datetime(2026, 12, 31, 10, tzinfo=timezone.utc)
    r = shapefile.Reader(str(shp), encoding="utf-8")
    f = [x[0] for x in r.fields[1:]]
    rows = [dict(zip(f, rec)) for rec in r.records()]
    rows = [c for c in rows if c["POP_MAX"] >= 100000 or "capital" in c["FEATURECLA"]]

    def one(c):
        lon, lat = c["LONGITUDE"], c["LATITUDE"]
        try:
            h = float(spin.height(lon, lat))
        except Exception as e:
            print("no height", c["NAME"], e)
            return None
        z = ZoneInfo(tzfpy.get_tz(lon, lat))
        # local midnight that starts 2027, in minutes after the very first one
        m = (datetime(2027, 1, 1, tzinfo=z).astimezone(timezone.utc) - first).total_seconds() / 60
        before = max([s["reached"] for s in steps if s["minute"] < m - 0.5], default=0.0)
        rise = {k: float(spin.rise(lon, lat, s)) for k, s in (("q", spin.push(24.25)), ("h", spin.push(25)), ("x", 1.0))}
        return [c["NAME"], c["ADM0NAME"], round(h), round(rise["q"]), round(rise["h"]), round(rise["x"]), round(m), round(before, 5), int(c["POP_MAX"])]
    with ThreadPoolExecutor(16) as ex:
        out = [x for x in ex.map(one, rows) if x]
    out.sort(key=lambda x: -x[-1])
    json.dump({"columns": ["city", "country", "height_now", "sea_24h15", "sea_25h", "sea_stopped", "minutes_after_first_midnight", "share_before", "people"], "rows": out},
              open(FILE, "w"), ensure_ascii=False, separators=(",", ":"))
    print(len(out), "places")


def tell(c):
    name, land, h, q, hr, x, m, before, _ = c
    new = h - x
    ends = f"{new:,} m above the new sea" if new >= 0 else f"{-new:,} m under water"
    return f"{name}, {land}: ends up {ends} (sea changes by {x:+,} m; {q:+} m with 15 extra minutes a day). 2027 arrives {m // 60} h {m % 60:02d} min after the first midnight, when {before:{'.1f' if before < 99.5 else '.3f'}}% of humanity is already there."


if __name__ == "__main__":
    if len(sys.argv) > 1 and not sys.argv[1].endswith(".shp"):
        rows = json.load(open(FILE))["rows"]
        for n in sys.argv[1:]:
            hit = [c for c in rows if plain(c[0]) == plain(n)] or [c for c in rows if plain(n) in plain(c[0])]
            print("\n".join(tell(c) for c in hit[:4]) or f"{n}: not in the list")
    else:
        build(sys.argv[1])
