"""Which channels has YouTube accepted for payment? The public "Join" button (memberships) only exists inside the Partner Program.
Switching it on is optional, so every share is a minimum.

    python3 accepted.py folder_from_niche_goal out.json niche [niche ...]
"""
import json
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ytdata import YT, RateLimited, walk


def joined_program(yt, url):
    data = yt._page(url.replace("http://", "https://"), keep=False)
    if not data.get("header"):
        return None
    return "Join" in [t for t in walk(data["header"], "title") if isinstance(t, str)]


if __name__ == "__main__":
    folder, out, niches = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
    done = json.loads(out.read_text()) if out.exists() else {}
    yt = YT(delay=0.55)
    random.seed(3)
    for n in niches:
        ch = [c for c in json.loads((folder / f"{n}.json").read_text())["channels"] if c["age_days"] is not None and c["age_days"] <= 365 and (c["subs"] or 0) >= 1000]
        random.shuffle(ch)
        ch = ch[:45]
        todo = [c for c in ch if c["channel_id"] not in done]
        try:
            with ThreadPoolExecutor(3) as ex:
                for c, j in zip(todo, ex.map(lambda c: joined_program(yt, c["url"]), todo)):
                    done[c["channel_id"]] = dict(name=c["name"], url=c["url"], age=c["age_days"], subs=c["subs"], join=j)
        except RateLimited:
            print("RATE LIMITED: stop", flush=True)
            break
        out.write_text(json.dumps(done))
        r = [done[c["channel_id"]] for c in ch if c["channel_id"] in done and done[c["channel_id"]]["join"] is not None]
        k = sum(x["join"] for x in r)
        print(f"{n:18s} up to a year old with 1,000+ subs: {len(r):3d}  accepted (Join button): {k:3d} = {k / max(len(r), 1):.0%}", flush=True)
    print("DONE", len(yt.failures), "failures", flush=True)
