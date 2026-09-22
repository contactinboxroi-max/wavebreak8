---
type: object
cluster: spine
universe: live
status: verified
verified: 2026-09-22
entity: list.py
---

# list.py

418 lines, imported by **97 of 173** tracked root scripts (re-counted 2026-09-22; the three counts
are printed by `python _meta/gen-index.py`). Config, credentials, token minting, the HTTP call, the
fee model, and the payload builders. Nothing in this repo is more connected.

## Why this shape

Five jobs live here rather than in five modules because each one had a failure that only a single
chokepoint could fix:

- **`fees_model()` (`list.py:143`)** returns `(fvfPct, fvfFixed)` from the registry and
  **hard-exits rather than defaulting**. Three scripts had hardcoded `0.135`, so correcting the
  registry alone would have been cosmetic. A silent fallback to a wrong rate is the exact failure
  this function ends.
- **`api()` (`list.py:283`)** is the one HTTP path, which is what let the video guard cover every
  caller in a single edit (`list.py:286`, where the autonomy write gate now hooks too). 66 tracked
  root scripts call it (re-counted 2026-09-22).
- **`_expand_b64()` (`list.py:58`)** decodes any `EBAY_*_B64` env var. See `credentials.md` for why
  base64 and not quoting.
- **`cfg` (`list.py:120`)** reads `os.environ` with `.env` layered on top, so a cloud session with
  no `.env` file works and the desktop path is unchanged.
- **Builders** `make_sku` (`:171`), `build_description` (`:179`), `build_inventory_item` (`:191`),
  `build_offer` (`:209`) are pure and make no network calls.

## Shape

`api()` is hardcoded to the `api.ebay.com` host (`list.py:103`), which is why Finances reads on the
**apiz** host go through `requests` directly instead.

## Connected to

- **owns:** the fee model accessor, the token, the HTTP call.
- **joins:** `listings.json` (for `feesModel`), `video-guard-py` (hooked into `api`).
- **looks-like-but-is-not:** a listing tool. Despite the name, `list.py` is the library. The
  builders are the only listing-shaped thing in it.

## If you change this

- **Hits:** 97 scripts. `api()` in particular is on the path of every write the store makes, so a
  regression here is a store-wide regression. The fee accessor reaches every margin, every floor,
  and the offers-to-buyers guard.
- **Does not hit:** `scrape.py`, `compose_*.py`, and the image and video composition scripts, which
  do no eBay I/O. That is the obvious wrong guess: "shared library" does not mean "everything".

## Surfaces

| Surface | Role |
|---|---|
| 97 tracked root scripts | import |
| `video_guard.py` | hooked into `api()` |

## See

- Source: `list.py`
