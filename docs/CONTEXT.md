# docs/

Reference prose. Read the one that matches the work BEFORE doing the work, not after something
goes wrong. The root `CLAUDE.md` routes here and stays the entry point.

| File | Read it before |
|---|---|
| `autonomy.md` | changing anything about unattended operation: the policy, the gate, the loop, the ledger |
| `goal-driven-design.md` | changing how the store is run from goals: the audit, the design, why so much went stale, and the build record. Slices 1 and 2 BUILT 2026-09-24 (charter, goals, inbox, tickets) |
| `owner-decisions.md` | reading WHY a goal, limit, freeze or dial in the charter is what it is. The live values are in `product data/autonomy/charter.json` |
| `rules/` | ANY write to the live store: `every-write.md`, then the one file for that action (`rules/CONTEXT.md` says which). The full text behind each one-line rule in the root `CLAUDE.md` |
| `writing.md` | writing anything the owner or a buyer reads |
| `testing.md` | proposing, running or reading any test, in any area: the one loop every area points to. eBay and Pinterest worked out, with the arithmetic: `brand-testing.md` |
| `navigation.md` | a task the root `CLAUDE.md` table does not name, or the warning behind a route |
| `identity.md` | deciding what to sell, entering or killing a lane, writing copy, or settling any "should we" argument. Carries the audience, the values and 7 decision rules |
| `ebay-api.md` | building, repricing or republishing a listing, or decoding ANY eBay error code |
| `building-kits.md` | building or editing a listing: the apply-script pattern and the key scripts (not every script; what a file is: `map/`). A new product starts as a product file (`product data/products/CONTEXT.md`) |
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

`docs/map/` is the exception worth knowing about, because it carries explicit `live` / `leftover` /
`ghost` marks per card. The desktop half of the `ghost` mark was retracted on 2026-09-17, when the
owner had a desktop with supplier access again, so read `ghost` as "unproven for this owner", not
"never run". Read `map/CONTEXT.md` before trusting any card.

## Where the old CLAUDE.md sections went (2026-09-24)

The root `CLAUDE.md` became a routing file on 2026-09-24 (`goal-driven-design.md`, owner go). Every
section moved word for word, under a "Moved out of the root CLAUDE.md on 2026-09-24" marker. An
older citation such as "CLAUDE.md, Live listings" or "CLAUDE.md FIFTH amendment" resolves here:

| Old section in CLAUDE.md | Now in |
|---|---|
| WHAT IS DUE TODAY; Session start | `checks.md` |
| THE FEEDBACK BADGE DECAYS ON ITS OWN | `account-standing.md` |
| WHAT TO DO WITH ALL OF IT, and its FIVE amendments (2026-09-19 to 2026-09-24) | `owner-decisions.md`; live values in the charter |
| THE CONTAINER CLOCK LIES | `environments.md` |
| What this is | `identity.md` |
| CRITICAL rules (velocity, terms, expanded autonomy, growth sends, PROMOTE, the A/B record) | `rules/`, split by action on 2026-09-24; start at `rules/CONTEXT.md` |
| Clear writing standard | `writing.md` |
| UNATTENDED OPERATION | `autonomy.md` (SCOPED_GRANTS is now the charter's MEDIA dial) |
| JEV | `jev.md` |
| Navigation map | `navigation.md` |
| Live listings | `listings/shared-state.md` |
| Fulfillment | `fulfillment.md` |
