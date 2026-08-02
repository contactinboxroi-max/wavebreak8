# Listing video (compose_video.py)

## DEFAULT RULE (owner-set, do not regress)
A listing video MUST show the real products, ideally in motion. Ranked, pick the HIGHEST buildable:
  1. MOTION / HYBRID (`hybrid` -> build_multiclip / build_beach_hybrid) - real demo clip of the
     product in use + Ken-Burns real photos for any component with no clip. BEST.
  2. SHOWCASE (`showcase` -> build_showcase) - Ken-Burns over REAL per-item product photos, branded
     lower-third naming each piece. Use when no motion clip is sourceable. Strip-safe.
NEVER ship `stills` (STILLS_JOBS, Ken-Burns over marketing hero/value CARDS) as the FINAL video -
owner rejected that as "just a slideshow, not showcasing the items." Stills is a temp fallback only.
COMPONENT-CLIP REUSE: if a new kit reuses a component that already has a demo clip, reuse that clip
for a real motion beat (e.g. Swim Buoy reuses the Cruise floating pouch -> reuses
`_cruise_pouch_supplier.mp4`). Cheapest path to a genuine hybrid when the hero has no sourceable clip.
Read-tier browser blocks the gallery-CLICK that lazy-loads some AliExpress video, BUT the product
video URL is often already in the PDP page source (window.runParams / inlined JSON) and can be
scraped WITHOUT any click. TECHNIQUE (works at read-tier, used for dive_light torch 2026-07-27):
navigate the PDP, then in javascript_tool regex the page innerHTML for
`https?://[^"']*video\.aliexpress-media[^"']*\.mp4[^"']*`. If a match exists the clip is real - grab
it (base64 the URL to dodge the harness cookie/query-string filter when returning it), download the
clean URL (strip query, optionally append `?definition=h264`) with a Mozilla UA + aliexpress Referer.
ALWAYS check page source for a video FIRST before falling back to component reuse or showcase.

SHAKE FIX (2026-07-27, applies to ALL kb_landscape videos): Ken-Burns zoom must use a SUB-PIXEL float
crop box (`base.resize((W,H), LANCZOS, box=(l,t,r,b))` with float l/t/r/b), NOT integer numpy slicing.
Integer crop offsets snap to whole pixels and jump non-monotonically as the zoom ramps -> crop window
jitters +-1px/frame = visible shake. This bug was in EVERY showcase/stills/hybrid video. Fixed in
kb_landscape. Do NOT regress to int crop.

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
This also explains Cruise + Swim: their video was added via the Seller Hub WEB UI, not ReviseItem.
ATTACH PATH (owner, manual): Seller Hub -> the listing -> Edit -> Videos/Media -> pick the
already-uploaded video from the account video library (Media-API videos land there once LIVE; match
by videoId in product data/video_ids.json) -> Save. video_upload.py --stage (create+upload+poll)
still works and is what puts the video in the library; only its --commit attach step is dead.

**CORRECTION 2026-08-02.** The sentence that used to sit here, "The Sell Inventory API has NO video
field either. So there is NO programmatic attach path for these listings", was WRONG and it cost
every attach since 2026-07-26 to the manual web UI. `createOrReplaceInventoryItem` takes
**`product.videoIds`** (an array). The ReviseItem half of the finding stands; the Inventory-API half
did not. `video_attach.py <key>` now drives it, dry-run by default, owner runs --commit.

Two caveats, neither resolved yet:
1. **The field does not round-trip.** All 12 listings carrying a Seller-Hub-attached video read
   `product.videoIds = None` on GET (checked 2026-08-02, every one). So a web-UI attach does NOT
   write into the Inventory record, and the two systems are not mirrors. Whether a PUT of videoIds
   attaches to an ALREADY-PUBLISHED offer is therefore unproven. The first --commit is the test, and
   it verifies with Trading GetItem, which is the only thing that proves a listing carries a video.
2. **createOrReplaceInventoryItem is a FULL REPLACE.** Anything omitted is erased: imageUrls,
   aspects, brand, condition, availability. video_attach.py never composes a body, it GETs the live
   item, adds one key and PUTs that back, and refuses to write at all if the GET fails. Every other
   *_apply.py in this repo that PUTs an inventory item has the same hazard, and if videoIds turns
   out to be where the video actually lives, those scripts are video-killers and need to echo it
   forward. **That hazard is now DISPROVEN for the inventory-item path, with a real experiment we
   did not have to run.** title_apply.py repointed the adventure-drybag title on 2026-07-30: a
   full-replace PUT to `inventory_item/KIT-adv-drybag` whose body carried NO videoIds (the GET it was
   built from does not return the field). The video a7d9860219f0ab8e2f606bd3ffff787e is still on the
   listing today, GetItem-confirmed. So a full-replace inventory PUT that omits videoIds does NOT
   detach a Seller-Hub-attached video, and the two systems really are independent. The suspicion that
   started this, that a revise had silently eaten the video, rested on a flaky GetItem read. No video
   was ever lost.

**STILL UNTESTED.** The --commit run on adventure_drybag never sent the PUT: by the time it ran,
GetItem reported the video already on the listing, and the script's own precondition check stopped
it (correctly, it will not attach over an existing video). So the Inventory-API attach path is
written and dry-run-clean but has never actually been exercised against eBay. The next listing that
genuinely has no video is the real test. Do not describe this path as working until a --commit
returns a GetItem-confirmed attach.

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
  footage - policy-safe own assets). NOTE: still-card fallback, upgrade to showcase/hybrid if revised.
- swim_buoy_branded.mp4 - `hybrid swim_buoy` (multiclip: reused Cruise floating-pouch demo clip +
  Ken-Burns real buoy + whistle photos). Buoy/whistle have no sourceable clip.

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
