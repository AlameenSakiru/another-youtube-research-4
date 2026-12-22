# Which niche reaches the goal in 14 days? 32 niches measured, 22 December 2026

Goal set by the channel owner: the subscribers and watch time for monetization within 14 days, or at least 80% of it. Taken as 800 of 1,000 subscribers **and** 3,200 of 4,000 watch hours by day 14.

## Method
`tools/niche_goal.py` took what was uploaded today and this week for three search phrases per niche (so uploads nobody watches are included), then looked up all 5,874 channels behind them: 1,533 were created 14 to 60 days ago, 526 less than 14 days ago. `tools/niche_day14.py` holds the reading of vidIQ's public daily numbers. Subscribers and views on day 14 are from those numbers. Watch hours are an estimate: views on day 14, share of views on long videos, 60% of public views counted, and the usual share watched for each length (50% up to 3 minutes, 38% to 5, 30% to 15, 26% to 60, 17% above).

**This replaces the 62% in `niche_recheck.md`.** That sample came from ordinary search results, which hide failures.

## Result
| Niche (search set) | New channels, 14-60 days | 800+ subs on day 14 | Both at 80% | Both at 100% | No data | Under 14 days old and already at 80% |
|---|---|---|---|---|---|---|
| ai_tools_news | 6 | 1 | 1 (17%) | 1 | 1 | 0 of 0 |
| what_if_you | 51 | 9 | 8 (16%) | 7 | 5 | 3 of 18 |
| countryballs | 44 | 9 | 6 (14%) | 6 | 7 | 0 of 9 |
| songs | 24 | 4 | 3 (12%) | 3 | 1 | 1 of 6 |
| family_comedy | 50 | 7 | 6 (12%) | 6 | 2 | 2 of 20 |
| romance_drama | 53 | 6 | 4 (8%) | 3 | 7 | 0 of 11 |
| revenge_stories | 63 | 4 | 4 (6%) | 2 | 4 | 0 of 12 |
| power_scaling | 34 | 2 | 2 (6%) | 2 | 6 | 1 of 9 |
| animals | 56 | 3 | 3 (5%) | 1 | 1 | 0 of 21 |
| survival_story | 64 | 4 | 3 (5%) | 2 | 1 | 0 of 28 |
| urban_legend | 43 | 2 | 2 (5%) | 2 | 2 | 1 of 25 |
| simulation | 45 | 3 | 2 (4%) | 2 | 0 | 0 of 12 |
| true_crime | 45 | 2 | 2 (4%) | 1 | 4 | 0 of 13 |
| maps_what_if | 54 | 4 | 2 (4%) | 2 | 4 | 0 of 16 |
| roblox_minecraft | 38 | 2 | 1 (3%) | 0 | 1 | 0 of 10 |
| every_x_explained | 46 | 1 | 1 (2%) | 1 | 0 | 0 of 14 |
| mysteries | 54 | 2 | 1 (2%) | 0 | 1 | 0 of 18 |
| philosophy | 114 | 2 | 2 (2%) | 1 | 4 | 0 of 46 |
| military | 61 | 1 | 1 (2%) | 1 | 6 | 1 of 20 |
| money_animated | 71 | 1 | 1 (1%) | 1 | 0 | 0 of 25 |
| space | 78 | 1 | 1 (1%) | 1 | 2 | 0 of 18 |
| psychology_people | 41 | 0 | 0 (0%) | 0 | 2 | 0 of 12 |
| business_story | 66 | 0 | 0 (0%) | 0 | 0 | 0 of 32 |
| football_quiz | 50 | 2 | 0 (0%) | 0 | 3 | 0 of 11 |
| learn_english | 23 | 1 | 0 (0%) | 0 | 3 | 0 of 6 |
| quiz | 35 | 1 | 0 (0%) | 0 | 0 | 0 of 16 |
| body_if | 66 | 1 | 0 (0%) | 0 | 2 | 1 of 18 |
| history_life | 77 | 0 | 0 (0%) | 0 | 2 | 0 of 35 |
| ambient | 8 | 0 | 0 (0%) | 0 | 0 | 0 of 3 |
| bible | 46 | 0 | 0 (0%) | 0 | 2 | 0 of 17 |
| celebrity_story | 27 | 1 | 0 (0%) | 0 | 0 | 0 of 3 |
| stick_explained | 59 | 0 | 0 (0%) | 0 | 1 | 0 of 35 |

