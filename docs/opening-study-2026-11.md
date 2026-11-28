# Opening study: where do new openings that travel come from? (plan written before any data)

Owner: "1" (find new openings that travel, 2026-11-28), "Let's refine the plan a little bit, treat this like a
research", "Yes" to the first plan, then (the same day, after the gate): "Why not test on all platforms?" and
"rewrite the plan so every study film goes on all platforms, each judged against its own normal". This is version 2.
Why: our three winning openings are wearing out (boxes falling: 2 wins, then 5 flops), and 0 of the last 14 new
openings were pushed on Instagram (3 of 32 since 2026-11-16).

## How each channel posts today (checked 2026-11-28)
| Channel | How a film goes out | Our normal so far | Where its views are read |
|---|---|---|---|
| Instagram | automatic: the cloud routine (`brand_post.py due --commit`) posts the queue, up to 10 Reels a day (charter) | 164.5 views (median, 54 Reels) | Meta's API, automatic |
| Facebook Page | automatic: the same routine posts the same film as a Facebook Reel, up to 6 a day (charter) | 225 plays (median, 23 films) | Meta's API (`predictor/channels.py`) |
| TikTok | by hand: Claude schedules each film in TikTok Studio in the owner's Chrome (laptop session); charter 10 a day. Metricool refused at its limit on 2026-11-24 and its TikTok numbers stop at 2026-11-22. 9 followers | 350 views (median, 11 films) | TikTok Studio in the owner's Chrome |
| YouTube Shorts | by hand: Claude uploads in YouTube Studio in the owner's Chrome; 3 Shorts so far (2026-11-27), none since; no charter number (the brief said 2 a day) | 1,400 to 2,400 views on the first 3 (all three were Instagram winners) | YouTube Studio in the owner's Chrome |
| Threads | joined 2026-11-27, nothing posted, no tool | none | none |

## Gate question (answered 2026-11-28)
Can another channel stand in for Instagram as a test? No: Facebook and TikTok pick different winners (results
below). That does NOT mean the study needs only Instagram: each channel judges its own results.

## Main question (days 3 to 16)
Which way of making a new opening gets more views, on each channel against that channel's own normal, and over all
channels together?
- H1: at least one source beats the others by 3 times or more. H0: all sources perform the same.
- Sources, one new film each per day:
  - A: remakes of formats trending in the last 2 weeks (100K+ views, read off their own pages);
  - B: new first scenes for our proven jokes;
  - C: films built to be sent to one specific person.
  - D (real people from licensed stock footage) waits for a second round.
- **Every study film goes to Instagram, Facebook, TikTok and YouTube on the same day** (Threads left out: no video
  tool). Instagram and Facebook take it in the routine's queue; TikTok and YouTube are scheduled by Claude in the
  owner's Chrome once a day, half an hour after the Instagram post. Each channel gets its own caption form, as now.
- The three sources rotate through the day's study slots on every channel, so each gets the same hours and days.
- Opening = the scene in the first second; "new" = it never opened a film of ours. Each film's source is written in
  its `1-idea.md` before it posts and never changed after. Held the same: caption form per channel, length 6 to
  15 s; how each film was made is recorded.
- Size: 14 films per source (42 films, 168 posts). On Instagram alone, 14 per source catches a 3x difference 91% of
  the time and 2x 58% (simulated on our views, SD of log views 0.95). With four channels whose rankings agree at only
  0.2 to 0.3, the average over channels is much less noisy: my estimate, about as strong as 30 films per source on
  one channel (2x caught about 85% of the time). That is an estimate, not measured.

## Analysis (fixed now)
- Each post's score: log(views at 72 hours / that channel's normal). 72 hours because TikTok and YouTube views are
  read by hand and keep rising for longer than Instagram's; the normal is each channel's median over the 14 days
  before the study, updated once at the start.
- Main measure: a film's average score over the four channels. Second: each channel's score on its own, and pushed
  or not on Instagram (over 800 views).
- Each source against the other two on the main measure: permutation test, 5% level. A source wins if it is
  significantly ahead AND its median is at least 2 times the others' (on the views scale). Per channel results are
  reported beside it: a source may win on one channel and not another, and that is worth knowing on its own.
- No early calls on the comparison. Running the store goes on: an opening that passes 800 views on Instagram, or 5
  times normal on another channel, gets 3 more films on that channel at once, outside the test.
- Stop line: if all 42 bring no push anywhere and no source leads, the making is the problem (next: filming the real
  mask, which needs samples, the owner's call).
- Threats reported: each channel's reach changing over two weeks and the Christmas season; slot and time (rotation);
  labels after the fact (blocked); production differences (recorded); TikTok and YouTube reads late by some hours
  (all read at 72 hours, give or take 6).

## What it needs
- Instagram and Facebook: nothing new (the routine). Facebook's cap of 6 a day leaves room for the 3 study films.
- TikTok: a laptop session each day with the owner's Chrome signed in to TikTok (it is now).
- YouTube: a laptop session each day, and a daily number from the owner: the study needs 3 Shorts a day.
- The owner: one yes a day on a batch of 3 films, the YouTube number, and the decision on day 17.

## Results
### Gate question, 2026-11-28: no channel stands in for Instagram
- Facebook (`predictor/channels.py`, Meta's fb_reels_total_plays): 30 films on both, rank agreement 0.27; on the 23
  films at least 2 days old, 0.18. Facebook's own top film, line-pull (1,102 plays), was an Instagram flop (167
  views). Facebook plays lean slightly toward Instagram's winners (median 274.5 against 188), not enough to judge.
- TikTok (Metricool, TKPO07 views): 11 films matched (2026-11-19 to 22), rank agreement 0.32. crew-drop (Instagram
  1,376) got 348 on TikTok like the rest; TikTok's best, forty-years (1,304), was an Instagram flop (164).
- YouTube: 3 Shorts, all three picked from Instagram winners, so they cannot answer.
- What it means: each channel picks its own winners, so each is a separate judge, and the study measures all four.
