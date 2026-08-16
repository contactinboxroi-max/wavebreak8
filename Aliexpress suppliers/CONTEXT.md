# Aliexpress suppliers: the human-facing supplier shelf

One job: give a person clickable shortcuts to the supplier pages behind each kit, plus the notes
needed to pick the right variant at cart time. 67 files. **Nothing in this repo reads this folder.**
It is for the owner, on a phone, standing at a cart.

## Layout

| Path | Holds |
|---|---|
| `Sets/<Kit Name>/` | one folder per kit, containing `.url` shortcuts per tier plus `REORDER NOTES.txt` |
| `Photos/<component>/` | downloaded supplier frames, kept for provenance |
| `*.url` at top level | legacy single-product shortcuts from the pre-rehab store |

## The authority question

**`fulfillment.json` is the source of truth for reordering, not this folder.** That file is what
`order_prep.py` reads to build a cart plan. These shortcuts are a convenience layer over it and can
drift from it silently, because nothing checks them.

## Two failure modes that have both happened here

1. **Link rot is silent.** The page still loads, so nothing flags it. The neck fan's supplier URL
   redirects to a DIFFERENT fan, and Beach v3's bill of materials broke in two places in 11 days.
   A dead AliExpress page and a healthy one are indistinguishable without rendering.
2. **The link does not guarantee the storefront.** A `www.aliexpress.us` link redirected a phone to
   `ja.aliexpress.com` quoting JPY with Japanese shipping. Item ids survived, so identity still
   held, but any price read there is meaningless. **`?shipTo=US` does not pin the storefront.** Set
   region United States and currency USD in AliExpress settings and confirm the domain stays
   `aliexpress.us`. A price from the wrong storefront looks exactly like a real reading.

## Human check

`python supplier_check.py --checklist --top 4` prints a manual sheet ordered by blast radius. Four
taps cover 10 of the 16 kits, because the floating pouch alone is in six of them. Confirm the item
id did not change AND that the specific variant you buy still exists. Identity is the half that
makes a kit unfulfillable; price drift only affects margin accuracy.

## See

- Truth: `../fulfillment.json`
- Card: `../docs/map/objects/registries/fulfillment-json.md`
