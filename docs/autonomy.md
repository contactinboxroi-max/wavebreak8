# Running wavebreak8 unattended

Built 2026-08-20. Arms itself on **2026-09-19**, when the owner is back at a desktop.

> **STATUS, 2026-09-24. The two lines above are history.** Arming was deferred to
> `ACTIVATION` 2026-10-17, and since 2026-09-24 crossing that date arms nothing by itself: a class
> runs without a per-action yes only when its dial in the owner's charter
> (`product data/autonomy/charter.json`, `python charter.py`) reads `auto`. A freeze in the
> charter beats any dial. `SCOPED_GRANTS` was replaced by the MEDIA dial, and the margin floors
> are read from the charter. Every check below still runs on an `auto` action.

Read this before changing anything under `autonomy.py`, `write_gate.py`, `autopilot.py`,
`learn.py`, `selfcheck.py` or `product data/autonomy/`.

---

## The one idea

The owner asked for the store to run without per-action permission, everything except
purchasing. The obvious reading is "delete the confirmation step". That reading is wrong, and
understanding why is the whole design.

Go and read the guardrails in `CLAUDE.md`. Almost none of them are permission checks:

> "compute post-discount net per variation tier ... if ANY tier lands under the floor, DO NOT SEND"
> "max 2-3 store-wide owner-facing actions/day"
> "never claim anything not already true of the listing"

Those are **arithmetic and honesty checks that happened to be performed during the conversation
where permission was asked**. The human was not the safety mechanism. The human was the
*execution environment* for the safety mechanism. Remove them and the checks do not become
permissive, they stop running, and every write still looks fine on the way out.

So the confirmation step was not deleted. It was decomposed and each piece rehomed:

| The old confirm did | Now done by |
|---|---|
| ran the margin and honesty maths | `autonomy.authorize()`, in code, refusing rather than asking |
| let the owner see before and after | `journal.jsonl`, append-only, with a reversal command per action |
| capped how fast things changed | budgets counted off the ledger, not off anyone's memory |
| noticed when something was not working | `learn.py` scoring outcomes, and a circuit breaker |

---

## What runs unattended, and what never will

`python autonomy.py` prints the live version of this table. The file is the authority; this is
the explanation.

**Autonomous.** `PRICING` `PROMO` `COPY` `LISTING` `MEDIA` `FULFILMENT` `MESSAGE` `GROWTH`.
Each has a daily cap and an undo path.

**Owner-only, and no setting in the file unlocks them:**

- **PURCHASE.** The owner excluded it. It is also structurally impossible: the rule is that
  nothing without an undo path runs unattended, and money leaving a bank has none. Fulfilment
  runs right up to a filled cart and stops.
- **TERMS.** `CLAUDE.md`: "ACCEPTING TERMS stays owner-only, no exception." Accepting a contract
  on someone's behalf is not a capability question, so no amount of capability answers it.
- **CREDENTIAL.** Rotating the refresh token locks the owner out if it goes wrong, and cannot be
  undone from inside this repo.
- **ACCOUNT.** Return, payment and fulfilment policies and the store subscription are contractual
  and financial commitments, not merchandising.

### Undo is three-valued, not a boolean

Getting this wrong broke the first draft of `autonomy.py`.

| Value | Meaning | Example |
|---|---|---|
| `command` | a literal shell command puts it back, and it is recorded | a price change |
| `correction` | cannot be undone, but a follow-up can correct it, and the damage is bounded by a check that runs BEFORE the act | a buyer reply, a watcher offer |
| `none` | nothing walks it back | a payment |

A boolean either bans buyer replies outright (they genuinely cannot be unsent) or pretends a
payment can be walked back. Both are wrong.

---

## The gate cannot be forgotten

`autonomy.authorize()` is only a gate if something calls it. A policy that 100-odd scripts must
each remember to consult is a convention, and this repo has watched conventions rot twice in the
same shape: `title_apply.py` and `promoted_bid_ab.py` both shipped without their registry
write-back, so `listings.json` was quietly wrong for weeks.

So the gate hooks where the writes physically leave, in `list.api()`, next to `video_guard` and
for the same reason: one edit covers every script that routes through it.

**It is inert unless unattended.** With `WAVEBREAK_UNATTENDED` unset, `api()` behaves exactly as
it did before the gate existed, so the owner at a keyboard is never blocked and the 100 existing
scripts carry no regression risk. Armed, a mutating call with no declared authorized context
raises rather than proceeding.

