# Goal-driven operation: audit and proposed design

**STATUS, 2026-09-24 evening: SLICES 1 AND 2 AND THE CLAUDE.md RESTRUCTURE ARE BUILT, on branch
`claude/intelligent-gates-v3d2mk`, owner go 2026-09-24 ("You have my go"). The build record is
section 13. Slice 3 (the daily routine) waits for this branch to reach master.** The text below
was written as a proposal (date checked against an HTTP Date header) and is kept as written. The owner asked for three things: audit
the codebase, design a way to run the store from goals and limits instead of from workflows,
and show the plan before building it.

**Revision 2, same day.** The owner then asked what keeps the new system from going stale, why
so much went stale before, and how we know this design is the best one (with a review through
the work of Jake Van Clief and Alex Hormozi). Sections 8 to 12 answer that. **Section 12
replaces the plan in section 5 and drops the play engine in section 3.4.** The owner confirmed
the goal order in section 3.2.

---

## 1. The short answer

The hard part is already built. `autonomy.py` holds the safety rules and enforces them in code
(profit floors, daily caps, honesty bans, the four owner-only kinds of action, a kill switch).
Every write goes through one gate, gets logged with its undo command, and gets scored afterwards.

What is missing is the layer ABOVE that. **The store has no file that says what the owner wants
to achieve.** The current goal (20 sales by 2026-11-15, to rebuild the feedback badge) is a
constant inside one report script. The current profit rule ($1.00 net per sale) is not in any
code at all. So the owner still has to act as the planner: pick which workflow to run, in what
order, and approve each step in a separate chat thread.

The proposal adds four things, in this order:

1. **A charter.** One file with the owner's goals, limits and approval settings, in plain words.
2. **A goal-driven planner.** The existing planner (`autopilot.py`), changed to read the charter,
   measure progress on each goal, and choose the work that closes the biggest gap.
3. **One daily inbox.** One message a day: progress per goal, what was done, and numbered cards
   that need a yes. One reply approves several cards.
4. **Approval dials.** Each kind of action gets a setting: `auto`, `batch`, `ask` or `never`. They
   start exactly where the owner's rules are today. The owner raises the store's autonomy by
   turning a dial, one kind of action at a time, when the evidence supports it.

After this, the owner's job is: set goals and limits, answer one inbox a day, pay for orders, and
turn dials. The repo decides which scripts to run and in what order.

---

## 2. What the audit found

### 2.1 What exists

198 Python scripts, about 43,500 lines. They fall into two groups.

**About 80 are one-off scripts** tied to one listing or one past task: 47 per-kit builders
(`*_apply.py`), 28 per-kit image composers (`compose_*`), 5 one-off fixes, and 18 underscore
scripts. They are the record of how each listing was built. **Several are also the recorded undo
command** for a live change (for example `pro_dive_reprice_apply.py --revert --commit`), so they
must stay where they are.

**About 100 are reusable tools.** Grouped by the business job they do:

| Job | Main tools |
|---|---|
| Watch the store (read-only) | `due.py`, `store_status.py`, `verify.py`, `scorecard.py`, `coverage_audit.py`, `video_audit.py`, `order_path_audit.py`, `suppliers.py`, `cred_health.py` |
| Find products | `demand_scan.py`, `winner_match.py`, `shortlist.py`, `lane_deep.py`, `wide_screen.py`, `cj_screen.py`, `aliexpress_api.py`, `sold_scout.py`, `ctr_scout.py`, `appearance_audit.py` |
| Build and publish a listing | `products.py` (a single product; `_templates/kit_apply.py` for a kit), `brand.py`, `compose_video.py`, `video_attach.py`, `promoted_apply.py`, `volume_pricing_apply.py` |
| Change a live listing | `title_set.py`, `price_set.py`, `ad_rate.py`, `aspects_apply.py`, `reprice_apply.py`, `promoted_bid_ab.py`, `reskin_apply.py`, `end_listing.py` |
| Fulfil orders | `new_orders.py`, `order_prep.py`, `order_guard.py`, `fulfillment.json` |
| Grow | `watchers_prep.py`, `watchers_send.py`, `feedback_prep.py`, the Pinterest scripts |
| Safety and decisions | `autonomy.py` (rules and gate), `write_gate.py` (hooks every eBay write), `journal.py` (log with undo), `metrics.py`, `learn.py` (scores results), `autopilot.py` (planner), `selfcheck.py`, `clock.py`, `route.py` (cheap-model router) |
| Memory | `product data/autonomy/calendar.json` (dated duties), `decisions.json` (settled decisions), `lessons.json` (what worked) |

**Schedules.** Eight cloud routines, each one fixed workflow with its own prompt: unshipped-order
check (daily), feedback-product batch (daily), feedback request (daily), cross-link (daily),
weekly scorecard, weekly supplier check, weekly AliExpress token renewal, weekly watcher offers.
Three older reminder routines are also still live and cannot be deleted from here
(`docs/environments.md`).

**Today's reads (2026-09-24):** `due.py` exit 0 (5 items due within 30 days, none overdue),
`store_status.py` exit 0 (all clear, 38 of 38 supplier parts alive), `autopilot.py` dry run with
`verify.py` IN SYNC and mode SUPERVISED.

### 2.2 What is already good, and stays

