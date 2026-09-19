#!/usr/bin/env python3
"""compose_dive_light_gallery.py - widen the Dive Light gallery from 4 frames to 8.

WHY THIS EXISTS. Measured 2026-08-20: dive-light carried 4 gallery images against a lane
median of 12 and a top-10-by-best-match median of 11. Over 30 days it took 79 impressions
and ZERO views. It is the widest measurable gap in the store, and image count is the one
variable that separates it from pro-dive, the only listing here with real traffic (14
images, ranks #15 of 2350, 602 impressions).

WHAT WAS RULED OUT FIRST, so nobody redoes this work:
  - TITLE. It already opens "Scuba Diving Flashlight Kit" and contains "Dive Torch". The
    search words are present and correctly placed. Not the problem.
  - THE BANNER HERO STYLE. The obvious theory was that our infographic heroes suppress
    clicks. pro-dive carries the SAME treatment and ranks best in the store, so the style
    is not disqualifying. The theory died on its own internal control.
  - PROMOTED SPEND. The 12% vs 25% A/B at 16 days: 2x the bid bought +50% impressions and
    zero extra clicks. Buying placement does not fix this.

THE HONEST LIMIT, AND IT IS THE POINT OF THIS DOCSTRING. Only THREE real product views
exist for this kit: the torch underwater, a clean torch-on-white with dimensions (baked
into the old value panel), and the clip-on strobe. AliExpress is unreachable from any
route in this environment, so no new supplier photography can be pulled. Comps carry 11 to
14 images because they PHOTOGRAPHED the product 11 to 14 times.

So this gets to 8, not 12, and it does it without inventing a single frame that is not
traceable to real material. Padding to 12 with more text panels would make the gallery MORE
infographic-heavy, which is the opposite of what the lane does, and would trade a
measurable deficit for an unmeasurable one.

THE LEAD FRAME CHANGES, AND THAT IS THE OTHER HALF OF THE FIX. Position 1 becomes the real
torch-underwater shot instead of the banner. In a search grid the thumbnail renders around
200px: the banner's header text becomes an unreadable smear and the product occupies about
a third of the frame, while the underwater shot is a high-contrast subject filling it. The
banner is kept, at position 2, because it does real work on the listing page where there is
room to read it.

CLAIMS. Every figure here is already documented on the live listing: IP68, 100M,
rechargeable 18650, water-activated, 300-hour, 142mm x 43mm. NO LUMEN FIGURE IS STATED
ANYWHERE, deliberately: this kit's moat is honest spec against a lane advertising
"90000LMS" and "300000LM", and no lumen value is documented in our records.
autonomy.NEVER_CLAIM_GLOBAL is asserted against every string before anything is written.

    python compose_dive_light_gallery.py            # compose to "kit images"
    python compose_dive_light_gallery.py --selftest
"""
import argparse
import io
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import brand as B

# The active palette. ONE constant in brand.py re-skins every script that uses
# these roles, which is why they are lookups rather than tuples now.
V = B.ACTIVE

HERE = Path(__file__).parent
OUT = HERE / "kit images"
ITEM_ID = "158124480574"

W = H = 1600
NAVY = B.col("deep", V)
TEAL = B.col("deep", V)
INK = B.col("ink", V)
GREY = B.col("ink_soft", V)
GREEN = B.col("good", V)
WHITE = B.col("surface", V)

MAX_UPSCALE = 2.5

# Every claim rendered into a frame. Checked against the honesty gate before writing.
CLAIMS = [
    "IP68 rated", "100M depth rating", "Rechargeable 18650 battery",
    "Water-activated strobe", "300-hour strobe runtime", "142mm x 43mm torch",
    "Wrist hand-rope included", "Carabiner clip",
]


def font(name, size):
    """Brand faces, resolved by the brand loader.

    MIGRATED 2026-09-19. The old version asked for `C:/Windows/Fonts/<name>`, which on Linux
    does not exist, so Pillow silently fell back to a bitmap face and every title rendered at
    roughly a fifth of the intended width with no error. brand.load() fails loud instead, and
    the display face ships in the repo so both machines render the same width.
    """
    low = name.lower()
    if "impact" in low or "ariblk" in low or "black" in low:
        return B.display(size)
    return B.text(size, bold=("bd" in low or "bold" in low))

