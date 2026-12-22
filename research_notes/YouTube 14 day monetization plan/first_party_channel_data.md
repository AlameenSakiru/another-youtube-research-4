# What brand-new channels are really doing on YouTube (own measurements, 22 December 2026)

**Evidence label for everything here: DATA (first-party).** I read YouTube's public search and channel pages with a small script (`tools/ytdata.py`, `tools/market_scan.py`) and calculated the tables with `tools/market_tables.py`. The anonymised rows are in `data/new_channels.csv` and `data/format_summary.csv`, so anybody can check the sums.

**What was measured**
- 28 faceless-friendly formats, 6,056 search results, 4,664 channels, of which **1,389 were at most 120 days old**.
- For every young channel: join date, subscribers, total views, and its most recent long videos and Shorts with their lengths and views.

**What this cannot show**
- The searches were sorted by views, so the winners are over-represented. The real average new channel does far worse. The "base rate" section below is the fairer estimate, and even that one is too optimistic.
- Watch hours are not public. I estimated them as views × length × 35% watched.
- Public pages do not show whether a channel is monetised.
- Subscriber counts are rounded by YouTube.

## 1. Is it possible in 14 days?

### Takeaway
Yes, but it is rare, even among the channels that search shows because they did well. Out of 175 channels at most 14 days old, 9 had 1,000 subscribers and 4 of those probably had 4,000 watch hours too. At three weeks it was 11 of 318, at 30 days 35 of 498. **None of the 498 youngest channels got there through Shorts views.**

| Channel age | Channels | 100+ subs | 500+ | 1,000+ | ~4,000 h | 1,000 subs **and** ~4,000 h | Fan-funding tier (500 subs and 3,000 h or 3M Shorts views) | 10M Shorts views |
|---|---|---|---|---|---|---|---|---|
| up to 14 days | 175 | 20 | 12 | 9 | 8 | **4 (2.3%)** | 4 | 0 |
| up to 21 days | 318 | 63 | 38 | 20 | 27 | **11 (3.5%)** | 19 | 0 |
| up to 30 days | 498 | 122 | 77 | 48 | 66 | **35 (7.0%)** | 52 | 0 |
| up to 45 days | 794 | 281 | 187 | 134 | 164 | **103 (13%)** | 145 | 2 |
| up to 60 days | 989 | 400 | 276 | 204 | 239 | 155 (16%) | 216 | 7 |
| up to 90 days | 1,251 | 590 | 420 | 321 | 348 | 237 (19%) | 332 | 17 |
| up to 120 days | 1,389 | 696 | 500 | 388 | 411 | 286 (21%) | 396 | 23 |

Rows are cumulative. These shares are for channels that surfaced in most-watched searches, so they are upper bounds, not odds for an average newcomer.

**Examples of very young channels that got there (22 Dec 2026, public pages):** Battleworld Central, 6 days old, 9,860 subscribers, 8.18M views, 5 long videos; FEDERAL CASE FILES, 12 days, 3,750 subscribers, 12 long videos of about 24 minutes; THE AI WAY, 13 days, 2,870 subscribers; MegaProcess 3D, 13 days, 2,420 subscribers, 11 long videos of about 24 minutes, one with 341K views; Shawon Archive, 21 days, 6,100 subscribers. Trakin AI Hindi (19 days, 17,900) belongs to an established brand, so it is not a fair comparison.

## 2. A fairer base rate for this niche

I searched broad geography and "what if" terms sorted by relevance instead of views, and kept channels between 14 and 60 days old.

| | Channels | 100+ subs | 500+ | 1,000+ | 10,000+ |
|---|---|---|---|---|---|
| Geography / what-if | 138 | 23.9% | 14.5% | **12.3%** | 0% |

So roughly 1 in 8 of the geography channels that YouTube is willing to show in search has 1,000 subscribers within two months. Channels that never surface in search are not counted, so the true rate is lower. A second sample on general terms had only 29 channels in the age range and is too small to use.

## 3. What the winners do differently

### Takeaway
They do not post more. They post **long videos**. Among channels up to 45 days old, both groups uploaded about 0.8 videos a day.

| Channels up to 45 days old | Channels | Long videos (median) | Shorts (median) | Uploads a day | Median long-video length | Led by long videos | Led by Shorts |
|---|---|---|---|---|---|---|---|
| 1,000+ subscribers | 134 | **11** | 2 | 0.78 | 10.7 min | **69%** | 22% |
| Under 1,000 | 660 | 4 | 8 | 0.80 | 10.0 min | 30% | 57% |

This is a correlation. A channel whose long videos fail may switch to Shorts, which would produce the same pattern.

Among winners with at least three long videos, **the single best video brought in a median of 45% of all long-video views** (n = 113). Most of the result comes from one hit, so the plan needs enough different attempts to find it.

## 4. How many views does it take?

Channels up to 120 days old with at least 5,000 views:

| Channel type | Channels | Subscribers per 1,000 views: lower quarter / middle / upper quarter | Views for 1,000 subs at the middle | At the upper quarter |
|---|---|---|---|---|
| Led by long videos | 435 | 1.76 / **2.75** / 4.95 | ~363,000 | ~202,000 |
| Led by Shorts | 509 | 0.65 / **1.09** / 1.99 | ~921,000 | ~501,000 |
| Mixed | 114 | 1.36 / 2.24 / 4.15 | ~447,000 | ~241,000 |

