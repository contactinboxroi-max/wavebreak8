---
type: object
cluster: registries
universe: live
status: stale
verified: 2026-08-16
entity: listings.json
---

# listings.json

The per-listing registry. One row per tracked kit, plus a store-wide `feesModel`. It is the
declared single source of truth for live listing state, and 60 tracked root scripts read it
(re-counted 2026-09-22).

## Why this shape

`skus` and `offers` inside a tier are **parallel arrays, positional, not sets**. Position N of one
corresponds to position N of the other. A right-set-wrong-order registry is not a cosmetic bug: it
makes `order_prep.py` resolve a buyer's variation to the wrong AliExpress colour and ship the wrong
item. `verify.py` therefore checks them positionally, not as a set (`verify.py:347`).

`feesModel` sits at the top rather than per-row because it is a property of the account, not the
listing. It is read through one function so no script can hardcode a rate (`list.py:143`).

## Shape

- Top level: `_note`, `feesModel`, `listings[16]`.
- Row: `key`, `itemId`, `title`, `groupKey`, `promotedPct`, `tiers[]`.
- Tier: `tier`, `price`, `landed`, `skus[]`, `offers[]`.
- `groupKey` is empty on 12 of 16 rows. Empty asserts the listing really is single-SKU. More than
  one SKU behind an empty `groupKey` means a lost variation listing (`verify.py:384`).
- 14 rows carry one tier. Only pro-dive (2) and beach-dry-set-v4 (3) are laddered.
- `promotedPct` today: 11 rows at `0.12`, 5 at `0.25`. The split is the live A/B, not drift.

Citations: `verify.py:74`, `verify.py:347`, `verify.py:384`, `list.py:143`.

## Connected to

- **owns:** the tier ladder, and the price and landed figures every margin in the repo is computed
  from.
- **owned-by:** the product files, since 2026-10-01. Each row lives in its record's `registry`
  field (`product data/products/<key>.json`) and `registry.py` builds this file from them; a
  hand edit here is reported by `registry.py check` and lost on the next build.
- **joins:** `fulfillment-json` on `itemId`; `promoted-bid-ab-json` on `key`; the eBay side on
  `itemId`, `offers`, `skus`, `groupKey`.
- **looks-like-but-is-not:** `inventory.json`, which is a different, near-dead file. See its card.

## If you change this

- **Hits:** every margin the store quotes (`list.py:143` feeds `verify.py:244`,
  `watchers_prep.py`, `volume_pricing_apply.py:54`); `volume_pricing_apply.wanted_ids`
  (`volume_pricing_apply.py:116`) computes promo coverage from this file, so a kit appears in the
  volume promo the moment it lands here; `promoted_bid_ab.py:150`; `order_prep.py:25`;
  `verify.py` in six separate checks.
- **Does not hit:** the live listing. This is the wrong guess and the expensive one. Editing this
  file changes nothing on eBay. It changes what the repo BELIEVES about eBay, which is how a
  registry and reality drift apart. To change the listing, run the matching apply script. To
  record a change eBay already accepted, the apply script should have written back here itself.

## Surfaces

| Surface | Role |
|---|---|
| 44 root scripts | read |
| `title_apply.sync_registry` (`title_apply.py:186`), `promoted_bid_ab.sync_registry` (`promoted_bid_ab.py:253`) | write back |
| `registry.py build` (via `registry.save_listings`) | the only writer since 2026-10-01: the write-backs above go through it |
| `verify.py` | checks price, title, bid, sku, groupKey, fees, landed floor against live |
| owner | reads for prices; the root CLAUDE.md says trust this file over its own prose |

## See

- Source: `listings.json`
- Checker: `verify.py`
