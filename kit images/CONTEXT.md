# kit images: composed gallery PNGs

One job: hold the own-composed gallery frames that `products.py build` or a `*_kit_apply.py`
uploads to eBay EPS.
Written by the `compose_*_images.py` family, read by the builders, `products.py` and `video_upload.py`.

## Naming

`<kit>_<frame>.png`, where the kit prefix is the SHORT key (`beach4`, `adv_drybag`, `dive_light`),
not the `listings.json` key (`beach-dry-set-v4`, `adventure-drybag-kit`). The two do not join
automatically. This is the same collision documented in `../docs/map/CONTEXT.md`.

Frames in use: `_hero` (19), `_value` (17), `_workflow` (2), and per-kit one-offs (`_sizes`,
`_fits`, `_pliers`, `_gripper`, `_scissors`, `_zinger`).

## Why these are composed and not supplier photos

Three reasons, all of which have cost something:

1. **Moderation strips scraped supplier motion clips** about 24h after attach. Own-photo showcase is
   the strip-safe default.
2. **Supplier frames carry other sellers' branding.** The fishing kit's gallery is 100% own-composed
   because 3 of 4 components had an unusable frame (a competitor logo, a watermark, a wrong-variant
   pack shot).
3. **A printed size on a photo becomes a claim.** The beach bag photo is printed "6L" and the
   listing sells three capacities, so `stamp_size()` overlays the size each appearance stands in for.
   The badge was published too low once and had to be corrected live.

## The font trap

The compose scripts ask Pillow for Windows font files by name. On Linux none resolve and
`load_font()` silently falls through to a bitmap default: "wavebreak8" renders 57px wide instead of
272px at 48pt, wrecking every frame with no error raised.
`.claude/hooks/session-start.sh` symlinks those names onto Liberation Sans. **If images ever look
wrong on a new machine, check fonts first.**

## Human check

Open the PNG before it is uploaded. An EPS upload is not easily undone, and a wrong badge or a
competitor's logo on a live gallery is a not-as-described liability, not a cosmetic issue.

## See

- Builders: `../docs/map/processes/publish-kit.md`
- Video: `../docs/video.md`