Compare that with watch time: at 8 minutes and about 39% watched, 4,000 hours take only about 77,000 views. **Subscribers are the bottleneck, not watch hours.** A Shorts view brings well under half as many subscribers as a long-video view.

In 61 map channels led by long videos the middle value was a little lower, 2.16 subscribers per 1,000 views.

## 5. Which formats work for new channels right now?

Sorted by the number of channels under 45 days old that already had 1,000 subscribers.

| Format | Channels seen | New (≤120 d) | New (≤45 d) | New with 1,000+ subs | Share of new | ≤45 d with 1,000+ | Median subs of new |
|---|---|---|---|---|---|---|---|
| AI-generated films | 154 | 51 | 21 | 38 | 75% | 12 | 2,860 |
| Quiz | 252 | 74 | 35 | 33 | 45% | 12 | 778 |
| Business and money | 227 | 80 | 50 | 17 | 21% | 10 | 24 |
| Horror stories | 145 | 29 | 15 | 19 | 66% | 9 | 2,490 |
| **What if / science** | 219 | 81 | 54 | 21 | 26% | 9 | 77 |
| Animals | 213 | 47 | 23 | 16 | 34% | 9 | 325 |
| Psychology | 201 | 56 | 26 | 31 | 55% | 8 | 1,180 |
| **Maps and geography** | 292 | 141 | 85 | 22 | 16% | 6 | 46 |
| **Simulation** | 248 | 87 | 48 | 31 | 36% | 6 | 195 |
| Reddit stories | 116 | 31 | 17 | 13 | 42% | 6 | 730 |
| Movies | 103 | 12 | 12 | 6 | 50% | 6 | 931 |
| Military | 151 | 56 | 38 | 10 | 18% | 6 | 88 |
| Tech and AI | 136 | 17 | 12 | 7 | 41% | 6 | 157 |
| **Comparison** | 192 | 33 | 17 | 11 | 33% | 5 | 186 |
| Body and health | 149 | 49 | 18 | 20 | 41% | 5 | 417 |
| Visual maths | 99 | 24 | 17 | 8 | 33% | 5 | 231 |
| **"2027" topics** | 138 | 16 | 9 | 10 | 62% | 5 | 2,375 |
| History | 238 | 61 | 40 | 13 | 21% | 4 | 23 |
| GTA 6 | 118 | 22 | 12 | 10 | 45% | 3 | 648 |
| List explainers | 170 | 53 | 26 | 13 | 25% | 3 | 123 |
| Mystery and crime | 215 | 57 | 31 | 13 | 23% | 3 | 33 |
| Cars | 144 | 25 | 14 | 8 | 32% | 2 | 535 |
| Stick figures | 187 | 77 | 49 | 10 | 13% | 2 | 28 |
| Engineering disasters | 201 | 78 | 47 | 11 | 14% | 1 | 30 |
| Ambient | 146 | 46 | 30 | 6 | 13% | 1 | 6 |
| Food | 135 | 32 | 14 | 3 | 9% | 0 | 86 |
| Sleep history | 135 | 60 | 41 | 1 | 2% | 0 | 6 |
| Sports | 111 | 18 | 7 | 3 | 17% | 0 | 117 |

**Reading it.** AI films, Reddit stories, movie clips and horror narration grow fastest but are the formats most exposed to the "inauthentic content" and reused-content rules (see policy_risks.md), and passing review is the goal here. Plain maps and geography is the most crowded format of all (141 new channels) with a low share of winners. Where it overlaps with "what if", simulation and comparison, it does better, and it can be made as original, data-driven animation, which is the safest side of the policy line.

**Within geography, by type of title** (channels up to 120 days old with that kind of title; a second scan):

| Title type | Channels | With 1,000+ subs | Videos over 10K / 50K / 200K views | Median length | Subs per 1,000 views |
|---|---|---|---|---|---|
| Map game ("last country standing", "how many fit inside…") | 16 | 75% | 41 / 17 / 4% | 9 min | 1.9 |
| 3D "how it works" | 34 | 38% | 28 / 16 / 7% | 11 min | **4.1** |
| What if | 42 | 38% | 30 / 17 / **8%** | 11 min | 2.5 |
| Every … explained | 64 | 39% | 27 / 12 / 5% | 14 min | 2.5 |

## 6. Topics with recent proof of demand (videos on channels up to 120 days old)

- Drained oceans: 1.49M, 1.26M and 1.13M views. The wave peaked about three weeks before this scan, and plain "We drained X" titles are now saturated, so the idea needs its own mechanic.
- Merging countries: 1.2M. Countries sized by population: 398K, 355K, and 64K in two days on a channel with 593 subscribers. How many countries fit inside Russia: 1.1M.
- "January 1 is NOT New Year in these countries": 154K on a 570-subscriber channel.
- Earth stops spinning: 176K and 73K.
- Map Shorts: countries as tall as their highest mountain 1.2M; rolling countries down a hill 3.9M; Earth without oceans 540K.

## 7. Quality of the data

Scan parts 0, 1, 3, 4, 5 and 6 had no failed lookups; one lookup failed in part 2b and one in the niche scan. All pages were read on 22 December 2026 (UTC).
