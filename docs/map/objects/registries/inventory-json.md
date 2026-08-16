---
type: object
cluster: registries
universe: ghost
status: verified
verified: 2026-08-16
entity: inventory.json
---

# inventory.json

A root-level registry with **exactly one reader in the entire repo**, and that reader is itself a
pre-rehab one-shot.

## Why this shape

It sits at the root next to `listings.json` and `fulfillment.json`, which makes it read as a peer
of the two live registries. It is not one. The audit on 2026-08-16 found `dedupe.py` and
`docs/building-kits.md` to be the only things in the tree that name it.

This is the shape the root `CLAUDE.md` already warns about in another context: a field, or here a
whole file, that nothing writes and nothing checks. It has no writer, no checker, and one
vestigial consumer, so nothing would report it if its contents went stale, and nothing has.

Marked `ghost` rather than `leftover` because the risk is not that it is unused. It is that its
position and name invite a future agent to treat it as live inventory state.

Citations: `dedupe.py:29`.

## Connected to

- **owned-by:** `dedupe.py`, which guards against listing a product the store already sells.
- **looks-like-but-is-not:** `listings.json`. Different file, different job, adjacent name.

## If you change this

- **Hits:** `dedupe.py` only.
- **Does not hit:** anything live. No listing, no margin, no check.

## Surfaces

| Surface | Role |
|---|---|
| `dedupe.py` | read |
| `docs/building-kits.md` | mentions |

## See

- Source: `inventory.json`
- Open question for the owner: keep as history, or archive it. Not this map's call.
