---
type: object
cluster: spine
universe: live
status: verified
verified: 2026-09-08
entity: active_listings.py
---

# active_listings.py

The Trading-API half of the shared code path. Imported by **31 tracked root scripts** and growing
(re-counted 2026-09-22; `store_status.py:86`, `order_prep.py`, `verify.py`, `video_audit.py`,
`coverage_audit.py` all use it). If `list.py` is the REST library, this is the XML-SOAP library: it
wraps the calls that have no REST equivalent.

## Why this shape

Two jobs, both small, both on the path of almost every Trading call:

- **`trading()` (`active_listings.py:25`)** wraps a Trading XML call. It returns the RAW XML
  string, NOT a parsed tuple. The repo learned this the hard way once: scripts that assumed a
  tuple failed on the string, and scripts that parse it themselves (`A.tag`, `re.findall`) are the
  ones that still work. Every caller parses its own fields.
- **`tag()` (`active_listings.py:44`)** pulls one XML tag value out of a Trading response
  (`eps_upload.py:33`, `store_status.py`).

The script also lists ACTIVE listings via `GetMyeBaySelling` when run directly (`active_listings.py:49`
`main`), but that is the original migration tool use, not why the other 30 scripts import it.

## Shape

- No `api()` here. Trading is SOAP over POST to the Trading host, not the REST `api()` in
  `list.py`. It mints its own token via `list.mint_access_token()`.
- Because it returns raw XML, `eps_upload.py`, `store_status.py` and others reach into the string
  with `re.findall` and `A.tag`.

Citations: `active_listings.py:25`, `active_listings.py:44`, `active_listings.py:49`.

## Connected to

- **owns:** every Trading-API XML call this account makes.
- **joins:** `list.py` (token + REST), the cards that cite Trading endpoints (`listing.md`,
  `order.md`, `ad-and-campaign.md`).
- **looks-like-but-is-not:** `list.py`. Same `import X as L/A` shape, different protocol. A Trading
  call is XML; a REST call is JSON. Confusing the two is how a caller ends up parsing an error
  body as data.

## If you change this

- **Hits:** every Trading-API read in the repo: `verify.py` title check, `order_prep.py` order
  read, `video_audit.py` GetItem, `store_status.py`, `coverage_audit.py`, plus the EPS uploader.
- **Does not hit:** the REST/Inventory path in `list.py`. Trading and REST are separate chokepoints.

## Surfaces

| Surface | Role |
|---|---|
| 31 tracked root scripts | import |
| `list.py` | provides the token it mints |

## See

- Source: `active_listings.py`
- Gotchas: `docs/ebay-api.md` (Trading vs REST authority per field)
