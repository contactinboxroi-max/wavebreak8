# docs/

Reference prose. Read the one that matches the work BEFORE doing the work, not after something
goes wrong. The root `CLAUDE.md` navigation map routes here and stays the entry point.

| File | Read it before |
|---|---|
| `autonomy.md` | changing anything about unattended operation: the policy, the gate, the loop, the ledger |
| `goal-driven-design.md` | **PROPOSAL, 2026-09-24, not built.** Running the store from goals, limits and approval dials instead of workflows: the audit, the design and the phased plan. Waits for the owner's go |
| `identity.md` | deciding what to sell, entering or killing a lane, writing copy, or settling any "should we" argument. Carries the audience, the values and 7 decision rules |
| `ebay-api.md` | building, repricing or republishing a listing, or decoding ANY eBay error code |
| `building-kits.md` | building a kit. Also the full script inventory |
| `video.md` | building or attaching a listing video |
| `strategy.md` | a store, promo or lane decision, and for what is parked or done |
| `competitor-research.md` | sizing the store's ceiling, or asking what the surviving competitors do differently |
| `vendor.md` | what third-party agent tooling is vendored here, what it may touch, and what was considered and declined |
| `checks.md` | running or trusting any check: the session commands, the corrected fee model, and the trap behind each verifier |
| `listings/` | anything about a specific live listing. Start at `listings/CONTEXT.md` |
| `fulfillment.md` | sourcing, carts, supplier liveness and the audits |
| `environments.md` | deciding WHICH machine a task needs (cloud, desktop, phone) and what each can reach |
| `account-standing.md` | the seller level, the defect metrics and the feedback badge deadline |
| `traffic.md` | impressions, the ad report, and why exposure is not the constraint |
| `delivery.md` | the shipping estimate and the item-location rule |
| `lanes.md` | whether the bundle thesis holds |
| `lane-spec-drift.md` | **quoting ANY lane number.** The two scouts disagree, median overlap 22.5% |
| `jev.md` | the second-opinion model pilot |
| `map/` | "what IS this thing" and "what else moves if I change it". Start at `map/CONTEXT.md` |
| `marketing/` | growth sends, cross-links, pins |

## The standing hazard in this folder

Prose drifts and live data does not. `CLAUDE.md` says it plainly about itself: trust
`listings.json` for prices, never the prose, and never quote a margin from a document. The same
caution applies to every file here. Where a doc and the code disagree, the code wins and the doc
is stale.

`docs/map/` is the exception worth knowing about, because it carries explicit `live` / `leftover`
/ `ghost` marks per card, and roughly a third of this repo is code that runs fine and must never
be run for this owner (the desktop-only branch). Read `map/CONTEXT.md` before trusting any card.
