---
type: object
cluster: registries
universe: live
status: verified
verified: 2026-08-20
entity: product data/autonomy/journal.jsonl
---

# journal-jsonl

The append-only record of what the agent did, why, and how to undo it. One JSON object per line.
Four entry types: `action`, `outcome`, `refusal`, `note`.

## Why this shape

**It is two thirds of what the removed confirmation step used to do.** That step did three jobs:
permission, accountability (the owner SAW the before and after), and reversibility (the owner knew
what changed, so could put it back). `autonomy.py` is the permission job. This file is the other
two. An unattended agent that cannot be audited is not autonomous, it is unaccountable, and the
difference is entirely whether a record like this exists.

**Append-only is load-bearing, not a storage preference.** An outcome is a NEW line referencing
the action's id, never a mutation of the action's line. Two reasons: a crash mid-rewrite cannot
corrupt history, and an agent that can rewrite its own account of what it did can quietly launder
a bad decision. The file is the evidence.

**Budgets are counted off it rather than held in a counter.** So a crashed run cannot forget what
it already spent, and the count and the audit trail can never disagree.

**Every action carries the literal reversal command**, not a description of one. The rule in
`autonomy.py` is that a class with no undo path cannot be autonomous, which is what makes
`PURCHASE` structurally impossible rather than merely disallowed.

**A refusal is recorded too.** An agent that silently declines to act looks identical to an agent
that had nothing to do, and those are very different stores. Dry runs do NOT record refusals: one
per candidate per run would bury the real history under thousands of "SUPERVISED until" lines.

Citations: `journal.py:87` (record), `journal.py:167` (spent_today), `journal.py:178`
(matured), `autonomy.py:347` (authorize reads the budget), `write_gate.py:196`.

## Shape

- `action`: `id`, `date`, `date_source`, `class`, `key`, `action`, `reason`, `reversal`,
  `before`, `after`, `metric`, `window_days`, `dry_run`, `play`, `baseline`.
- `outcome`: `action_id`, `verdict` (win / loss / flat / unmeasurable), `before`, `after`, `note`.
- `date_source` records whether the date was externally verified. The container clock has jumped
  twice in this repo's history.
- `baseline` is the metric snapshot taken IMMEDIATELY BEFORE the action, so `learn.py` never has
  to reconstruct one after seeing the result.

## Connected to

- **owns:** the history of every autonomous action, and the evidence for every lesson.
- **feeds:** `learn.py` scoring, `autonomy.py` budgets and the loss-streak circuit breaker.

## If you change this

- **Hits:** budgets immediately (a deleted line hands the agent back a spent allowance), the
  circuit breaker, and every weight in `lessons.json`.
- **Does not hit:** anything on eBay. This records history, it does not make it.
- **Never hand-edit it.** See above.

## Surfaces

| Surface | Role |
|---|---|
| `journal.py` | the only writer |
| `learn.py`, `autonomy.py`, `selfcheck.py` | readers |
| owner | `python journal.py --tail 30`, `--undo <id>`, `--pending`, `--matured` |

## See

- Source: `product data/autonomy/journal.jsonl`
- Writer: `journal.py`
- Doc: `docs/autonomy.md`, `product data/autonomy/CONTEXT.md`
