---
type: object
cluster: registries
universe: leftover
status: verified
verified: 2026-08-16
entity: product data/kits/
---

# Kit spec (`product data/kits/*.json`)

21 JSON files, one per kit ever attempted, holding the build-time definition a `*_kit_apply.py`
script read when it created the listing. Product word "kit", code-side "kit spec".

## Why this shape

Build input, not live state. Once a listing is published the authority moves to eBay and to
`listings.json`; this file stops being consulted. That is why the cluster is `registries` but the
universe is `leftover`: the files are real and worth keeping as the record of how a listing was
built, and reading one to answer "what is live" gives a stale answer.

21 specs against 16 live kits, so five extras. They are superseded versions (`beach_dry_kit.json`,
`_v2`, `_v3`, `family_bundle.json`) and one that never shipped (`action_cam_water_kit.json`).

## Shape

- One file per kit, named in snake_case while `listings.json` keys are kebab-case. The two do not
  join automatically, which is part of why the "kit" collision bites.
- Read by the matching builder at publish time only.

Citations: `list.py:179`, `list.py:191`, `list.py:209`.

## Connected to

- **owns:** the copy, components, and aspects a listing was published with.
- **joins:** its `*_kit_apply.py` builder by filename convention; for a single product, its
  product file `product data/products/<key>.json`, whose `evidence.research` names this file.
  Since 2026-09-28 a single product is built from that product file, which reads nothing here.
- **looks-like-but-is-not:** `listings.json`, which is live truth. Never quote a price from here.

## If you change this

- **Hits:** nothing, until the matching builder is re-run.
- **Does not hit:** the live listing, `listings.json`, margins, or `verify.py`. This is the most
  inert registry in the repo.

## How a new one is made

`cp _templates/kit.json "product data/kits/<kit>.json"`, then fill every `REPLACE-ME`. Before
2026-08-16 there was no stamp and a new spec was made by copying a previous kit's, which is how the
count drifted to 21 behind 16.

## Surfaces

| Surface | Role |
|---|---|
| `*_kit_apply.py` | read at build time |
| `eps_upload.py` (`eps_upload.py:26`) | writes `epsGroupImageUrls` / `epsImageUrl` back after EPS hosting |
| everything else | none |

## See

- Source: `product data/kits/`
- Builders: `processes/publish-kit.md`
