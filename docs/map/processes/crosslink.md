---
type: process
universe: live
status: verified
verified: 2026-09-08
consumes: ["../objects/registries/listings-json.md"]
produces: ["../objects/ebay-entities/listing.md"]
---

# crosslink

Inject the "You may also like" block into live listing descriptions. A free on-eBay traffic layer:
every description links three related listings to keep a shopper inside the store. One listing at a
time, on the rehab cadence.

## Input → Movement → Output

`listings.json` (single source of truth for titles and itemIds) plus a per-listing `RELATED`
affinity map. Generate the HTML block, inject it idempotently into ONE live description. Three live
listings that point at each other.

## Why this shape

**The injection state used to live in a hand-maintained table, and that table rotted.** `Injected?`
columns went stale and even named an ENDED listing. The audit reads the LIVE description instead
(`cross_links_audit.py:48`), the same principle as `verify.py` against prices: trust the live
resource, never the prose. A description that cannot be read prints UNKNOWN and forces exit 1,
because reporting it "missing" would send a revise at a listing that may already be fine.

Three scripts, one verb:

1. **`cross_links.py`** generates the block from `listings.json` and the `RELATED` affinity map
   (`cross_links.py:72`), writing a fresh HTML fragment per key.
2. **`cross_links_audit.py`** is the read-only state check: which LIVE listings actually carry the
   block (`cross_links_audit.py:63`). Exit 0 = all carry it, 10 = at least one missing, 1 = could
   not be determined.
3. **`cross_links_apply.py`** is the writer, gated to ONE listing (`cross_links_apply.py:55`).
   Idempotent: it strips the prior `<!--wb8-xlink-start-->` region before appending the fresh
   block (`cross_links_apply.py:37`, `:42`), so re-runs never duplicate. The target resource
   depends on listing shape: group description for multi-variation, offer + inventory item
   description for single-SKU.

## Steps

1. `cross_links.py` to (re)generate blocks from `listings.json`.
2. `cross_links_audit.py` to see which live listings lack a block (`cross_links_audit.py:63`).
3. `cross_links_apply.py <key>` dry run, then `--commit` for ONE listing
   (`cross_links_apply.py:55`). Rehab velocity: one per day max.

The scheduled routine (`wavebreak8-crosslink-inject`) runs the audit then a dry run for one listing.
It never runs `--commit` itself.

## If you change this

- **Hits:** the live description of one listing. Re-running is safe: the marker region is stripped
  first, so the block never duplicates.
- **Does not hit:** `verify.py` (no price, title, bid or sku changes), the promoted campaign, or
  `video_ids.json`.

## Surfaces

| Surface | Role |
|---|---|
| `cross_links.py` | generate |
| `cross_links_audit.py` | read (live descriptions) |
| `cross_links_apply.py` | write, one listing at a time |
| owner | approves each `--commit` |

## See

- Objects: `../objects/registries/listings-json.md`, `../objects/ebay-entities/listing.md`
- Source: `docs/marketing/cross_links.md`, `docs/marketing/growth_sop.md`
