# reels: finished videos and the scripts that built the ads

One job: hold rendered video files that a post, an ad or a listing points at by path. A file here is
an output. The record of what a video claims is its job in `compose_video.py` or its build script,
and the product's file.

| Path | What it is | Made by | Read by |
|---|---|---|---|
| `*_reel.mp4` | product Reels and listing videos, one file per cut | `python compose_video.py reel <job>` (`docs/video.md`) | `meta_post.py` (a post's `video`), `video_upload.py` |
| `ads/` | the Meta ad builds: scripts (`make_*.py`), stills, AI clips, the black card and drop-off versions | the scripts in the folder | `meta_ad.py build`, `docs/meta-one-necklace-plan.md` |
| `drafts-2026-11/` | the four brand videos and the gap filler video, each with a `.prices.json` | by hand, 2026-11-02 | `meta_post.video_price_problems`: a price that changed since the render stops the post |
| `brag-output/` | the gift page video and its plan | by hand, 2026-11-01 | `meta_post.PAGES["gifts-page"]` |
| `voice/` | AI voice lines kept so a re-render does not pay for them again | `compose_video.py` | `compose_video.py` |

## The trap
A video shows a price and claims as they were on the day it was rendered. Posting an old file after a
price change is how a wrong price goes out; the `.prices.json` beside a file is what catches it, so a
new video made outside `compose_video.py` needs one.
