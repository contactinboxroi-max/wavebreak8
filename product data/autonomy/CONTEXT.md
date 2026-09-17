# product data/autonomy/

State for the unattended operation of the store. Created 2026-08-20. Full reasoning in
`docs/autonomy.md`.

Everything here is **operational state, not configuration you edit casually**. Three of the five
files are written by code and one of them is evidence.

| File | Written by | Read by | Hand-edit? |
|---|---|---|---|
| `journal.jsonl` | `journal.py` only, append-only | `learn.py`, `autonomy.py` budgets, `selfcheck.py` | **Never.** See below. |
| `lessons.json` | `learn.py`, regenerated each run | `autopilot.py` ranking | No, it is overwritten |
| `decisions.json` | a human, or an agent recording a decision | `autopilot.py` suppression | **Yes, this is the one you edit** |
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

## STOP

Presence halts every autonomous action, whatever else is green. A file rather than a flag so it
survives a crash, a new container and a new session. `WAVEBREAK_AUTOPILOT=off` in the environment
does the same thing.
