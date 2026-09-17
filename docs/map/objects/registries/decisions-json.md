---
type: object
cluster: registries
universe: live
status: verified
verified: 2026-08-20
entity: product data/autonomy/decisions.json
---

# decisions-json

Standing decisions the agent must not re-litigate, each with a review date. The one file under
`product data/autonomy/` that a human is expected to edit.

## Why this shape

**A decision leaves no trace in the data.** The ski kit has no video ON PURPOSE: it is seasonal,
its lane data window is November to February, and it is parked. Nothing about that appears in a
traffic report. So a rule that flags listings without video will flag it today, tomorrow and every
day after, and an agent working the list will eventually build a video nobody wanted for a listing
nobody is searching for yet. The same is true of every decision already made and lost.

Memory of what was DECIDED is as load-bearing as memory of what HAPPENED. `journal.jsonl` is the
second. This is the first.

**Every entry needs `review_on`, or an explicit `null` for never.** A suppression with no expiry
lets a decision made under one set of facts silently govern a different set two months later. When
the date passes the suppression lifts on its own and the candidate comes back for a fresh look.
That is the point: this file freezes decisions, not thinking.

**It suppresses, it does not hide.** A suppressed candidate is reported as SETTLED with its
reason, and `--explain` prints them all. A filter you cannot see is indistinguishable from a bug.

**`never_touch_copy` is separate and has no expiry**, because those entries are not decisions
about timing, they are the honesty positions the store's moat is built on. An agent optimizing a
title for click-through is exactly the thing that would quietly sand off "unpadded" or "4 real
tools".

Citations: `autopilot.py:169` (suppressed), `autopilot.py:414` (execute checks it first),
`selfcheck.py:189` (freshness audit).

## Shape

- `suppress[]`: `key` (a `listings.json` key or an ItemID), `plays[]`, `reason`, `review_on`,
  `source` naming where the decision came from.
- `never_touch_copy{}`: per-listing phrases that must survive any rewrite.
- Seeded 2026-08-20 from `CLAUDE.md`: 5 suppressions, 2 permanent.

## Connected to

- **owns:** which candidates never reach the policy gate at all.
- **read by:** `autopilot.suppressed`, on every candidate, before anything else.

## If you change this

- **Hits:** what autopilot proposes. Adding an entry silences a whole class of candidate for one
  listing until its review date.
- **Does not hit:** the policy floors. A suppression cannot authorize anything, only prevent it.
  It is a brake, never an accelerator.
- **Guarded by:** `selfcheck.py` FAILS an entry with no `review_on` field and WARNS on entries
  past their date, because an expired suppression that nobody revisits is a decision rotting in
  place.

## Surfaces

| Surface | Role |
|---|---|
| `autopilot.suppressed` | the only reader |
| `selfcheck.check_decisions_are_fresh` | freshness audit |
| owner or agent | edits it when a decision is made |

## See

- Source: `product data/autonomy/decisions.json`
- Doc: `docs/autonomy.md`, `product data/autonomy/CONTEXT.md`
