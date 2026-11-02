#!/usr/bin/env python3
"""jev_photos.py - Jev (TypeSafe system_one) compares our listing photo with a buyer's photo.

Owner, 2026-11-02: "Yes both optional decisions" (Jev on photos), then "Add the permission". Jev's
image input is experimental: TypeSafe asks for the header TypeSafe-Danger-Zone-Images: true (its
own opt-in name; it switches nothing off). Answers: match same / similar / different / unclear, and
face yes / no, each with Jev's confidence. Images go as plain JPEG (Jev refuses anything else).

    python jev_photos.py test     # 4 pairs whose answer is known: 3 same, 1 different

This is a trial before Jev replaces or joins route.py in footage.py sort; the sort itself is
unchanged until the test says Jev is right.
"""
import io
import sys
import time
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
WORK = HERE / "reels" / "drafts-2026-11" / "work"
HEADER = {"TypeSafe-Danger-Zone-Images": "true"}


def _jpeg(path):
    im = Image.open(path).convert("RGB")
    im.thumbnail((800, 800))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=85)
    return buf.getvalue()


def compare(client, ours, theirs):
    import typesafe_sdk as t
    return client.system_one(
        state="Image ours is our listing photo of a product. Image theirs is a buyer's photo.",
        questions={
            "match": t.Choice(instructions="Is the item in image theirs the same item, same design and colour, as in image ours?",
                              criteria={"same": "the same item, same design and colour",
                                        "similar": "the same kind of item, different design or colour",
                                        "different": "a different item", "unclear": "cannot tell"}),
            "face": t.Choice(instructions="Is a real person's face visible in image theirs?",
                             criteria={"yes": None, "no": None})},
        assets={"ours": t.Image(_jpeg(ours)), "theirs": t.Image(_jpeg(theirs))},
        extra_headers=HEADER)


def test():
    import typesafe_sdk as t
    c = t.TypeSafeClient()
    pairs = [("gap", "gap-14", "same"), ("catbowl", "catbowl-31", "same"),
             ("remote", "remote-31", "same"), ("gap", "mirror-25", "different")]
    right = 0
    for ours, theirs, want in pairs:
        t0 = time.time()
        r = compare(c, WORK / "ours" / f"{ours}.jpg", WORK / "buyer" / f"{theirs}.jpg")
        got = r.answers["match"]
        ok = got.choice == want
        right += ok
        print(f"{ours} vs {theirs}: want {want}, Jev {got.choice} ({got.confidence:.2f}), face "
              f"{r.answers['face'].choice}, {time.time() - t0:.1f}s {'OK' if ok else 'WRONG'}")
    print(f"{right} of {len(pairs)} right")
    return 0 if right == len(pairs) else 1


if __name__ == "__main__":
    sys.exit(test() if sys.argv[1:2] == ["test"] else print(__doc__) or 2)
