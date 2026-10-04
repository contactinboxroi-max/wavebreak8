#!/usr/bin/env python3
"""compose_batch_2026_10_04_images.py - galleries for the five cards approved 2026-10-04 (owner
"Yes 1 to 5"): red heart braided bracelet (9dfeecff), multicolor stone bead bracelet (d6c12c1a),
purple braided stone bracelet (7ae73f86), two-stone leather tiger eye bracelet (c4f49ba5),
black braided leather wristband (f7a401fe).

SOURCE FRAMES are each supplier's own photos of the OPTION WE BUY, read 2026-10-04:
  - heart: only the Style A option photo shows Style A (every other frame is another style), so
    its five photos are that one frame: whole, a close-up crop, and three cards built on it.
  - multicolor: gallery 1 to 5 (all the MULTI bracelet). Gallery 6 carries the supplier's own
    size text, so it is left out and the size goes on our own card.
  - purple: gallery 1, 2, 4, 5 (the 16.5 cm option, purple beads).
  - leather two-stone: the Style 1 B photo with its "8.5 inches" label painted out, gallery 5 (the
    same two-stone bracelet, no text) and gallery 4 (on a wrist). LEFT OUT: the one-stone styles,
    the frames whose clasp is engraved "Love you forever" (ours is plain), the two-bracelet stacks
    (one ships) and the description panels with "Stainless Steel" text (the spec does not say it).
  - leather wristband: the Black option photo and gallery 1, 2, 4, 5. Gallery 3 shows a mark on
    the clasp that the option photo does not, so it is left out.

NOT CLAIMED, though a supplier title, a frame or the copied listing does: natural, genuine, any
named gemstone on cards 1 to 3 (each spec says only "Stone"; card 3's spec names three different
stones), healing, chakra, reiki, energy, a gift bag or box, stainless steel (card 5's spec says zinc
alloy; card 4's spec names no metal), a bead size on card 1.

    python compose_batch_2026_10_04_images.py
"""
from PIL import Image, ImageDraw

import compose_batch_2026_09_30_images as C

C.SOURCES.update({
    # heart, Style A, sku 12000060611128400
    "hb_main": ("_hb_main.jpg", "S8952a505227f4b8bafb6448f2bd2853fW.jpg", None),
    "hb_close": ("_hb_close.jpg", "S8952a505227f4b8bafb6448f2bd2853fW.jpg", (230, 290, 770, 830)),
    # multicolor, MULTI, sku 12000050294925045
    "mc_1": ("_mc_1.jpg", "S71238c1547a344fc9fc9b60a9da73b74C.jpg", None),
    "mc_2": ("_mc_2.jpg", "Sc33d7b81c86946698bcef86a6f6051c01.jpg", None),
    "mc_3": ("_mc_3.jpg", "S9ab962e43fe74305a822c082f29ed379U.jpg", None),
    "mc_4": ("_mc_4.jpg", "S22cf386a5267423a8054333923cd4c81a.jpg", None),
    "mc_5": ("_mc_5.jpg", "S2be6f09126ba44a88a6a9c49e8c9267dp.jpg", None),
    # purple, 16.5cm Imperial jasper option, sku 12000039539898811
    "pb_1": ("_pb_1.jpg", "Se09c8ea6f6574d14be7d9f25b90da3f7g.jpg", None),
    "pb_2": ("_pb_2.jpg", "S59a4b66f686a400cb800ce7695c84448H.jpg", None),
    "pb_4": ("_pb_4.jpg", "S7ba7b54ea036419e8b7cd7ce32e84a0e2.jpg", None),
    "pb_5": ("_pb_5.jpg", "S5e06764c6d7c4f7ba5a803fe16d027c6u.jpg", None),
    # leather two-stone, Style 1 B, sku 12000041603598309
    "lt_raw": ("_lt_raw.jpg", "Sb102bede16d64e6192fc3e4226dd5b7bL.jpg", None),
    "lt_opt": ("_lt_opt.png", None, None),          # written by unlabel() below, never fetched
    "lt_white": ("_lt_white.jpg", "Sed85611d9c6c4bf6b0de16365d131f66a.jpg", None),
    "lt_wrist": ("_lt_wrist.jpg", "Sb237b53e2a90454297bb4be026ad6acc0.jpg", None),
    # leather wristband, Black 21cm, sku 12000043082334075
    "lw_opt": ("_lw_opt.jpg", "S3b8a503e760f45569e604793fa5fc576d.jpg", None),
    "lw_1": ("_lw_1.jpg", "S4b6527ff44f6495eb6cb416d5b805a5fm.jpg", None),
    "lw_2": ("_lw_2.jpg", "S0aadf2eef3e64837bd0c808d41ae395fC.jpg", None),
    "lw_4": ("_lw_4.jpg", "Sfaa01455284d4f0282ce8e9686d11a8es.jpg", None),
    "lw_5": ("_lw_5.jpg", "Se27b0a26332f4a7aa13bbd6364b8752a3.jpg", None),
})


def unlabel():
    """The Style 1 B photo with the supplier's "8.5 inches" label painted out in its own white."""
    im = C.source("lt_raw")
    ImageDraw.Draw(im).rectangle([620, 60, 960, 165], fill=im.getpixel((990, 10)))
    im.save(C.OUT_DIR / "_lt_opt.png")


