# Listing video (compose_video.py)

READ THIS when building or revising a listing video. PASS COMPLETE: all 8 listings have live video
(7 uploaded 2026-07-24/25; Swim Training Kit pool_swim_branded.mp4 uploaded 2026-07-26).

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
