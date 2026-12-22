"""How often does a new channel actually make it?

market_scan.py looks at most-watched videos, so it only sees winners. This
samples ordinary search results (YouTube's default relevance order, this week
and this month, several pages deep), keeps every channel created 14-60 days
ago, and reports what share has reached each subscriber level.
Search still favours larger channels, so treat the result as an upper bound.

    python3 base_rate.py out.json "query one" "query two" ...
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor

from ytdata import YT, RateLimited

out, queries = sys.argv[1], sys.argv[2:]
yt = YT(delay=0.6)
rows = []
try:
    for q in queries:
        for when in ("week", "month"):
            rows += yt.search(q, when=when, kind="video", pages=3)
    ids = sorted({r["channel_id"] for r in rows if r.get("channel_id")})
    with ThreadPoolExecutor(5) as ex:
        chans = [c for c in ex.map(yt.channel, ids) if c]
except RateLimited:
    raise SystemExit("YouTube asked us to slow down: nothing written")
json.dump({"queries": queries, "rows": len(rows), "channels": chans, "failures": yt.failures}, open(out, "w"))
new = [c for c in chans if c["age_days"] is not None and 14 <= c["age_days"] <= 60]
print(len(queries), "queries,", len(rows), "videos,", len(chans), "channels,", len(new), "aged 14-60 days, failures", len(yt.failures))
for lim in (100, 500, 1000, 10000):
    k = sum((c["subs"] or 0) >= lim for c in new)
    print(f"  >= {lim:>6,} subs: {k} = {100 * k / max(len(new), 1):.1f}%")
