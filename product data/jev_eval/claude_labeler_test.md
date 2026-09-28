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

## Result, 2026-09-28 (scored after `claude_labels.json` was committed as 70bcb44)
**Claude does NOT qualify. Bar 2 failed, and the rule was all three.**
1. Counted rows: 176 of 193 = 91.2%. PASS.
2. Disputed rows: 112 of 128 = 87.5%. FAIL (bar 90%).
3. Rounds: 89.5% (94/105), 93.8% (45/48), 92.5% (37/40). PASS.

Beside it, on the same counted rows: Jev 163/193 (84.5%), disputed 109/128 (85.2%); keywords
79/193 (40.9%), disputed 27/128 (21.1%). CORRECTED the same day: the first version of this line
scored Jev's round 1 from `key.json`, its V1 question, while Claude labelled by V2. Scored from
`key_v2.json` Jev's round 1 is 96/105 (91.4%), above Claude's 94/105 (V2 on round 1 is in-sample). Claude kept owner-junk 9 times, dropped owner-keeps 7,
said unclear once.

Where the 17 misses sit: 7 are one call, kids' dive-ring toys and swim arm bands kept in
`swim-training-kit`, which the owner labelled junk. Owner kept both full SUP board sets, a
Hawaiian jewellery set and a hair claw as beach accessories, doll pool floaties as pool
accessories, and the pool party belt; Claude junked them. Owner junked the beach belt bag and
a surfboard mount; Claude kept them.

Round 3 was not fully blind: its label COUNTS were read in `docs/jev.md` before this test.

Found after scoring, so a hypothesis for the next round, not a rule: Claude and Jev agreed on
148 of 193 counted rows and the owner differed from both on 6 (4%). They disagreed on 45 (23%).
An owner who labels only the Claude-Jev disagreements would label about a quarter of a sheet.

## Diagnostic, same day: is Jev set up with less than Claude had? Yes: the store.
Jev is sent the search words only (`jev_filter.classify`); Claude labelled knowing what the
store sells. Rounds 2 and 3 re-run through Jev today, twice in the same session: as set up now,
and with one added sentence, "The store running this search is an eBay store that sells
swimming, pool, beach, snorkel, dive and water sports gear." Raw: `jev_store_context_test.json`.

| | Jev as set up | Jev + store sentence | Claude |
|---|---|---|---|
| Round 2 (48 counted) | 40 (83.3%) | 44 (91.7%) | 45 (93.8%) |
| Round 3 (40 counted) | 25 (62.5%) | 39 (97.5%) | 37 (92.5%) |
| Disputed, rounds 2 and 3 (63) | 51 | 60 | 58 |

Jev-with-store's round 2 misses include the same three rows Claude missed (a jewellery set, a
hair claw, doll pool floats); its one round 3 miss sat at confidence 0.14.
**This is IN-SAMPLE and proves nothing about promotion:** rounds 2 and 3 are where the store
weakness was diagnosed, so the sentence was chosen knowing where it would help. It names no
product. Also note run-to-run spread: Jev "as set up" scored 79.2% and 72.5% on these rounds in
September and 83.3% and 62.5% today. The clean test is fresh lanes.
