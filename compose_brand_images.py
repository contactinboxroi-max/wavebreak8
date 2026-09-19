#!/usr/bin/env python3
"""compose_brand_images.py - the wavebreak8 PROFILE ART.

There are only two profile surfaces on this account, and the reason is measured rather
than assumed:

  brand/avatar.png   800x800   the eBay profile photo AND the Pinterest avatar
  brand/cover.png    800x450   the Pinterest profile cover

WHY THE BILLBOARD IS GONE. This script used to write brand_billboard.png at 1600x400 as a
"store banner". On 2026-09-19 Trading GetStore returned Ack Failure, ErrorCode **13003**
"User must have a store subscription". There is no storefront, no billboard and no store
logo on this account, so NOTHING could ever have uploaded that file, and the repo had no
apply script for it either. Producing an asset with no destination is how a brand folder
fills up with files that look authoritative and are inert. The same art at the cover ratio
is what a profile can actually use. If a Store subscription is ever added, the billboard is
this art at 1600x400 and one extra call to B.horizon().

The old subtitle line also carried an EM DASH, which this repo bans in every output
including code. It is gone; the promise line replaces it.

Art direction: a golden-hour ocean horizon, sky to sea gradient, a soft sun, layered
translucent wave bands for depth, and the wordmark with a gold underline. Everything comes
from brand.py, so the palette is ONE constant and the display face is the one shipped in
the repo rather than whatever the host OS happens to have.

The avatar is CIRCLE-SAFE: eBay renders a profile photo as a circle in some placements, so
the wordmark and its underline are kept inside the centre disc.

    python compose_brand_images.py
    python compose_brand_images.py B      # render the other palette
"""
import sys
from pathlib import Path

from PIL import ImageDraw

import brand as B

OUT = B.HERE / "brand"
OUT.mkdir(exist_ok=True)

# Layered wave bands, per surface. (base_y, amplitude, frequency, phase, role, alpha)
AVATAR_WAVES = [
    (500, 26, 2.0, 0.4, "teal", 150),
    (545, 30, 1.6, 2.1, "sea", 170),
    (515, 14, 3.0, 1.0, "on_dark", 55),
    (600, 34, 1.3, 3.4, "deep", 200),
    (585, 12, 3.4, 0.2, "on_dark", 45),
]
COVER_WAVES = [
    (280, 18, 2.2, 0.3, "teal", 150),
    (320, 22, 1.7, 2.0, "sea", 170),
    (295, 9, 3.4, 1.0, "on_dark", 55),
    (370, 24, 1.4, 3.2, "deep", 200),
]


def avatar(variant):
    """800x800 profile photo. Circle-safe: art kept inside the centre disc."""
    w, h = B.SURFACES["avatar"]
    img = B.horizon(w, h, variant, sun_at=(0.5, 0.30), sun_r=78)
    img = B.add_waves(img, AVATAR_WAVES, variant)
    # 74% of the width keeps the mark clear of a circular crop on the diagonal.
    size = B.fit_size(B.WORDMARK, B.DISPLAY_FONT, w * 0.74, 150)
    _, top, _, _ = B.display(size).getbbox(B.WORDMARK)
    return B.wordmark(img, w / 2, h * 0.40 - top * 0.35, size=size,
                      align="center", underline=True, variant=variant)


def cover(variant):
    """800x450 Pinterest profile cover: the wordmark plus the store promise."""
    w, h = B.SURFACES["pin_cover"]
    img = B.horizon(w, h, variant, sun_at=(0.86, 0.34), sun_r=44)
    img = B.add_waves(img, COVER_WAVES, variant)
    size = B.fit_size(B.WORDMARK, B.DISPLAY_FONT, w * 0.52, 120)
    img = B.wordmark(img, w * 0.07, h * 0.20, size=size, variant=variant)
    fnt, _, tracking = B.role("subtitle")
    B.draw_text(ImageDraw.Draw(img), w * 0.07 + 4, h * 0.20 + size * 1.02,
                B.PROMISE, fnt, B.rgba("#E9F6FF", 255), tracking)
    return img


def main():
    variant = (sys.argv[1] if len(sys.argv) > 1 else B.ACTIVE).upper()
    if variant not in B.PALETTES:
        sys.exit(f"unknown palette {variant!r}; expected one of {sorted(B.PALETTES)}")
    # The ACTIVE palette owns the canonical filenames, because those are the ones the
    # owner uploads. A non-active palette is a COMPARISON render, so it goes to render/
    # with a suffix rather than sitting beside the real asset. Two reasons, and the first
    # was a bug: both palettes once wrote to avatar.png, so rendering B silently replaced
    # A. The second is that brand/ must contain ONLY files that have a destination.
    if variant == B.ACTIVE:
        out_dir, suffix = OUT, ""
    else:
        out_dir, suffix = OUT / "render", f"_{variant}"
        out_dir.mkdir(exist_ok=True)

    print(B.describe(variant))
    print()
    for name, fn in (("avatar", avatar), ("cover", cover)):
        img = fn(variant)
        path = out_dir / f"{name}{suffix}.png"
        img.convert("RGB").save(path)
        print(f"  {path.name:16} {img.size}  {path.stat().st_size // 1024} KB")

    print(f"\nwrote to {out_dir}")
    print("Upload by hand: avatar.png is the eBay profile photo AND the Pinterest avatar,")
    print("cover.png is the Pinterest cover. There is no API for either one.")


if __name__ == "__main__":
    main()
