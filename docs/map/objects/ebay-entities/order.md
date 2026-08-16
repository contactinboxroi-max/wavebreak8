---
type: object
cluster: ebay-entities
universe: live
status: verified
verified: 2026-08-16
entity: Trading GetOrders
---

# Order

A buyer purchase. Read through Trading `GetOrders`, because the Sell Fulfillment API returns 403 on
this account.

## Why this shape

Pre-rehab orders carry a **blank SKU**, so the resolver cannot join on SKU alone and falls back to
ItemID plus variation specifics (`order_prep.py:45`, `order_prep.py:77`).

`GetOrders NumberOfDays` is hard-capped at 30 (`coverage_audit.py:46`), so any longer window has to
be paged.

**Fulfillment for beach-dry-set-v4 was broken until 2026-08-04 and nothing flagged it.**
`pick_tier` matched only on Package Option, and the SKU fallback its own comment promised was never
implemented, so a Capacity-axis order resolved to None. Any future kit on a NEW variation axis
should be order-tested before it can sell.

Citations: `order_prep.py:39`, `order_prep.py:45`, `order_prep.py:77`, `order_prep.py:134`,
`new_orders.py:35`.

## Connected to

- **owns:** what was bought, by whom, to which address.
- **joins:** `listing` on ItemID; `fulfillment.json` on ItemID; `sku` when present.
- **looks-like-but-is-not:** a shipment. Unshipped is the state that matters, and
  `new_orders.py:35` sets handling at 2 days.

## If you change this

- **Hits:** `store_status.py`, `new_orders.py`, `order_prep.py`, and the reorder cart.
- **Does not hit:** margins. Fees land later, as `fee-transaction`.

**`KNOWN_UNSOURCEABLE`** (`order_prep.py:134`) prints a contingency rather than failing, because a
seller-cancel defect costs more than an $6 to $8 loss on a substitute.

## Surfaces

| Surface | Role |
|---|---|
| `store_status.py`, `new_orders.py` | detect |
| `order_prep.py` | plan the reorder |
| owner | pays at cart |

## See

- Source: Trading `GetOrders`
- Movement: `processes/fulfil-order.md`