- **The gate.** `autonomy.authorize()` runs the margin, honesty, pace and undo checks in code and
  refuses rather than asks. `write_gate.py` hooks it into `list.api()`, so no script can skip it on
  the unattended path.
- **The ledger.** `journal.jsonl` is append-only and every action carries its undo command.
- **The learning loop.** `learn.py` records a baseline before each action and scores the result
  after, with small-sample rules so it cannot learn from noise.
- **Honest reads.** `store_status.py` exit 1 means "could not check", never "all clear".

None of this is rewritten. The new layer sits on top of it.

### 2.3 The six gaps

**Gap 1. Goals are not data.** The owner's goal of 20 sales by 2026-11-15 exists as
`GOAL_SALES, GOAL_DATE = 20, date(2026, 11, 15)` in `scorecard.py`, which only reports it. The
planner never reads it. Nothing in the repo can answer "are we on pace, and what should happen
today to close the gap".

**Gap 2. The planner works on the old strategy.** Every rule in `autopilot.py` is a
fix-a-kit-listing rule: retitle for clicks, raise a bid, cut a price, add a video. The owner moved
the store to new single products on 2026-09-23. In today's dry run, all 9 candidates were about
the old kit listings and none was about the current goal.

**Gap 3. The planner does not know the owner's rules.** 5 of the 6 candidates it printed today
would change kits that are frozen until 2026-10-16 (a bid raise on cruise-kit, title work on
pool-swim, adventure-drybag, surf-changing-mat and fishing-tool). **This is not dangerous today**:
the whole store is SUPERVISED, so all of them were refused, and the freeze ends before the planner
is due to arm on 2026-10-17. But it shows the problem. The freeze lives in `CLAUDE.md` prose. In
code it exists only for dive-nav position 0 inside `reskin_apply.py`, plus suppressions in
`decisions.json` for two kits (dive-light and scuba). That is why the other 3 of today's 9
candidates were hidden: they were already settled there.

**Gap 4. The current profit rule is not in code.** The $1.00-net floor for feedback products
(owner decision, 2026-09-24) appears in no script. A session applies it by hand from
`docs/feedback-batch.md`. Meanwhile `shortlist.py` still applies the old 20% bar through
`wide_screen.judge()`, so the weekly shortlist would reject products the owner now wants to see.
Across the repo there are seven different profit floors: 12% (autonomous changes), 6% (watcher
offers), 10% (`promoted_bid_ab.py`), 20% (`wide_screen.py`), 25% and $5 (`score.py`), $0.50 a unit
(volume pricing) and $1.00 (prose only). Some differences are right, because they cover different
actions. But no single place lists which floor governs what.

**Gap 5. Workflows are wired into schedules.** Each routine carries its workflow in its prompt.
When the goal changes, the owner has to ask for a new routine or a rewritten one. The routine
decides nothing.

**Gap 6. Rules pile up as prose amendments.** `CLAUDE.md` is 826 lines. The 2026-10-16 freeze has
been amended five times (2026-09-19, 09-22, 09-23 twice, 09-24). Each owner decision is written as a
paragraph that every session has to read and apply correctly by hand.

---

## 3. The design

### 3.1 The layers

```
  OWNER        states goals and limits in chat, answers one inbox a day, pays for orders
    |
    v
  CHARTER      product data/autonomy/charter.json
    |          goals (target, deadline, priority), limits (floors, freezes, pace, spend),
    |          approval dials (auto / batch / ask / never per kind of action)
    v
  PLANNER      autopilot.py, made goal-driven
    |          measure each goal -> find the gap -> pick plays that close it
    |          -> drop anything a limit forbids -> label each with its dial
    v
  PLAYS        small functions: "when this is true, this work serves that goal"
    |          each names the tools it runs, its kind of action, how it is measured
    v
  TOOLS        the ~100 reusable scripts, unchanged
    |
    v
  SAFETY       autonomy.authorize + write_gate + journal + learn + selfcheck, unchanged
```

Every day the loop runs: **measure, plan, act (within the dials), report, learn.**

### 3.2 The charter

One JSON file next to `calendar.json` and `decisions.json`. The owner never edits it by hand. The
owner says what they want in chat; Claude shows the change in plain words; the owner says yes;
Claude commits it and logs it. `selfcheck.py` checks it on every run.

Illustration with today's real values (field names may change when built):

