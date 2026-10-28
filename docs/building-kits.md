# Building / editing listings

READ THIS before creating a new kit, repricing, or doing an image/title/guarantee pass.
Also READ docs/ebay-api.md (error codes + category validation).

## Apply-script pattern
All `*_apply.py` scripts: dry-run default / `--commit`, with built-in GET-verify (`--stage` exists
only on the remaining builders).
`--commit` requires an explicit per-action "go" and the velocity rule: one listing at a time.
**It no longer has to be the owner at a Windows box.** A live `--commit` runs from a cloud session:
proven on the bid endpoint, a full-replace inventory item PUT, an inventory item group and publishes
(record: `docs/rules/cloud-writes.md`). Dry-run every `--commit` first, and treat the first one on
any endpoint not yet exercised as unproven.

## Key scripts (all in root, inter-import by bare name, run from root)
- `list.py` (import L) - core eBay API: `mint_access_token()`, `api(method,path,token,body)`.
- `active_listings.py` (import A) - Trading helper `trading(call, token, xml_inner)` (returns raw
  string, NOT a tuple).
- `verify.py` - read-only drift check (listings.json vs LIVE), profit table, exit 1 on drift.
- `order_prep.py <x>` - buyer -> supplier prep plan, read-only by default (`--all`, `--json`);
  `--cart=` records an order's exact profit, `--place` dry-runs an UNPAID AliExpress order and
  `--place --commit` creates it under the SUPPLIER_ORDER dial (`docs/fulfillment.md`). Paying stays
  the owner's.
- `dashboard.py` - local web dashboard (localhost:8000), listings + reorder links.
- `analytics_report.py --days N` - read-only eBay Analytics getTrafficReport (views/impr/CTR/CVR/
  txn per listing). `analytics_scope_grant.py` = re-consent flow if scope drops.
- `reprice_apply.py` - one-off live reprice (registry-driven, one target/run). `title_set.py <key> "<title>"`
  - one live title under an approved COPY card (title_apply.py, its predecessor, deleted 2026-10-28). `seo_enrich_aspects.py` - merge missing item specifics (non-destructive, skips
  variation axes, drops stale 0.0 weight to dodge 25709).
- Per-kit builders (all but three) and the one-off guarantee and image edits (all but
  `pro_complete_images_apply.py`) were DELETED 2026-09-29 (owner: "delete old code"); git history
  keeps them. `beach_dry_kit_v4_apply.py`, `ski_snowboard_travel_kit_apply.py` and
  `fishing_tool_kit_apply.py` stay only because other files name them: do not run them
  (`docs/map/processes/CONTEXT.md`). A new product starts as a product file (`products.py new`).
- Photos on a LIVE listing: `reskin_apply.py <key> --images a.png` (replace from position 0),
  `--insert` (new first photo, keep the rest), `--append`, `--tier "<tier>"` (one tier, when the
  tiers carry different galleries, as on pro-dive), `--restore --commit` (undo). Dry run first.
- **The explainer card is `cards.value` (since 2026-10-25, audit, owner "Yes all")**: the photo across
  the card, at most 3 ticks of 26 characters, a headline and an "In the pack" band, every word through
  the copy check. Write no new value card layout in a one-off script. Sizes inches first. On a live
  listing it goes in at that listing's next photo fix (`lifecycle.py`), not inside its first 28 days.
- Compose: `compose_*_images.py` (Pillow hero/value, all-EPS to dodge 25014), `eps_upload.py`
  (`upload_one` EPS-mirrors a URL); a local file uploads with `upload_local` in
  `pro_complete_images_apply.py`, which `products.py` imports.
- Sourcing pipeline: `scrape.py` / `pipeline.py` / `dedupe.py` / `score.py`.

## Landed cost method (CONFIRMED 2026-07-17, ship-to US, checkout-confirm)
listings.json holds current landed per kit. Confirmed components: Kids $7.36 (standalone <$10 pays
ship) · Pro Mask Mount $23.81 · Pro Set Mount $30.39 · antifog $2.42 · mesh $2.84 · keeper $2.28 ·
mouthpiece Blue $3.95. Prior fulfillment.json estimates were WRONG (stale list prices, omitted
import tax, summed per-item ship). Always confirm under US ship-to (prices HIGHER than ILS/3.7).

## Pricing
Ad rates are per listing in listings.json `promotedPct` (verify.py prints PROMO% + TRUE net); a new
card's rate follows the charter's `new_product_default_ad` (12% where it still nets the new-product
floor for a buyer at the highest US tax, else 2%). PLS Standard = pay-per-SALE -> higher % costs
nothing until a sale lands. Pro Dive = ONE ItemID / 2 tiers -> one promoted rate covers both; Pro
Mask is the margin floor. Net figures live in listings.json, do NOT copy elsewhere (drift risk).

## Folder layout
```
*.py                  scripts (keep together, run from root)
listings.json         live-state source of truth      | verify.py __file__-bound -> root
fulfillment.json      reorder registry                | dashboard.py __file__-bound -> root
inventory.json                                         | dedupe.py __file__-bound -> root
.env / .env.example   secrets (gitignored)
Start Dashboard.bat   double-click -> localhost:8000
product data/         kits/ components/ candidates/ (*.json)
kit images/           composed PNGs; *.mp4 + _* gitignored
Aliexpress suppliers/ Sets/ (per-kit reorder links) + Photos/
docs/                 this file + ebay-api.md + video.md + strategy.md
firebase*/            hosting/functions
```

## Environment
Which machine does what: `docs/environments.md` (cloud sessions run Linux; the font trap is there,
and the brand fonts ship in `brand/fonts/`). eBay env = production. Arial has NO checkmark glyph -
draw checks with lines. AliExpress ship-to defaults to IL - force US via
`www.aliexpress.us/item/<id>.html?shipTo=US` and verify US context.
