"""Which niches bring a new channel to a goal within 14 days?

Step 1 (this file): for every niche, take what was uploaded today and this week (so channels nobody watches are seen too),
look up every channel, keep those created 10-60 days ago.
Step 2 (niche_day14.py) reads each candidate's dated numbers and checks where it stood on day 14.

    python3 niche_goal.py out_folder [niche ...]
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ytdata import YT, RateLimited

NICHES = {
    "what_if_you": ["what if you", "what if you were born", "what if you could animated story"],
    "survival_story": ["100 days survival animated story", "how to survive animated story", "zombie apocalypse survival story animation"],
    "urban_legend": ["urban legend animated story", "creepypasta animated", "scary story animated"],
    "family_comedy": ["strict mom animation story", "african parents animation", "american mom vs mom animation"],
    "revenge_stories": ["reddit revenge story", "entitled family story", "my family betrayed me story"],
    "romance_drama": ["billionaire love story audiobook", "mafia boss romance story", "she was rejected full story"],
    "psychology_people": ["psychology of people who", "signs of a person who psychology", "why you do this psychology"],
    "philosophy": ["carl jung", "stoicism", "philosophy explained animated"],
    "bible": ["bible story animated", "bible explained", "book of enoch"],
    "body_if": ["what happens to your body if", "what happens if you never", "human body explained animation"],
    "ai_tools_news": ["claude ai tutorial", "ai news today", "make videos with ai tutorial"],
    "business_story": ["how this company made billions", "business documentary", "rise and fall of company"],
    "celebrity_story": ["what really happened to", "untold story of celebrity", "celebrity documentary"],
    "true_crime": ["true crime documentary", "unsolved case documentary", "fbi case explained"],
    "military": ["weapon explained", "war documentary explained", "special forces explained"],
    "history_life": ["life in ancient rome", "a day in the life medieval", "history explained animated"],
    "space": ["universe documentary", "james webb telescope discovered", "planets explained"],
    "mysteries": ["iceberg explained", "unsolved mysteries explained", "strange discoveries scientists"],
    "maps_what_if": ["what if every country map", "map animation countries", "us states map animation"],
    "countryballs": ["countryballs animation", "countryball story", "countryballs what if"],
    "quiz": ["guess the quiz", "trivia quiz general knowledge", "riddles with answers"],
    "football_quiz": ["guess the football player", "football quiz 2026", "football player animation"],
    "roblox_minecraft": ["roblox animation story", "minecraft animation movie", "roblox horror story animated"],
    "power_scaling": ["who would win animation", "anime what if story", "superhero vs animation"],
    "animals": ["animals that", "animal facts", "10 animals"],
    "simulation": ["marble race", "satisfying simulation", "physics simulation survival"],
    "learn_english": ["learn english through story", "english podcast for beginners", "english listening practice"],
    "ambient": ["rain sounds for sleep", "cozy ambience", "sleep music"],
    "songs": ["original animated song", "ai song", "villain song original"],
    "every_x_explained": ["every type explained", "every level explained", "explained in 10 minutes"],
    "stick_explained": ["stickman explained", "stick figure story", "simple animation explained"],
    "money_animated": ["money explained animated", "how poor boy became rich story animated", "financial mistakes animated"],
}

if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    yt = YT(delay=0.5)
    for n in sys.argv[2:] or NICHES:
        if (out / f"{n}.json").exists():
            continue
        try:
            rows = [r for q in NICHES[n] for when in ("today", "week") for r in yt.search(q, when=when, kind="video", pages=2)]
            ids = sorted({r["channel_id"] for r in rows if r.get("channel_id")})
            with ThreadPoolExecutor(4) as ex:
                ch = [c for c in ex.map(yt.channel, ids) if c]
        except RateLimited:
            raise SystemExit(f"RATE LIMITED at {n}: stop and try later")
        json.dump(dict(rows=rows, channels=ch), open(out / f"{n}.json", "w"))
        new = [c for c in ch if c["age_days"] is not None and 10 <= c["age_days"] <= 60]
        big = sum((c["subs"] or 0) >= 800 for c in new)
        print(f"{n:18s} videos {len(rows):4d} channels {len(ch):4d} aged 10-60 days {len(new):4d}  now 800+ subs {big:3d} = {big / max(len(new), 1):.0%}  failures {len(yt.failures)}", flush=True)
    print("DONE", flush=True)
