#!/usr/bin/env python3
"""compose_solar_eye_images.py - the gallery for card 9aed4ea6 (owner "yes new title", 2026-10-02):
the solar eye LED car window light, red, AE 3256812377206294 option Color 1.

SOURCE FRAMES are the supplier's own photos, read 2026-10-02. None carries a watermark or another
seller's branding. LEFT OUT on purpose: the photo with a strip of all three colours and the size
diagram (it shows the yellow and blue version), since only the red one ships. The red option's
photo is cropped to the light alone: it also shows a USB cable, and the supplier's pack list names
only the light, so the gallery does not suggest a cable.

NOT CLAIMED, though the supplier or the competitor does: a cable in the pack, road legality, any
front windshield use, "dynamic" or animated eyes, durability, brightness. Size is the supplier's
spec (13.5 x 4.5 x 1.5 cm).

    python compose_solar_eye_images.py
"""
from PIL import Image

import compose_batch_2026_09_30_images as C

C.SOURCES.update({
    "se_unit": ("_se_unit.jpg", "S6ad8b53e9bed40b0a199341196dc9aa6F.jpg", (40, 120, 960, 480)),
    "se_lit": ("_se_lit.jpg", "S62987a6bb5d24260ac342c1370026b71R.jpg", None),
    "se_rear": ("_se_rear.jpg", "Seae312012d674a07a89e70c9670d00c6q.jpg", None),
    "se_side": ("_se_side.jpg", "S5a311a81e94846b6a146a586ffdf83d0B.jpg", None),
    "se_jeep": ("_se_jeep.jpg", "S4031200ab36f4cf690a98f55be2469c3t.jpg", None),
})


def main():
    C.hero("se_unit", "solar_eye_hero.png")
    C.value("se_lit", "solar_eye_value.png", "EYES IN THE WINDOW",
            "Solar LED car window light, red", [
                ("SOLAR + USB-C", "charges in the sun or from a USB-C port"),
                ("SUCTION CUPS", "sticks to the inside of a window"),
                ("13.5 x 4.5 x 1.5 CM", "about 5.3 x 1.8 x 0.6 in, the supplier's size"),
                ("RED EYES", "with white and yellow LED dots"),
            ], "In the pack: 1 light",
            note="No charging cable promised. Check your state's rules on car lights.")
    C.hero("se_lit", "solar_eye_lit.png")
    C.hero("se_rear", "solar_eye_rear.png")
    C.hero("se_side", "solar_eye_side.png")
    C.hero("se_jeep", "solar_eye_jeep.png")
    for p in sorted(C.OUT_DIR.glob("solar_eye_*.png")):
        print(f"  {p.name:26} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
