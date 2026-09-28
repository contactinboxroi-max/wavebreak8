# Jev round 4: may Jev DECIDE which eBay listings count? Preregistered 2026-09-28, before any row was fetched.

Owner: "Go" (2026-09-28), to decide the same day whether Jev gets more responsibility.

## The responsibility being tested
Jev, with one store sentence added, becomes the DECIDER of which eBay listings count in a lane
read (`lane_deep.read_lane`); the keyword filter becomes the logged second opinion; Jev rows under
0.5 confidence are flagged in the report; if Jev is unreachable the keyword filter decides.
Nothing else: no price, profit, stock, brand, listing words, photo match or card.

## Frozen before labelling
- Lanes: `round4_lanes.json`. Main: the five in `main`. The keyword arm is each lane's spec exactly
  as written for today's batch (`winner_candidates_2026-09-28*.json`), before this test existed.
- Rows: eBay Browse search on each `q` (fixed price, new, limit 100), the first 40 unique titles
  in API order. Saved as `d_sheet.json` with no verdicts.
- Jev setup: `jev_filter.CRITERIA` (V2) and the `classify` call, batches of 10, with the state key
  `store` and this sentence prepended to each instruction: "The store running this search is an
  eBay store that sells swimming, pool, beach, snorkel, dive and water sports gear." Run ONCE;
  a batch that errors is retried, nothing is re-run to change an answer.

## Order of work
1. Fetch `d_sheet.json` and commit it.
2. Claude labels every row (keep / junk / unclear, V2 criteria, store context) WITHOUT seeing any
   Jev or keyword verdict, and commits `d_claude.json`.
3. Run the keyword filter and Jev; commit `d_key.json`.
4. Owner list: every row where Claude and Jev differ (a Claude "unclear" counts as differing), plus
   10 rows drawn at random (seed 20260928) from rows where they agree, shuffled together so the
   owner cannot tell which is which. Owner labels keep / junk / unclear in chat.

## Truth used for scoring
Owner label where given (owner "unclear" rows are excluded); otherwise the shared Claude-Jev
answer. This fallback favours Jev on rows where both are wrong together, which is why the guard
below exists.

## Bars: the three conditions in `jev_score.py`, unchanged, plus one guard. All must pass.
1. Rows where Jev and the keyword filter disagree: Jev right on at least 2 of 3.
2. Jev's mean confidence on wrong answers is below its mean on right answers by more than 0.05.
3. Per lane, the median price of Jev's kept rows is closer to the truth-kept median than the
   keyword filter's, in more lanes than the keyword filter wins (ties count for neither).
4. GUARD: the owner overrules the shared Claude-Jev answer on at most 2 of the 10 sampled agreed
   rows. More than 2 means the shortcut is unsafe and this test does not count.

## Enough evidence
If condition 1 has fewer than 15 counted rows, the backup lanes are added one at a time, in
order, until it has 15 or the backups run out. If it still has fewer than 15, the result is
INCONCLUSIVE, not a pass.

## What a pass means
It licenses the OWNER to decide; it decides nothing by itself. A fail leaves Jev as a second
opinion with the store sentence.

## Result, 2026-09-28: FAIL. Jev stays a logged second opinion; nothing changes.
Owner labelled all 40 listed rows keep ("Keep: 1-40", `d_labels.json`), so truth is keep on all 171.
- GUARD: owner overruled the shared Claude-Jev answer on 0 of 10 sampled rows. PASS.
- Condition 1: 22 disputed rows; Jev right 12 (54.5%), keywords 10. FAIL (bar 2 of 3).
- Condition 2: confidence right 0.590 (144), wrong 0.197 (27), gap +0.392. PASS.
- Condition 3: lanes won Jev 1, keywords 2, tied 2. FAIL.
Claude: 167 of 171 right; the 4 misses were its "unclear" rows (automotive and RV seals), all keep.

Where Jev failed: 25 of its 27 wrong answers were in `hummingbird-wind-chime`, including the exact
item searched ("Large Hummingbird Wind Chimes Outdoor Garden Decor Black Aluminum Tubes"). 24 of
the 27 sat under 0.5 confidence; 58 of 171 answers were under 0.5 in all.
Probable cause, a HYPOTHESIS not tested here: two parts of the setup describe the store as it was.
`CRITERIA_V2` lists "decorations" as junk (written when every lane was water sports gear), and the
frozen store sentence says the store sells water sports gear, while it now sells home, kitchen,
garden and car items. Testing a corrected setup needs fresh lanes, never a re-run of these.
The sentence was frozen before this was noticed; the owner was told before labelling.
