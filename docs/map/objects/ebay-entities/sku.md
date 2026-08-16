---
type: object
cluster: ebay-entities
universe: live
status: verified
verified: 2026-08-16
entity: listings.json tiers[].skus
---

# SKU

The string that joins an offer to an inventory item. Built by `list.make_sku` (`list.py:171`).

## Why this shape

In `listings.json`, `skus` is **positional against `offers`**, not a set. `verify.py:347` checks it
that way on purpose. A right-set-wrong-order registry passes a set comparison and then makes
`order_prep.py` resolve a buyer's variation to the wrong AliExpress colour. That is a
shipped-the-wrong-item defect on an account at 83.3% feedback, not a cosmetic one.

Citations: `list.py:171`, `verify.py:347`, `order_prep.py:77`.

## Connected to

- **owns:** the item-to-offer join.
- **joins:** `offer`, `inventory-item`, `inventory-item-group.variantSKUs`.
- **looks-like-but-is-not:** the kit key in `listings.json`, which is a repo slug and never reaches
  eBay.

## If you change this

- **Hits:** `order_prep.pick_tier` (`order_prep.py:77`), which matches on SKU first, longest-first
  so `6l` cannot match inside another label, then falls back to a single unambiguous variation axis
  for blank-SKU pre-rehab orders.
- **Does not hit:** anything a buyer sees.

## Surfaces

| Surface | Role |
|---|---|
| `order_prep.py` | read, resolves the buyer's variant |
| `verify.py` | positional check |

## See

- Source: `listings.json`, `list.py:171`