**It fails closed**, which is the opposite of the video guard sitting one line below it. That one
is wrapped so it can never break a call, because the worst it prevents is a re-attachable video.
This one refuses the write if it cannot run, because an unattended write whose checks did not
execute is precisely the write that must not go out.

```python
with write_gate.acting("PRICING", "cruise-kit",
                       action="price 29.99 -> 28.99",
                       reason="21 days of views with no sales",
                       reversal="python reprice_apply.py cruise --price 29.99 --commit",
                       margin_after=0.19, price_change_pct=-0.033,
                       metric="cvr", window_days=21, play="PRICING/step-down"):
    ...
```

A subprocess gets a **grant**: one class, one key, 15 minutes, expiring on its own. Not a blanket
"the parent said so".

---

## The floors

| Floor | Value | Why not the CLAUDE.md number |
|---|---|---|
| net margin, autonomous | **12%** | the 6% offers floor was set for a human making one considered decision with the reasoning written down. Unattended, the failure is not one bad offer, it is a slow drift toward the floor nobody is reading. |
| net margin, watcher offers | 6% | unchanged, that is `CLAUDE.md`'s floor for this specific action |
| single price step | 10% | move in stages so each step stays measurable |
| cumulative drift from baseline | 20% | more than that is a strategy change, not a tweak |
| absolute price | $9.99 | the fixed-fee tier changes underneath it |
| store-wide proactive actions | 3/day | the rehab velocity rule. `FULFILMENT` and `MESSAGE` are exempt because they are reactive, and throttling a reply to a buyer who already paid is its own defect risk |

For `PRICING`, `PROMO` and `GROWTH` the margin is **required**, not optional. A caller that omits
it is refused. An optional check is one a caller can skip by forgetting.

**Consequence worth knowing:** pro-dive sits at 10.3% and 11.9%, already under the floor. Money
actions on it are refused until its margin improves. That is correct (the agent should not thin
the thinnest listing further) and it means the real lever there is landed cost, not price.

### Honesty bans are per listing, not store-wide

The first version banned "lanyard" everywhere because the fishing kit ships none. `selfcheck.py`
immediately flagged the live dive-nav and cruise titles, both of which ship a lanyard and say so
truthfully. That is the aspect trap `CLAUDE.md` already documents: a store-wide diff manufactures
false positives. A ban is a fact about one product's bill of materials, not about English.

`autonomy.bans_for(key)` returns the global bans plus that listing's own.

---

## The loop that makes it improve

```
autopilot   picks a play, snapshots the metric, acts, journals the bet
(wait)      the outcome window passes
learn       re-measures the SAME metric with the SAME function, scores it
lessons     the play's weight moves, autopilot ranks differently tomorrow
autonomy    three losses in a row and the circuit breaker halts everything
```

Four rules keep it honest:

1. **The baseline is captured before the action.** A baseline chosen after the result is known is
   a rationalisation. No baseline means `unmeasurable`, not a generous score.
2. **A failed measurement is not a result.** An API outage leaves the action in the queue. It is
   never booked as a loss, because a loss trips the breaker and halting the store over an outage
   is absurd.
3. **Under n=3 a play cannot move its own weight.** This store makes a handful of data points a
   month. A loop that swung on n=1 would learn noise, confidently.
4. **Confidence never exceeds `moderate`.** No sample this store can reach soon justifies more.

### What it is actually learning about

Measured 2026-08-20: 16 kits, 1424 impressions, 26 views, **zero transactions** over 30 days.

So every verdict is a **traffic** verdict. That is a real but partial proxy, and calling a traffic
win a profit win is the same error as reading Browse ACTIVE listings as demand. `lessons.json`
says so in its own text.

### Memory, so it stops re-litigating

Two mechanisms, both essential once nobody is watching:

- **`decisions.json`** holds standing decisions with a review date. The ski kit has no video *on
  purpose*; without this, a missing-video rule nags about it daily until someone gives in. Every
  entry needs a `review_on` or an explicit `null`, because a suppression with no expiry lets a
  decision made under one set of facts govern a different set later.
- **Cooldown.** Nothing is retried on a listing until the previous attempt has been scored.
  Without it the agent retitles on Monday, sees no lift on Tuesday, retitles again, and the
  outcome window never closes while each change forces a fresh re-index dip.

