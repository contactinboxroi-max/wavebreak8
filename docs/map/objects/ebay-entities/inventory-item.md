---
type: object
cluster: ebay-entities
universe: live
status: verified
verified: 2026-08-16
entity: Sell Inventory /inventory_item
---

# Inventory item

The product record behind one SKU: title, description, aspects, images, weight, and sometimes
`product.videoIds`.

## Why this shape

Writes here are **full replace**. A PUT that echoes a GET drops anything the GET did not return,
and `videoIds` does not dependably round-trip on GET. That is the entire reason `video_guard.py`
exists and is hooked into `list.api` (`list.py:266`).

On a multi-variation listing this record carries **only the variation axes** (Capacity, Color).
Every shared descriptive aspect lives on the GROUP. Reading only the SKU reported 1 to 2 aspects on
three healthy listings and nearly produced a false store-wide alarm.

Citations: `list.py:191`, `list.py:266`, `video_guard.py:91`.

## Connected to

- **owns:** aspects (partially), images, weight, per-SKU content.
- **owned-by:** `listing` (via an offer), and `inventory-item-group` when variations exist.
- **joins:** `offer` on SKU.
- **looks-like-but-is-not:** the listing. This record resolves happily for an ENDED listing.

## If you change this

- **Hits:** the live listing content, and every unspecified field in the body, because the write is
  a full replace. A PUT proven from a cloud session on 2026-08-16 (`title_apply.py scuba --commit`).
- **Does not hit:** price (that is the offer) or the promoted bid (that is the ad).

## Surfaces

| Surface | Role |
|---|---|
| `title_apply.py`, `aspects_apply.py`, `*_kit_apply.py`, `products.py build` | write, full replace (`products.py` refuses a live product) |
| `audit_specifics.py` | read, merged with the group |
| `video_guard.py` | injects `videoIds` into outbound PUTs |

## See

- Source: `PUT /sell/inventory/v1/inventory_item/{sku}`
