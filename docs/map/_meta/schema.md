# Schema for the wavebreak8 system map

Closed set. Two node types. When practice and this file disagree, reconcile the same day. Schema
drift is how structures rot, and this repo has already paid for that lesson once in
`listings.json`.

## Node types

| `type:` | Lives at | Template |
|---|---|---|
| `object` | `objects/<cluster>/<slug>.md` | `_templates/object.md` |
| `process` | `processes/<slug>.md` | `_templates/process.md` |

There is no third type. If something is neither a noun nor a movement, it belongs in a
`CONTEXT.md`, not in a card.

## Frontmatter

| Field | On | Values |
|---|---|---|
| `type` | both | `object` \| `process` |
| `cluster` | object | `registries` \| `ebay-entities` \| `spine` |
| `universe` | both | `live` \| `leftover` \| `ghost` (defined in `../CONTEXT.md`) |
| `status` | both | `stub` \| `verified` \| `stale` |
| `verified` | both | ISO date, required when `status: verified` |
| `entity` | object | repo path of the file or resource that owns the fact |
| `consumes` / `produces` | process | links to object cards |

## The verification rule

`status: verified` requires a date AND at least one `path:line` citation in the body. A card with
neither is `stub`, and that is a perfectly good state to ship. This mirrors the rule the root
`CLAUDE.md` learned the hard way about registry fields: **a field nothing writes and nothing
checks will rot silently.** For this map, `_meta/gen-index.py` is the checker. It refuses to mark
a card verified in the index if the frontmatter says verified and the body carries no citation.

## Naming

- Slugs are kebab-case. A card about a file keeps the filename recognisable
  (`listings-json.md`, `list-py.md`).
- `_meta/` holds the rules and the generators. Generated files are never hand-edited.
- Clusters group by how an editor asks a question, not by where files sit in the repo.
