---
type: object
cluster: ebay-entities
universe: live
status: verified
verified: 2026-08-16
entity: Sell Inventory /offer
---

# Offer

The priced, marketplace-bound half of a listing. One per SKU. Offer ids are 12 digits and are
recorded per tier in `listings.json`.

## Why this shape

The offer GET is the cheapest read in the repo and carries three fields for the price of one:
`price`, `sku`, and `listingStatus`. Two of those went unchecked for weeks purely because nobody
read them, at **zero** extra API cost (`verify.py:347`).

## Shape

- `offers[]` in a `listings.json` tier is positional against `skus[]`.
- `listingStatus != ACTIVE` means the listing is ended even when every inventory record still
  resolves.

Citations: `list.py:209`, `verify.py:347`.

## Connected to

- **owns:** price, and the SKU binding.
- **owned-by:** `listing`.
- **joins:** `sku`, `inventory-item`.
- **looks-like-but-is-not:** the inventory item. The item carries the product content; the offer
  carries the money.

## If you change this

- **Hits:** the live price a buyer pays, immediately; every margin in the profit table once the
  registry is synced.
- **Does not hit:** the title, the aspects, or the video. Those live on the item or the group.

## Surfaces

| Surface | Role |
|---|---|
| `verify.py` | read, the price and status check |
| `reprice_apply.py`, `*_kit_apply.py`, `products.py build` | write (`products.py` refuses a live product) |

## See

- Source: `GET /sell/inventory/v1/offer/{offerId}`
