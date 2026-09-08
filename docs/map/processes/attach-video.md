---
type: process
universe: live
status: verified
verified: 2026-08-16
consumes: ["../objects/registries/video-ids-json.md"]
produces: ["../objects/ebay-entities/listing.md"]
---

# attach-video

Put a staged video onto a live listing. Programmatic, not Seller Hub.

## Input → Movement → Output

A composed video. Upload to the media library, PUT the id onto the right resource. A videoId that
Trading GetItem confirms on the listing.

## Why this shape

**The old "no programmatic attach path exists" finding was half wrong.** Trading ReviseItem does
still refuse Inventory-API listings, but the Sell Inventory API carries `videoIds` and it is not
inert on an already-published offer. Seller Hub is now the fallback, not the path.

**Which resource depends on the listing shape.** Single-SKU goes to `product.videoIds` on the
inventory ITEM. Multi-variation goes to TOP-LEVEL `videoIds` on the inventory item GROUP, because a
group has no product wrapper. The group path is proven (204, then GetItem confirmed). The
single-SKU path is written and dry-run-clean but has never sent a PUT.

Both are full replace, so `video_attach.py` GETs the live resource, adds one key, PUTs it back, and
**refuses to write if the GET fails**.

## Steps

1. Compose the video if none is staged: `compose_video.py <mode> <job>` builds an MP4 from kit
   images. Modes: `showcase` (`compose_video.py:617`), `stills` (`:430`), `hybrid` (`:678`, which
   also routes `build_multiclip` at `:887` for clip-based jobs), `supplier`, `split`, `colors`.
   `video_upload.py:172` tells you which mode a job needs when the MP4 is missing.
2. `video_upload.py <job> --stage`.
3. `video_attach.py <job>` dry run (`video_attach.py:65`, `:127`).
4. `--commit`.
5. `video_audit.py`. **This is the only proof.** A 204 is not proof, and neither is the media API.

## If you change this

- **Hits:** the gallery. No price or offer is touched, so `verify.py` stays in sync.
- **Does not hit:** `video_ids.json`, unless the script writes back. And a `None` on GET proves
  nothing: exactly two of 16 resources return a videoId while 15 of 16 listings carry one.

Scraped supplier motion clips get stripped by moderation about 24h after attach. Own-photo showcase
is the strip-safe default.

## Surfaces

| Surface | Role |
|---|---|
| `compose_video.py` | build |
| `video_upload.py`, `video_attach.py` | write |
| `video_audit.py` | the only proof |
| `video_guard.py` | protects unrelated PUTs |

## See

- Objects: `../objects/registries/video-ids-json.md`, `../objects/spine/video-guard-py.md`
- Source: `docs/video.md`
