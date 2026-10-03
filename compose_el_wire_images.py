#!/usr/bin/env python3
"""compose_el_wire_images.py - the gallery for card 6362dda3 (owner "yes 1", 2026-10-03): EL wire,
3 m, blue, with the battery box, AE 3256809147556752 option Battery Box / Crystal Blue / 3m.

SOURCE FRAMES are the supplier's own, read 2026-10-03:
  - the blue option's own photo (the lit coil on black).
  - the battery box from its "Multiple power supplies" picture, cropped to the white panel only
    (its printed text and the USB driver, which does not ship with this option, are left out).
  - one frame of its own video (18.5 s): the blue wire unlit on a plain background. The lit inset
    in the corner of that frame is painted out with the background, and the Chinese caption below
    it is cropped off.
LEFT OUT on purpose: every picture of another colour or a grid of colours, the USB, cigarette and
wiring drivers, the car interior pictures (the wire there is ice blue, a different option), and
the install steps (they show the wire being cut).

NOT CLAIMED, though the supplier or the competitor does: LED, waterproof or water resistant, cut to
any length, any life in hours, any brightness. The battery box photo shows two AA batteries in the
box; the supplier says they are not included, and the gallery says so on the image. Length is the
option (3 m), the wire's thickness the supplier's description (approx 2.3 mm), the 3 modes its
description of the 3V battery box (fast flash, slow flash, constant light).

    python compose_el_wire_images.py
"""
from PIL import Image, ImageDraw

import compose_batch_2026_09_30_images as C

VIDEO = C.OUT_DIR / "_el_wire_src.mp4"
VIDEO_URL = "https://video.aliexpress-media.com/play/5000507300530.mp4"

C.SOURCES.update({
    "el_coil": ("_el_coil.jpg", "S81573df742bd4d22a2b5533bd65572211.jpg", None),
    "el_box": ("_el_power.jpg", "Sf6fd0cb70bd942369abd4b854f863e42H.jpg", (356, 650, 756, 948)),
    "el_pack": ("_el_pack.png", None, None),        # written by pack() below, never fetched
    "el_unlit": ("_el_unlit.png", None, None),      # written by unlit() below, never fetched
})


def pack():
    """The coil and the battery box on one black card: everything that ships, nothing else."""
    coil, box = C.source("el_coil"), C.source("el_box")
    c = Image.new("RGB", (1000, 1000), (0, 0, 0))
    C.paste_center(c, C.fit(coil, 900, 520), 500, 290)
    C.paste_center(c, C.fit(box, 800, 400), 500, 775)
    c.save(C.OUT_DIR / "_el_pack.png")


def unlit():
    """The supplier video's frame at 18.5 s: the blue wire with the power off."""
    import subprocess
    if not VIDEO.exists():
        subprocess.run(["curl", "-sSL", "--retry", "2", "-A", "Mozilla/5.0", "-o", str(VIDEO), VIDEO_URL],
                       check=True)
    frame = C.OUT_DIR / "_el_frame.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "18.5", "-i", str(VIDEO), "-frames:v", "1",
                    str(frame)], check=True)
    im = Image.open(frame).convert("RGB").crop((0, 100, 720, 500))
    ImageDraw.Draw(im).rectangle([300, 295, 720, 400], fill=im.getpixel((700, 290)))
    im.save(C.OUT_DIR / "_el_unlit.png")


def main():
    pack()
    unlit()
    C.hero("el_coil", "el_wire_hero.png")
    C.value("el_coil", "el_wire_value.png", "GLOWING EL WIRE",
            "3 m (9.8 ft), blue, battery powered", [
                ("3 M / 9.8 FT", "of wire, about 2.3 mm thick"),
                ("3 MODES", "steady, slow flash, fast flash"),
                ("BATTERY BOX", "takes 2 AA batteries"),
                ("BENDS TO SHAPE", "for cars, parties and decorations"),
            ], "In the pack: 3 m wire + battery box",
            note="2 AA batteries not included.")
    C.value("el_pack", "el_wire_pack.png", "IN THE PACK",
            "1 wire and 1 battery box", [
                ("1 x EL WIRE", "3 m (9.8 ft), glows blue"),
                ("1 x BATTERY BOX", "3V, takes 2 AA"),
                ("NO BATTERIES", "2 AA needed, not included"),
            ], "Blue light only. Batteries not included.")
    C.value("el_box", "el_wire_box.png", "THE BATTERY BOX",
            "Runs the wire on 2 AA batteries", [
                ("2 x AA", "batteries not included"),
                ("3 MODES", "steady, slow flash, fast flash"),
                ("3V", "the supplier's rating"),
            ], "The batteries shown are not included")
    C.value("el_unlit", "el_wire_unlit.png", "WHEN IT IS OFF",
            "The wire unlit, from the supplier's video", [
                ("OFF", "a light blue tube"),
                ("ON", "the whole wire glows blue"),
                ("2.3 MM", "about, the supplier's size"),
            ], "3 m (9.8 ft) of wire in the pack")
    for p in sorted(C.OUT_DIR.glob("el_wire_*.png")):
        print(f"  {p.name:24} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
