---
type: process
universe: live
status: verified
verified: 2026-08-16
consumes: ["../objects/ebay-entities/order.md", "../objects/registries/fulfillment-json.md"]
produces: []
---

# fulfil-order

Turn an unshipped order into a supplier cart. Trigger: "get x's order ready to ship".

## Input → Movement → Output

An unshipped eBay order. Resolve ItemID and variation to a `fulfillment.json` tier and its
components. A cart plan, and a stop before payment.

## Why this shape

`store_status.py` is the one command for "how is my store", built for a phone. **Exit 1 means the
answer could NOT be determined, which is not a clean bill of health** (`store_status.py:30`). Exit
10 means attention needed, 0 all clear. Nothing else in the repo answers "is anything unshipped
right now": `order_prep.py` needs a named buyer and `sales_report.py` only tallies history.

## Steps

1. `store_status.py` (three lines) or `new_orders.py` alone. Handling is 2 days
   (`new_orders.py:35`).
2. `order_prep.py <buyer>` resolves the order (`order_prep.py:149`). Matches on username OR
   ship-to name, unshipped only.
3. `pick_tier` matches SKU first, longest-first, then falls back to a single unambiguous variation
   axis for blank-SKU pre-rehab orders (`order_prep.py:77`).
4. Open each `supplierUrl`, pick the variant, add to cart, ship-to the buyer.
5. **Stop at cart.**

## If you change this

- **Hits:** what the owner is told to buy. A wrong variant resolution ships the wrong item.
- **Does not hit:** margin. `landed` in `listings.json` is what the profit table uses.

**Any kit on a NEW variation axis must be order-tested before it can sell.** Beach v4 was
unfulfillable for two days because `pick_tier` matched only on Package Option and the promised SKU
fallback had never been implemented.

**Carting cannot run from a cloud session.** It needs a rendered browser, and a landed cost or cart
total cannot be confirmed here at all, which trips the purchase guardrail's own "if any guardrail
cannot be evaluated, STOP and hand off".

## Surfaces

| Surface | Role |
|---|---|
| owner | pays, always |
| CCR routine `wavebreak8-unshipped-order-check` | daily 04:10 UTC, stops at the plan |

## See

- Objects: `../objects/ebay-entities/order.md`, `../objects/registries/fulfillment-json.md`
- Source: `order_prep.py`, `store_status.py`
