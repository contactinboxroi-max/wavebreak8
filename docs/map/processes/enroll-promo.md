---
type: process
universe: live
status: verified
verified: 2026-08-16
consumes: ["../objects/registries/listings-json.md"]
produces: ["../objects/ebay-entities/ad-and-campaign.md", "../objects/ebay-entities/volume-promotion.md"]
---

# enroll-promo

Put a listing into the promoted campaign and the volume-pricing promotion, and change bids.

## Input → Movement → Output

A tracked listing. Three separate resources with three separate tools. Ad spend and a discount
ladder.

## Why this shape

**Three tools, and they do not overlap.** `promoted_apply.py` is ADD-ONLY and skips
already-advertised listings, so with all 16 enrolled it has nothing left to do. Bid changes go
through `promoted_bid_ab.py`. `unpromote.py` removes one ad.

**A pull is not done when the dict is edited. It is done when the live bid reads 12%.** Deleting a
key from `TEST_ARM` is a leak: every bid function iterates that dict, so a removed listing keeps
burning its 25% bid with nothing able to reach it. Pulled listings stay named in `PULLED`
(`promoted_bid_ab.py:125`), and `check_pulled` (`:228`) prints STRANDED until eBay agrees. A normal
run refuses while anything is stranded.

## Steps

1. `promoted_apply.py "<name>" --commit` to add an ad at the registry's `promotedPct`.
2. `promoted_bid_ab.py` for any bid change (`apply_bids`, `:313`), which syncs the registry
   (`:253`).
3. `volume_pricing_apply.py`, whose target set is computed by `wanted_ids` (`:116`). **Read the
   SENT versus STORED verify line**: a 200 is not proof of enrolment.
4. `verify.py` afterwards. FLAKY right after a bid commit is the documented ad-GET lag, not a fault.

## If you change this

- **Hits:** ad spend, buyer price at quantity, and the A/B readout due around 2026-09-02.
- **Does not hit:** single-unit price. And **do NOT run `unpromote.py` as part of ending a
  listing**: ending auto-removes the ad, and running it anyway once silently targeted the neck fan
  instead of the named listing. That near-miss is fixed (an unresolvable positional is now a hard
  exit) but the rule stands.

**Check the neck fan's ad status whenever you touch the campaign.** It is deliberately unpromoted
and has re-promoted itself once under a new ad id. Cause never identified.

## Surfaces

| Surface | Role |
|---|---|
| `promoted_apply.py` | add |
| `promoted_bid_ab.py` | change, pull, revert |
| `unpromote.py` | remove |
| `volume_pricing_apply.py` | volume ladder |

## See

- Objects: `../objects/ebay-entities/ad-and-campaign.md`, `../objects/ebay-entities/volume-promotion.md`
- Source: `promoted_bid_ab.py`, `volume_pricing_apply.py`
