#!/usr/bin/env python3
"""_harvest_raw_frames.py - recover missing supplier frames from the live eBay galleries.

THE FINDING THIS EXPLOITS: the 8 blocked compose scripts need raw supplier photos that were
never committed, but those SAME photos are already in the live galleries as the raw JPG entries
after our composed frames. eBay is hosting them, and eBay's CDN answers from here.

WHAT IT DOES NOT DO: it does not GUESS which photo is which. A wrong mapping would put the wrong
product in a composed frame, which is the not-as-described failure class on an account with two
negatives. So it downloads every candidate, writes a CONTACT SHEET with them numbered, and stops.
A human confirms the mapping, which is a two-minute look at a picture instead of a hunt for 28
files on a desktop.

IT ALSO REPORTS THE LOCAL PHOTOS, because some source frames already exist in
`Aliexpress suppliers/Photos/` under descriptive names. The Snorkel Care Kit's three components
are there (`anti fog spray/`, `snorkel keeper/`, `scuba dive mouthpiece/`), so at least one of the
8 blocked listings may need no download at all.

    python _harvest_raw_frames.py                 # dry run: what is available, per listing
    python _harvest_raw_frames.py --download      # fetch candidates into kit images/_raw_cand/
"""
import argparse
import base64
import io
import re
from pathlib import Path

import list as L
import reskin_apply as R

HERE = Path(__file__).parent
CAND = HERE / "kit images" / "_raw_cand"
PHOTOS = HERE / "Aliexpress suppliers" / "Photos"
SHOTS = HERE / "brand" / "render"

WANTED = {
    "snorkel-care-kit": ["_care_c1.jpg", "_care_c4.jpg", "_mp1.jpg"],
    "beach-dry-set-v4": ["_b4v_bag.jpg", "_b4v_bag_24.jpg", "_b4v_waist.jpg"],
    "dive-light-kit": ["_dive_primary_1.jpg", "_dive_primary_2.jpg", "_dive_strobe_1.jpg"],
    "fishing-tool-kit": ["_fish_pliers_1.jpg", "_fish_scissors_2.jpg", "_fish_zinger_0.jpg"],
    "kayak-deck-bag-kit": ["_kayak_deckbag_1.jpg", "_kayak_deckbag_2.jpg",
                           "_kayak_deckbag_main.jpg", "_kayak_pouch.jpg"],
    "scuba-mesh-gear-bag-kit": ["_scuba_bag_a.jpg", "_scuba_bag_c.jpg", "_scuba_antifog.jpg",
                                "_kayak_pouch.jpg"],
    "ski-snowboard-travel-kit": ["_skibag_0.jpg", "_skibag_1.jpg", "_skibag_3.jpg",
                                 "_skistrap_0.jpg", "_skistrap_3.jpg"],
    "surf-changing-mat-kit": ["_surfmat_0.jpg", "_surfmat_1.jpg", "_surfmat_2.jpg",
                              "_kayak_pouch.jpg"],
}

# Local photo folders that may already hold the source, keyed by the listing they serve.
LOCAL = {
    "snorkel-care-kit": ["Snorkel Care Kit", "anti fog spray", "snorkel keeper",
                         "scuba dive mouthpiece"],
}


def big(url):
    """The largest variant eBay will serve for this image, so the source is not upscaled."""
    if "/$_" in url:
        return url.split("/$")[0] + "/s-l1600.jpg"
    return url


def is_ours(u):
    """Our composed frames are 1600x1600 PNGs. Everything else in the gallery is raw."""
    return "MTYwMFgxNjAw" in u and ".PNG" in u


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--download", action="store_true")
    a = ap.parse_args()

    token = L.mint_access_token()
    CAND.mkdir(parents=True, exist_ok=True)

    for key, wanted in WANTED.items():
        print(f"=== {key} ===")
        print(f"  needs : {', '.join(wanted)}")

        local = LOCAL.get(key)
        if local:
            found = []
            for folder in local:
                d = PHOTOS / folder
                if d.exists():
                    found += [p.name for p in sorted(d.iterdir()) if p.is_file()]
            print(f"  LOCAL : {len(found)} photo(s) in Aliexpress suppliers/Photos under "
                  f"{', '.join(local)}")
            for n in found[:8]:
                print(f"            {n}")
            if len(found) > 8:
                print(f"            ... {len(found) - 8} more")

        try:
            g, s, i = R.target(key)
            grp, items, gal, mir, sw = R.live_gallery(g, s, token)
        except SystemExit as e:
            print(f"  GALLERY: REFUSED {str(e)[:70]}\n")
            continue

        raw = [u for u in gal if not is_ours(u)]
        print(f"  GALLERY: {len(raw)} raw candidate(s) against {len(wanted)} needed")

        if a.download and raw:
            import requests
            out = []
            for n, u in enumerate(raw):
                try:
                    r = requests.get(big(u), timeout=40,
                                     headers={"User-Agent": "Mozilla/5.0"})
                    if r.status_code != 200:
                        print(f"    [{n}] HTTP {r.status_code}")
                        continue
                    p = CAND / f"{key}_{n}.jpg"
                    p.write_bytes(r.content)
                    im = __import__("PIL.Image", fromlist=["Image"]).open(io.BytesIO(r.content))
                    out.append((n, p, im.size))
                    print(f"    [{n}] {im.size}  {len(r.content) // 1024} KB  -> {p.name}")
                except Exception as e:                                # noqa: BLE001
                    print(f"    [{n}] failed: {type(e).__name__}: {e}")
            if out:
                _sheet(key, out)
        print()

    if not a.download:
        print("DRY RUN. Add --download to fetch the candidates and write contact sheets.")


def _sheet(key, items):
    """A numbered contact sheet so a human can confirm which photo is which."""
    from PIL import Image, ImageDraw
    import brand as B
    cell = 300
    cols = min(4, len(items))
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell + (cols + 1) * 20, 90 + rows * (cell + 34)),
                      "#141A21")
    d = ImageDraw.Draw(sheet)
    B.draw_text(d, 20, 16, f"RAW CANDIDATES: {key}", B.display(34), (255, 255, 255, 255), -0.8)
    B.draw_text(d, 20, 56, "Confirm which is which before any compose. A wrong mapping puts the "
                           "wrong product in a listing.", B.text(18), (200, 140, 140, 255))
    for n, p, size in items:
        r, c = divmod(n, cols)
        x = 20 + c * (cell + 20)
        y = 90 + r * (cell + 34)
        B.draw_text(d, x, y, f"[{n}]  {size[0]}x{size[1]}", B.text(18),
                    B.rgb(B.col("gold")) + (255,))
        sheet.paste(Image.open(p).convert("RGB").resize((cell, cell), Image.LANCZOS),
                    (x, y + 26))
    SHOTS.mkdir(parents=True, exist_ok=True)
    out = SHOTS / f"RAW_{key}.png"
    sheet.save(out)
    print(f"    contact sheet -> {out.name}")


if __name__ == "__main__":
    main()