def main():
    unlabel()
    # ---------- 1. red heart braided bracelet ----------
    C.hero("hb_main", "heart_bracelet_hero.png")
    C.hero("hb_close", "heart_bracelet_close.png")
    C.value("hb_main", "heart_bracelet_value.png", "RED HEART CHARM",
            "Braided bracelet, double row of stone beads", [
                ("HEART CHARM", "red with a blue-green pattern"),
                ("2 ROWS OF BEADS", "braided onto cord"),
                ("SLIDING KNOT", "pull the cords to fit"),
                ("16 TO 26 CM", "6.3 to 10.2 in around"),
            ], "In the pack: 1 bracelet")
    C.value("hb_close", "heart_bracelet_size.png", "FITS MOST WRISTS",
            "The supplier's measurement", [
                ("SMALLEST 16 CM", "6.3 in around"),
                ("LARGEST 26 CM", "10.2 in around"),
                ("ADJUST IT", "slide the knot, pull the cords"),
            ], "One size, adjustable")
    C.value("hb_main", "heart_bracelet_pack.png", "IN THE PACK",
            "Exactly what arrives", [
                ("1 x BRACELET", "the red heart shown"),
                ("NO BOX OR BAG", "the bracelet only"),
                ("STONE BEADS", "colours vary a little"),
            ], "1 bracelet, red heart")

    # ---------- 2. multicolor stone bead bracelet ----------
    C.hero("mc_1", "multicolor_bracelet_hero.png")
    C.hero("mc_2", "multicolor_bracelet_flat.png")
    C.hero("mc_3", "multicolor_bracelet_side.png")
    C.value("mc_4", "multicolor_bracelet_value.png", "COLOURFUL STONE BEADS",
            "4 mm beads, gold tone spacers", [
                ("4 MM BEADS", "the supplier's size"),
                ("GOLD TONE SPACERS", "between the beads"),
                ("SLIDING KNOT", "pull the cords to fit"),
                ("UNISEX", "for men and women"),
            ], "In the pack: 1 bracelet")
    C.value("mc_5", "multicolor_bracelet_size.png", "ADJUSTABLE FIT",
            "The supplier's measurement", [
                ("SMALLEST 16 CM", "about 6.3 in around"),
                ("LARGEST 26 CM", "about 10.2 in around"),
                ("1 BRACELET", "no box or bag"),
            ], "Bead colours vary a little")

    # ---------- 3. purple braided stone bracelet ----------
    C.hero("pb_1", "purple_bracelet_hero.png")
    C.hero("pb_2", "purple_bracelet_open.png")
    C.hero("pb_4", "purple_bracelet_side.png")
    C.value("pb_5", "purple_bracelet_value.png", "PURPLE STONE BEADS",
            "Double row, braided on cord", [
                ("4 MM BEADS", "the supplier's size"),
                ("2 ROWS", "braided with silver tone beads"),
                ("SLIDING KNOT", "with pull cords"),
                ("16.5 CM", "6.5 in, the supplier's length"),
            ], "In the pack: 1 bracelet")
    C.value("pb_1", "purple_bracelet_pack.png", "IN THE PACK",
            "Exactly what arrives", [
                ("1 x BRACELET", "the purple one shown"),
                ("NO BOX OR BAG", "the bracelet only"),
                ("STONE BEADS", "colours vary a little"),
            ], "1 bracelet, purple")

    # ---------- 4. two-stone leather tiger eye bracelet ----------
    C.hero("lt_white", "leather_tiger_bracelet_hero.png")
    C.hero("lt_opt", "leather_tiger_bracelet_angle.png")
    C.hero("lt_wrist", "leather_tiger_bracelet_wrist.png")
    C.value("lt_white", "leather_tiger_bracelet_value.png", "TWO TIGER EYE STONES",
            "3 layer black leather bracelet", [
                ("2 STONES", "tiger eye, as the supplier names it"),
                ("3 LAYERS", "braided and flat leather"),
                ("MAGNETIC CLASP", "black, plain"),
                ("8.5 IN", "about 21.6 cm long"),
            ], "In the pack: 1 bracelet")
    C.value("lt_opt", "leather_tiger_bracelet_size.png", "8.5 INCHES",
            "About 21.6 cm, clasp included", [
                ("ONE LENGTH", "not adjustable"),
                ("MEASURE FIRST", "your wrist plus about 1 in"),
                ("1 BRACELET", "no box or bag"),
            ], "Stones vary a little in colour")

    # ---------- 5. black braided leather wristband ----------
    C.hero("lw_opt", "leather_wristband_hero.png")
    C.hero("lw_1", "leather_wristband_angle.png")
    C.hero("lw_2", "leather_wristband_clasp.png")
    C.hero("lw_4", "leather_wristband_upright.png")
    C.value("lw_5", "leather_wristband_value.png", "BRAIDED LEATHER",
            "Black wristband, magnetic clasp", [
                ("21 CM", "about 8.3 in long"),
                ("MAGNETIC CLASP", "black, zinc alloy"),
                ("BLACK LEATHER", "flat braid"),
                ("ONE LENGTH", "not adjustable"),
            ], "In the pack: 1 wristband")

    names = ("heart_bracelet", "multicolor_bracelet", "purple_bracelet", "leather_tiger_bracelet",
             "leather_wristband")
    for p in sorted(C.OUT_DIR.glob("*.png")):
        if p.name.startswith(names):
            print(f"  {p.name:40} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
