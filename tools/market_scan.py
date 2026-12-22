"""Which formats are brand-new channels breaking out in right now?

For each format: search this month's most-watched videos plus Shorts, look up
every channel behind them, and keep the ones created recently.

    python3 market_scan.py formats.json out_dir [--max-age 120]
"""
import argparse
import csv
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ytdata import YT, RateLimited, age_days

ap = argparse.ArgumentParser()
ap.add_argument("formats")
ap.add_argument("out")
ap.add_argument("--max-age", type=int, default=120, help="a 'new' channel is at most this many days old")
ap.add_argument("--workers", type=int, default=5)
ap.add_argument("--delay", type=float, default=0.22)
a = ap.parse_args()
out = Path(a.out)
out.mkdir(parents=True, exist_ok=True)
yt = YT(delay=a.delay)
formats = json.load(open(a.formats))


def log(*x):
    print(*x, file=sys.stderr, flush=True)


def scan(job):
    fmt, q = job
    rows = yt.search(q, when="month", kind="video", length="3to20", sort="views", pages=2)
    rows += yt.search(q, when="month", kind="video", length="over20", sort="views", pages=1)
    rows += yt.search(q, kind="short", pages=1)
    for r in rows:
        r["format"] = fmt
    return rows


def safe(fn, x):
    try:
        return fn(x)
    except RateLimited:
        raise SystemExit("YouTube asked us to slow down: results are incomplete, re-run later with a larger --delay")
    except Exception as e:  # one odd page must not stop the scan
        log("skip", x if isinstance(x, str) else "", repr(e)[:120])
        return None


jobs = [(f, q) for f, qs in formats.items() for q in qs]
with ThreadPoolExecutor(a.workers) as ex:
    rows = [r for part in ex.map(lambda j: safe(scan, j) or [], jobs) for r in part]
log(len(jobs), "searches gave", len(rows), "rows")

shorts = sorted({r["id"] for r in rows if r["short"]})
with ThreadPoolExecutor(a.workers) as ex:
    owners = dict(zip(shorts, ex.map(lambda v: safe(yt.owner, v) or {}, shorts)))
for r in rows:
    if r["short"]:
        o = owners.get(r["id"], {})
        r["channel"], r["ref"] = o.get("author_name"), o.get("author_url")
    else:
        r["ref"] = r["channel_id"]
refs = sorted({r["ref"] for r in rows if r.get("ref")})
log(len(shorts), "Shorts,", len(refs), "channels to look up")
with ThreadPoolExecutor(a.workers) as ex:
    chans = dict(zip(refs, ex.map(lambda c: safe(yt.channel, c), refs)))
log("channels found", sum(1 for c in chans.values() if c))

with open(out / "rows.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow("format query short video_id title views published age_days_video seconds channel channel_id joined channel_age_days subs channel_views channel_videos country".split())
    for r in rows:
        c = chans.get(r.get("ref")) or {}
        w.writerow([r["format"], r["query"], int(r["short"]), r["id"], r["title"], r["views"], r.get("published"),
                    age_days(r.get("published")), r.get("seconds"), c.get("name") or r.get("channel"), c.get("channel_id"),
                    c.get("joined"), c.get("age_days"), c.get("subs"), c.get("views"), c.get("videos"), c.get("country")])

new = {}
for r in rows:
    c = chans.get(r.get("ref"))
    if c and c["age_days"] is not None and c["age_days"] <= a.max_age:
        n = new.setdefault(c["channel_id"], {**c, "formats": set(), "hits": 0})
        n["formats"].add(r["format"])
        n["hits"] += 1
log(len(new), "channels are at most", a.max_age, "days old; reading their uploads")


def detail(cid):
    v, s = yt.uploads(cid, "videos"), yt.uploads(cid, "shorts")
    return cid, v, s


with ThreadPoolExecutor(a.workers) as ex:
    for res in ex.map(lambda c: safe(detail, c), list(new)):
        if not res:
            continue
        cid, v, s = res
        n = new[cid]
        n["long"] = [{k: x.get(k) for k in ("id", "title", "views", "published", "seconds")} for x in v]
        n["shorts"] = [{k: x.get(k) for k in ("id", "title", "views")} for x in s]
for n in new.values():
    n["formats"] = sorted(n["formats"])
json.dump(sorted(new.values(), key=lambda c: -(c["views"] or 0)), open(out / "new_channels.json", "w"), indent=1)
log("done,", len(yt.failures), "requests failed", yt.failures[:3])
if len(yt.failures) > 0.03 * (len(jobs) * 4 + len(shorts) + len(refs)):
    raise SystemExit("too many failed requests: treat this scan as incomplete")