```json
{
 "goals": [
  {"id": "orders-arrive", "rank": 1,
   "plain": "Every order ships on time with tracking and arrives before eBay's latest promised date.",
   "gauge": "orders_at_risk", "target": 0},
  {"id": "no-loss", "rank": 2,
   "plain": "No live listing sells below its profit floor or depends on a dead supplier.",
   "gauge": "listings_below_floor_or_dead_supplier", "target": 0},
  {"id": "feedback-runway", "rank": 3,
   "plain": "20 sales from new single products by 2026-11-15, before the feedback badge decays.",
   "gauge": "sales_since", "since": "2026-09-24", "target": 20, "by": "2026-11-15"},
  {"id": "standing", "rank": 4,
   "plain": "Seller level stays Above Standard with 0 defects.",
   "gauge": "seller_dashboard", "target": "Above Standard"},
  {"id": "kits-readout", "rank": 5,
   "plain": "Call the stop-or-pivot verdict on the 16 kits on 2026-10-16.",
   "gauge": "calendar:pivot-readout-2026-10-16"}
 ],
 "limits": {
  "profit_floor": {
   "new_single_product": {"net_usd": 1.00, "includes": "fees, ad, 7.5% sales tax"},
   "live_listing_change": {"margin": 0.12},
   "watcher_offer": {"margin": 0.06}
  },
  "freezes": [
   {"scope": "the 16 kits: copy, price, gallery, title, bid", "until": "2026-10-16"},
   {"scope": "dive-nav 158112804122 gallery position 0", "until": "2026-10-16"}
  ],
  "pace": {"new_listings_per_day": 5, "live_price_or_copy_changes_per_day": 2},
  "spend": {"llm_usd_per_day": 1.00}
 },
 "approval": {
  "read_and_report": "auto",
  "media": "auto until 2026-10-16 (the re-skin grant)",
  "new_listing": "batch",
  "supplier_email": "batch",
  "price": "ask", "promo": "ask", "copy": "ask",
  "buyer_reply": "ask", "growth_send": "ask", "tracking_upload": "ask",
  "purchase": "never", "terms": "never", "credential": "never", "account": "never"
 }
}
```

**What each dial means:**

| Dial | What happens |
|---|---|
| `auto` | the system does it, then reports it in the inbox with its undo command |
| `batch` | it goes in the daily inbox as a card; one reply can approve several cards |
| `ask` | one card, one yes, one action |
| `never` | owner-only. The four classes in `autonomy.py` (purchase, terms, credential, account) are hardcoded as `never`, and `selfcheck.py` fails if the charter tries to set them to anything else |

**These starting values reproduce today's rules exactly.** On day one nothing becomes more
autonomous. The change is in how work is chosen and how the owner is asked.

**The charter only moves things within the safety layer, never around it.** A charter setting
can make a check stricter or loosen an approval dial. It cannot remove a check. The floors, caps,
honesty bans and undo rules in `autonomy.py` still run on every action, whatever the dial says.

### 3.3 The planner

`autopilot.py` keeps its structure (read the store, propose candidates, rank them, send each
through the gate). Four changes:

1. **Goals first.** For each goal in rank order it reads a gauge and labels the goal: met, on
   pace, behind, or unknown. **Unknown is never read as met**; it becomes "find out", the same rule
   `store_status.py` uses.
2. **Every candidate names the goal it serves.** Ranking becomes goal rank, times how far behind
   the goal is, times the play's learned weight (the weight part exists today in `learn.py`).
3. **Limits filter before ranking.** A candidate that touches a frozen listing, breaks a floor, or
   exceeds a pace cap is dropped, with its reason shown on `--explain`. Today's five frozen-kit
   candidates would disappear from the plan.
4. **Dials label the output.** Each surviving candidate is marked `auto`, `batch` or `ask` from
   the charter, and goes to the right place: done now, or put in the inbox.

**Pace, stated honestly.** For "20 sales by 2026-11-15" the planner can compute the gap (20 left,
52 days) and a straight-line pace (about 2.7 sales a week). It **cannot** yet predict how many
listings it takes to get a sale, because new single products have 0 sales history here. The
planner will say that, and replace the guess with a measured rate once sales land.

### 3.4 Plays

**SUPERSEDED BY SECTION 12 (revision 2).** A play engine puts strategy into code, and strategy in
code is what went stale in `autopilot.py` after the 2026-09-23 pivot. The table below stays as the
list of work each goal needs; section 12 says who chooses among it.

A play is a small Python function, the same shape as the rules inside `autopilot.propose()`
today: when a condition is true, propose this work, for this goal, as this kind of action,
measured this way. No new rule language.

The first set, from the current goals:

| Goal | Play | What it runs | Dial today |
|---|---|---|---|
| orders-arrive | order waiting | `new_orders.py`, `order_prep.py` builds the cart plan, stops before pay | purchase: never |
| orders-arrive | bought order has no tracking | `order_guard.py upload` dry run, card for the go | ask |
| orders-arrive | parcel stalled or near the promised date | `order_guard.py` alert, draft a buyer note | buyer_reply: ask |
| no-loss | supplier part dead | `suppliers.py --live`, then a find-a-replacement work order | read: auto |
| no-loss | listing under its floor | reprice or end proposal with the numbers | price: ask |
| feedback-runway | behind pace | daily sourcing batch per `docs/feedback-batch.md`, up to 5 cards | new_listing: batch |
| feedback-runway | approved card | publish with `products.py build --commit`, promote, volume pricing, `verify.py`, `order_path_audit.py` | runs under the card's yes |
| feedback-runway | listing 30 days with no sale | end proposal | ask |
| standing | feedback-ready orders | `feedback_prep.py` (ends in a Seller Hub click, no API) | owner |
| kits-readout | date reached | calendar obligation, verdict per the rule set in advance | ask |

The existing kit plays (retitle, bid up, price down, video) stay, tagged to a "kits" goal that the
owner can switch on or off after the 2026-10-16 readout.

### 3.5 The daily inbox

One message a day, in plain words, in this order:

1. **Goals:** one line each. For example: "Sales for the badge: 0 of 20, 52 days left, behind
   pace (need about 2.7 a week)."
2. **Done today (auto):** what ran, with results. For example: "Checked 38 supplier parts, all
   alive."
