---
type: object
cluster: registries
universe: live
status: verified
verified: 2026-08-16
entity: product data/video_ids.json
---

# video_ids.json

The staged video library: per kit, a `videoId`, a style, and an attach status. It is the input the
video guard injects from, and it is **not** proof that a listing carries a video.

## Why this shape

This file describes the **asset**, not the listing. Those are different facts and they have
disagreed in production: the registry read `attached: true, status: LIVE` while Trading GetItem
reported no video on the listing, and the media API agreed with the registry, because both
describe the asset. Only `GetItem VideoDetails/VideoID` speaks to the listing.

Keys here are short (`pro_dive`), keys in `listings.json` are long (`pro-dive-kit`). `video_audit.py`
therefore joins on `itemId`, never on key. A key join reports "none staged" for every listing and
would bury a real detach.

## Shape

- Top level: `_note` plus one entry per kit, keyed by short name.
- Entry carries the `videoId`, the composition style (motion, showcase, stills, hybrid), and
  attach state.

Citations: `video_guard.py:41`, `video_guard.py:71`, `video_attach.py:65`.

## Connected to

- **owns:** which videoId is the intended one for a kit.
- **owned-by:** `video-asset` (the eBay-side asset) for status, and `listing` for truth.
- **joins:** `listings.json` on `itemId`, never on key.
- **looks-like-but-is-not:** proof of attachment. `video_audit.py` is that proof.

## If you change this

- **Hits:** `video_guard.carry_video_forward` (`video_guard.py:91`), which injects the staged id
  into ANY full-replace PUT to an inventory item or group routed through `list.api`
  (`list.py:266`). So a wrong id here can be written onto a live listing by a script that has
  nothing to do with video. This is the highest-leverage registry in the repo per byte.
- **Does not hit:** the listing directly. Editing this attaches nothing. `video_attach.py` does.

## Surfaces

| Surface | Role |
|---|---|
| `video_guard.py` | read on every guarded PUT |
| `video_attach.py`, `video_upload.py` | read and write |
| `video_audit.py` | compares against GetItem |

## See

- Source: `product data/video_ids.json`
- Truth for the listing: `video_audit.py`
