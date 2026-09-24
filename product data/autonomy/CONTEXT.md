# product data/autonomy/

State for the unattended operation of the store. Created 2026-08-20. Full reasoning in
`docs/autonomy.md`.

Everything here is **operational state, not configuration you edit casually**. Three of the five
files are written by code and one of them is evidence.

| File | Written by | Read by | Hand-edit? |
|---|---|---|---|
| `journal.jsonl` | `journal.py` only, append-only | `learn.py`, `autonomy.py` budgets, `selfcheck.py` | **Never.** See below. |
| `lessons.json` | `learn.py`, regenerated each run | `autopilot.py` ranking | No, it is overwritten |
| `charter.json` | Claude, only after the owner's yes in chat, committed to master the same day | `charter.py`, and through it `autonomy.py`, `autopilot.py`, `goals.py`, `inbox.py`, `tickets.py`, `scorecard.py`, `watchers_prep.py` | **Only on the owner's word.** It is the owner's decisions and nothing else |
| `tickets.jsonl` | `tickets.py` only, append-only | `tickets.py check` before a publish, `inbox.py` | **Never.** A card's state is worked out from its events |
| `decisions.json` | a human, or an agent recording a decision | `autopilot.py` suppression | **Yes, this is the one you edit** |
| `calendar.json` | whoever adds or pays an obligation (`goal`, `last_result` since 2026-09-24) | `due.py`, `goals.py`, `inbox.py`, `autopilot.py` | Yes. Mark a paid item done, never delete it |
| `state.json` | `autonomy.py` on first activation | `autonomy.mode()` | No |
| `STOP` | `autonomy.py --stop`, or `touch` | every `authorize()` call | Yes, creating or deleting it is the kill switch |
| `clock_cache.json` | `clock.py` | `clock.py` fallback | No |

## Why the journal is never edited

It is the accountability record that replaced "the owner saw it before it happened". Append-only
is load-bearing for two reasons: a crash mid-rewrite cannot corrupt history, and an agent that can
rewrite its own account of what it did can quietly launder a bad decision. An outcome is a NEW
line referencing the action's id, never a mutation of the action's line.

Budgets are counted off it rather than held in a counter, so a crashed run cannot forget what it
already spent, and the count and the audit trail can never disagree.

`python journal.py --undo <id>` prints the reversal command for any action.

## decisions.json is the memory, and it is the file that needs a human

It holds decisions the agent must not re-litigate. Without it an unattended agent re-proposes
every decision that was already made and lost, forever, because a decision leaves no trace in the
data it reads. The ski kit has no video ON PURPOSE, and a missing-video rule will nag about it
daily until someone gives in and builds one nobody wanted.

**Every entry needs `review_on`, or an explicit `null` for never.** A suppression with no expiry
lets a decision made under one set of facts silently govern a different set two months later.
`selfcheck.py` fails an entry with no `review_on` field and warns on ones past their date.

When a suppression expires the candidate comes back for a fresh look. That is the point: this file
freezes decisions, not thinking.

## charter.json is the owner's, and nothing else lives in it

Goals, limits, freezes and one approval dial per kind of action (`python charter.py` prints it in
plain words). It holds no fact about the store, because every "where are we" number is worked out
fresh by `goals.py`. Every entry carries a source and a review date, and `charter.py` refuses to
load a charter whose four owner-only kinds are not `never`. Added 2026-09-24,
`docs/goal-driven-design.md`.

## STOP

Presence halts every autonomous action, whatever else is green. A file rather than a flag so it
survives a crash, a new container and a new session. `WAVEBREAK_AUTOPILOT=off` in the environment
does the same thing.
