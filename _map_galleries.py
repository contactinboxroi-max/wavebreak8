#!/usr/bin/env python3
"""_map_galleries.py - what is in each ready listing's live gallery, in order.

WHY: reskin_apply REPLACES positions 0..n-1 and keeps the rest, so a batch runner has to know
HOW MANY composed frames to hand it, and in what order. Getting that wrong either leaves an old
banner in the gallery or overwrites a raw supplier photo that is not ours to touch.

Read-only.

    python _map_galleries.py
"""
import list as L
import reskin_apply as R


def main():
    token = L.mint_access_token()
    for k in R.RESKIN_PLAN["ready"]:
        try:
            g, s, i = R.target(k)
            grp, items, gal, mir, sw = R.live_gallery(g, s, token)
        except SystemExit as e:
            print(f"{k:24} REFUSED: {str(e)[:70]}\n")
            continue
        # eBay EPS urls are opaque, so a frame is identified by the size and the upload shape:
        # our COMPOSED frames are 1600x1600 PNGs, raw supplier photos are JPGs or other sizes.
        print(f"{k:24} {len(gal)} frame(s)")
        for n, u in enumerate(gal):
            size = "1600x1600" if "MTYwMFgxNjAw" in u else (
                "1000x1000" if "MTAwMFgxMDAw" in u else (
                    "800x800" if "ODAwWDgwMA" in u else "?"))
            fmt = "PNG" if ".PNG" in u else ("JPG" if ".JPG" in u else "?")
            composed = "COMPOSED?" if (size == "1600x1600" and fmt == "PNG") else "raw"
            print(f"    [{n}] {composed:10} {size:10} {fmt}")
        print()


if __name__ == "__main__":
    main()