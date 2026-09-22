# effects: if you are changing X, open these cards

An index, not an explanation. The waterfalls live on the cards. If this page and a card disagree,
**fix the card**, then fix this page.

## By what you are about to touch

| You are changing | Open, in this order |
|---|---|
| a **price** | `objects/registries/listings-json.md`, `objects/ebay-entities/offer.md`, `objects/ebay-entities/fee-transaction.md` |
| a **title** | `objects/ebay-entities/listing.md` (authority table), `objects/ebay-entities/inventory-item.md` (full replace), `objects/spine/video-guard-py.md` |
| a **promoted bid** | `objects/ebay-entities/ad-and-campaign.md`, `objects/registries/promoted-bid-ab-json.md`, `processes/enroll-promo.md` |
| the **fee model** | `objects/ebay-entities/fee-transaction.md`, `objects/spine/list-py.md`, then every margin floor in `processes/growth-send.md` |
| **aspects** | `objects/ebay-entities/inventory-item.md` AND `objects/ebay-entities/inventory-item-group.md` (they split the aspects), `objects/spine/video-guard-py.md` |
| a **video** | `objects/registries/video-ids-json.md`, `objects/ebay-entities/video-asset.md`, `processes/attach-video.md` |
| a **supplier component** | `objects/registries/fulfillment-json.md`, then `processes/fulfil-order.md`. Check blast radius first: the floating pouch is in six kits. |
| **adding a listing** | `processes/publish-kit.md`, then `enroll-promo.md`, then `attach-video.md`, then `coverage_audit.py` |
| **ending a listing** | `objects/ebay-entities/ad-and-campaign.md` (ending auto-removes the ad; do NOT run `unpromote.py`), `objects/ebay-entities/volume-promotion.md` (prune ENDED), then `coverage_audit.py` |
| **ending an UNTRACKED listing** | `processes/verify-drift.md` (the untracked direction), `end_untracked.py` (`end_untracked.py:116`) |
| **reading traffic / why no clicks** | `objects/ebay-entities/listing.md`, `analytics_report.py` (`analytics_report.py:144`), `ctr_scout.py` (`ctr_scout.py:144`) |
| **anything in `list.py`** | `objects/spine/list-py.md`. 97 tracked root scripts import it (re-counted 2026-09-22). |
| **credentials** | `objects/spine/credentials.md`, `processes/auth.md` |
| **a new variation axis** | `objects/ebay-entities/sku.md`, `objects/ebay-entities/order.md`, `processes/fulfil-order.md`. Order-test it before it can sell. |

## Four traps that catch cold agents

Not a full list. These are the ones where the obvious next move is the wrong one.

1. **Editing a registry does not change eBay.** It changes what the repo believes. The reverse is
   also true: eBay never writes back, so an apply script that does not sync the registry leaves a
   field to rot. Two rotted this way for weeks.
2. **A 200 is not proof.** Not for volume-pricing enrolment (17 sent, 16 stored, silently), not for
   a video attach (204 with no attachment), not for a group GET (a dead group still resolves).
   Read the verify line the script prints.
3. **A green check only covers what it looked at.** `verify.py` said "IN SYNC. No drift." through a
   wrong title on 5 of 16 listings and a 13-point-optimistic margin. Read the banner's scope line.
4. **Ask which machine the action needs.** A cloud session runs everything eBay-API, but a
   rendered supplier page, a cart, Terapeak and the seller-standards dashboard need the desktop,
   which the owner has had since 2026-09-17. See `processes/CONTEXT.md`.

## What is deliberately not indexed here

Copy, imagery, and the honesty constraints on specific listings (the ski kit's unpadded sleeve, the
fishing kit's 4-piece guard, the scuba bag's refused "XXL"). Those are per-listing product
decisions, they live in the root `CLAUDE.md` where the owner reads them, and duplicating them here
would create a second home for a fact that already has one.
