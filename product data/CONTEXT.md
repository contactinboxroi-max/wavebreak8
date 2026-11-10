# product data: the build-time shelf

One job: hold what a listing was BUILT from, plus two pieces of live state that had nowhere else to
go. Nothing here is authoritative about a live listing. `listings.json` is.

## What is in here

| Path | Role | Universe | Read by |
|---|---|---|---|
| `kits/` (21 files) | the full research and build record per kit: persona, lane evidence, price ladder, components, copy, and the ready-to-paste registry blocks | leftover after publish | the matching `*_kit_apply.py`, at build time only |
| `products/` (12 files) | one file per single product since 2026-09-28: IDs, copy, item details, photos, price, honesty bans, parts, evidence (`products/CONTEXT.md`) | **live**: where it shares a field with `listings.json` or `fulfillment.json`, `products.py check` reports any difference | `products.py` (new, import, check, build) |
| `video_ids.json` | staged videoId per kit, plus style | **live** | `video_guard.py` on EVERY guarded PUT, `video_attach.py`, `video_audit.py` |
| `promoted_bid_ab.json` | A/B baseline and `lastAction` | **live** | `promoted_bid_ab.py` |
| `supplier_check_fixtures.json` | stub fixtures for `supplier_check.py --selftest` | test only | `supplier_check.py` |
| `candidates/` | pre-rehab scouting notes, plus the Christmas files `scout.py daily` reads first until 2026-12-05 (`scout.XMAS`: last year's gift sellers from Terapeak) | the Christmas files **live** until that date; the rest no readers | `scout.py` |
| `ebay_reads.jsonl` | one line per `scout.py` or `lifecycle.py --live` run: eBay's daily read count before and after | **live**, append only | `python scout.py reads` |
| `components/` (5 files) | pre-rehab per-component notes | **no readers** | nothing |

## The trap

**This folder mixes factory and product, and two of its files are not build-time at all.**
`video_ids.json` and `promoted_bid_ab.json` describe the store as it is right now. They live here
for historical reasons and are easy to mistake for the inert build records around them.
`video_ids.json` is the higher-stakes of the two: `video_guard.py` injects from it into any
full-replace PUT to an inventory item or group, so a wrong id here can be written onto a live
listing by a script that has nothing to do with video.

`components/` was checked on 2026-08-16 and **nothing in the repo reads it**; of `candidates/` only the Christmas files have a reader (`scout.py`, checked 2026-11-10).
They are kept as the record of what was considered and rejected. Do not wire anything to them
without deciding they are truth first.

## Human check

Before trusting a number from `kits/*.json`, confirm it against `listings.json`. A kit spec records
what was PLANNED. `verify.py` is what knows what is live. The two diverge the moment a price changes,
and nothing reconciles them.

## See

- Card: `../docs/map/objects/registries/kit-json.md`
- Live truth: `../listings.json`
