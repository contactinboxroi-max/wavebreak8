# Listing video (compose_video.py)

READ THIS when building or revising a listing video. STATUS 2026-07-27: all 8 listings now carry
video. Owner rejected the `stills` rebuild ("just a slideshow, not showcasing the items") and asked
for item showcase. The 6 rebuilt this way, ATTACHED via Seller Hub web UI 2026-07-27:
  - MOTION (compose_video.py `hybrid` -> build_multiclip/build_beach_hybrid): snorkel_care, beach,
    dive_nav. Real supplier/alt-seller demo clips (product in use) + Ken-Burns stills for any
    component with no clip. IP/VeRO risk accepted; eBay may strip these async ~24h after attach
    (that is what killed the original 6) -> if stripped, fall back to that job's `showcase`.
  - SHOWCASE (compose_video.py `showcase` -> build_showcase): pro_dive, kids, family. NO motion
    footage exists for these, so Ken-Burns over REAL per-item product photos (item-by-item, branded
    lower-third naming each piece), NOT the marketing-card slideshow. Own-asset -> strip-safe.
STATUS 2026-07-26 (historical): eBay moderation silently stripped 6 of 8 supplier-footage videos;
only Cruise + Swim survived. Those 6 were first rebuilt as own-composed `stills` (STILLS_JOBS), then
superseded by the showcase/motion rebuild above after owner feedback. video_ids.json caches every
staged videoId (status=LIVE, attached=true).

SHOWCASE photo sourcing: real per-item photos beat marketing cards. Clean supplier crops kept local
in `kit images` (gitignored). Pull the LIVE listing gallery raws via Sell Inventory API GET
inventory_item -> product.imageUrls (last few entries = raw supplier JPGs, e.g. antifog 20ml + mesh
bag for Pro Dive); crop off supplier watermarks (JUNHAIINS top band ~11-13%). build_showcase uses
gentle zoom z1=1.05 so multi-piece set shots stay fully in frame. If a component only appears inside
a group shot, give it its OWN item beat so the buyer sees all pieces, not just the mask.

ATTACH FINDING 2026-07-26: `video_upload.py dive_nav --commit` FAILED. Trading ReviseItem returns
"Inventory-based listing management is not currently supported by this tool" - eBay refuses ANY
Trading ReviseItem on an Inventory-API-created listing (every listing in this store is one). The
minimal `<VideoDetails><VideoID>` payload is not the problem; the API path itself is a dead end.
The Sell Inventory API has NO video field either. So there is NO programmatic attach path for these
listings. This also explains Cruise + Swim: their video was added via the Seller Hub WEB UI, not
ReviseItem. ATTACH PATH (owner, manual): Seller Hub -> the listing -> Edit -> Videos/Media -> pick
the already-uploaded video from the account video library (Media-API videos land there once LIVE;
match by videoId in product data/video_ids.json) -> Save. video_upload.py --stage (create+upload+
poll) still works and is what puts the video in the library; only the --commit attach step is dead.

## Programmatic upload (video_upload.py)
Media API host = apim.ebay.com (NOT api/apiz). createVideo body needs classification=["ITEM"] (only
valid enum; "LISTING" -> serializes to null). Flow: POST create -> videoId in Location header; POST
{id}/upload octet-stream bytes; GET {id} poll until status LIVE; Trading ReviseItem
<VideoDetails><VideoID>. Scope sell.inventory (granted). Video = gallery asset -> verify.py stays IN SYNC.

## Script
`compose_video.py` modes: supplier / split / colors / stills / hybrid. `hybrid` routes to
`build_multiclip` when the job has a `clips` list (each clip: src/start/dur/cap/portrait), else
`build_beach_hybrid` (1 clip + Ken-Burns stills). Constants INTRO 1.6s / OUTRO 2.2s / 1280x720 /
30fps. Outputs in `kit images/*.mp4` (gitignored, along with `_*` source assets).

## Per-listing builds
- pro_dive_branded.mp4 - `supplier` (own supplier footage item 3256804453967780)
- family_branded.mp4 - `split` (side-by-side adult|kids color pairs)
- kids_branded.mp4 - `colors` (single-product color slideshow)
- beach_branded.mp4 - `hybrid beach` (alt-seller bag-dunk clip + Ken-Burns pouch/card stills)
- dive_nav_branded.mp4 - `hybrid dive_nav` (multiclip: compass own + slate/lanyard alt-seller)
- care_branded.mp4 - `hybrid snorkel_care` (antifog + mouthpiece alt-seller clips + keeper still)
- cruise_branded.mp4 - `hybrid cruise` (floating-pouch + magnetic-hooks alt-seller clips + 3 stills)
- pool_swim_branded.mp4 - `stills pool_swim` (own composed hero + value cards, Ken-Burns; no supplier
  footage - policy-safe own assets)

## Reusable technique
- Detect supplier video: probe PDP HTML for `video.aliexpress-media.com` substring (JS self-retry
  gated on `img[src*="/kf/"]` count >20 = load signal).
- Append `?definition=h264` to the video URL for ffmpeg decode (some have no `?definition=` param).
- `pillarbox_portrait` for portrait clips on dive-blue; landscape passthrough.
- `overlay_lower_third` = branded captions; `stamp_size` / `_panel(crop_top=)` crop supplier
  watermarks (JUNHAIINS / KEEP DIVING / etc).
- Most listings' OWN PDPs have NO video -> use alt-seller clips of the same product (function demo
  only, NOT our reorder links). No search filter for video -> open PDPs one by one.
- IP/VeRO risk of supplier footage ACCEPTED by owner. eBay moderates video async before it renders
  on the gallery. Video is a gallery asset only -> no price/offer change, verify.py stays IN SYNC.
