---
type: object
cluster: ebay-entities
universe: live
status: verified
verified: 2026-08-16
entity: commerce/media/v1_beta
---

# Video asset

A video in the account's media library, identified by a 32-hex `videoId`. 15 of 16 tracked kits
carry one on the listing.

## Why this shape

**The asset and the listing are different facts.** An asset can read `status=LIVE, moderation=null`
while the listing shows no video, and the media API will agree with `video_ids.json` because both
describe the asset. Only Trading `GetItem VideoDetails/VideoID` speaks to the listing.

**GetItem can lie once.** Two calls returned no VideoDetails for a listing; later calls returned a
stable videoId across four more reads, with nothing changed on eBay's side. That false reading
produced a confident write-up claiming a new failure mode. There was no detach.
`video_audit.py` now re-queries any listing reporting no video and prints FLAKY READ rather than a
miss. Do not reintroduce a detach narrative without a miss that survives the re-query.

Citations: `video_attach.py:58`, `video_attach.py:102`, `video_guard.py:71`.

## Connected to

- **owns:** the media file and its moderation state.
- **joins:** `video_ids.json` on key; `listing` on ItemID.
- **looks-like-but-is-not:** proof of attachment.

## If you change this

- **Hits:** nothing on its own. Attachment is a separate PUT.
- **Does not hit:** the listing. Scraped supplier motion clips get stripped by moderation about 24h
  after attach, which is why own-photo showcase videos are the strip-safe default.

## Surfaces

| Surface | Role |
|---|---|
| `compose_video.py` (`compose_video.py:617`, `:430`, `:678`) | build (showcase / stills / hybrid) |
| `video_upload.py` | stage |
| `video_attach.py` | attach |
| `video_audit.py` | the only proof |

## See

- Source: `https://apim.ebay.com/commerce/media/v1_beta`
