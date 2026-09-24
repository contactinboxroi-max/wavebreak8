# Goal-driven operation: audit and proposed design

**STATUS: PROPOSAL, 2026-09-24 (date checked against an HTTP Date header). Nothing here is built
yet, and nothing here changes what the owner has authorized.** The owner asked for three things:
audit the codebase, design a way to run the store from goals and limits instead of from
workflows, and show the plan before building it. This file is that plan. It waits for the
owner's go.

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
| Build and publish a listing | `_templates/kit_apply.py`, `brand.py`, `compose_video.py`, `video_attach.py`, `promoted_apply.py`, `volume_pricing_apply.py` |
| Change a live listing | `title_apply.py`, `aspects_apply.py`, `reprice_apply.py`, `promoted_bid_ab.py`, `reskin_apply.py`, `end_listing.py` |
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
| feedback-runway | approved card | publish from `_templates/`, promote, volume pricing, `verify.py`, `order_path_audit.py` | runs under the card's yes |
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
2. **Goals and their order.** Proposed: orders arrive, then no listing loses money, then 20 sales
   by 2026-11-15, then seller standing, then the kits readout. Add, drop or reorder.
3. **Dials instead of one arming date.** Replace the single 2026-10-17 on/off date with the
   per-action dials, all starting at today's settings? Nothing would become more autonomous until
   the owner turns a dial.
4. **Start.** Phases 1 to 3 change nothing live. Go ahead with them now, one phase per session,
   with a check-in after each?