3. **Needs your yes:** numbered cards. Each card shows everything the go covers (photo, title,
   price, cost, profit, supplier, delivery, stock).
4. **Needs you to do:** things only the owner can do (pay a cart, read a signed-in price, click a
   feedback request).

The owner replies, for example, "yes 1 and 3, no 2".

**Each yes becomes a single-use ticket.** The ticket records exactly what the card showed and
expires after a few days. `write_gate.py` lets the matching action through once. If the price,
title or supplier changed since the card, the ticket does not match and the action is refused.
This turns the owner's existing rule ("the go covers exactly what was shown; any later change needs
a new go") from a rule a session must remember into a check the code runs.

### 3.6 One daily operator

One routine replaces the fixed-workflow routines over time. Its prompt stays short and stable:
run the loop, do what the dials allow, send the inbox. When the owner changes a goal, the routine
does not need rewriting, because the goal lives in the charter.

A weekly review replaces the scorecard routine. Per goal: target, actual, pace, what was tried,
what `learn.py` scored, and any proposed change to a goal, limit or dial, each with its evidence.

---

## 4. What stays with the owner, and why

A goal-driven design cannot remove these. They are limits of the business, the platform or this
environment, not of the code:

- **Paying for orders.** Money leaving the bank has no undo. `PURCHASE` stays `never`.
- **Accepting terms, rotating credentials, changing account policy.** Owner-only in `CLAUDE.md`
  and in `autonomy.py`, with no exception.
- **Signed-in AliExpress reads.** A cloud session hits a CAPTCHA. The inbox lists them under
  "needs you to do", and `desktop_queue.py` keeps them.
- **Feedback requests.** eBay has no API for them, so each ends in a Seller Hub click.
- **Strategy calls on thin data.** The store has 1 sale in the last 89 days. `learn.py` can score
  traffic, but a call like "stop the kits" or "move into a new niche" will still rest on small
  numbers. The planner will bring the evidence and the options; the owner decides.
- **Arming the store.** `autonomy.ACTIVATION` (2026-10-17) is a holding date, not a go. Moving it,
  or turning any dial up, is an owner decision.

---

## 5. Execution plan

**SUPERSEDED BY SECTION 12 (revision 2).** Kept as the record of the first proposal.

Each phase is small, ends with a check, and can be undone by reverting its commit. **Phases 1 to 3
change no live listing and no approval.** They only change how work is chosen and how the owner is
asked.

### Phase 1. Write the goals down (one session)
- Add `product data/autonomy/charter.json` with today's goals, limits and dials, copied from
  `CLAUDE.md` and the owner's 2026-09-24 decisions.
- Add `goals.py`: prints each goal, its gauge, target, deadline and status. Needs no credentials
  for the offline parts, like `due.py`; reads eBay for sales, like `scorecard.py`.
- Put the $1.00 floor in one shared function, and let `shortlist.py` and `winner_match.py` report
  against it next to the 20% bar.
- `selfcheck.py`: every goal has a gauge; the four owner-only classes cannot be loosened; no dial
  names an unknown kind of action.
- **Check:** `goals.py` agrees with `scorecard.py` and `due.py`; all selftests pass.

### Phase 2. Point the planner at the goals (one session)
- `autopilot.py` reads the charter: freezes and floors filter, every candidate carries a goal,
  ranking uses goal rank and gap.
- Add the plays in section 3.4. The daily sourcing batch becomes a work order the planner raises
  when the sales goal is behind pace.
- Still SUPERVISED. Nothing new is allowed to run.
- **Check:** the dry run shows no frozen-kit candidates and puts the sales goal first; selftests
  cover a frozen listing, a floor breach and an unknown gauge.

### Phase 3. One inbox, with tickets (one session)
- Add `inbox.py`: builds the daily message from `due.py`, `store_status.py`, `goals.py`, the
  planner, `desktop_queue.json` and pending supplier emails.
- Approval tickets in the journal; `write_gate.py` accepts a matching, unused, unexpired ticket.
- **Check:** selftests prove a ticket with a changed price is refused, a used ticket cannot be
  reused, and an expired ticket is refused.

### Phase 4. One daily operator (owner's go to change routines)
- Change the "daily listing batch" routine to run the operator loop. Keep the other routines until
  the operator has run cleanly for two weeks, then fold them in one at a time.
- Replace the weekly scorecard routine with the weekly goal review.
- **Check:** two weeks of inbox messages that match what `store_status.py` and `due.py` say.

### Phase 5. Turn dials (owner decisions, earliest after the 2026-10-16 readout)
- The weekly review proposes dial changes with evidence. For example: "price corrections on new
  single products that keep at least $1.00 profit: ask to auto".
- Each change is one line in the charter, logged, and reversible in one line.

---

## 6. What this plan deliberately does not do

- **No rewrite.** The ~100 tools and the safety layer stay as they are.
- **No moving or deleting the one-off scripts.** Some are recorded undo commands.
- **No new rule language and no new dependencies.** Plays are Python functions; the charter is JSON
  read with the standard library.
- **No model deciding money or copy.** `route.py` already refuses both; that stays.
- **No change to any floor, cap, freeze or approval** without the owner's explicit go.
- **No change to `autonomy.ACTIVATION`.**

---

## 7. Decisions the owner needs to make

