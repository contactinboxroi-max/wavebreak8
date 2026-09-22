# How to walk this map

Built 2026-08-16 by an audit of the tree at commit `81ce438`. Slices: inventory, catalog, nouns,
verbs, change-impact, re-verify.

## The three universes

Every card declares one in frontmatter. This is the single most load-bearing field in the map,
because roughly a third of this repo is code that runs fine and should never be run.

| Universe | Meaning | What you do with it |
|---|---|---|
| `live` | In force today. | Implement and cite against these. |
| `leftover` | Still present, no longer the main path. Usually a one-shot that already ran, or a superseded version. | Touch only if that path is in scope. Do not delete on sight: several are the only record of how a live listing was built. |
| `ghost` | Filed but not wired for this owner. | Do NOT implement against these, and do not propose them to the owner. |

**The ghost branch here is unusual and worth stating plainly.** It was built 2026-08-16, when the
root `CLAUDE.md` said the owner worked from an iPad and a phone and the "Windows box" this repo's
prose assumes was not in use, which retroactively ghosted a working, tested, desktop-only branch
of the codebase. **The desktop half of that was RETRACTED on 2026-09-17: the owner has a computer
with supplier access and works from a desktop.** So read `ghost` as "unproven for this owner", not
"impossible", and check the root `CLAUDE.md` environment section before refusing anything.
`processes/CONTEXT.md` carries the per-item status.

## Name collisions, stated once

These four bite hardest. Nothing else in the repo says them in one place.

| The word | Means at least four things |
|---|---|
| **kit** | a `key` in `listings.json`; a JSON file in `product data/kits/`; an `*_kit_apply.py` builder; a live eBay ItemID. They are not interchangeable and the builder is often `leftover` while the listing is `live`. |
| **`fvfPct`** | does NOT mean the eBay final value fee. It is total fees as a share of price (0.1554), absorbing the tax-inclusive basis, `INTERNATIONAL_FEE`, and the real 13.60% rate. See `objects/ebay-entities/fee-transaction.md`. |
| **`sku`** | in `listings.json` a tier's `skus` is positional against its `offers`, not a set. Right set, wrong order ships a buyer the wrong colour. |
| **video** | the media ASSET (media API, `video_ids.json`) and the video ON THE LISTING (Trading GetItem) are different facts and disagree routinely. Only GetItem speaks to the listing. |

Product language versus code: a "kit" to a buyer is an inventory item GROUP plus N offers to eBay
when it has variations, and a single inventory item plus one offer when it does not. Which one
decides where a title, an aspect, or a videoId has to be written.

## Reading protocol

Entry file, then one hub, then one card. That is the budget. If you find yourself opening a fifth
file to answer "what is X", the card is wrong and should be fixed rather than supplemented.
