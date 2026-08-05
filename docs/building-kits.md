# Building / editing listings

READ THIS before creating a new kit, repricing, or doing an image/title/guarantee pass.
Also READ docs/ebay-api.md (error codes + category validation).

## Apply-script pattern
All `*_apply.py` scripts: dry-run default / `--stage` / `--commit`, with built-in GET-verify.
`--commit` requires an explicit per-action "go" and the rehab velocity rule: one listing at a time.
**It no longer has to be the owner at a Windows box.** The auto-mode classifier blocked live
PUT/publish from a cloud session until 2026-08-05, when settings commit 045591b lifted it (proven
on a promoted-bid round trip; see CLAUDE.md). Only the bid endpoint has actually been exercised,
so treat the first `--commit` on any other endpoint as unproven and dry-run it first.

## Key scripts (all in root, inter-import by bare name, run from root)
- `list.py` (import L) - core eBay API: `mint_access_token()`, `api(method,path,token,body)`.
- `active_listings.py` (import A) - Trading helper `trading(call, token, xml_inner)` (returns raw
  string, NOT a tuple).
- `verify.py` - read-only drift check (listings.json vs LIVE), profit table, exit 1 on drift.
- `order_prep.py <x>` - read-only buyer -> supplier prep plan (`--all`, `--json`).
- `dashboard.py` - local web dashboard (localhost:8000), listings + reorder links.
- `analytics_report.py --days N` - read-only eBay Analytics getTrafficReport (views/impr/CTR/CVR/
  txn per listing). `analytics_scope_grant.py` = re-consent flow if scope drops.
- `reprice_apply.py` / `title_apply.py <target>` - one-off live reprice / title (registry-driven,
  one target/run). `seo_enrich_aspects.py` - merge missing item specifics (non-destructive, skips
  variation axes, drops stale 0.0 weight to dodge 25709).
- Per-kit build: `pro_dive_kit_apply.py`, `family_bundle_v2_apply.py`, `beach_dry_kit_v3_apply.py`,
  `dive_nav_kit_apply.py`, `cruise_kit_apply.py`, `kids_snorkel_apply.py`.
- Guarantee edits: `*_guarantee_apply.py`. Image apply: `*_images_apply.py` (EPS-upload local PNG
  via raw multipart, swap into gallery, republish).
- Compose: `compose_*_images.py` (Pillow hero/value, all-EPS to dodge 25014), `eps_upload.py`
  (image hosting: `upload_local` raw multipart / `upload_one` EPS-mirror a URL).
- Sourcing pipeline: `scrape.py` / `pipeline.py` / `dedupe.py` / `score.py`.

## Landed cost method (CONFIRMED 2026-07-17, ship-to US, checkout-confirm)
listings.json holds current landed per kit. Confirmed components: Kids $7.36 (standalone <$10 pays
ship) · Pro Mask Mount $23.81 · Pro Set Mount $30.39 · antifog $2.42 · mesh $2.84 · keeper $2.28 ·
mouthpiece Blue $3.95. Prior fulfillment.json estimates were WRONG (stale list prices, omitted
import tax, summed per-item ship). Always confirm under US ship-to (prices HIGHER than ILS/3.7).

## Pricing
Promoted uniform 12% (owner-set 2026-07-23, elevated to buy visibility while ranking builds; DIAL
BACK toward 4% once traffic comes - revisit Aug-4). Beach at 4%. PLS Standard = pay-per-SALE ->
higher % costs nothing until a sale lands. Per-listing in listings.json `promotedPct` (verify.py
prints PROMO% + TRUE net). Pro Dive = ONE ItemID / 2 tiers -> one promoted rate covers both; Pro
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
Windows. Python + Pillow 11.3.0 + ffmpeg. Fonts: arialbd, arial, ariblk, impact, segoeuib,
calibrib (Arial has NO checkmark glyph - draw checks with lines). eBay env = production. Chrome MCP
logged into AliExpress as "liron", USD. AliExpress ship-to defaults to IL - force US via
`www.aliexpress.us/item/<id>.html?shipTo=US` and verify US context.
