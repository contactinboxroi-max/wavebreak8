---
type: object
cluster: spine
universe: live
status: verified
verified: 2026-08-16
entity: video_guard.py
---

# video_guard.py

Injects the staged `videoId` from `video_ids.json` into any full-replace PUT to an inventory item
or group. Hooked into `list.api` (`list.py:266`), so one edit covers every script that routes
through it.

## Why this shape

A PUT to an inventory item or group is a full replace, `videoIds` does not dependably round-trip on
GET, and a body assembled by echoing a GET can therefore omit a video the listing really carries.

Three deliberate limits, each load-bearing:

- It **never overwrites a different video** already in the body. That would be a decision, not a
  repair.
- It **no-ops on unknown SKUs**, so pre-publish creates are untouched.
- It is **wrapped so it can never fail a call**. A guard that can fail a publish is worse than the
  drop it prevents.

## Shape

`item_id_for` (`:55`) resolves the target, `staged_video` (`:71`) looks up the id, `parse_path`
(`:80`) decides whether the path is guardable, `carry_video_forward` (`:91`) does the injection.

Citations: `video_guard.py:55`, `video_guard.py:71`, `video_guard.py:80`, `video_guard.py:91`,
`list.py:266`.

## Connected to

- **owns:** the injection.
- **joins:** `video-ids-json` (input), `inventory-item` and `inventory-item-group` (targets).
- **looks-like-but-is-not:** a fix for a confirmed bug.

## If you change this

- **Hits:** every guarded PUT, including ones that have nothing to do with video.
- **Does not hit:** `video_attach.py` and `aspects_apply.py`, which use `requests` directly and
  handle it themselves. That is the wrong guess: the `list.api` hook is not universal.

**Be honest about its status.** The drop it prevents is **UNPROVEN**. No run here has been caught
removing a video, and the one time it looked that way the cause was a GetItem flake. It fired on a
real PUT on 2026-08-03 and the video survived, but nobody ran the counterfactual, and `videoIds` is
absent from most GETs whether or not a video exists. This is cheap insurance on an asymmetric bet.
Do not upgrade it to "the guard prevented a drop".

## Surfaces

| Surface | Role |
|---|---|
| `list.api` | calls it on every PUT |
| `video_ids.json` | read |

## See

- Source: `video_guard.py`
