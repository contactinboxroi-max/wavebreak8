#!/usr/bin/env python3
"""_check_reskin_frames.py - verify re-skinned frames use the brand palette, not the old one.

WHY: a compose script that silently kept a hardcoded colour would look fine and be wrong, and
the whole point of moving to brand.py is that a palette change is ONE constant. So this reads
the actual pixels and asserts they are brand roles.

It also checks the CONTRAST of every band, because the teal bands it replaced were the reason
this rewrite happened: white on the sea glass teal is 2.49:1 and fails.

    python _check_reskin_frames.py kayak_seat
"""
import sys
from pathlib import Path

from PIL import Image

import brand as B

V = B.ACTIVE
HERE = Path(__file__).parent
IMG = HERE / "kit images"

# Colours that belong to a DIFFERENT palette or to the old hardcoded scripts, and so should
# never appear in a frame drawn from brand.py.
#
# THE FIRST VERSION OF THIS LIST WAS WRONG and produced two false failures. It named
# #111827 and #6B7280 as "old", but those are the ACTIVE palette's own `ink` and `ink_soft`,
# so it flagged correct frames. A checker that cries wolf on its own palette teaches you to
# ignore it, which is worse than no checker. The rule is now: a colour is a problem only if
# it is NOT a role in the active palette.
FOREIGN = {
    "palette B navy #0C4A6E": (12, 74, 110),
    "palette B teal #0D9488": (13, 148, 136),
    "old red CTA #DC2626": (220, 38, 38),
    "old yellow #FACC15": (250, 204, 21),
}


def contrast(a, b):
    def lum(c):
        def ch(v):
            v /= 255
            return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
        return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def main():
    stem = sys.argv[1] if len(sys.argv) > 1 else "kayak_seat"
    files = sorted(IMG.glob(f"{stem}_*.png"))
    if not files:
        sys.exit(f"no frames matching {stem}_*.png")

    print(B.describe(V))
    print()
    problems = []

    for f in files:
        im = Image.open(f).convert("RGB")
        px = list(im.getdata())
        counts = {}
        for p in px:
            counts[p] = counts.get(p, 0) + 1
        top = sorted(counts.items(), key=lambda kv: -kv[1])[:8]

        print(f"{f.name}")
        for colour, n in top[:5]:
            pct = n / len(px) * 100
            role = next((r for r in B.palette(V)
                         if B.rgb(B.col(r, V)) == colour), None)
            tag = f"= brand {role}" if role else ""
            print(f"    {str(colour):<18} {pct:5.1f}%  {tag}")

        # Any FOREIGN colour present in a meaningful quantity is a missed hardcode.
        for label, rgb in FOREIGN.items():
            n = counts.get(rgb, 0)
            if n / len(px) > 0.002:
                problems.append(f"{f.name}: still contains {label} ({n / len(px):.1%})")
                print(f"    !! {label} still present at {n / len(px):.1%}")

        # Contrast of the bands, if this frame has one.
        #
        # IT CHECKS BOTH WHITE AND INK AND PASSES IF EITHER WORKS. The first version assumed
        # white text on every band and reported "gold band FAILS at 2.15:1" on two correct
        # frames whose gold bands carry INK text at 8.26:1. That is the second false positive
        # this checker has produced, and a checker that cries wolf gets ignored, which is
        # worse than not having one. It cannot tell which colour was drawn without reading the
        # script, so it reports both and fails only when NEITHER is readable.
        for name, role in (("deep band", "deep"), ("gold band", "gold")):
            rgb = B.rgb(B.col(role, V))
            if counts.get(rgb, 0) / len(px) <= 0.02:
                continue
            on_white = contrast((255, 255, 255), rgb)
            on_ink = contrast(B.rgb(B.col("ink", V)), rgb)
            best, which = max((on_white, "white"), (on_ink, "ink"))
            verdict = "PASS" if best >= 4.5 else "FAIL"
            print(f"    {name}: white {on_white:5.2f}:1   ink {on_ink:5.2f}:1   "
                  f"-> use {which}, {verdict}")
            if best < 4.5:
                problems.append(f"{f.name}: {name} is unreadable with either white or ink")
        print()

    if problems:
        print("PROBLEMS:")
        for p in problems:
            print(f"  {p}")
        sys.exit(1)
    print("no foreign-palette colours found. Small anti-aliased counts are the product photo,")
    print("not a missed hardcode.")


if __name__ == "__main__":
    main()
