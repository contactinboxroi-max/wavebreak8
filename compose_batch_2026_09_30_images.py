#!/usr/bin/env python3
"""compose_batch_2026_09_30_images.py - galleries for the four cards approved 2026-09-30
(owner "Yes all 4 cards"): magnetic window cleaner, 5 tier closet hanger, 2 in 1 squeegee,
multi layer pants hanger.

SOURCE FRAMES are each supplier's own photos, read 2026-09-30. None carries a watermark or
another seller's branding; the closet hanger's pack drawing is cropped below its caption.

TWO FRAMES per product, every claim on them from the supplier's own record:
  <key>_hero   the product photo, no text of ours. Position 0.
  <key>_value  what the buyer gets, with any honesty line ON THE IMAGE.

NOT CLAIMED, though a supplier frame or title does: any material for the two hangers (the spec
says stainless steel, the frames say iron and EVA sponge), "non slip clips", "rust free", a
load rating, glass thicker than 8 mm or double pane windows, "high quality".

    python compose_batch_2026_09_30_images.py
"""
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import brand as B

OUT_DIR = Path(__file__).with_name("kit images")
OUT_DIR.mkdir(exist_ok=True)

W = H = B.SURFACES["ebay_image"][0]
V = B.ACTIVE
AE = "https://ae01.alicdn.com/kf/"

# (local cache name, supplier file, crop box on the source or None)
SOURCES = {
    "wc_glass": ("_wc_glass.jpg", "S25db1bf424714c99b517df5db02ffffdW.jpg", None),
    "wc_plain": ("_wc_plain.jpg", "S9149ae407f8e416f81f34fb9953feafdX.jpg", None),
    "ch_hung": ("_ch_hung.jpg", "Sfa3aacf5e8dc47f8965cd3756d645009u.jpg", None),
    "ch_pack": ("_ch_pack.jpg", "S4856dd31b47d4e189f3f7f4bdfe210fdE.jpg", (0, 150, 1500, 1500)),
    "sq_plain": ("_sq_plain.jpg", "S46b98cf6559f43a390169633f78dc3deH.jpg", None),
    "sq_hand": ("_sq_hand.jpg", "S5135f7f0157944dc857d0500e517022du.jpg", None),
    "ph_plain": ("_ph_plain.jpg", "S8b0bf74639de4918a9d41f117256ed07T.jpg", None),
    "ph_swing": ("_ph_swing.jpg", "S9b63bfcc518d40d3a382452b647fad29l.jpg", None),
}


def source(key):
    """The (cropped) source frame. Fetched with curl: the supplier CDN refuses python-requests."""
    name, file, box = SOURCES[key]
    path = OUT_DIR / name
    if not path.exists():
        subprocess.run(["curl", "-sS", "--retry", "2", "-A", "Mozilla/5.0", "-o", str(path), AE + file],
                       check=True)
    try:
        im = Image.open(path).convert("RGB")
    except OSError:
        path.unlink(missing_ok=True)
        raise SystemExit(f"{name}: the supplier CDN did not return an image. Re-run.")
    return im.crop(box) if box else im


def fit(img, box_w, box_h):
    scale = min(box_w / img.width, box_h / img.height)
    im = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    if scale > 1.15:
        im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=90, threshold=3))
    return im


