# _templates: the stamps for a new product

One job: give a new listing a blank starting point, so nobody builds one by copying a previous
listing.

## Why this exists

Before 2026-08-16 there was no template anywhere in this repo. A new kit was made by copying the
last `*_kit_apply.py` and editing it. **Copying the instance rather than a stamp is how the shelf
drifted**: there are 21 kit specs behind 16 live kits, superseded builders sit next to live ones,
and a builder for an ENDED listing is indistinguishable at a glance from a working one.

Copying an instance also carries its previous listing's decisions forward invisibly. The fishing
kit's copy guard bans the exact words that would creep back from a supplier title. Copied onto a
different kit, that guard is either wrong or silently deleted.

## Files

| File | Produces | Use |
|---|---|---|
| `product.json` | `product data/products/<key>.json`, the product file | **every new product since 2026-09-28** (owner, `docs/owner-decisions.md` ELEVENTH): no builder script is written |
| `kit.json` | `product data/kits/<key>.json`, the research record | the research and evidence behind a new product or kit |
| `kit_apply.py` | `<kit>_kit_apply.py` at the repo root, a builder | the older stamp. A new product does not use it; a multi-variation product would first need `products.py` extended to that shape |

## How to use (a new product)

1. `python products.py new <key>`, with the approved card's key. It copies `product.json`; never
   copy another product's file.
2. Fill every `REPLACE-ME`. The note beside each field (keys starting with `_`) says what goes
   there. `products.py build` refuses to run, even a dry run, while any remains, so a half-filled
   file cannot reach eBay.
3. `python products.py build <key>` (dry run), then `--commit`. `--commit` stops before any write
   unless an approved, unused card in `tickets.py` matches the file's price, title, cost before
   tax and ad exactly. Expect more than one `--commit`: eBay names a missing required aspect one
   per publish attempt (25002); add it to the file's `aspects` and run again. After publish it
   writes the `listings.json` and `fulfillment.json` entries itself and prints the steps that stay
   by hand.

The research record still starts from `kit.json` (`cp _templates/kit.json "product
data/kits/<key>.json"`). Its `buildPlan.readyBlocks` are not needed for a product built by
`products.py`, which writes both registry entries from the product file.

## Human check

Read the filled `honesty` section before the first dry run. It is the only thing standing between a
supplier's marketing claim and this store's copy, and it has to be written for THIS product. An
empty guard is a decision, not a default: say why in `honesty.why`.

## See

- One file per product: `../product data/products/CONTEXT.md`, `../products.py`
- Movement: `../docs/map/processes/publish-kit.md`
- Worked multi-variation example (kit builders): `../beach_dry_kit_v4_apply.py`
