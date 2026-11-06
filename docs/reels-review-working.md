# Reel review: saved evidence, pending Meta readings

The saved records let us identify the posts and their intended tests. They do not
let us say why some reached more people. This environment has no META_PAGE_TOKEN;
`meta_post.py stats` stops before reading Meta. Store checks also stop for a missing
eBay refresh token. Nothing here changes posting rules or approves a test.

## What is ready

The last twelve posted entries with a video in `product data/meta_batch.json`, in
posting order, are below. Times are actual UTC posting times from
`product data/meta_posted.json`, rounded here to the minute. Opening words are
from the render jobs in `compose_video.py`, not inferred from the captions.

| Post | Product or page | Posted (UTC) | Opening or evidence | Intended test |
|---|---|---|---|---|
| 85 | Black closet hanger | Oct 18, 20:07 | Five shirts. One spot on the rod. | New opening on existing footage |
| 114 | Mop clips | Oct 25, 20:09 | Stop tripping over the mop | Real speed, new opening |
| 115 | Black closet hanger | Oct 26, 20:09 | Out of closet space? Watch this. | Real speed, new opening |
| 116 | Yellow travel bag | Oct 27, 20:09 | Packing for a trip? Start here. | Liam AI voice on existing footage |
| 117 | Fishing pliers | Oct 28, 20:10 | The pliers for small fishing jobs. | First posted Reel for this product |
| 152 | Gift page | Nov 2, 15:29 | Photo Reel; inspect rendered opening | Gift page versus single product |
| 157 | Grey steering wheel cover | Nov 3, 15:08 | Supplier footage; inspect render | First Reel for a product that sold |
| 135 | Black closet hanger | Nov 3, 20:13 | Five shirts. One spot on the rod. | Fourth weekly cut |
| 162 | Store brand | Nov 4, 15:09 | Buyer photos, AI voice; inspect render | First brand video |
| 161 | Car seat gap filler | Nov 4, 17:08 | Buyer photos; inspect render | First buyer-photo product Reel |
| 136 | Yellow travel bag | Nov 4, 20:09 | Socks and bras, all in one bag. | Fourth weekly cut |
| 163 | Store brand, theirs | Nov 5, 15:08 | Buyer photos, AI voice; inspect render | Compare at 72 hours with post 162 |

## What this already reveals

Post 117's test label says its opening names the buyer with "Fishing?", but its
actual render job opens "The pliers for small fishing jobs." The caption starts
"Fishing?". A caption and words on the video are different evidence. Use the
render when assessing the first two seconds.

The set varies in product, format, voice, date and hour together. Even with views,
it cannot isolate the effect of an opening, voice or hour. Post 85 and post 135
reuse the same opening with different speed settings. These are useful comparisons,
but are not controlled experiments.

The twelve view counts in the handoff are not attached to post IDs or a stated
sort order. Do not attach them to this chronological table by position. Do not
treat views and accounts reached as the same number.

`meta_post.py stats` returns totals for a window. It does not print each post's
watch time or its individual view count, so that command alone cannot complete
the proposed comparison.

## Complete on a machine with Meta access

Read each Instagram media ID from the posted records. Save the post ID, reading
time, views, reach and average watch time where Meta makes them available. Keep
Facebook readings separate. Record a missing metric as unknown, never zero.
Use equal post ages where possible, including the scheduled 72-hour brand read.

Inspect each rendered opening, runtime and words on screen. Then compare the
109 to 124 group with the 5 to 22 group using verified per-post readings. Twelve
posts remain a thin base, so report associations, not causes.

The proposed good-post rule, next-week experiment and voice changes still need
the owner's approval under `docs/continue-work.md`. The ad tests stay unchanged
until their scheduled read.
