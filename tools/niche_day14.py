"""Where did each new channel stand 14 days after it was created? Reads vidIQ's public daily numbers and the channel's upload list.

    python3 niche_day14.py folder_from_niche_goal
Writes day14.json: subscribers and views on day 14, share of views on long videos, estimated watch hours.
"""
import html
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

import requests

from ytdata import YT, RateLimited

UNIT = {"K": 1e3, "M": 1e6, "B": 1e9}
num = lambda t: float(t.rstrip("KMB").replace(",", "")) * UNIT.get(t[-1], 1)
ROW = re.compile(r"(\d{1,2} [A-Z][a-z]{2} 20\d\d) ([\d.,]+[KMB]?) (?:[+\-\u2212] ?[\d.,]+[KMB]?|0|[-\u2013\u2014]) ([\d.,]+[KMB]?)")
WATCHED = ((3, .50), (5, .38), (15, .30), (60, .26), (10 ** 9, .17))          # median share of a video that is watched, by length in minutes
ENGAGED = 0.6                                                               # share of public views that count


class SlowDown(RuntimeError):
    """The site refused because of too many requests; the text is the wait it asked for, if any."""


PAUSE = 5.0                                                                 # seconds between pages of the statistics site


def daily(session, handle, cache):
    path = cache / (re.sub(r"\W", "_", handle) + ".json")
    if path.exists():
        return json.loads(path.read_text())
    r = session.get(f"https://vidiq.com/youtube-stats/channel/{handle}/", timeout=25)
    if r.status_code not in (200, 404):                             # asked to slow down: say so, never store it as "no data"
        raise SlowDown(r.headers.get("retry-after") or "")
    time.sleep(PAUSE)
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", r.text))))
    rows = sorted({(datetime.strptime(d, "%d %b %Y").date().isoformat(), num(s), num(v)) for d, s, v in ROW.findall(text)})
    money = re.search(r"([\d.,]+[KMB]?) in 28 d Est\. revenue Est\. ad revenue \(USD\) \$[\d.,]+[KMB]? \$([\d,]+)", text)
    out = dict(status=r.status_code, rows=rows, views28=num(money[1]) if money else None, usd28=num(money[2]) if money else None)
    path.write_text(json.dumps(out))
    return out


def minutes(seconds):
    m = (seconds or 0) / 60
    return m * next(p for lim, p in WATCHED if m <= lim)


def at_day(rows, joined, day):
    """Numbers on that day (straight line between the two nearest snapshots), or None if nothing is known."""
    j = datetime.fromisoformat(joined).date()
    pts = [(0, 0.0, 0.0)] + [((datetime.fromisoformat(d).date() - j).days, s, v) for d, s, v in rows]
    if len(pts) < 2 or pts[-1][0] < day:
        return None
    for (a, s0, v0), (b, s1, v1) in zip(pts, pts[1:]):
        if a <= day <= b:
            k = (day - a) / max(b - a, 1)
            return dict(subs=s0 + k * (s1 - s0), views=v0 + k * (v1 - v0), gap=b - a)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    cache = folder / "vidiq"
    cache.mkdir(exist_ok=True)
    ses = requests.Session()
    ses.headers["User-Agent"] = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"
    yt = YT(delay=0.5)
    res = json.loads((folder / "day14.json").read_text()) if (folder / "day14.json").exists() else {}
    todo = {}
    for f in sorted(folder.glob("*.json")):
        if f.stem == "day14":
            continue
        for c in json.loads(f.read_text())["channels"]:
            if c["age_days"] is not None and 10 <= c["age_days"] <= 60 and (c["subs"] or 0) >= 600 and c["channel_id"] not in res:
                todo[c["channel_id"]] = c
    print(len(todo), "channels to read", flush=True)
    for i, (cid, c) in enumerate(todo.items()):
        try:
            d = daily(ses, c["url"].rstrip("/").split("/")[-1].lower(), cache)
            long_, short = yt.uploads(cid, "videos"), yt.uploads(cid, "shorts")
        except (RateLimited, SlowDown) as e:
            print("asked to slow down, stopping:", e, flush=True)
            break
        except requests.RequestException as e:
            print("skip", c["name"], type(e).__name__, flush=True)
            continue
        lv, sv = sum(v.get("views") or 0 for v in long_), sum(v.get("views") or 0 for v in short)
        watch = sum((v.get("views") or 0) * minutes(v.get("seconds")) for v in long_)
        per_view = watch / max(lv + sv, 1) * ENGAGED / 60                      # hours that count, per public view of the whole channel
        p = at_day(d["rows"], c["joined"], min(14, c["age_days"]))
        res[cid] = dict(name=c["name"], url=c["url"], joined=c["joined"], age=c["age_days"], subs=c["subs"], views=c["views"], long=len(long_), shorts=len(short),
                        long_share=lv / max(lv + sv, 1), length=sorted([v.get("seconds") or 0 for v in long_])[len(long_) // 2] / 60 if long_ else 0,
                        day14=p, hours14=round(p["views"] * per_view) if p else None, usd=(d["usd28"] / d["views28"] * 1000) if d.get("views28") and d.get("usd28") else None,
                        top=max(long_, key=lambda v: v.get("views") or 0)["title"] if long_ else (short[0]["title"] if short else ""))
        if i % 10 == 9:
            (folder / "day14.json").write_text(json.dumps(res))
            print(i + 1, "done", flush=True)
    (folder / "day14.json").write_text(json.dumps(res))
    print("DONE", len(res), flush=True)