1. **Direction.** Build the charter, goal-driven planner, inbox and dials as described?
2. ~~**Goals and their order.**~~ **CONFIRMED BY THE OWNER, 2026-09-24:** orders arrive, then no
   listing loses money, then 20 sales by 2026-11-15, then seller standing, then the kits readout.
3. **Dials instead of one arming date.** Replace the single 2026-10-17 on/off date with the
   per-action dials, all starting at today's settings? Nothing would become more autonomous until
   the owner turns a dial.
4. **Start.** Phases 1 to 3 change nothing live. Go ahead with them now, one phase per session,
   with a check-in after each?

---

# REVISION 2 (2026-09-24): staleness, alternatives, and an outside review

## 8. Why so much went stale

This repo has written down its own staleness cases as it found them. Collected in one place, they
fall into five causes.

| What went stale | Found | Cause |
|---|---|---|
| `listings.json` titles wrong on 5 of 16 listings | 2026-08-03 | A. hand copy of a live fact |
| `promotedPct` wrong within minutes of a bid change | 2026-08-03 | B. the script did the work but not the write-back |
| Every margin in prose 2.0 points too high (fee model assumed, never measured) | 2026-08-03 | A |
| `volume_pricing_apply.py` hardcoded its listing list, so new kits were never enrolled | 2026-08-02 | C. same fact in two places |
| Live bid and title changes made on branches nobody merged, which master read as an "outside agent" | 2026-09-17 | B |
| The same activation date hardcoded in three self-tests | 2026-09-17 | C |
| `docs/map` index a month out of date | 2026-09-17 | A |
| Two of three "overdue" obligations were already done; nobody ticked the box | 2026-09-22 | B |
| The 2026-10-16 readout, the most important date, was missing from the diary | 2026-09-22 | D. a decision kept as prose |
| "rehab account" used as a reason in about 83 files, never re-measured | 2026-09-19 | E. no expiry |
| `route.py` hardcoded three free model names | 2026-09-22 | A |
| The same 16 lanes defined differently in two scripts (22.5% median overlap) | 2026-09-22 | C |
| `CLAUDE.md` named two suppliers as dead a day after both were replaced | 2026-09-23 | A |
| `CLAUDE.md`'s video count ("15 of 16") and ad count | weeks | A |
| **Found in this audit:** the planner still works only on the kits, a day after the pivot | 2026-09-24 | D |
| **Found in this audit:** the $1.00 floor is in no code; `shortlist.py` still uses 20% | 2026-09-24 | D |
| **Found in this audit:** `docs/aliexpress-api.md` says the token routine must read an unmerged branch and that `.gitignore` lacks the token file. Both stopped being true once that branch merged | 2026-09-24 | A |
| **Found in this audit:** the handoff note says its branch "is not merged"; it is | 2026-09-24 | A |

**The five causes:**

