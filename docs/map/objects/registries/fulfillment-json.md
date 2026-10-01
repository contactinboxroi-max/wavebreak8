---
type: object
cluster: registries
universe: live
status: stale
verified: 2026-08-16
entity: fulfillment.json
---

# fulfillment.json

The reorder registry: eBay ItemID to tiers to components to an AliExpress URL, a cost, and which
variant to pick. 16 products. This is what turns a sale into a shopping list.

## Why this shape

It is keyed by `itemId` and not by kit key, because the thing that arrives when a buyer purchases
is an order line carrying an ItemID and variation specifics, not a repo slug. `order_prep.py`
walks exactly that path (`order_prep.py:149`).

The `cost` field **means three different things across this file**: pro-dive costs are fully
landed, snorkel-care includes tax but not shipping, beach-v4 is bare item price. That is why
`verify.py` checks `landed >= summed component cost` as a FLOOR and not equality
(`verify.py:460`, `verify.py:497`). Tightening it to equality would print false drift on most rows.

## Shape

- Top level: `_note`, `_schema`, `products[16]`.
- Product: `itemId`, `title`, `groupKey`, `tiers[]`.
- Tier: `tier` (a human string carrying price, offers, and SKU range), `components[]`.
- Component: `name`, `supplierUrl`, `cost`, `isChoice`, `note` (the variant to pick, and when the
  landed figure was last confirmed).

Citations: `order_prep.py:24`, `order_prep.py:149`, `verify.py:460`, `verify.py:497`,
`supplier_audit.py:55`.

## Connected to

- **owns:** the bill of materials, the supplier links, and the variant instructions.
- **owned-by:** the product files, since 2026-10-01 (each record's `registry` field);
  `registry.py` builds this file from them.
- **joins:** `listings-json` on `itemId`; the AliExpress product ids inside `supplierUrl`.
- **looks-like-but-is-not:** `product data/kits/*.json`, which is build-time input, not reorder
  truth. See `kit-json.md`.

## If you change this

- **Hits:** `order_prep.py` (what the owner is told to buy); `verify.py:497` landed floor;
  `supplier_audit.py` identity and blast-radius maths; `supplier_check.py`; `dashboard.py`
  (ghost, see its universe); `coverage_audit.py:87`.
- **Does not hit:** margin. `landed` in `listings.json` is what every profit table uses. Changing a
  component `cost` here does NOT reprice anything. The floor check is the only thing that notices,
  and only in the dangerous direction.

## Surfaces

| Surface | Role |
|---|---|
| `order_prep.py` | read, the main consumer |
| 26 root scripts | read |
| `registry.py build` | the only writer since 2026-10-01; a new listing's block comes from its product file |
| owner | reads at cart time |

## See

- Source: `fulfillment.json`
- Companion shortcuts: `Aliexpress suppliers/Sets/`
