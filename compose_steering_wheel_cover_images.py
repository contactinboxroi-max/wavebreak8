#!/usr/bin/env python3
"""compose_steering_wheel_cover_images.py - the gallery for card 3e28849c (owner "Yes", 2026-10-03):
the suede steering wheel cover, round, 38 cm, AE 3256806810150425 option O Shape Black, which is a
dark grey suede cover (the option name is the colour of its stitched mark).

SOURCE FRAMES are the supplier's own, read 2026-10-03:
  - the O SHAPE BLACK quadrant of its 2x2 colour grid (the cover on a car's wheel). Its printed
    label "O SHAPE BLACK" sat on the plain white background above the dashboard and is painted
    white; the cover and the car are untouched.
  - three frames of the supplier's own video (2.0s, 19.0s and 20.75s): the real cover, dark grey,
    no coloured mark, leaning on an office wall.
  - two quadrants of its close-up photo: the suede surface and the textured lining inside.
LEFT OUT on purpose: every photo with a red, yellow or blue mark or a D (flat-bottom) shape,
which do not ship; the close-up quadrant with red stitches; the hand-on-wheel photo (a red mark
shows behind it); and the plain option photo, whose text "Genuine Leather Suede, Non-slip
Wearable" sits over a faint pattern that could not be removed cleanly.

NOT CLAIMED, though the supplier or the competitor does: Alcantara, Universal, black, genuine
leather, breathable, wear-resistant, any car make or model. Size is the supplier's spec (Item
Diameter 38, title 37-38cm); the material is its spec (top layer leather, cowhide suede).

    python compose_steering_wheel_cover_images.py
"""
import subprocess

from PIL import Image, ImageDraw

import compose_batch_2026_09_30_images as C

VIDEO = C.OUT_DIR / "_wheel_cover_src.mp4"
VIDEO_URL = "https://video.aliexpress-media.com/play/5000500426933.mp4"
GRID = "S5c8f8dcdbf6a4bde97df2ed46cb1fed8Y.jpg"

C.SOURCES.update({
    "swc_grid": ("_swc_grid.jpg", GRID, (0, 0, 500, 500)),
    "swc_car": ("_swc_car.png", GRID, None),             # written by car() below, never fetched
    "swc_suede": ("_swc_closeup.jpg", "Se056843fe91741e2aedf192d837ed9406.jpg", (22, 18, 474, 537)),
    "swc_lining": ("_swc_closeup.jpg", "Se056843fe91741e2aedf192d837ed9406.jpg", (488, 424, 940, 942)),
    # (second, crop box on the 720x1280 frame) of the supplier's video
    "swc_v02": ("_swc_v02.png", None, (0, 40, 720, 880)),
    "swc_v19": ("_swc_v19.png", None, (0, 0, 720, 840)),
    "swc_v21": ("_swc_v21.png", None, (0, 20, 720, 840)),
})
FRAMES = {"swc_v02": 2.0, "swc_v19": 19.0, "swc_v21": 20.75}


def car():
    """The grid's O SHAPE BLACK quadrant with its printed label painted out (plain white there)."""
    im = C.source("swc_grid")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 128, 31], fill=(255, 255, 255))
    d.rectangle([0, 31, 100, 67], fill=(255, 255, 255))
    im.save(C.OUT_DIR / "_swc_car.png")


def frames():
    """Stills from the supplier's own video, fetched once."""
    if not VIDEO.exists():
        subprocess.run(["curl", "-sS", "--retry", "2", "-A", "Mozilla/5.0", "-o", str(VIDEO), VIDEO_URL],
                       check=True)
    for key, t in FRAMES.items():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(VIDEO), "-frames:v", "1",
                        str(C.OUT_DIR / C.SOURCES[key][0])], check=True)


def main():
    car()
    frames()
    C.hero("swc_car", "steering_wheel_cover_hero.png")
    C.value("swc_v19", "steering_wheel_cover_value.png", "38 CM SUEDE COVER",
            "Steering wheel cover, dark grey", [
                ("DARK GREY SUEDE", "cowhide suede, the supplier's spec"),
                ("FITS 37-38 CM", "wheels about 14.6 to 15 in across"),
                ("ROUND WHEELS", "O shape, not for a flat-bottom wheel"),
                ("TEXTURED LINING", "on the inside, against the wheel"),
            ], "In the pack: 1 cover",
            note="Measure your wheel across before you buy.")
    C.hero("swc_v21", "steering_wheel_cover_front.png")
    C.hero("swc_v02", "steering_wheel_cover_angle.png")
    C.hero("swc_suede", "steering_wheel_cover_suede.png")
    C.hero("swc_lining", "steering_wheel_cover_lining.png")
    for p in sorted(C.OUT_DIR.glob("steering_wheel_cover_*.png")):
        print(f"  {p.name:36} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