- **A. Hand copies of live facts.** Someone writes down what is true today (a title, a count, a
  supplier's status). The world changes and the copy does not. This is most of the table.
- **B. Two-step bookkeeping.** Doing the work and recording it are separate steps, and the second
  one gets skipped: the write-back, the tick in the diary, the merge to master.
- **C. One fact in several places.** One copy gets updated and the others do not. Today there are
  seven different profit floors in the code and the rules live in `CLAUDE.md`, `autonomy.py` and
  individual scripts at once.
- **D. Decisions kept as prose.** Prose does not run. An owner decision written as a paragraph
  changes nothing until a session reads it and applies it by hand, and one session in five
  missing it is enough.
- **E. No expiry.** A claim with no re-check date stays "true" forever.

**The driver underneath all five.** Every session starts with no memory, so each one writes down
what it learned for the next. Writing is cheap and feels safe. Nothing's job is to re-check or
delete. So text piles up faster than anyone can keep it true: `CLAUDE.md` is 826 lines and the
2026-10-16 freeze alone has five amendments.

**The cure is already proven here, piecemeal.** Every fix that held was the same move: **replace
a written copy with a command that works it out fresh.** `due.py` replaced a pinned list,
`suppliers.py` replaced the dead-supplier sentence, `video_audit.py` replaced the video count,
`verify.py` checks the registry against live eBay, the map index is regenerated by script, and
volume pricing now computes its listing set from `listings.json`. Section 9 applies that move
everywhere.

## 9. What keeps the new system from going stale

Nine rules. Each one names the check that enforces it, because a rule with no check is prose, and
prose is cause D.

1. **The charter holds decisions, never facts.** Goals, limits and dials only. Every "where are
   we" number is worked out when it is read. *Check:* the charter has no field for a measured
   value.
2. **One home per rule.** Every floor, cap, freeze and goal lives only in the charter; scripts
   read it from there. `CLAUDE.md` points at `python goals.py`, the way it already points at
   `due.py`. *Check:* `selfcheck.py` fails if a profit floor or cap is defined as a number
   anywhere else.
3. **Everything expires.** Every goal, limit and dial carries a review date. On that date the
   daily message asks "keep, change or drop?". Nothing continues silently and nothing disappears
   silently. *Check:* `selfcheck.py` fails on an entry with no review date.
4. **The doer writes the record.** No manual ticks. The action that does the work closes its own
   diary item (a journal entry carrying the obligation's id), the gate uses up the approval
   ticket, the publish script writes `listings.json`. *Check:* a diary item cannot be marked done
   without a journal entry that names it.
5. **Could not read means "unknown", never an old number.** A goal whose gauge fails shows
   UNKNOWN and the age of its last good read. *Check:* self-test on a failed read.
6. **Strategy changes reach the machinery the same day.** Work is tied to a goal. Retire a goal
   and its work stops being proposed. This is exactly what failed after the 2026-09-23 pivot.
   *Check:* every candidate the planner shows names a live goal.
7. **Only master counts.** Charter changes and records land on master the same day. The daily
   routine reads master only. *Check:* the daily message lists any branch holding work not on
   master.
8. **Staleness is a number in the daily message.** One line: expired entries, UNKNOWN gauges,
   unmerged branches, duplicated rules. It should read 0, the same way `store_status.py` should
   exit 0.
9. **Deleting is a scheduled step.** The weekly review lists any work type that produced nothing
   in 4 weeks, and any doc line that names something no longer true, and proposes removing it.

**What can still go stale, stated plainly.** These rules shrink the problem; they cannot remove
it. A gauge's definition can drift (the lane-spec problem is exactly that). eBay and AliExpress
change their behaviour without notice. And any judgment written into a playbook can age. The
weekly review is where those surface, and it depends on someone reading it.

## 10. Is this the best design?

**I do not know that it is, and the first proposal did not compare alternatives. That was a gap.**
No one can prove a design is best before it runs. What can be done is: compare it with the real
alternatives, check which of its parts have already worked in this repo, and set in advance the
result that would prove it wrong.

| Option | What it is | Build cost | Main risk |
|---|---|---|---|
| A. Keep as is | fixed routines, prose rules, the owner picks the work | none | the staleness in section 8 continues; the owner stays the router |
| B. Folders only (Van Clief's method) | a plain-text charter, a short `CLAUDE.md`, one daily routine where Claude reads the charter and decides; scripts only for mechanical work | lowest | rules are applied by an agent reading prose each day, which is cause D |
| C. Revision 1 (sections 3 to 5) | JSON charter, planner code with a play engine, tickets, inbox | about 3 sessions | the play engine puts strategy into code, which is what went stale in `autopilot.py` |
| D. Fully autonomous agent | a model decides and acts | medium | breaks the owner-only rules and cannot be audited. Rejected |
| **E. Hybrid (recommended)** | B's shape for choosing the work, code only where "prose does not fire" has been proven | about 2 sessions | depends on the daily agent choosing well; mitigated by the gate, the tickets and the weekly review |

**Evidence from this repo about which parts hold:**

- **Commands that work state out fresh have held** (`due.py`, `verify.py`, `suppliers.py`). Keep
  them and add `goals.py`.
- **Checks that run as code have caught what prose missed.** `verify.py` caught the live bid and
  title changes made on unmerged branches (2026-09-17), and `video_guard` fired on a full-replace
  write and kept a video that would otherwise have been dropped (2026-08-16). The store has never
  run unattended, so the gate itself is proven only by its self-tests. Still, limits belong in
  code rather than in prose.
- **Prose rules have failed repeatedly** (section 8, cause D). So no limit may live only in prose.
- **Strategy written into code went stale.** `autopilot.py`'s rules were built for the kits and
  never updated for the pivot. So the choice of WHICH work to do should not be hardcoded. That is
  the case against revision 1's play engine.

**How we would know, set before building.** Measured for 4 weeks after the switch:

1. **Owner routing:** how often the owner has to say which task to run next. Should fall to near 0.
2. **Staleness line:** should reach 0 and stay there.
3. **Sourcing volume:** products checked and cards shown per week (from `batch_log.md`) must NOT
   drop while this is built. This is the Hormozi test in section 11.
4. **Rule-breaking proposals:** today 5 of the planner's 6 shown candidates touched frozen kits.
   Should be 0.

**Kill condition:** if the daily message is not used, or sourcing volume drops, for 2 weeks in a
row, revert to the routines and keep only `goals.py` and the freshness line.

## 11. What Jake Van Clief and Alex Hormozi would say

**This section is inference from their published work, not their words about this store.** The
sources are listed at the end of this section. Where a source is a secondary summary, it says so.

### Jake Van Clief (Interpretable Context Methodology)

His method, in brief: one agent reading the right plain-text files at the right moment replaces a
multi-agent framework; the entry file routes and holds no content (the vendored skill targets under
about 60 lines); one home per fact; status is worked out from what exists, and indexes are rebuilt
by script; human attention is "heavy at the start", "light through the middle", "heavy again at
the end". His paper names where it fits poorly: "Workflows that require complex branching logic
based on AI decisions mid-pipeline are awkward in ICM."

**Where he would agree:**
- The charter is what he calls productionizing your opinion: "you need to productionize your
  opinion not just your process."
- Owner at the start (goals) and at the end (approvals), machine in the middle: his exact shape.
- One home per fact and generated status are his invariants 8 and 9.

**Where he would push back:**
- **Revision 1's play engine is infrastructure** where "plain files win over more infrastructure".
  He would let the agent choose the work from a written playbook and keep scripts for the
  mechanical steps.
- **`CLAUDE.md` at 826 lines is the biggest staleness engine in the repo.** It is an entry file
  carrying content, and his method says an entry file routes and never holds content.
- **His ladder:** chat, then a saved prompt, then folders plus one agent. "Only climb when the rung
  below is genuinely automated and repeating." The daily sourcing batch repeats daily, so it earns
  structure. The one-off kits readout does not need code.

**The caveat on his evidence:** his paper reports observations from 33 practitioners through
conversation, and says no "controlled comparison has been conducted". It is a strong,
well-argued method, not a proven one. The same is true of this design.

### Alex Hormozi

Frameworks used: the $100M Scaling Roadmap (10 stages, from Improvise to Capitalize, and the
warning that solving the wrong problem too early hurts); supply against demand ("businesses are
either constrained by their supply or their demand, but never both at once", from a summary of his
podcast episode 899); the theory of constraints (fix the one thing limiting growth); and from
*$100M Leads*, "volume negates luck" and More, Better, New (most businesses first need MORE of what
works). Several of these are read through secondary summaries.

**His first question would be: what is the constraint?** It is demand. 1 sale in the last 89
days, nothing waiting to ship, 38 of 38 supplier parts alive. The store has capacity and too few
buyers. By his supply-or-demand rule, operations work is not the constraint. **This design is
operations work.** It reorganises how the store runs. It does not put a single new product in
front of a buyer.

**His second point would be the stage.** The sourcing notes place the store at stage 0,
Improvise, where the job is "get something people actually want". Building systems belongs to a
much later stage (Productize, stage 5). A goal-driven operating system is a later-stage tool in
an early-stage business.

**His third point would be the clock.** 52 days to 2026-11-15, and each session spent building
this is a session not spent finding and listing products.

**Where he would agree:** the owner should work on the constraint and hand off the routine work.
Today the owner spends time acting as the router. The cheapest part of this design that frees
that time is the one-message inbox with batch approvals. And a system that runs the daily
sourcing batch every day, reliably, is "volume" pointed at the constraint.

**So his test for this design is one question:** does it put more products in front of buyers
per week? Anything that does not should wait. That is measure 3 in section 10.

### Sources (read 2026-09-24)

- Van Clief and McDermott, "Interpretable Context Methodology: Folder Structure as Agentic
  Architecture", arXiv:2603.16021: https://arxiv.org/abs/2603.16021 and
  https://arxiv.org/html/2603.16021v2 (limits, practitioner evidence)
- Van Clief, "The Machine Is Smart", Clief Notes, 2026-06-14:
  https://jakevanclief.substack.com/p/the-machine-is-smart
- The vendored skill: `.claude/skills/icm-architect/SKILL.md` (invariants, the ladder, the ~60-line
  entry file)
- Hormozi, $100M Scaling Roadmap stage list: https://www.acquisition.com/training/improvise; stage
  summaries (secondary): https://ahmeedbakare.com/blog/stages-of-business-growth/
- Hormozi, supply against demand, The Game episode 899 (secondary summary):
  https://www.shortform.com/podcast/episode/the-game-w-alex-hormozi-2025-06-03-episode-summary-supply-vs-demand-stop-focusing-on-the-wrong-problems-ep-899
- Hormozi, theory of constraints: https://www.acquisition.com/alexhormoziandtheoryofconstraints
  (page reachable, content not readable by fetch)
- Hormozi, *$100M Leads*, More Better New (secondary summary):
  https://www.gregfaxon.com/blog/100m-leads-summary

## 12. Revised recommendation (replaces section 5)

**Option E, built in the smallest slices, with the demand work protected.**

Keep from revision 1: the charter (decisions only, per section 9), `goals.py`, limits enforced in
the existing gate, the daily message with single-use tickets, and the freshness line. **Drop:**
the play engine. The daily routine's agent reads `goals.py` and a short written playbook per goal
(what to do when that goal is behind), and chooses the work. The gate still refuses anything that
breaks a limit, whoever chose it.

**Order, and what each step must not cost:**

1. **Slice 1 (one session):** the charter, `goals.py`, the freshness line; the $1.00 floor and the
   freeze moved into code (read from the charter by `autonomy.py`, `autopilot.py` and
   `shortlist.py`); the two stale doc lines from section 8 corrected. **Not built until the owner
   says go, and not in a session that replaces a sourcing batch.**
2. **Slice 2 (one session):** the daily message and single-use tickets. The daily listing batch
   becomes the first user of it.
3. **Slice 3 (owner's go):** point the daily routine at the charter and the playbooks. Other
   routines move over one at a time, only after 2 clean weeks.
4. **Separate owner decision:** move the owner decisions out of `CLAUDE.md` into the charter,
   **VERBATIM, never shortened**, leaving a pointer, as the 2026-09-22 restructure did. It is a
   separate decision because `CLAUDE.md` itself says not to shorten it for readability. This is
   relocation for one home per fact, not simplification, but that call belongs to the owner.

**Success measures and the kill condition are in section 10, set before building.**

## 13. Build record (2026-09-24, owner go)

**What was built, and the check that proves each piece:**

| Piece | What it does | Check |
|---|---|---|
| `product data/autonomy/charter.json` | the owner's decisions only: 5 goals in the confirmed order, 5 limits, 2 freezes, 14 dials, each with a source and a review date | `python charter.py --selftest` |
| `charter.py` | the one reader; refuses a charter that breaks its own rules, and any owner-only kind not set to `never` | its selftest; `selfcheck.py` check `charter` |
| `autonomy.py` | floors, freezes and dials read from the charter. `SCOPED_GRANTS` became the MEDIA dial. Crossing ACTIVATION no longer arms a class whose dial reads `ask`. An unreadable charter refuses | `python autonomy.py --selftest`, `_test_scoped_grant.py`, `_test_unattended_path.py` |
| `goals.py` | each goal ok / behind / unknown, worked out fresh, and the staleness line | its selftest; first live run: all 5 ok |
| `inbox.py` | the one daily message: goals, done today, cards needing a yes, owner-only jobs, coming due, staleness | its selftest |
| `tickets.py` | the owner's yes as a single-use, exact-match, 3-day card; the $1.00 floor and 5-a-day cap at proposal | its selftest; the template's `--commit` checks and redeems it |
| `autopilot.py` | drops frozen listings, tags every candidate with a goal, ranks by the owner's goal order | its selftest; the live dry run went from 5 frozen-kit proposals shown to 0 |
| `watchers_prep.py`, `scorecard.py`, `reskin_apply.py`, `winner_match.py`, `shortlist.py` | read their values from the charter instead of holding copies; the two sourcing tools report the $1.00 floor | `charter.duplicates()` reads 0; `shortlist.py --selftest` |
| `CLAUDE.md` | 826 lines to 59. It routes; every section moved word for word to its shelf (12 segments, each verified byte for byte at its destination before the old file was replaced); `docs/CONTEXT.md` maps each old section name to its new home | the walk test; every path it names exists |

`python selfcheck.py` reads 0 failures, 0 warnings, 24 passing after the build.

**Found and fixed on the way:** `docs/aliexpress-api.md` and `docs/handoff-2026-09-24.md` both
said a branch was unmerged when it was fully on master (marked corrected, not deleted), and a
`docs/map` card still pointed at a `CLAUDE.md` environment section that had moved on 2026-09-22.

**What behaves differently now, stated plainly:**
1. On 2026-10-17 the store no longer switches itself on for all eight kinds of action. Each kind
   needs its dial turned to `auto`, by the owner.
2. The 16 kits are refused by the gate for copy, price, promo, gallery and end/republish until
   2026-10-16, even on the unattended MEDIA path. The re-skin that path existed for finished on
   2026-09-19.
3. A new listing built from `_templates/` or with `products.py` cannot `--commit` without an approved card that matches it.

**Slice 3, waiting on master.** The daily listing routine (`trig_01FJZmi41amV4ta2hxTvmbpC`) runs
on master, and none of this is on master yet. Once it is, the routine's step 4 becomes: "Read
CLAUDE.md, run `python inbox.py`, then follow `docs/feedback-batch.md` exactly." The other
routines keep their prompts until the daily one has run cleanly for two weeks (section 12).

### Efficiency items 1 to 3 (2026-09-24, owner go)

Measured the same day, at roughly 4 characters per token:

| Item | Before | After |
|---|---|---|
| 1. `docs/rules.md` split by action into `docs/rules/` (13 line ranges moved verbatim, each verified; the ranges cover the old file exactly once, in order) | a publish read ~7,150 tokens of rules | ~2,340 (`CONTEXT.md` + `every-write.md` + `publish.md`); a buyer reply ~2,020 |
| 2. `verify.py` short by default; `--full` gives the old output | 20,570 characters in sync | 101 characters (one line); a planted wrong price and wrong title printed exactly those 2 rows, exit 1 |
| 3. `inbox.py` is the one start command; buyer mail joined the orders goal, experiments and overdue next steps joined COMING DUE; `due.py` stays as the no-credential fallback | due + store_status + inbox: ~130 s, every live check run twice | inbox alone: 68 s, each check once, ~470 tokens of output |

Session start overall: about 23,000 tokens before 2026-09-24, about 1,700 now (`CLAUDE.md` plus
the daily message). Skipped on purpose: a cache for live checks, because one start command already
runs each check once; add it when a second caller in the same session needs one.

### Efficiency items 4 and 5 (2026-09-24, owner go)

- **Item 5, `inbox.py --owner`:** the same single reading of the store, rendered as the finished
  message: plain goal names (new charter field `name`), on track / behind / could not check (NOT an
  all-clear), check labels in plain words with every number and date kept, one plain line per card,
  diary items as date and what. The routine sends it unchanged, so no model rewrites a number.
- **Item 4, routines:** the daily listing batch became the daily operator (one session, one
  message, all daily duties plus Sunday watchers and Monday scorecard); five routines paused, not
  deleted; the two mechanical weekly jobs moved to Haiku 4.5. Sessions a week: 47 to 24, and to 9
  once the owner pauses the three old reminders, which only the owner can do. Detail and trigger
  ids: `docs/environments.md`, "CCR ROUTINES, AS OF 2026-09-24 EVENING".
- **Found on the way:** the daily cross-link routine had been proposing a change to a frozen kit
  every day. `cross_links_audit.py` now holds frozen listings back; all 9 it had left are frozen.
- **The honest risk:** the design said to move routines over one at a time after two clean weeks.
  They moved at once, at the owner's request. The mitigation is that nothing was deleted: each
  paused routine turns back on in one step, and the operator reports any step that fails while
  still doing the rest.
