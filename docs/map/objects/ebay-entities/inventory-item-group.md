---
type: object
cluster: ebay-entities
universe: live
status: verified
verified: 2026-08-16
entity: Sell Inventory /inventory_item_group
---

# Inventory item group

The variation container. 4 of 16 tracked kits have one; the other 12 carry `groupKey: ""`.

## Why this shape

A group has **no `product` wrapper**, so a video attaches at TOP LEVEL `videoIds` here, while a
single-SKU listing attaches at `product.videoIds` on the item. Getting that wrong is a silent
no-op. The group path is the proven one (204, then GetItem confirmed).

The group also carries **every shared descriptive aspect**. The per-SKU items carry only the
variation axes. An aspect audit that reads one and not the other is wrong by construction.

**A 200 on the group GET is not evidence the group is alive.** A dead group still resolves, which
is exactly how `title_apply.py` came to target an ENDED listing twice. The proof is the chain
`offer -> offer.sku -> group.variantSKUs` (`verify.py:384`).

Citations: `verify.py:384`, `video_attach.py:127`.

## Connected to

- **owns:** variation axes, shared aspects, group-level video.
- **joins:** `inventory-item` via `variantSKUs`; `listings.json` on `groupKey`.
- **looks-like-but-is-not:** a live listing.

## If you change this

- **Hits:** all variations at once, and the propagation reaches the live listing.
- **Does not hit:** per-SKU price. Each offer still holds its own.

**Unproven from a cloud session:** a PUT to a GROUP. The item PUT and the bid POST are proven; this
one is not. Dry-run the first one.

## Surfaces

| Surface | Role |
|---|---|
| `video_attach.py` | writes top-level `videoIds` |
| `verify.py` | walks the SKU chain |

## See

- Source: `PUT /sell/inventory/v1/inventory_item_group/{groupKey}`
