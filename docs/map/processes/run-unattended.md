---
type: process
universe: live
status: verified
verified: 2026-08-20
consumes: ["../objects/spine/autonomy-policy.md", "../objects/registries/journal-jsonl.md", "../objects/registries/lessons-json.md", "../objects/registries/decisions-json.md", "../objects/registries/listings-json.md"]
produces: ["../objects/registries/journal-jsonl.md", "../objects/registries/lessons-json.md"]
---

# run-unattended

One cycle of the store operating itself. **SUPERVISED.** `autonomy.ACTIVATION` reads 2026-10-17
(read from the module on 2026-09-22) and that date is a HOLDING date, not an authorization.

## Input → Movement → Output

Live traffic, the registry and the ledger. In: what is wrong. Out: a ranked, authorized, journalled
set of actions plus work orders for the parts needing judgment.

## Why this shape

**The confirmation step was decomposed, not deleted.** Its four jobs went to four places: the
maths to `autonomy.authorize`, the visibility to `journal.jsonl`, the pacing to budgets counted
off that ledger, and the "is this working" to `learn.py` plus a circuit breaker. Deleting the step
outright would have removed the maths along with the permission, because the maths only ever ran
inside that conversation.

**Preflight blocks on registry drift, and a failed check counts as a blocker.** `listings.json`
feeds every margin calculation here, so if it disagrees with live eBay the floors are being
evaluated against fiction. A `verify.py` that cannot run is not a pass. Same distinction as the
"0 aspects" false alarm: could-not-check is not a clean bill of health.

**Memory runs before policy.** Suppression and cooldown are checked first, because both describe
a reason not to act that no amount of reading live data would ever reveal, and both are cheap.

**A shared symptom becomes ONE candidate.** On the first live run 6 of 16 listings showed
impressions with zero views. As 6 separate retitle jobs that reads like 6 copywriting faults and
would burn a fortnight of rehab velocity budget testing the wrong theory. Six at once is evidence
about the store: gallery style, price position, category placement.

**Judgment work is a work order, not a stub.** Generating a title from lane research is a
decision, not a transform. Autopilot emits the diagnosis, the evidence and the constraints; the
agent writes the copy and commits it through the same gate with the same floors.

Citations: `autopilot.py:497` (run), `autopilot.py:225` (propose), `autopilot.py:361`
(_systemic), `autopilot.py:116` (gather), `autonomy.py:455` (preflight).

## Steps

1. `autonomy.preflight()`: clock external, kill switch clear, loss streak under 3, budget left,
   `verify.py` IN SYNC. Red gate means nothing commits.
2. `autopilot.gather()`: traffic via `metrics.traffic`, listing ages, unshipped orders, lessons.
   Every failure reported as a failure, never as a zero.
3. `autopilot.propose()`: rules to candidates. Cold-start listings under 14 days are skipped,
   because a new listing ranks poorly regardless of how busy its lane is.
4. `_systemic()`: collapse a shared symptom, demote the individuals rather than deleting them.
5. `rank()`: priority times learned weight.
6. Per candidate: suppressed? cooling? blocked here? then `autonomy.authorize`.
7. Snapshot the baseline BEFORE acting. No baseline means refuse, because the result could never
   be scored and an unmeasurable action cannot teach anything.
8. Execute inside `write_gate.acting`, which journals on the way out, including on failure.
9. Later: `learn.py` matures the window, scores it, rewrites `lessons.json`.

## Failure modes seen or designed against

- **The loop eating itself.** Retitle Monday, no lift Tuesday, retitle again, and the outcome
  window never closes while each change forces a fresh re-index dip. Cooldown prevents it.
- **Nagging about settled decisions.** `decisions.json` prevents it.
- **Booking an API outage as a loss** and tripping the breaker. `learn.measure` returns None for
  transient failures and the action stays queued.
- **A store-wide honesty ban condemning a truthful listing.** Caught by `selfcheck.py` on the
  first run: "lanyard" was banned globally for the fishing kit, and dive-nav and cruise both ship
  one. Bans are per listing now.

## If you change this

- **Hits:** what happens to a live store at 3am with nobody reading.
- **Guarded by:** `selfcheck.py`, which asserts every play has a metric, a window and an undo
  path, and that the gate is still wired into `list.api()`.

## See

- Doc: `docs/autonomy.md`
- Source: `autopilot.py`, `autonomy.py`, `write_gate.py`, `learn.py`