### Patterns beat enumeration

When four or more listings share a symptom, autopilot raises **one** systemic candidate above the
individual ones. On the first live run, 6 of 16 listings had impressions and zero views. Emitted
as 6 separate "rewrite this title" jobs that reads like 6 copywriting faults, and an agent would
dutifully burn a fortnight of velocity budget testing the wrong theory. Six at once is evidence
about the store, not about six titles.

---

## Operating it

```
python autonomy.py                  # the policy, in words
python autonomy.py --preflight      # are the gates green
python autonomy.py --stop "reason"  # kill switch, survives restarts
python autonomy.py --resume

python autopilot.py                 # dry run, full plan, changes nothing
python autopilot.py --commit        # execute what it may
python autopilot.py --explain       # include settled and cooling candidates

python learn.py                     # score matured actions, update lessons
python journal.py --tail 30         # what happened
python journal.py --undo <id>       # print the reversal command
python selfcheck.py                 # audit the governance itself
```

**Preflight blocks on registry drift.** `listings.json` is the input to every margin
calculation here, so if it disagrees with live eBay the floors are being evaluated against
fiction. A `verify.py` that cannot run counts as a blocker, not a pass.

**The kill switch is a file** (`product data/autonomy/STOP`), so it survives a crash and a new
session. `WAVEBREAK_AUTOPILOT=off` does the same from the environment.

---

## What is not wired, stated plainly

- **AliExpress carting and address fill** need a rendered browser. That works on the desktop from
  2026-09-19 and has never worked from a cloud session (chromium is installed but its networking
  is broken through the egress proxy, and every non-browser route to AliExpress is dead). Until
  then `FULFILMENT` produces the plan and stops.
- **Title and copy generation** is an `AGENT` work order, not a script. Generating a title from
  lane research is a decision, not a transform. Autopilot emits the diagnosis, the evidence and
  the constraints; the agent writes the copy and commits through the same gate.
- **Feedback requests** have no API at all (settled 2026-08-04, `ErrorCode 2`). That one genuinely
  ends in a Seller Hub click.
- **The `GROWTH` send has never returned a 200.** Auth and schema are proven; nothing has been
  eligible. Expect to debug the first real send.

---

## If you change this

`selfcheck.py` enforces the invariants: every class has a cap and an undo path, the four
owner-only classes stay owner-only, every play has a metric and a window, every committed action
carries a reversal, the gate is still wired into `list.api()`, and every spine module has a
selftest that passes. Run it. It exits 10 on a failure.

It will not fix anything it finds. A tool that silently repairs its own governance is a tool whose
governance means nothing.