def paste_center(canvas, img, cx, cy):
    canvas.paste(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def check(d, x, y, s, colour):
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=colour, width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=colour, width=max(3, s // 8))


def band(img, top, bottom):
    """Bands are deep, never teal: white on the brand teal is 2.49:1 and fails."""
    ImageDraw.Draw(img).rectangle([0, top, W, bottom], fill=B.col("deep", V))


def ctext(d, cx, y, s, fnt, fill, tracking=0.0):
    B.draw_text(d, cx, y, s, fnt, fill, tracking, "center")


def hero(key, out):
    """The photo alone on its own corner colour, no text."""
    src = source(key)
    c = Image.new("RGB", (W, H), src.getpixel((4, 4)))
    paste_center(c, fit(src, W - 40, H - 40), W / 2, H / 2)
    c.save(OUT_DIR / out)


def value(key, out, head, sub, rows, foot, note=None):
    white = B.rgba(B.col("on_dark", V), 255)
    src = source(key)
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, head, B.display(96), white, -2.0)
    ctext(d, W / 2, 168, sub, B.text(46, bold=True), white)
    panel = Image.new("RGB", (760, 760), src.getpixel((4, 4)))
    paste_center(panel, fit(src, 740, 740), 380, 380)
    paste_center(c, panel, 430, 790)
    fx, fy = 870, 470
    for i, (title, use) in enumerate(rows):
        y = fy + i * 190
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(29), fill=B.col("ink_soft", V))
    if note:
        ctext(d, W / 2, H - 215, note, B.text(34), B.col("ink_soft", V))
    band(c, H - 140, H)
    ctext(d, W / 2, H - 116, foot, B.text(44, bold=True), white)
    c.save(OUT_DIR / out)


def main():
    # ---------- magnetic window cleaner, blue ----------
    hero("wc_glass", "window_cleaner_hero.png")
    value("wc_plain", "window_cleaner_value.png", "BOTH SIDES AT ONCE",
          "Magnetic window cleaner, blue", [
              ("DOUBLE SIDED", "magnets hold the two halves together"),
              ("3 TO 8 MM GLASS", "single pane windows only"),
              ("6.29 x 5.3 x 1.57 IN", "the supplier's measurement"),
              ("SAFETY ROPE", "tie the outer half to your hand"),
          ], "In the pack: 1 window cleaner",
          # Honesty line, ON THE IMAGE. Do NOT remove: the supplier states 3 to 8 mm single glass.
          note="Not for double pane or insulated windows, or glass thicker than 8 mm.")

    # ---------- 5 tier closet hanger, black ----------
    hero("ch_hung", "closet_hanger_hero.png")
    value("ch_pack", "closet_hanger_value.png", "5 SHIRTS, ONE SPOT",
          "5 tier closet hanger, black", [
              ("1 HOOK + 5 HANGERS", "the hangers clip on one below another"),
              ("TAKE ONE OFF", "each hanger lifts off the hook"),
              ("BLACK", "black hook and hangers"),
              ("SHIRTS AND COATS", "sweaters, T-shirts, jackets"),
          ], "In the pack: 1 hook and 5 hangers")

    # ---------- 2 in 1 window squeegee, green ----------
    hero("sq_plain", "window_squeegee_hero.png")
    value("sq_hand", "window_squeegee_value.png", "WASH, THEN WIPE",
          "2 in 1 window squeegee, green", [
              ("SPONGE + BLADE", "scrub with one side, wipe with the other"),
              ("POLE 50 TO 80 CM", "adjustable, about 20 to 31 in"),
              ("HEAD 20 CM", "about 8 in wide"),
              ("PP PLASTIC", "green head and grip"),
          ], "In the pack: 1 squeegee with pole")

    # ---------- multi layer pants hanger, white ----------
    hero("ph_plain", "pants_hanger_hero.png")
    value("ph_swing", "pants_hanger_value.png", "7 PANTS, ONE HANGER",
          "Folding pants hanger, white", [
              ("7 BARS", "one pair of pants on each"),
              ("SWINGS OUT", "open it to reach the pair you want"),
              ("WHITE", "white frame, metal bars"),
              ("SAVES SPACE", "hangs from one hook"),
          ], "In the pack: 1 pants hanger")

    print(B.describe(V).splitlines()[0])
    for p in sorted(OUT_DIR.glob("*.png")):
        if p.name.split("_")[0] in ("window", "closet", "pants") and "2026" not in p.name:
            print(f"  {p.name:32} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
