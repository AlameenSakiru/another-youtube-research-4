"""Same fair sample for every niche: ordinary search order, this month, channels created 14-60 days ago."""
import json, sys, re, numpy as np
from concurrent.futures import ThreadPoolExecutor
from ytdata import YT, RateLimited
S=(sys.argv[1].rstrip('/')+'/') if len(sys.argv)>1 else './'      # folder for the raw results
Q={
"what_if_you":["what if you animated story","what would happen if you animation","how long would you survive","what if animation explained"],
"maps_what_if":["what if countries map animation","map animation countries","what if us states","countries comparison map"],
"body_health":["what happens to your body when","what happens if you stop animation","health explained animation","inside the human body 3d animation"],
"ai_tools":["ai tools tutorial","ai news","new ai tool free","how to use ai agents"],
"psychology":["psychology of people who","carl jung","stoicism","dark psychology"],
"business":["business case study","how this company became","rise and fall of company","money explained animation"],
"animals":["animal facts","animals explained","wild animals comparison","dangerous animals"],
"horror_animated":["horror story animated","scary story animation","animated horror stories","creepy story animation"],
"how_it_works_3d":["how it works 3d animation","how it is made 3d animation","inside a machine animation","engineering explained animation"],
"quiz":["guess the quiz","general knowledge quiz","riddles quiz","guess the country quiz"],
}
yt=YT(delay=0.55)
for n,qs in Q.items():
    try:
        rows=[r for q in qs for r in yt.search(q,when="month",kind="video",pages=2)]
        ids=sorted({r["channel_id"] for r in rows if r.get("channel_id")})
        with ThreadPoolExecutor(4) as ex: ch=[c for c in ex.map(yt.channel,ids) if c]
    except RateLimited: print("RATE LIMITED at",n,flush=True); raise SystemExit(1)
    json.dump(dict(rows=rows,channels=ch),open(S+f"base-{n}.json","w"))
    new=[c for c in ch if c["age_days"] is not None and 14<=c["age_days"]<=60]
    k=lambda l:sum((c["subs"] or 0)>=l for c in new)
    print(f"{n:16s} videos {len(rows):4d} channels {len(ch):4d} new {len(new):4d}  >=100 {k(100)/max(len(new),1):.0%}  >=500 {k(500)/max(len(new),1):.0%}  >=1000 {k(1000):3d} = {k(1000)/max(len(new),1):.1%}  >=10000 {k(10000)}  median {np.median([c['subs'] or 0 for c in new]) if new else 0:.0f}  fail {len(yt.failures)}",flush=True)
print("DONE",flush=True)
