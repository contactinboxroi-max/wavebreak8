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

SINCE CARD 883c4642 (owner "yes", 2026-10-03) the same wire is ONE listing in 7 colours, the 7 the
copied eBay listing sells: blue, green, red, white, pink, purple, orange. Each colour's own option
photo (the lit coil on black, no text) is that option's first photo, written el_colors_<colour>.png.
The shared photos name no colour: el_colors_hero (the 7 coils), el_colors_value, el_colors_pack and
el_wire_box. el_wire_unlit shows the blue wire, so only the blue option carries it. The blue-only
frames (el_wire_value, el_wire_pack) stay for the ended single listing's record.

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
    "el_grid": ("_el_grid.png", None, None),        # written by grid() below, never fetched
    "el_cpack": ("_el_cpack.png", None, None),      # written by grid() below, never fetched
})
# Each colour's own option photo (Battery Box / 3m), read 2026-10-03.
COLOURS = {
    "blue": "S81573df742bd4d22a2b5533bd65572211.jpg",
    "green": "Sa3d098184a3d4c8188f231ef90a6944cP.jpg",
    "red": "Sdfceaa16b874411d835a755be39d610dD.jpg",
    "white": "S03eeb182249546669b15dde1c62c93aam.jpg",
    "pink": "Sfc9176556d0149adb62d1f6e2e9ba0e7i.jpg",
    "purple": "S7c5e10f51fbf4093bc1f9d1aa9b478b8P.jpg",
    "orange": "S0fe6d715818548878755bf96b7769d8bU.jpg",
}
C.SOURCES.update({f"el_{c}": (f"_el_{c}.jpg", f, None) for c, f in COLOURS.items()})
# The white photo has a 3 px white line down its left edge: cropped off.
C.SOURCES["el_white"] = ("_el_white.jpg", COLOURS["white"], (4, 0, 800, 800))


def grid():
    """The 7 coils on black, 4 over 3, and the same 7 beside the battery box for the pack photo."""
    tiles = [C.source(f"el_{c}") for c in COLOURS]
    g = Image.new("RGB", (1600, 820), (0, 0, 0))
    for i, t in enumerate(tiles):
        row, col = divmod(i, 4)
        x = 200 + col * 400 if row == 0 else 400 + col * 400
        C.paste_center(g, C.fit(t, 390, 390), x, 205 + row * 410)
    g.save(C.OUT_DIR / "_el_grid.png")
    c = Image.new("RGB", (1000, 1000), (0, 0, 0))
    C.paste_center(c, C.fit(g, 960, 560), 500, 300)
    C.paste_center(c, C.fit(C.source("el_box"), 800, 380), 500, 790)
    c.save(C.OUT_DIR / "_el_cpack.png")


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
    grid()
    C.hero("el_grid", "el_colors_hero.png")
    C.value("el_grid", "el_colors_value.png", "GLOWING EL WIRE",
            "3 m (9.8 ft), battery powered, 7 colours", [
                ("3 M / 9.8 FT", "of wire, about 2.3 mm thick"),
                ("7 COLOURS", "pick one: each pack is one colour"),
                ("3 MODES", "steady, slow flash, fast flash"),
                ("BATTERY BOX", "takes 2 AA batteries"),
            ], "In the pack: 1 wire + battery box",
            note="2 AA batteries not included.")
    C.value("el_cpack", "el_colors_pack.png", "IN THE PACK",
            "1 wire and 1 battery box", [
                ("1 x EL WIRE", "3 m (9.8 ft), the colour you pick"),
                ("1 x BATTERY BOX", "3V, takes 2 AA"),
                ("NO BATTERIES", "2 AA needed, not included"),
            ], "One colour per pack. Batteries not included.")
    for c in COLOURS:
        C.hero(f"el_{c}", f"el_colors_{c}.png")
    for p in sorted([*C.OUT_DIR.glob("el_wire_*.png"), *C.OUT_DIR.glob("el_colors_*.png")]):
        print(f"  {p.name:24} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
