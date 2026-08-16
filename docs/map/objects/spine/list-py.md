---
type: object
cluster: spine
universe: live
status: verified
verified: 2026-08-16
entity: list.py
---

# list.py

349 lines, imported by **74 of 106** root scripts. Config, credentials, token minting, the HTTP
call, the fee model, and the payload builders. Nothing in this repo is more connected.

## Why this shape

Five jobs live here rather than in five modules because each one had a failure that only a single
chokepoint could fix:

- **`fees_model()` (`list.py:143`)** returns `(fvfPct, fvfFixed)` from the registry and
  **hard-exits rather than defaulting**. Three scripts had hardcoded `0.135`, so correcting the
  registry alone would have been cosmetic. A silent fallback to a wrong rate is the exact failure
  this function ends.
- **`api()` (`list.py:254`)** is the one HTTP path, which is what let the video guard cover all 37
  API-touching scripts in a single edit (`list.py:266`).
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

- **Hits:** 74 scripts. `api()` in particular is on the path of every write the store makes, so a
  regression here is a store-wide regression. The fee accessor reaches every margin, every floor,
  and the offers-to-buyers guard.
- **Does not hit:** `scrape.py`, `compose_*.py`, and the image and video composition scripts, which
  do no eBay I/O. That is the obvious wrong guess: "shared library" does not mean "everything".

## Surfaces

| Surface | Role |
|---|---|
| 74 root scripts | import |
| `video_guard.py` | hooked into `api()` |

## See

- Source: `list.py`
