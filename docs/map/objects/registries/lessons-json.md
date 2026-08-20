---
type: object
cluster: registries
universe: live
status: verified
verified: 2026-08-20
entity: product data/autonomy/lessons.json
---

# lessons-json

Per-play win rates and the weight `autopilot.py` multiplies into its ranking. Regenerated whole by
`learn.py` on every run. This is the only file in the repo whose contents change what the agent
chooses to do next.

## Why this shape

**Aggregation is by PLAY, not by class.** "COPY worked" is not a usable finding. "Putting a size
word in the title lifted CTR on 3 of 4 listings" is. A class says which lever was pulled; a play
says which theory was being tested.

**Under n=3 a play cannot move its own weight at all.** This store produces a handful of data
points a month. A loop that swung on n=1 would be learning noise, and would do it with total
confidence. Below the threshold the weight is pinned at exactly 1.0 and the confidence reads
`none`.

**Confidence is capped at `moderate`.** No sample size this store can reach soon justifies more,
and a label of `high` would invite exactly the over-reading the threshold exists to prevent.

**Weights are bounded to 0.5 to 1.5.** A learned weight nudges the order candidates are tried in.
It is not allowed to override priority entirely, because priority encodes what the problem costs
the store and that does not stop being true because three attempts went badly.

**WHAT IT IS LEARNING ABOUT, STATED IN THE FILE ITSELF.** Measured 2026-08-20: 16 kits, 1424
impressions, 26 views, ZERO transactions over 30 days. Every verdict here is therefore a TRAFFIC
verdict. A traffic win is a real but partial proxy for profit, and quoting one as a sales result
is the same error as reading Browse ACTIVE listings as demand. The `_note` inside the file carries
this warning so the next agent reads it without reading this card.

Citations: `learn.py:124` (rebuild_lessons), `learn.py:68` (MIN_N), `learn.py:80`
(weight_for), `autopilot.py:405` (rank).

## Shape

- `plays{}`: keyed by play name. Each carries `n_scored`, `win`, `loss`, `flat`, `unmeasurable`,
  `metric`, `confidence`, `weight`, `listings[]`.
- `thresholds{}`: the win and loss percentages, the per-metric noise floors, and `min_n`, recorded
  so a reader can tell what a verdict meant at the time it was written.
- `listing_notes{}`: carried forward across regenerations, not overwritten.
- `generated`, `generated_clock_source`: whether the date was externally verified.

## Connected to

- **owns:** the ranking multiplier for every candidate action.
- **derived from:** `journal.jsonl` outcomes only. It has no independent state, so deleting it
  costs nothing permanent: the next `learn.py` run rebuilds it from the ledger.

## If you change this

- **Hits:** the ORDER autopilot tries things in, nothing else. A weight cannot authorize an action
  the policy would refuse, cannot raise a cap, and cannot lower a margin floor.
- **Do not hand-edit.** The next `learn.py` run overwrites the whole file. To change behaviour
  durably, change the rule in `autopilot.py` or add a suppression in `decisions.json`.

## Surfaces

| Surface | Role |
|---|---|
| `learn.py` | the only writer, full regeneration each run |
| `autopilot.rank` | reads `weight` |
| owner | `python learn.py --show` |

## See

- Source: `product data/autonomy/lessons.json`
- Writer: `learn.py`
- Doc: `docs/autonomy.md`
