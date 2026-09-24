---
type: object
cluster: spine
universe: live
status: verified
verified: 2026-09-24
entity: autonomy.py
---

# autonomy-policy

The decision about what the agent may do with nobody watching. One module, twelve action classes,
eight of them autonomous and four structurally owner-only. **`autonomy.ACTIVATION` reads
2026-10-17, and that date is a HOLDING date, not an authorization** (deferred from 2026-09-19 on
2026-09-17, owner decision). The store is SUPERVISED; `python autonomy.py --preflight` prints the
live mode. **Since 2026-09-24 a class runs without a yes only when its dial in the owner's charter
(`product data/autonomy/charter.json`) reads `auto`**, so crossing ACTIVATION arms nothing by
itself; a freeze in the charter beats any dial; the margin floors are read from the charter; and
an unreadable charter refuses. `SCOPED_GRANTS` became the MEDIA dial.

## Why this shape

**The guardrails it replaces were never permission checks.** Read them in `docs/rules.md` and
they are arithmetic and honesty checks that happened to run inside the conversation where
permission was asked: compute the post-discount net per tier, cap the store at 2-3 actions a day,
never claim anything not already true of the listing. The human was the execution environment for
the safety mechanism, not the safety mechanism. So removing the human does not make the checks
permissive, it stops them running, and every write still looks fine on the way out.

**It refuses, it never asks.** There is nobody to ask, and an autonomous agent that blocks on a
question is a broken cron job.

**Undo is three-valued, and a boolean broke the first draft.** `command` means a literal shell
command puts it back. `correction` means it cannot be undone but a follow-up can correct it and
the damage is bounded by a check that runs BEFORE the act. `none` means nothing walks it back, and
forces owner-only whatever the disposition field says. A boolean either bans buyer replies (they
genuinely cannot be unsent) or pretends a payment is reversible.

**The margin floor is 12%, not the 6% in `CLAUDE.md`.** That 6% governs one considered human
decision about one listing with the reasoning written down. Unattended, the failure mode is not
one bad offer, it is a slow drift toward the floor that nobody is reading. 6% still applies to
watcher offers specifically (charter limit `offer_min_margin`).

**Bans are per listing.** A store-wide ban list flagged the live dive-nav and cruise titles for
saying "lanyard", which both kits truthfully ship. Same trap the aspect audit already documents: a
store-wide diff manufactures false positives. `bans_for(key)` merges global bans with that
listing's own.

Citations: `autonomy.py:162` (CLASSES), `autonomy.py:428` (authorize), `autonomy.py:305`
(bans_for), `autonomy.py:547` (preflight), `autonomy.py:242` (MONEY_CLASSES),
`autonomy.py:100` (ACTIVATION), `autonomy.py:126` (dial_allows), `charter.py:1` (the charter
reader), `write_gate.py:144`, `list.py:323`.

## Shape

- `CLASSES`: 12 entries, each with `disposition`, `daily_cap`, `undo`, `what`.
- Autonomous: `PRICING` `PROMO` `COPY` `LISTING` `MEDIA` `FULFILMENT` `MESSAGE` `GROWTH`.
- Owner-only, unlockable by nothing: `PURCHASE` `TERMS` `CREDENTIAL` `ACCOUNT`.
- `MONEY_CLASSES` require a margin. Omitting it is a refusal, not a skipped check.
- `mode()` returns SUPERVISED / AUTONOMOUS / HALTED. Crossing to AUTONOMOUS needs an EXTERNAL
  date reading once, then it caches.
- Kill switch is a FILE, so it survives a crash and a new container.
- Circuit breaker halts everything after 3 measured losses in a row.
- The charter's dials decide which classes may run without a yes (`dial_allows`); its freezes
  refuse a frozen listing for the frozen classes before any dial is read.

## Connected to

- **owns:** whether any given unattended write happens at all.
- **reads:** `journal.py` for budgets, `clock.py` for the date, `verify.py` for drift in preflight.
- **enforced by:** `write_gate.py`, hooked into `list.api()`.

## If you change this

- **Hits:** every unattended write in the repo, because `list.api()` consults the gate that
  consults this. Loosening a cap or a floor changes what happens at 3am with nobody reading.
- **Does not hit:** anything the owner runs by hand. The gate is inert unless
  `WAVEBREAK_UNATTENDED` is set, deliberately, so the 100 existing scripts carry no regression
  risk and a human at a keyboard is never blocked.
- **Guarded by:** `selfcheck.py` fails if any class loses its cap or undo path, or if one of the
  four owner-only classes stops being owner-only.

## Surfaces

| Surface | Role |
|---|---|
| `write_gate.acting` | the only intended caller |
| `autopilot.execute` | authorizes every candidate through it |
| `selfcheck.check_policy_integrity` | asserts the invariants still hold |
| owner | `python autonomy.py` prints the whole policy in words |

## See

- Source: `autonomy.py`
- Doc: `docs/autonomy.md`
- Checker: `selfcheck.py`
