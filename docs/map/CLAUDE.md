# wavebreak8 system map

The catalog for this repo. It answers "what is X" and "what else moves if I change X" without
reading the whole tree (173 tracked root scripts on 2026-09-22; `python _meta/gen-index.py` prints
the live count). The repo is the source of truth. Every card cites it by `path:line`.

Read [CONTEXT.md](CONTEXT.md) first if you have not walked this map before. It carries the three
universes and the name collisions, and both will mislead you if you skip them.

## Where to go

| If you are | Open |
|---|---|
| asking what a file or entity IS | `objects/_index.md`, then the one card |
| asking what a change HITS | `effects/CONTEXT.md`, then the cards it names |
| following a movement end to end | `processes/<verb>.md` |
| adding or editing a card | `_meta/schema.md`, then `_templates/` |
| wondering why a script exists but nothing calls it | `CONTEXT.md`, the universes table |

## Shelves

| Shelf | Holds |
|---|---|
| `objects/registries/` | the JSON files that carry state |
| `objects/ebay-entities/` | what eBay owns: listing, offer, ad, order, fee |
| `objects/spine/` | the shared code path every script routes through |
| `processes/` | the movements that actually repeat |
| `effects/` | index only: change X, open these cards |

## Rules for this map

- A card is `verified` only with a citation and a date. `stub` and `stale` are allowed. A
  confident wrong claim is not. `gen-index.py` checks that a citation RESOLVES (the file exists and
  is at least that long); it cannot tell whether the line still holds the symbol the card names.
  Code moves, so a card whose citations have shifted needs a re-read and a new `verified` date,
  not just a rebuild.
- The map never restates behaviour. It points at the file that owns it.
- Do not read the whole `objects/` folder. The index exists so you do not have to.
- `AGENTS.md` and `routing.md` are generated twins of this file. Never hand-edit them. Rebuild
  with `python _meta/gen-twins.py`, which also takes `--check` and exits 1 on drift.
- `objects/_index.md` is generated from card frontmatter. Rebuild with `python _meta/gen-index.py`.

## What this map does not do

It holds no credentials, runs nothing against eBay, and does not extend the `--commit` autonomy
rules in the root `CLAUDE.md`. It is documentation that cites code.