- `ai_tools_news` has only six new channels; `songs` is led by three channels that re-upload Bollywood songs. Neither is usable.
- All six `family_comedy` winners are "What if" channels, so it is the same niche.
- Grouped by what channels really make: "What if YOU" stories 11 of 91 plus 4 of 35 younger than 14 days; countryballs 5 of 32 plus 0 of 9; maps 1 of 58.

## Inside "What if YOU"
| Type | Videos by channels up to 60 days old | 10K+ views | 50K+ | 100K+ |
|---|---|---|---|---|
| One extreme condition ("10% oxygen for 10 years", "inside a volcano") | 38 | 6 | 4 | 3 |
| Born in a country | 67 | 6 | 1 | 1 |
| Born in another time | 39 | 2 | 2 | 2 |

- Copying a title fails: "What If You Grew Up in 100x Gravity?" has 5.1M views on its original; three copies by channels under 20 days old have 600 to 2,300.
- First-week views of "What if YOU" videos by new channels: half under 543, best quarter above 16K, best tenth above 76K, best twentieth above 194K. A few hits decide everything.
- Fastest example: Elyas, 9 days old, 8 videos, 1,610 subscribers, 842K views.

## Does YouTube accept these channels? (added after the owner said a refusal is not acceptable)
`tools/accepted.py` looks for the public "Join" button (paid memberships). It only exists inside the Partner Program, and the payment data behind it was confirmed on every young channel listed below. Switching it on is optional, so each share is a minimum. It proves at least the first level of the program, not advertising income. A missing button does not mean a refusal.

| Niche | Channels up to a year old with 1,000+ subscribers | Join button |
|---|---|---|
| Mysteries | 13 | 4 (31%) |
| Psychology | 15 | 4 (27%) |
| **"What if YOU" stories** | 38 | **9 (24%)** |
| Military | 21 | 4 (19%) |
| True crime | 19 | 3 (16%) |
| Survival stories | 27 | 4 (15%) |
| Philosophy | 36 | 5 (14%) |
| Roblox and Minecraft | 29 | 3 (10%) |
| "What if" maps | 33 | 3 (9%) |
| Business | 12 | 1 (8%) |
| Simulation | 29 | 2 (7%) |
| Animals | 19 | 1 (5%) |
| Countryballs | 42 | 1 (2%) |
| Mafia and romance audio | 45 | 1 (2%) |
| Revenge stories | 41 | 0 |
| Body and health; space; urban legends; quizzes; history | 22; 12; 13; 12; 5 | 0 |

- Only "What if YOU" does well on both questions: growth in 14 days and acceptance.
- A wider sample of the same niche: of 59 "What if YOU" channels up to 90 days old with 1,000+ subscribers, 9 have the button. Youngest: GLITCHLUCK (27 days), StewyVerse (38), Glowing Hoodie (38), Doll Theory (48), Hypo Room (51), The Answer Lab (52). All were created after late September 2026, so they were accepted during or after the November wave.
- Countryballs are therefore a weak backup.

## Risks
- Approval: story and animation channels were reported as hit hard in November 2026 (https://cliptude.com/learn/youtube-demonetized/). A countryball storyteller with 440K subscribers says it lost monetization in April 2026 (https://x.com/AnimeVersus_X/status/2048322981517291648).
- Income: about $0.90 to $1.80 per 1,000 views (vidIQ model).
- The wave is about two months old and may fade.
