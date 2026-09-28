# Can Claude's labels stand in for the owner's? Preregistered 2026-09-28, before any labelling.

Owner asked for this ("test yourself", 2026-09-28) as a cheaper route than a fresh
owner-labelled round. `jev_label_sheet.py` says the owner must label because scoring Jev
against an LLM's labels only measures whether two models agree. This test measures the step
that rule skips: does Claude agree with the OWNER, on the owner's own past labels.

## Method
- Claude labels every row of `sheet.json` (110, round 1), `c_sheet.json` (55, round 2) and
  `bb_sheet.json` (49, round 3): 214 rows, from lane, query, title and price only.
- Blind: `labels.json`, `c_labels.json`, `bb_labels.json` and every `*key*.json` stay unopened
  until Claude's labels are written to `claude_labels.json` and committed.
- Labels: keep / junk / unclear, by `CRITERIA_V2` in `jev_label_sheet.py` (parts and add-ons
  FOR the item named in the query count as keep), read with this store's context (it sells
  water sports, swim, dive and beach gear), as the owner did.

## Scoring
- Counted rows: those the owner labelled keep or junk. Owner "unclear" rows are excluded.
- A Claude "unclear" on a counted row is a miss.
- "Disputed" rows: where the keyword filter and Jev disagreed, from the key files.

## Bars (all three, or Claude's labels do not replace the owner's)
1. Agreement with the owner on counted rows: 90% or more.
2. Agreement on counted DISPUTED rows: 90% or more (Jev scored 71% to 74% there).
3. Every round (1, 2, 3) at 85% or more.

Reported beside the bars, not part of them: how often Claude keeps what the owner called junk
(the direction that contaminates a lane's typical price), and the reverse.
