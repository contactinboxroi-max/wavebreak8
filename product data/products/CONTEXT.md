# product data/products: one file per product

One job: hold a single product's hand-kept facts in ONE file, so one shared command,
`products.py`, can start, build, check and refresh it. Owner's yes 2026-09-28
(`docs/owner-decisions.md`, ELEVENTH amendment): **a new product starts here, and no new builder
script is written.** It replaces the per-listing `*_apply.py` builder (about 360 lines each, alike
but for ~15 facts) and the `buildPlan.readyBlocks` copies in `product data/kits/`.

## The record, `<key>.json`, key = the listing's key in listings.json

| Section | Holds | Was in |
|---|---|---|
| `key`, `status` | the listing key; draft or live | the builder's KIT_KEY |
| `ebay` | sku, itemId, offerId, categoryId, quantity, supplierMaxDays | the builder, listings.json, the kit json |
| `listing` | title, descriptionHtml, aspects, aspectsSkipped (eBay-recommended item specifics the record cannot prove, each with why; owner 2026-10-02), gallery (file, slug, and the eBay photo url once uploaded) | the builder |
| `money` | price, promotedPct, costBeforeTax (landed is worked out, never written) | the builder, listings.json, the kit json |
| `honesty` | banned, required and negated phrases, and why | the builder (the copy guard) and prose in notes |
| `parts`, `cartRule` | each supplier part: url, option we buy, cost, Choice, note | fulfillment.json, the kit json |
| `supplierVideo` | the supplier's clip links, whether every second used shows what ships, and which seconds are safe (owner, 2026-09-30) | the card's summary |
| `evidence` | the approval card, the research file, a one-line summary | notes in three files |

The blank stamp, with a note beside each field, is `_templates/product.json`.

## The commands

| Command | Does | Writes |
|---|---|---|
| `python products.py new <key>` | starts a file from the stamp | the new file only |
| `python products.py build <key>` | dry run; names every blank left, runs the copy guard, prints the net | nothing |
| `python products.py build <key> --commit` | publishes, after an approved card matches price, title, cost and ad | eBay, then the file, `listings.json` and `fulfillment.json` |
| `python products.py check <key>` or `all` | compares the file with the registry and live eBay, field by field | nothing |
| `python products.py import <key>` | writes or refreshes a LIVE product's file from live eBay and the registry, and prints every field it changed | the file only |

`build --stage` and `--commit` refuse a live product: a PUT to a published offer revises the live
listing at once, and a change to a live listing is a fix with its own card.

## Who writes what, in this first phase

Other tools still read `listings.json` and `fulfillment.json`, and some write them (repricing,
`backups.py` swaps, `lifecycle.py` fixes). So in this phase:

- **A new product is born as a record.** `products.py build <key> --commit` publishes it and then
  writes its listings.json and fulfillment.json entries itself, from the record.
- **An existing product is imported, never rebuilt blind.** `products.py import <key>` takes
  everything eBay holds (title, description, aspects, photos, category, price, quantity) from the
  LIVE listing, the cost and ad from listings.json, the parts from fulfillment.json, and the rest
  (the honesty guard, the supplier's days, the photo file names, the evidence) from the file
  itself, or on the very first import from the old builder. On 2026-09-28 the 12 live single
  products were imported this way, and 7 of their 12 old builders were behind their own live
  listing (item details and photos added later by other tools).
- **The 12 old builders were deleted on 2026-09-28** (owner "yes"; git history keeps them), because
  a `--stage` or `--commit` would have put their first-publish copy back and deleted what was added
  since. Each file now refreshes from its own record, not a builder.
- **Backups and life-cycle fixes** are written by their tools (`backups.py`, `lifecycle.py`) through
  `registry.save_listings()` / `save_fulfillment()`, which put each row into its product file and
  rebuild the two registry files (the 2026-10-01 section below).
- **Where the record and the registry both hold a field** (title, price, cost, sku, offer, parts),
  `check` reports any difference, and `import` brings the file back in line, printing each field
  it changed. Two homes are tolerated only while every writer is moved over, and never silently.

## Later phases

Phases 1 and 2 landed on 2026-10-01 (section below): the writers save through `registry.py`, and
listings.json and fulfillment.json are built from the records. Still listed as not built: 3. the
owner can set budgets instead of approving tasks one by one.

Colour options (owner, 2026-09-30): a record with `variants` is ONE listing with an option per
colour, and `build` and `check` handle it as an inventory item group. Each option carries its own
sku, quantity, price, costBeforeTax, parts and photos; `products.py` `group_shape` says the shape.
First one: `mop-holder-6-colors.json`. Import is still single-SKU only: the 4 older multi-variation
listings (pro-dive, kids, family, beach) refuse to import until that shape is added, and most kits' builders were deleted on 2026-09-29, so each
kit needs its file written by hand from its live listing. One builder stamped before 2026-09-28
never published: `kiddush_cup_apply.py` (planned). If it goes ahead, write its product file first.

## Since 2026-10-01: the product file is the only record (registry.py, listing_events.py)

Owner "do all 4". Every listing, kits included, has a product file here, and each carries its
own two registry rows under `registry` (its listings.json row and its fulfillment.json row, with
their positions). `listings.json` and `fulfillment.json` are BUILT from these files
(`python registry.py build`); their headers live in `product data/registry_head.json`. The kits'
files (15 live since the ski bag ended on 2026-10-15, plus 2 ended) are of kind `kit`: they hold
only the rows. A kit's copy is on its live listing and in its block in `docs/listings/KITS.md`; most
kit builders were deleted on 2026-09-29 (git history keeps them).
- **Ending a listing** is one change: `python listing_events.py ended <key> --reason "..."` (which
  `end_listing.py` calls itself) sets status "ended", the rows drop out, and every follow-up runs:
  the volume discount drops it, its social posts go, its video diary item closes, and any other
  diary item still naming it is reported.
- **Writers** (products.py, backups.py, lifecycle.py, pro_dive_reprice_apply.py) save through
  `registry.save_listings()` / `save_fulfillment()`; a row left out is refused, never dropped.
- **A hand edit** to listings.json or fulfillment.json shows in `python registry.py check`;
  `python registry.py split` absorbs it into the product files.
- `python listing_events.py sync` (daily) brings everything that follows the product files in line.
