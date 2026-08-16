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

1. Scout the active side with Browse `item_summary/search`. **Filter the titles before taking any
   median**: one scan pulled gym tracksuits into a swim-kit query and 113 of 178 results were junk.
   Browse measures competition and asking price, never demand.
2. Resolve the leaf by GetItem-tallying live comps.
3. Compose the gallery (`compose_*_images.py`), then `eps_upload.py`.
4. `<kit>_kit_apply.py` builds inventory item, group if variations, and offer
   (`list.py:191`, `:209`).
5. Publish. Show listing, price, margin and what changed, then wait for the go.
6. Append blocks to `listings.json` and `fulfillment.json`.
7. Enrol: `processes/enroll-promo.md`, then `processes/attach-video.md`.
8. `coverage_audit.py` after any listing add or end.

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
- Source: `docs/building-kits.md`, `docs/ebay-api.md`
