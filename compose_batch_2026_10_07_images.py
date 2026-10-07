#!/usr/bin/env python3
"""compose_batch_2026_10_07_images.py - galleries for the cards approved 2026-10-07 (owner
"yes 1 to 5"): telescopic gap brush (918b21bd), car plastic restorer (aa53fad4), cap carrier
(92a79a75), meatball spoon set (4d83ceb6), fryer basket (f8b1bf78).

SOURCE FRAMES are each supplier's own photos of the OPTION WE BUY, read 2026-10-07:
  - gap brush (AE 3256813029844601, White, sku 12000060545587558): the White option photo, the
    brush on a floor seam (no text), the supplier's size drawing (1 piece, 38.5 to 115 cm, head
    10.2 x 2 cm) and its 4-step "How to Use" frame. LEFT OUT: "Hang it Anywhere" ("ventilates
    and dries quickly"), the "Before / After" mould frame, "Cleans Deep Into Gaps" and the
    L-shaped head frame ("labor-saving", "cleans deeply"): claims, not facts.

NOT CLAIMED, though a supplier title, a frame or the copied listing does: gap brush: stainless
steel (the spec says plastic), "durable", "eco-friendly", dries quickly, removes mould or
stains, labor-saving, "high quality".

    python compose_batch_2026_10_07_images.py [gapbrush|restorer|cap|meatball|fryer]
"""
import sys

from PIL import Image

import compose_batch_2026_09_30_images as C

C.SOURCES.update({
    # gap brush, White, sku 12000060545587558
    "gb_opt": ("_gb_opt.jpg", "S1df0d8e61ec04750899a73e9493138e1I.jpg", (230, 110, 730, 880)),
    "gb_use": ("_gb_use.jpg", "S95dd3fa66ab4411fa0f1924cf2c966d1D.jpg", None),
    "gb_size": ("_gb_size.jpg", "Sc47527e5c32c465f8f1644f99c72463fv.jpg", None),
    "gb_howto": ("_gb_howto.jpg", "Sb67bb519e36140e2b54e2c4305aa821dI.jpg", None),
    # meatball spoon set, 304-1 set, sku 12000060286754409
    "ms_opt": ("_ms_opt.jpg", "Sb1fde00cbf1c41458fa1a21d578e44427.jpg", None),
    "ms_use": ("_ms_use.jpg", "S28159b045f1141cd9c94790978b15826R.jpg", None),
    "ms_size": ("_ms_size.jpg", "S571b623a70324d61b59893fc323a0270J.jpg", None),
    "ms_helper": ("_ms_helper.jpg", "S9c73c818033545a1a5424e1db15bac58q.jpg", None),
    # fryer basket, 18cm, sku 12000041401636118
    "fb_plain": ("_fb_plain.jpg", "S0e9d09e9a8d54cf2a2bf9c12f13e6227g.jpg", None),
    "fb_size": ("_fb_size.jpg", "S07990b7d1e9240288e4d968d72db1626m.jpg", None),
    "fb_pasta": ("_fb_pasta.jpg", "S50907f70a6934797b5ded508676c37f6W.jpg", None),
    "fb_detail": ("_fb_detail.jpg", "S1a6a354789fb4473bd3290abf10890dcA.jpg", None),
    # plastic restorer, 1PCS, sku 12000058900532625
    "pr_opt": ("_pr_opt.jpg", "S9eff240b7f8d433fa28b886f9b4b3335s.jpg", None),
    "pr_plain": ("_pr_plain.jpg", "Sf43151d95f4b48eea24994a9687dfebeX.jpg", None),
    "pr_door": ("_pr_door.jpg", "S9f9f378bb40745f994491ab746ad42edS.jpg", None),
    "pr_mirror": ("_pr_mirror.jpg", "Sf8f31c39f2fe40a8a4d12e1d16c9d688I.jpg", None),
    # cap carrier, Black with holes, sku 12000055994544817
    "cc_opt": ("_cc_opt.jpg", "Sd92db754e6994f5bbf45507c58ab1a8bl.jpg", None),
    "cc_open": ("_cc_open.jpg", "Sece5a1446cdb4dddb381db33d94ebb9a0.jpg", None),
    "cc_carry": ("_cc_carry.jpg", "S746fe74976a0425c9f0d18ceea953c1do.jpg", None),
    "cc_size": ("_cc_size.jpg", "S2336d37204d545ba8d925e63aadf6ff8w.jpg", None),
})