def live_pictures():
    """The listing's current gallery, fetched from eBay. Sourcing from the LIVE listing
    rather than from local files is deliberate: the originals lived on a machine this
    environment cannot reach, and the live frames are what buyers actually see."""
    import requests
    import active_listings as AC
    import list as L
    xml = AC.trading("GetItem", L.mint_access_token(),
                     f"<ItemID>{ITEM_ID}</ItemID><DetailLevel>ReturnAll</DetailLevel>")
    urls = re.findall(r"<PictureURL>(.*?)</PictureURL>", xml)
    out = []
    for u in urls:
        # ASK FOR THE FULL-SIZE RENDITION. GetItem hands back a `$_12` URL, and although
        # the path segment reads MTYwMFgxNjAw (base64 for "1600X1600") the bytes at that
        # URL are 500x500: the suffix selects a size variant, the path only records the
        # original's dimensions. `$_57` is the 1600px original. This cost a full rebuild:
        # cropping a product out of the 500px rendition yielded a 73x197 sliver, and since
        # PIL's thumbnail() never upscales it rendered 185px tall in a 780px box, which is
        # the "product is a speck" fault this whole script exists to fix.
        big = re.sub(r"\$_\d+\.", "$_57.", u.split("?")[0])
        r = requests.get(big, timeout=40)
        if r.status_code != 200:
            r = requests.get(u, timeout=40)
        r.raise_for_status()
        im = Image.open(io.BytesIO(r.content)).convert("RGB")
        if min(im.size) < 900:
            sys.exit(f"refusing to compose from a {im.size} source. The full-size "
                     f"rendition did not resolve, and upscaling a small crop produces a "
                     f"blurry gallery that is worse than the 4 frames we have.")
        out.append(im)
    return out, urls


def trim_white(img, tol=18):
    """Crop away the white margin so the PRODUCT fills the frame, not the padding.

    WITHOUT THIS THE WHOLE EXERCISE BACKFIRES. The source crops carry their own white
    surround, so containing them in a box and centring leaves the product occupying a
    fraction of the frame. The first build of this script did exactly that and produced a
    'what's in the box' panel where each item was a speck in an ocean of white, which is a
    worse version of the very fault this gallery is meant to correct.

    Scans for the bounding box of everything darker than `tol` from pure white. If the
    image is entirely near-white it returns the original rather than an empty crop.
    """
    from PIL import ImageChops
    bg = Image.new("RGB", img.size, WHITE)
    diff = ImageChops.difference(img.convert("RGB"), bg).convert("L")
    box = diff.point(lambda p: 255 if p > tol else 0).getbbox()
    if not box:
        return img
    pad = 6
    x0, y0, x1, y1 = box
    return img.crop((max(0, x0 - pad), max(0, y0 - pad),
                     min(img.width, x1 + pad), min(img.height, y1 + pad)))