<!-- Moved out of the root CLAUDE.md on 2026-09-22 by the ICM restructure, VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## UNATTENDED OPERATION. Built 2026-08-20, LANDED 2026-09-17, SUPERVISED AND DEFERRED. Read `docs/autonomy.md`.
**STATUS FIRST, BECAUSE THE REST OF THIS SECTION READS LIKE A LIVE GRANT AND IS NOT ONE.** The
stack was taken off its unmerged branch on 2026-09-17 so the work would not be lost. Its own commit
armed it for **2026-09-19**, and the owner DEFERRED that. `autonomy.ACTIVATION` now reads
**2026-10-17**, the first day after the 2026-10-16 readout. **THAT DATE IS A HOLDING DATE, NOT AN
AUTHORIZATION.** Arming it is a standing pre-authorization, which the rules above otherwise refuse
("one approval covers ONE action, never a standing pre-authorization"), so **MOVING THAT LINE IS AN
OWNER DECISION, not a maintenance edit.** `python autonomy.py --preflight` prints the live mode and
currently reads `mode SUPERVISED`, 30 days out.
**THE OWNER CHOSE THE MIDDLE PATH ON 2026-09-19, AND IT IS NOT THE DATE MOVING.** Asked to re-skin
18 listings without 18 confirms, the owner picked a **scoped grant** over arming the store:
`autonomy.SCOPED_GRANTS["reskin-2026-09"]` lets **MEDIA** through while everything else stays
SUPERVISED. **That is deliberately NOT the same as moving ACTIVATION**, which would have armed
pricing, promos, copy and listings at the same moment to get a media job done. The grant is dated,
greppable and one line to delete, and it does not skip a single check: margin, honesty, velocity
and the caps all still run on a granted action, asserted by `_test_scoped_grant.py`.
**WHAT IT REPLACES, AND WHY THAT IS A DECOMPOSITION RATHER THAN A REMOVAL.** Almost none of the
guardrails above are permission checks. "compute post-discount net per tier and if ANY tier is under
the floor, DO NOT SEND", "max 2-3 store-wide actions/day", and "never claim anything not already
true of the listing" are ARITHMETIC and HONESTY checks that happened to be performed in the
conversation where permission was asked for. The human was not the safety mechanism, the human was
the EXECUTION ENVIRONMENT for it. Delete the confirm and the checks do not become permissive, **they
stop running, and every write still looks fine on the way out.** So the confirm was DECOMPOSED:
maths into `autonomy.py`, which refuses instead of asking; visibility into
`product data/autonomy/journal.jsonl`, append-only with a literal reversal command per action;
pacing into budgets counted off that ledger; and "is this working" into `learn.py` plus a circuit
breaker.
**FOUR OWNER-ONLY CLASSES, AND NO SETTING UNLOCKS THEM.** `PURCHASE` (nothing without an undo path
runs unattended, and money out of a bank has none), `TERMS` (unchanged, no exception, ever),
`CREDENTIAL` (rotating the refresh token locks the owner out), `ACCOUNT` (return, payment and
fulfilment policy are contractual, not merchandising). Fulfilment runs up to a filled cart and
STOPS.
**THE GATE HOOKS `list.api()`**, beside `video_guard.py` and for the same reason: one edit covers
every script that routes through it. It is INERT unless `WAVEBREAK_UNATTENDED` is set, so a human at
a keyboard is never blocked and today's scripts carry zero regression risk. Armed, it FAILS CLOSED,
the opposite of the video guard: that one can never break a call because the worst it prevents is a
re-attachable video, while this one refuses the write, because an unattended write whose checks did
not run is exactly the write that must not go out.
**THE AUTONOMOUS MARGIN FLOOR IS 12%, NOT THE 6% ABOVE.** The 6% was set for a human making one
considered decision about one listing, and it still governs watcher offers specifically.
**TOOLS:** `python autopilot.py` = "what does the store need today", ranked with the evidence per
candidate, dry run by default. `python selfcheck.py` = the repo auditing its own governance, exits
10 on a failure. **It is NOT side-effect free: every run APPENDS a note to
`product data/autonomy/journal.jsonl`, the append-only evidence ledger.** Measured on 2026-09-17:
three verification runs left three identical entries in it, which had to be reverted before
committing. The ledger is evidence, so do not run selfcheck in a loop and do not commit its noise
as if it were a record of something the agent did. `python journal.py --tail 20` = what the agent
has actually done. `python autonomy.py` = the whole policy in human words, plus `--preflight` and
`--stop "reason"`.

<!-- Moved out of the root CLAUDE.md on 2026-09-24 by the second ICM restructure (docs/goal-driven-design.md, owner go 2026-09-24), VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->
<!-- Note added 2026-09-24: the block below is superseded in part. SCOPED_GRANTS was replaced by the charter's MEDIA dial, and crossing ACTIVATION no longer arms any class whose charter dial is not 'auto' (autonomy.dial_allows, python charter.py). -->

## UNATTENDED OPERATION: BUILT, LANDED, AND DELIBERATELY NOT ARMED.
`autonomy.ACTIVATION` reads **2026-10-17** and `mode()` reads **SUPERVISED**.
**THAT DATE IS A HOLDING DATE, NOT AN AUTHORIZATION. Moving it is an OWNER decision, not a
maintenance edit**, because arming it is a standing pre-authorization, which the CRITICAL
rules otherwise refuse. `python autonomy.py --preflight` prints the live mode.
ONE scoped exception is open: `SCOPED_GRANTS["reskin-2026-09"]`, **MEDIA only**, expires
2026-10-16, and it bypasses exactly ONE thing, the human confirm. Every other check still
runs. Deleting that dict entry closes it.
FOUR OWNER-ONLY CLASSES THAT NO SETTING UNLOCKS: `PURCHASE`, `TERMS`, `CREDENTIAL`, `ACCOUNT`.
-> How the confirm was decomposed, the gate, the ledger and the tools: **`docs/autonomy.md`**.
