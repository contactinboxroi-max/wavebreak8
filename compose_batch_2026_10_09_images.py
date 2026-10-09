#!/usr/bin/env python3
"""compose_batch_2026_10_09_images.py - galleries for the cards approved 2026-10-09 (owner "Yes on
all today's cards"): brass A/C port caps (42789a1e), heated steering wheel cover (2b17d9d2),
chicken feet socks (cc6f2907). The table runner (ab3d87a1) is held: the option on the card is the
45 x 30 cm piece and every room frame shows a long runner.

SOURCE FRAMES are each supplier's own photos of the OPTION WE BUY, read 2026-10-09:
  - caps (AE 3256812160956822, the only option): H and L caps side by side, the inside of both
    caps with the O-ring seated, H and L at an angle, and the H, L and inset frame. LEFT OUT: the
    loose O-ring frame (it reads as spare rings, and the pack is the 2 caps).
  - wheel (AE 3256812734565974, the only option): the cover fitted in a car with the plug insets,
    the glow render, the contents frame (cover, cable, plug), the 14.5 to 15 in frame cut above
    its "Compatible with 95% of vehicles" band, and the in-car frame cut above its "90-110 F in
    1-3 minutes" band. LEFT OUT: the thermo-control frame (90 to 110 degrees) and the flames.
  - socks (AE 3256810465112331, F-1pair): its option photo is the ONLY frame of the chicken feet
    print, so every picture comes from it: whole, the pair, the claws close up. LEFT OUT: every
    cat, tiger and dog frame (other options).

NOT CLAIMED, though a supplier title, frame or the copied listing does: caps: leak proof,
universal fit, thread sizes; wheel: 95% of vehicles, universal, a temperature, a heat-up time,
automatic temperature control, 24 V; socks: anti-slip, sweat-wicking, odour resistant, a fit for
"most adult feet".

    python compose_batch_2026_10_09_images.py [caps|wheel|socks]
"""
import sys

from PIL import Image

import compose_batch_2026_09_30_images as C

C.SOURCES.update({
    # caps, sku 12000058138739069
    "cp_hl": ("_cp_hl.jpg", "S0969baa7457d4c1989db5db78a78c3afx.jpeg", None),
    "cp_inside": ("_cp_inside.jpg", "Sf339baa4bd344a24971e211f96f06f8ac.jpeg", None),
    "cp_angle": ("_cp_angle.jpg", "S775e83b99a54452ca4822fc476562996R.jpeg", None),
    "cp_inset": ("_cp_inset.jpg", "S010b8b1109d8428284b4b6fd7dcd021dc.jpeg", None),
    # heated wheel cover, sku 12000059719213218
    "wh_car": ("_wh_car.jpg", "S8559d37c3c02411c85226b47d11e1730c.jpg", None),
    "wh_glow": ("_wh_glow.jpg", "S811c2bed95a7429bb6394fdd3ca970d2g.jpg", None),
    "wh_pack": ("_wh_pack.jpg", "Sc86d4b76a5054f21ae053b4bb469aeddM.jpg", None),
    "wh_size": ("_wh_size.jpg", "Se92dfd3c0aa44582a5edf1a5165458caN.jpg", (0, 0, 800, 520)),
    "wh_dash": ("_wh_dash.jpg", "S944fe51533434e55b001e10c0bc60b36s.jpg", (0, 0, 800, 512)),
    # socks, F-1pair, sku 12000053081851908
    "sk_opt": ("_sk_opt.jpg", "Se9a405f973fc4303931b37b3fd45fcf8X.jpg", None),
    "sk_pair": ("_sk_opt.jpg", "Se9a405f973fc4303931b37b3fd45fcf8X.jpg", (530, 30, 990, 970)),
    "sk_toe": ("_sk_opt.jpg", "Se9a405f973fc4303931b37b3fd45fcf8X.jpg", (540, 560, 990, 970)),
})


def caps():
    C.hero("cp_hl", "ac_port_caps_hero.png")
    C.value("cp_hl", "ac_port_caps_value.png", "A/C PORT CAPS",
            "Brass, high and low side", [
                ("H CAP", "for the high side port"),
                ("L CAP", "for the low side port"),
                ("O-RING INSIDE", "a seal fitted in each cap"),
                ("R134A SYSTEMS", "the supplier's spec"),
            ], "In the pack: 2 caps, H and L",
            note="Compare with your car's ports before you buy.")
    C.hero("cp_inside", "ac_port_caps_inside.png")
    C.hero("cp_angle", "ac_port_caps_angle.png")
    C.hero("cp_inset", "ac_port_caps_inset.png")


def wheel():
    C.hero("wh_car", "heated_wheel_cover_hero.png")
    C.value("wh_glow", "heated_wheel_cover_value.png", "HEATED COVER",
            "Steering wheel cover, 12 V", [
                ("12 V PLUG", "into the cigarette lighter socket"),
                ("39 CM COVER", "for wheels 14.5 to 15 in across"),
                ("PLUSH COVER", "black, the supplier's material"),
                ("1.5 M CABLE", "from the cover to the plug"),
            ], "In the pack: 1 heated cover with cable",
            note="Unplug it when you leave the car.")
    C.hero("wh_pack", "heated_wheel_cover_pack.png")
    C.hero("wh_size", "heated_wheel_cover_size.png")
    C.hero("wh_dash", "heated_wheel_cover_dash.png")


def socks():
    C.hero("sk_opt", "chicken_feet_socks_hero.png")
    C.hero("sk_pair", "chicken_feet_socks_pair.png")
    C.value("sk_pair", "chicken_feet_socks_value.png", "CHICKEN FEET SOCKS",
            "Funny novelty print", [
                ("1 PAIR", "pink chicken feet print"),
                ("ONE SIZE", "about 40 cm (15.7 in) long"),
                ("MID CALF", "the supplier's tube height"),
                ("POLYESTER", "the supplier's material"),
            ], "In the pack: 1 pair of socks")
    C.hero("sk_toe", "chicken_feet_socks_claws.png")
    C.value("sk_toe", "chicken_feet_socks_size.png", "ONE SIZE",
            "Check the length first", [
                ("40 CM LONG", "about 15.7 in, the supplier's size"),
                ("ONE SIZE SHIPS", "no other sizes"),
                ("PINK ON BLACK", "chicken feet print, black sides"),
                ("1 PAIR", "in each order"),
            ], "In the pack: 1 pair of socks")


PRODUCTS = {"caps": caps, "wheel": wheel, "socks": socks}


def main():
    names = sys.argv[1:] or list(PRODUCTS)
    for n in names:
        PRODUCTS[n]()
    for p in sorted(C.OUT_DIR.glob("*.png")):
        if any(p.name.startswith(s) for s in ("ac_port_caps", "heated_wheel_cover", "chicken_feet_socks")):
            print(f"  {p.name:36} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