def gapbrush():
    C.hero("gb_opt", "gap_brush_hero.png")
    C.hero("gb_use", "gap_brush_use.png")
    C.value("gb_opt", "gap_brush_value.png", "REACH THE GAPS",
            "Telescopic crevice brush, white", [
                ("38.5 TO 115 CM", "about 15 to 45 in, telescopic"),
                ("NARROW HEAD", "10.2 cm wide, angled"),
                ("HANGING HOLE", "hang it up after use"),
                ("WHITE AND GREY", "white handle, grey bristles"),
            ], "In the pack: 1 brush")
    C.hero("gb_size", "gap_brush_size.png")
    C.hero("gb_howto", "gap_brush_howto.png")


def meatball():
    C.hero("ms_opt", "meatball_spoon_hero.png")
    C.hero("ms_use", "meatball_spoon_use.png")
    C.value("ms_opt", "meatball_spoon_value.png", "MEATBALL SPOON SET",
            "Stainless steel, 2 pieces", [
                ("SPOON WITH HOLE", "press the meat through to shape a ball"),
                ("PLUS A SCOOP", "to take the ball off the spoon"),
                ("26 CM AND 14 CM", "about 10.2 and 5.5 in long"),
                ("HANGING LOOP", "on the end of the handle"),
            ], "In the pack: 1 meatball spoon and 1 scoop")
    C.hero("ms_size", "meatball_spoon_size.png")
    C.hero("ms_helper", "meatball_spoon_helper.png")


def fryer():
    C.hero("fb_plain", "fryer_basket_hero.png")
    C.hero("fb_pasta", "fryer_basket_use.png")
    C.value("fb_plain", "fryer_basket_value.png", "FRYER BASKET 18 CM",
            "Round wire mesh, stainless steel", [
                ("18 CM ACROSS", "about 7.1 in at the top, 11 cm deep"),
                ("WIRE MESH", "fry, blanch or drain"),
                ("FOLDING HANDLE", "13.5 cm, folds for storage"),
                ("STAINLESS STEEL", "the supplier's material"),
            ], "In the pack: 1 basket")
    C.hero("fb_size", "fryer_basket_size.png")
    C.hero("fb_detail", "fryer_basket_detail.png")


def restorer():
    C.hero("pr_opt", "plastic_restorer_hero.png")
    C.value("pr_opt", "plastic_restorer_value.png", "PLASTIC RESTORER",
            "Black lotion with applicator sponge", [
                ("100 ML BOTTLE", "3.38 fl oz, the label's content"),
                ("SPONGE INCLUDED", "about 7 x 3 x 1.5 cm"),
                ("WATER BASED", "the supplier's description"),
                ("TRIM AND DASH", "faded black plastic parts"),
            ], "In the pack: 1 bottle and 1 sponge")
    C.hero("pr_plain", "plastic_restorer_pack.png")
    C.hero("pr_door", "plastic_restorer_door.png")
    C.hero("pr_mirror", "plastic_restorer_mirror.png")


def cap():
    C.hero("cc_opt", "cap_carrier_hero.png")
    C.value("cc_open", "cap_carrier_value.png", "CAP CARRIER CASE",
            "Hard shell, black with air holes", [
                ("HARD SHELL", "keeps caps in shape"),
                ("32.5 x 25 x 13 CM", "about 12.8 x 9.8 x 5.1 in"),
                ("ZIP AND HANDLE", "carry it by the top handle"),
                ("PA + PE", "the supplier's material"),
            ], "In the pack: 1 case",
            note="Caps are not included.")
    C.hero("cc_open", "cap_carrier_open.png")
    C.hero("cc_carry", "cap_carrier_carry.png")
    C.hero("cc_size", "cap_carrier_size.png")


PRODUCTS = {"gapbrush": gapbrush, "meatball": meatball, "fryer": fryer, "restorer": restorer,
            "cap": cap}


def main():
    names = sys.argv[1:] or list(PRODUCTS)
    for n in names:
        PRODUCTS[n]()
    for p in sorted(C.OUT_DIR.glob("*.png")):
        if any(p.name.startswith(s) for s in ("gap_brush", "meatball_spoon", "fryer_basket", "cap_carrier", "plastic_restorer")):
            print(f"  {p.name:32} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
