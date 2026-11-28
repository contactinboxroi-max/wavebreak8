# Opening study: where do new openings that travel come from? (plan written before any data)

Owner: "1" (find new openings that travel, 2026-11-28), "Let's refine the plan a little bit, treat this like a
research", then "Yes" to the plan below (2026-11-28). Why: our three winning openings are wearing out (boxes
falling: 2 wins, then 5 flops), and 0 of the last 14 new openings were pushed (3 of 32 since 2026-11-16).

## Gate question (days 1 to 2)
Do the same films win on Facebook, TikTok and YouTube as on Instagram? Pass: rank agreement 0.5 or more over at
least 20 films on that channel. A channel that passes becomes an extra free test audience for new openings, and the
study can run faster; one that fails is not used to judge films.

## Main question (days 3 to 16)
Which way of making a new opening gets more Instagram views than the others?
- H1: at least one source beats the others by 3 times or more. H0: all sources perform the same.
- Sources, one new film each per day, rotating through the three daily new-film slots so each gets the same hours
  and days:
  - A: remakes of formats trending in the last 2 weeks (100K+ views, read off their own pages);
  - B: new first scenes for our proven jokes;
  - C: films built to be sent to one specific person.
  - D (real people from licensed stock footage) waits for a second round.
- Opening = the scene in the first second; "new" = it never opened a film of ours. Each film's source is written in
  its `1-idea.md` before it posts and never changed after.
- Held the same: caption form, length 6 to 15 s; how each film was made is recorded.
- Size: 14 films per source (42). Simulated on our own views (SD of log views 0.95, 54 Reels): 14 per source
  catches a 3x difference 91% of the time, 2x 58%, 1.5x 30%.

## Analysis (fixed now)
- Main measure: Instagram views at 24 hours. Second: pushed (over 800 views, the natural gap in our numbers).
- Each source against the other two: rank test on 24 hour views, 5% level, plus push counts.
- A source wins if it is significantly ahead AND its median views are at least 2 times the others'. It then gets most
  new-film slots, on the owner's yes.
- No early calls on the comparison. Running the store goes on: an opening that passes 800 views gets 3 more films
  at once, outside the test.
- Stop line: if all 42 bring no push and no source leads, the making is the problem (next: filming the real mask,
  which needs samples, the owner's call).
- Threats reported: the account's reach changing over two weeks and the Christmas season; slot and time (handled by
  rotation); labels after the fact (blocked); production differences (recorded).

## Results
### Gate question, 2026-11-28: no channel passes; Instagram stays the only judge
- Facebook (`predictor/channels.py`, Meta's fb_reels_total_plays): 30 films on both, rank agreement 0.27; on the 23
  films at least 2 days old, 0.18. Fails. Facebook's own top film, line-pull (1,102 plays), was an Instagram flop
  (167 views). Facebook plays lean slightly toward Instagram's winners (median 274.5 against 188), not enough to judge.
- TikTok (Metricool, TKPO07 views): only 11 films reached TikTok (2026-11-19 to 22; nothing since, though
  `tiktok_posts.json` lists 49 scheduled). Rank agreement 0.32 on 11, too few for the gate. crew-drop (Instagram
  1,376) got 348 on TikTok like the rest; TikTok's best, forty-years (1,304), was an Instagram flop (164).
- YouTube: 3 Shorts, all three picked from Instagram winners, so they cannot answer.
- Threads: nothing posted.
- What it means: each channel picks its own winners. The study runs on Instagram alone, 3 new films a day for 14
  days, as planned.
