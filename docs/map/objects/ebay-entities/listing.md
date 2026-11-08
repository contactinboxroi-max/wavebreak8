---
type: object
cluster: ebay-entities
universe: live
status: verified
verified: 2026-08-16
entity: eBay Trading GetItem
---

# Listing (ItemID)

What a buyer sees. 18 active on this account, 16 tracked in `listings.json`. Identified by a
12-digit ItemID. Everything else in this cluster is a component eBay assembles into one.

## Why this shape

**The listing is not any one API resource, and this is the single most expensive fact in the repo.**
The Inventory API owns some fields, Trading owns others, Marketing owns others, and each is silent
or wrong about the ones it does not own. Reading the wrong one produces a confident false result
that looks exactly like a real one.

Authority per field, as used by `verify.py`:

| Field | Ask | Never ask |
|---|---|---|
| price | Sell Inventory offer GET | Trading |
| title | Trading `GetItem` | the Inventory record, which is NOT authoritative for the LISTING |
| promoted bid | the campaign ad GET | anything else |
| video | Trading `GetItem VideoDetails/VideoID` | the media API or `video_ids.json`, which describe the ASSET |
| aspects | inventory item MERGED with inventory item group | `GetItem`, which omits them entirely on an Inventory-API listing |
| fees | Sell Finances on the **apiz** host | `api.ebay.com`, which answers a bare 404 with an empty body |
| listingStatus | rides free on the offer GET | inventory records, which resolve fine for an ENDED listing |

Citations: `verify.py:78`, `verify.py:94`, `verify.py:199`, `verify.py:115`, `verify.py:145`.

## Shape

- Single-SKU listing: one inventory item plus one offer.
- Multi-variation listing: one inventory item GROUP plus one inventory item and one offer per
  variation. 4 of 16 tracked kits are multi-variation.

## Connected to

- **owns:** what the buyer sees.
- **owned-by:** eBay.
- **joins:** `offer`, `inventory-item`, `inventory-item-group`, `ad-and-campaign`,
  `volume-promotion`, `video-asset`; `listings.json` on `itemId`.
- **looks-like-but-is-not:** the inventory item. A live inventory record does not mean a live
  listing. `listingStatus != ACTIVE` on a resolvable record is the trap `verify.py` catches.

## If you change this

- **Hits:** buyer-facing search placement (a title change forces a re-index dip before traffic
  recovers); `verify.py` will report drift until the registry is synced.
- **Does not hit:** `listings.json`. eBay does not write back. If the apply script does not sync
  the registry, the change is invisible to every check. Two fields rotted this way for weeks.

## Surfaces

| Surface | Role |
|---|---|
| buyers | read |
| `verify.py`, `coverage_audit.py`, `video_audit.py` | read |
| `analytics_report.py` (`analytics_report.py:144`) | read, traffic per listing |
| `ctr_scout.py` (`ctr_scout.py:144`) | read, why impressions do not click |
| `twin_gap.py` (`twin_gap.py:27`) | read, each listing against the eBay listing it copied (Trading GetItem) |
| `*_apply.py` | write |

## See

- Source: Trading `GetItem`
- Gotchas: `docs/ebay-api.md`
