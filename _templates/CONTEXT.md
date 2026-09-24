# _templates: the stamp for a new kit

One job: give a new listing a blank starting point, so nobody builds one by copying a previous
listing's builder.

## Why this exists

Before 2026-08-16 there was no template anywhere in this repo. A new kit was made by copying the
last `*_kit_apply.py` and editing it. **Copying the instance rather than a stamp is how the shelf
drifted**: there are 21 kit specs behind 16 live kits, superseded builders sit next to live ones,
and a builder for an ENDED listing is indistinguishable at a glance from a working one.

Copying an instance also carries its previous listing's decisions forward invisibly. The fishing
kit's copy guard bans the exact words that would creep back from a supplier title. Copied onto a
different kit, that guard is either wrong or silently deleted.

## Files

| File | Produces |
|---|---|
| `kit.json` | `product data/kits/<kit>.json`, the research and build record |
| `kit_apply.py` | `<kit>_kit_apply.py` at the repo root, the builder |

## How to use

1. Copy both, renaming to the new kit. Do NOT edit them in place.
2. Fill every `REPLACE-ME` in the copy. Both files **hard-exit** while any placeholder remains, so
   a half-filled template cannot reach eBay.
3. Dry run. Then `--stage`. Then `--commit` only after the per-action confirm. Since 2026-09-24
   `--commit` checks for that confirm itself: it stops before any write unless an approved, unused
   card in `tickets.py` matches this build's price, title, cost before tax and ad exactly
   (`python tickets.py propose NEW_LISTING ...`, then `approve <card> --quote "<owner's words>"`).
   Expect more than one `--commit`: eBay names a missing required aspect one per publish attempt (25002), and since
   2026-09-24 a re-run reuses the staged gallery and skips any PUT that would not change anything.

`kit_apply.py` covers the **single-SKU** shape, which is 12 of 16 live kits. For a multi-variation
kit, start here and read `beach_dry_kit_v4_apply.py` as the worked example: it adds `build_group`,
a per-variation `build_inventory_item`, and one offer per variation.

## Human check

Read the filled `guard_copy()` before the first dry run. It is the only thing standing between a
supplier's marketing claim and this store's copy, and it has to be written for THIS kit. An empty
guard is a decision, not a default.

## See

- Movement: `../docs/map/processes/publish-kit.md`
- Worked single-SKU example: `../fishing_tool_kit_apply.py`
- Worked multi-variation example: `../beach_dry_kit_v4_apply.py`
