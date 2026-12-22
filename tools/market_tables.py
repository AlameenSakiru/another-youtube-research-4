"""Every number in first_party_channel_data.md, from the raw scans.

    python3 market_tables.py <out folder> <base-rate folder> <scan folder> [<scan folder> ...]

Writes format_summary.csv, title_types.csv and new_channels.csv. The last one has no names, ids or links:
one row per channel with its age, size and output, which is all the tables need."""
import csv
import glob
import json
import re
import sys
from collections import defaultdict
from statistics import median, quantiles

out, base, *dirs = sys.argv[1:]
rows, new = [], {}
for d in dirs:
    for f in glob.glob(f"{d}/rows.csv"):
        rows += list(csv.DictReader(open(f)))
    for f in glob.glob(f"{d}/new_channels.json"):
        for c in json.load(open(f)):
            k = new.setdefault(c["channel_id"], c)
            k["formats"] = sorted(set(k["formats"]) | set(c["formats"]))

for c in new.values():
    c["age"], c["subs"], c["views"] = max(c["age_days"], 1), c["subs"] or 0, c["views"] or 0
    L, S = c.get("long", []), c.get("shorts", [])
    c["ln"], c["lv"], c["sn"], c["sv"] = len(L), sum(v["views"] or 0 for v in L), len(S), sum(v["views"] or 0 for v in S)
    c["kind"] = "Shorts-led" if c["sv"] > 4 * c["lv"] else "long-led" if c["lv"] > 4 * c["sv"] else "mixed"
    c["hours"] = sum((v["views"] or 0) * (v["seconds"] or 0) for v in L) / 3600 * 0.35
    c["mins"] = sum((v["seconds"] or 0) for v in L) / 60 / len(L) if L else 0
N = [c for c in new.values() if c["age"] <= 120]
print(f"{len(rows)} search results, {len({r['channel_id'] for r in rows})} channels, {len(N)} of them at most 120 days old")

seen, fresh = defaultdict(set), defaultdict(list)
for r in rows:
    if r["channel_id"]:
        seen[r["format"]].add(r["channel_id"])
for c in N:
    for f in c["formats"]:
        fresh[f].append(c)
table = []
for f, n in fresh.items():
    y, k = [c for c in n if c["age"] <= 45], [c for c in n if c["subs"] >= 1000]
    table.append(dict(format=f, channels_seen=len(seen[f]), new_120d=len(n), new_45d=len(y), new_with_1k_subs=len(k), share_of_new=round(100 * len(k) / len(n)),
                      under_45d_with_1k=sum(c["subs"] >= 1000 for c in y), median_subs=round(median(c["subs"] for c in n))))
table.sort(key=lambda t: -t["under_45d_with_1k"])
w = csv.DictWriter(open(f"{out}/format_summary.csv", "w"), table[0].keys())
w.writeheader(), w.writerows(table)
for t in table:
    print("|", " | ".join(str(v) for v in t.values()), "|")

print("\nage | channels | 100 subs | 500 | 1,000 | 4,000 h | both | fan tier | 10M Shorts views")
for a in (14, 21, 30, 45, 60, 90, 120):
    g = [c for c in N if c["age"] <= a]
    k = [c for c in g if c["subs"] >= 1000]
    print("|", a, "|", len(g), "|", sum(c["subs"] >= 100 for c in g), "|", sum(c["subs"] >= 500 for c in g), "|", len(k), "|", sum(c["hours"] >= 4000 for c in g), "|", sum(c["hours"] >= 4000 for c in k), "|",
          sum(c["subs"] >= 500 and (c["hours"] >= 3000 or c["sv"] >= 3e6) for c in g), "|", sum(c["sv"] >= 1e7 for c in g), "|")

print("\nsubscribers per 1,000 views (channels with at least 5,000 views)")
for kind in ("long-led", "Shorts-led", "mixed"):
    q = [1000 * c["subs"] / c["views"] for c in N if c["kind"] == kind and c["views"] >= 5000]
    p = quantiles(q, n=4)
    print(f"| {kind} | {len(q)} | {p[0]:.2f} | {p[1]:.2f} | {p[2]:.2f} | {1e6 / p[1]:,.0f} | {1e6 / p[2]:,.0f} |")

y = [c for c in N if c["age"] <= 45]
for name, g in (("1,000+ subs", [c for c in y if c["subs"] >= 1000]), ("under 1,000", [c for c in y if c["subs"] < 1000])):
    print(f"\n<=45 days, {name}: n={len(g)}, median long videos {median(c['ln'] for c in g)}, Shorts {median(c['sn'] for c in g)}, uploads a day {median((c['ln'] + c['sn']) / c['age'] for c in g):.2f}, "
          f"median length of long videos {median([c['mins'] for c in g if c['ln']]):.1f} min, led by long videos {100 * sum(c['kind'] == 'long-led' for c in g) / len(g):.0f}%, by Shorts {100 * sum(c['kind'] == 'Shorts-led' for c in g) / len(g):.0f}%")
best = [max((v["views"] or 0) for v in c["long"]) / max(c["lv"], 1) for c in y if c["subs"] >= 1000 and c["ln"] >= 3 and c["lv"]]
print(f"share of all long-video views that came from the single best video: median {100 * median(best):.0f}% (n={len(best)})")

for f in sorted(glob.glob(f"{base}/*.json")):
    b = json.load(open(f))
    b = b["channels"].values() if isinstance(b["channels"], dict) else b["channels"]
    age = next(k for k in next(iter(b)) if "age" in k)
    b = [c for c in b if c[age] and 14 <= c[age] <= 60]
    print("\nbase rate", f.split("/")[-1], "channels 14-60 days old:", len(b), {k: f"{100 * sum((c['subs'] or 0) >= k for c in b) / max(len(b), 1):.1f}%" for k in (100, 500, 1000, 10000)})

with open(f"{out}/new_channels.csv", "w") as fh:
    w = csv.writer(fh)
    w.writerow("formats age_days subscribers total_views long_videos long_views average_minutes shorts shorts_views est_watch_hours led_by".split())
    for c in sorted(N, key=lambda c: (c["age"], -c["subs"])):
        w.writerow([" ".join(c["formats"]), c["age"], c["subs"], c["views"], c["ln"], c["lv"], round(c["mins"], 1), c["sn"], c["sv"], round(c["hours"]), c["kind"]])
