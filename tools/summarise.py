"""Turn market_scan output into the tables used to pick a format.

    python3 summarise.py scan_dir [scan_dir ...] [--csv out.csv] [--top 40]
"""
import argparse
import csv
import glob
import json
from collections import defaultdict
from statistics import median

ap = argparse.ArgumentParser()
ap.add_argument("dirs", nargs="+")
ap.add_argument("--csv")
ap.add_argument("--top", type=int, default=40)
ap.add_argument("--format")
a = ap.parse_args()

rows, new = [], {}
for d in a.dirs:
    for f in glob.glob(f"{d}/rows.csv"):
        rows += list(csv.DictReader(open(f)))
    for f in glob.glob(f"{d}/new_channels.json"):
        for c in json.load(open(f)):
            k = new.setdefault(c["channel_id"], c)
            k["formats"] = sorted(set(k["formats"]) | set(c["formats"]))

for c in new.values():
    c["age"] = max(c["age_days"], 1)
    lv, sv = [v["views"] or 0 for v in c.get("long", [])], [v["views"] or 0 for v in c.get("shorts", [])]
    c["long_n"], c["long_views"], c["short_n"], c["short_views"] = len(lv), sum(lv), len(sv), sum(sv)
    c["kind"] = "shorts" if c["short_views"] > 4 * c["long_views"] else "long" if c["long_views"] > 4 * c["short_views"] else "mixed"
    mins = [(v["views"] or 0) * (v["seconds"] or 0) / 3600 for v in c.get("long", [])]
    c["watch_hours_at_35pct"] = round(sum(mins) * 0.35)

by = defaultdict(lambda: {"ch": {}, "new": []})
for r in rows:
    if r["channel_id"] and r["channel_age_days"]:
        by[r["format"]]["ch"][r["channel_id"]] = int(r["channel_age_days"])
for c in new.values():
    for f in c["formats"]:
        by[f]["new"].append(c)


def pct(x, n):
    return f"{100 * x / n:.0f}%" if n else "-"


print(f"{'format':<21}{'chans':>6}{'new<=120d':>10}{'share':>7}{'<=45d':>7}{'1k subs':>9}{'of new':>7}{'med subs':>9}{'med views':>11}{'<=45d &1k':>10}")
for f, v in sorted(by.items(), key=lambda kv: -sum(1 for c in kv[1]["new"] if (c["subs"] or 0) >= 1000 and c["age"] <= 45)):
    n = v["new"]
    k = [c for c in n if (c["subs"] or 0) >= 1000]
    y = [c for c in n if c["age"] <= 45]
    yk = [c for c in y if (c["subs"] or 0) >= 1000]
    print(f"{f:<21}{len(v['ch']):>6}{len(n):>10}{pct(len(n), len(v['ch'])):>7}{len(y):>7}{len(k):>9}{pct(len(k), len(n)):>7}"
          f"{median([c['subs'] or 0 for c in n]) if n else 0:>9,.0f}{median([c['views'] or 0 for c in n]) if n else 0:>11,.0f}{len(yk):>10}")

pick = [c for c in new.values() if not a.format or a.format in c["formats"]]
pick.sort(key=lambda c: -(c["subs"] or 0) / c["age"])
print(f"\nFastest by subscribers per day{' in ' + a.format if a.format else ''} ({len(pick)} new channels)")
for c in pick[:a.top]:
    print(f"{c['age']:>4}d {c['subs'] or 0:>8,}s {c['views'] or 0:>12,}v {c['kind']:<6} L{c['long_n']:<3}{c['long_views']:>11,} S{c['short_n']:<3}{c['short_views']:>12,} wh~{c['watch_hours_at_35pct']:>8,} | {(c['country'] or '')[:12]:<12} | {','.join(c['formats'])[:34]:<34} | {(c['name'] or '')[:30]}")
if a.csv:
    cols = "name channel_id url country joined age subs views videos kind long_n long_views short_n short_views watch_hours_at_35pct formats".split()
    with open(a.csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for c in pick:
            w.writerow([";".join(c[k]) if k == "formats" else c.get(k) for k in cols])