def fit(img, box, margin=0.04, trim=True):
    """Contain img inside a square of side `box`, centred on white.

    `margin` is the breathing room left around the product as a fraction of the box, so a
    caller asks for a size and gets a product that actually fills it.
    """
    im = trim_white(img) if trim else img.copy()
    inner = int(box * (1 - 2 * margin))
    c = Image.new("RGB", (box, box), WHITE)
    im = im.copy()
    # scale() not thumbnail(): thumbnail ONLY shrinks, so a source smaller than the box
    # silently stays small and the frame renders a speck on white.
    #
    # MAX_UPSCALE is 2.5, chosen against the real material rather than as a round number.
    # The cropped strobe is 540x700, so filling a 1600px frame needs 2.1x. LANCZOS at that
    # ratio on a clean product shot is mildly soft and perfectly usable (eBay's own floor
    # is 500px on the long side). Beyond 2.5x it starts to look like an upscale, and a
    # visibly blurry frame costs more trust than a missing frame saves.
    ratio = min(inner / im.width, inner / im.height)
    if ratio > MAX_UPSCALE:
        raise ValueError(f"source {im.size} would need {ratio:.1f}x upscaling to fill a "
                         f"{box}px box, over the {MAX_UPSCALE}x ceiling. Fetch a larger "
                         f"rendition rather than blurring it.")
    im = im.resize((max(1, int(im.width * ratio)), max(1, int(im.height * ratio))),
                   Image.LANCZOS)
    c.paste(im, ((box - im.width) // 2, (box - im.height) // 2))
    return c


def square(img):
    return fit(img, W)


def strobe_clean(strobe):
    """The supplier strobe photo carries a PET application inset: a cartoon pig on a green
    collar. It is a genuine photo of a genuinely multi-use product, but a pet graphic on a
    scuba listing reads as a mis-sourced image and undercuts the dive-safety position. The
    left portion is the product itself, so it is cropped to that and recentred."""
    w, h = strobe.size
    # 0.44, not 0.52. The first attempt kept a green sliver of the pet inset at the right
    # edge, which is exactly the mis-sourced-image tell it was meant to remove.
    return fit(strobe.crop((0, 0, int(w * 0.44), h)), W)


def strobe_lit(strobe):
    """The lit-LED half of the same photo, cropped away from the cartoon. It shows the
    thing the buyer is actually buying: the beacon visibly on."""
    w, h = strobe.size
    return fit(strobe.crop((int(w * 0.46), int(h * 0.22), w, int(h * 0.92))), W)


def header(d, title, sub=None, bar=NAVY):
    d.rectangle([0, 0, W, 250 if sub else 190], fill=bar)
    f = font("arialbd.ttf", 96)
    t = d.textbbox((0, 0), title, font=f)
    d.text(((W - (t[2] - t[0])) // 2, 40), title, font=f, fill=WHITE)
    if sub:
        f2 = font("arial.ttf", 46)
        t2 = d.textbbox((0, 0), sub, font=f2)
        d.text(((W - (t2[2] - t2[0])) // 2, 165), sub, font=f2, fill=(214, 240, 255))


def torch_portrait(torch_white):
    """Just the standalone torch, without the hand shot beside it.

    The torch_white crop holds THREE things: the torch, its dimension callouts, and a hand
    holding a second torch. That group is landscape, so scaling it into a square box makes
    the torch small next to a portrait strobe. Taking the left portion gives a portrait
    subject that fills its box the way the strobe does. The dimensioned version is still
    used on the spec frame, where the callouts are the point.
    """
    w, h = torch_white.size
    return torch_white.crop((0, 0, int(w * 0.52), h))


def contents_frame(torch_white, strobe):
    """What is in the box. Two items, named, counted. The lane pads counts; this does not."""
    c = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(c)
    header(d, "WHAT'S IN THE BOX", "2 pieces. Nothing padded.")

    for img, cx, label, sub in (
            (torch_portrait(torch_white), 430, "1x DIVE TORCH",
             "IP68, 100M rated, rechargeable 18650"),
            (strobe, 1170, "1x SAFETY STROBE", "water-activated, clips to BCD or gear")):
        th = fit(img, 780, margin=0.02)
        c.paste(th, (cx - 390, 300))
        fb = font("arialbd.ttf", 54)
        t = d.textbbox((0, 0), label, font=fb)
        d.text((cx - (t[2] - t[0]) // 2, 1120), label, font=fb, fill=INK)
        fs = font("arial.ttf", 34)
        for i, line in enumerate(_wrap(sub, 30)):
            t2 = d.textbbox((0, 0), line, font=fs)
            d.text((cx - (t2[2] - t2[0]) // 2, 1195 + i * 46), line, font=fs, fill=GREY)

    d.rectangle([0, H - 130, W, H], fill=GREEN)
    f = font("arialbd.ttf", 58)
    msg = "BOTH PIECES SHIP TOGETHER"
    t = d.textbbox((0, 0), msg, font=f)
    d.text(((W - (t[2] - t[0])) // 2, H - 100), msg, font=f, fill=WHITE)
    return c


def spec_frame(torch_white):
    """The honest-spec panel. This kit's whole position is real numbers against a lane
    advertising 90000LMS and 300000LM, so the numbers have to be legible and there is
    deliberately no lumen figure among them."""
    c = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(c)
    header(d, "HONEST SPEC", "Real numbers. No invented lumen count.")

    c.paste(fit(torch_white, 780, margin=0.02), (40, 400))
    rows = [("IP68", "sealed against dust and water"),
            ("100M", "depth rating, not a splash rating"),
            ("18650", "rechargeable battery included"),
            ("142 x 43mm", "torch body, fits a BCD pocket"),
            ("300 HOURS", "strobe runtime"),
            ("AUTO-ON", "strobe activates in water")]
    y = 420
    for big, small in rows:
        fb = font("arialbd.ttf", 62)
        d.text((820, y), big, font=fb, fill=TEAL)
        fs = font("arial.ttf", 34)
        d.text((820, y + 74), small, font=fs, fill=GREY)
        y += 165

    d.rectangle([0, H - 130, W, H], fill=NAVY)
    f = font("arialbd.ttf", 50)
    msg = "WE DO NOT PRINT A LUMEN NUMBER WE CANNOT BACK"
    t = d.textbbox((0, 0), msg, font=f)
    d.text(((W - (t[2] - t[0])) // 2, H - 96), msg, font=f, fill=WHITE)
    return c


def _wrap(s, n):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines


def guard_claims():
    """Assert every rendered string against the honesty gate BEFORE writing anything.

    Mirrors fishing_tool_kit_apply.guard_copy(): a build that would ship a banned claim
    fails, it does not warn. The gate is the same one autonomy uses on live copy, so this
    cannot drift away from it.
    """
    import autonomy
    strings = CLAIMS + [
        "WHAT'S IN THE BOX", "2 pieces. Nothing padded.", "1x DIVE TORCH",
        "IP68, 100M rated, rechargeable 18650", "1x SAFETY STROBE",
        "water-activated, clips to BCD or gear", "BOTH PIECES SHIP TOGETHER",
        "HONEST SPEC", "Real numbers. No invented lumen count.",
        "sealed against dust and water", "depth rating, not a splash rating",
        "rechargeable battery included", "torch body, fits a BCD pocket",
        "strobe runtime", "strobe activates in water",
        "WE DO NOT PRINT A LUMEN NUMBER WE CANNOT BACK",
    ]
    bad = []
    for s in strings:
        for pat, why in autonomy.copy_violations(s, "dive-light-kit"):
            bad.append(f"{s!r} matches {pat}: {why}")
    if bad:
        sys.exit("REFUSING TO BUILD. Banned claims in gallery copy:\n  " + "\n  ".join(bad))
    if re.search(r"\d+\s*(lm|lumen)", " ".join(strings), re.I):
        sys.exit("REFUSING TO BUILD. A lumen figure appeared in the gallery copy. This "
                 "kit's position is honest spec against a lane advertising 300000LM, and "
                 "no lumen value is documented in our records.")
    return len(strings)


def build():
    n = guard_claims()
    print(f"  honesty gate: {n} strings checked, clean")

    pics, urls = live_pictures()
    if len(pics) < 4:
        sys.exit(f"expected 4 live pictures, got {len(pics)}. Re-check the listing.")
    banner, value, torch_uw, strobe = pics[0], pics[1], pics[2], pics[3]
    print(f"  fetched {len(pics)} live frames from {ITEM_ID}")

    # The clean torch-on-white with dimensions lives inside the old value panel. Cropping
    # it back out recovers a real product view rather than inventing one.
    vw, vh = value.size
    torch_white = value.crop((int(vw * 0.03), int(vh * 0.15),
                              int(vw * 0.46), int(vh * 0.78)))

    OUT.mkdir(exist_ok=True)
    frames = [
        ("dl_g1_torch_underwater.png", square(torch_uw)),
        ("dl_g2_contents.png", contents_frame(torch_white, strobe_clean(strobe))),
        ("dl_g3_spec.png", spec_frame(torch_white)),
        ("dl_g4_strobe.png", strobe_clean(strobe)),
        ("dl_g5_strobe_lit.png", strobe_lit(strobe)),
        ("dl_g6_torch_white.png", fit(torch_white, W)),
    ]
    for name, im in frames:
        im.save(OUT / name)
        print(f"  wrote kit images/{name}")
    print(f"\n  {len(frames)} new frames. With the existing banner hero and value panel "
          f"that is 8 gallery images, up from 4.")
    print("  Lane median is 12. This does NOT reach parity, and it cannot from here: only "
          "3 real\n  product views exist and AliExpress is unreachable for more.")
    return [n for n, _ in frames]


def selftest():
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    want("fonts resolve without the Windows path", bool(font("arialbd.ttf", 40)))
    want("honesty gate passes the intended copy", guard_claims() > 10)

    import autonomy
    want("gate would catch a banned claim",
         bool(autonomy.copy_violations("100% waterproof torch", "dive-light-kit")))
    want("no lumen figure anywhere in the copy",
         not re.search(r"\d+\s*(lm|lumen)", " ".join(CLAIMS), re.I))

    # Geometry, on a stand-in, so a crop bug cannot ship a sliver.
    fake = Image.new("RGB", (1000, 1000), (30, 30, 30))
    want("strobe crop stays square and full size", strobe_clean(fake).size == (W, H))
    want("lit crop stays square and full size", strobe_lit(fake).size == (W, H))
    want("contents frame is 1600x1600", contents_frame(fake, fake).size == (W, H))
    want("spec frame is 1600x1600", spec_frame(fake).size == (W, H))
    return ok


def main():
    ap = argparse.ArgumentParser(description="Widen the dive-light gallery")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest() else 1
    build()
    return 0


if __name__ == "__main__":
    sys.exit(main())
