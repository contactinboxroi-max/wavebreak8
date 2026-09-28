---
type: process
universe: live
status: verified
verified: 2026-08-16
consumes: ["../objects/registries/kit-json.md"]
produces: ["../objects/ebay-entities/listing.md", "../objects/registries/listings-json.md"]
---

# publish-kit

Build and publish one new kit listing. The longest movement in the repo, and the one governed by
the rehab velocity cap.

## Input → Movement → Output

A researched lane and a kit spec. Compose the gallery, upload to EPS, build the inventory records
and offer, publish, then enrol. A live ItemID and a new row in `listings.json`.

## Why this shape

**One listing at a time, deliberate.** This is a rehab account and velocity flags kill it. Max 2 to
3 store-wide owner-facing actions per day, shared across publish and the growth sends, not a
separate allowance each.

Category lookup has exactly one working method on this account: **GetItem-tally live comps in the
target leaf**. `GetSuggestedCategories` and `GetCategories` are Akamai-blocked, and Taxonomy and the
Browse category-suggestion path 403. That is a statement about category lookup only. Browse
`item_summary/search` is NOT blocked and needs only a client_credentials token.

## Steps

**A single product (every new product since 2026-09-23) has no builder script since 2026-09-28**
(owner, `docs/owner-decisions.md` ELEVENTH). Steps 1, 2, 4 (compose only; the build uploads), 7,
9 and 10 below still hold; steps 3, 5, 6 and 8 become:
`python products.py new <key>` (the stamp is `_templates/product.json`), fill every `REPLACE-ME`
including the record's `honesty` section, `python products.py build <key>` (a dry run), then
`--commit`, which also writes the `listings.json` and `fulfillment.json` entries. Layout:
`product data/products/CONTEXT.md`. The steps below are the kit path, as they were:

1. Scout the active side with Browse `item_summary/search`. **Filter the titles before taking any
   median**: one scan pulled gym tracksuits into a swim-kit query and 113 of 178 results were junk.
   Browse measures competition and asking price, never demand.
2. Resolve the leaf by GetItem-tallying live comps.
3. **Start from the stamp, not from a previous kit.** `cp _templates/kit_apply.py
   <kit>_kit_apply.py` and `cp _templates/kit.json "product data/kits/<kit>.json"`. Both
   hard-exit while any `REPLACE-ME` remains. Copying the last builder instead is how 21 kit
   specs ended up behind 16 live kits, and it carries the previous kit's copy guard forward
   onto a kit it was never written for.
4. Compose the gallery (`compose_*_images.py`), then EPS-host it via `eps_upload.py`
   (`eps_upload.py:26` mirrors a URL into EPS; `:39` drives it). Variation listings reject a mix
   of self-hosted and EPS URLs at publish, so every image ends on EPS.
5. Fill `guard_copy()` for THIS kit before the first dry run. An empty guard is a decision.
6. `<kit>_kit_apply.py` builds inventory item, group if variations, and offer
   (`list.py:191`, `:209`).
7. Publish. Show listing, price, margin and what changed, then wait for the go.
8. Append the pre-written `buildPlan.readyBlocks` to `listings.json` and `fulfillment.json`.
9. Enrol: `processes/enroll-promo.md`, then `processes/attach-video.md`.
10. `coverage_audit.py` after any listing add or end.

## If you change this

- **Hits:** `volume_pricing_apply.wanted_ids` picks the kit up the moment it lands in
  `listings.json` (`volume_pricing_apply.py:116`); `verify.py` starts checking it.
- **Does not hit:** the promoted campaign. `promoted_apply.py` is ADD-ONLY and must be run; it
  cannot change a bid.

**Publish and republish are still UNPROVEN from a cloud session.** The proven writes are a
single-field bid POST and a full-replace PUT to an inventory item. Treat the first publish from
here as unproven and dry-run it.

## Surfaces

| Surface | Role |
|---|---|
| owner | approves each publish |
| `verify.py`, `coverage_audit.py` | pick it up afterwards |

## See

- Objects: `../objects/registries/kit-json.md`, `../objects/ebay-entities/inventory-item.md`
- Stamp: `_templates/CONTEXT.md` (`product.json` for a single product, `kit_apply.py` for a kit)
- One file per product: `product data/products/CONTEXT.md`, `products.py`
- Source: `docs/building-kits.md`, `docs/ebay-api.md`
