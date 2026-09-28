# product data/products: one file per product

DRAFT, 2026-09-28, shown to the owner before anything goes live. The third abstraction shift
(docs/goal-driven-design.md): a product's hand-kept facts live in ONE file, and one shared
command, `products.py`, builds, checks and imports from it. It replaces the per-listing
`*_apply.py` builder (60 of them, about 360 lines each, alike but for ~15 facts) and the
`buildPlan.readyBlocks` copies in `product data/kits/`.

## The record, `<key>.json`, key = the listing's key in listings.json

| Section | Holds | Was in |
|---|---|---|
| `key`, `status` | the listing key; draft, live or ended | the builder's KIT_KEY |
| `ebay` | sku, itemId, offerId, categoryId, quantity, supplierMaxDays | the builder, listings.json, the kit json |
| `listing` | title, descriptionHtml, aspects, gallery (file, slug, and the eBay photo url once uploaded) | the builder |
| `money` | price, promotedPct, costBeforeTax (landed is worked out, never written) | the builder, listings.json, the kit json |
| `honesty` | banned, required and negated phrases, and why | the builder (the copy guard) and prose in notes |
| `parts`, `cartRule` | each supplier part: url, option we buy, cost, Choice, note | fulfillment.json, the kit json |
| `evidence` | the approval card, the research file, a one-line summary | notes in three files |

## Who writes what, in this first phase

Other tools still read `listings.json` and `fulfillment.json`, and some write them (repricing,
`backups.py` swaps, `lifecycle.py` fixes). So in this phase:

- **A new product is born as a record.** `products.py build <key> --commit` publishes it and then
  writes its listings.json and fulfillment.json entries itself, from the record. That replaces the
  two hand steps every builder ended with, and the readyBlocks copies.
- **An existing product is imported, never rebuilt blind.** `products.py import <key>` takes
  everything eBay holds (title, description, aspects, photos, category, price, quantity) from
  the LIVE listing, and from the old builder only what eBay does not hold (the honesty guard,
  the supplier's days, the photo file names). Measured 2026-09-28: 7 of 12 single builders
  were behind their own live listing (aspects and photos added later by other tools), so
  re-running an old builder would have deleted them. `products.py check <key>` then
  compares the record with the registry AND with live eBay, field by field. It writes nothing.
- **Backups and life-cycle fixes stay where their tools write them** (fulfillment.json,
  listings.json). The record does not copy them, so nothing is kept in two places.
- **Where the record and the registry both hold a field** (title, price, cost, sku, offer, parts),
  `check` reports any difference. Two homes are tolerated only while every writer is moved over,
  and never silently.

## Later phases, not built

1. Point each writer (reprice, title, photo, backups, lifecycle) at the record.
2. Then generate listings.json and fulfillment.json from the records, so they stop being hand-kept.
3. Then the owner can set budgets instead of approving tasks one by one.

Single-SKU listings only for now. The 4 multi-variation listings (pro-dive, kids, family, beach)
refuse to import until the shape is added.
