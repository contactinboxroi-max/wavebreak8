#!/usr/bin/env python3
"""compose_batch_2026_11_03_images.py - gallery for the card approved 2026-11-03 (owner "Yes 1 and 2, and
move the 21"): the 2 inch Venturi fertilizer injector with check valve and filter (card c821329d).

SOURCE FRAMES are the supplier's own product photos (product.get image_urls and its description, read
2026-11-03), all on white. The "1set" option photo shows what ships: the injector, a check valve, a
filter and a hose barb. Left out: the store's banner with garden photos, and every frame with a hose
or a bucket, which do not ship.

    python compose_batch_2026_11_03_images.py
"""
import subprocess

from PIL import Image

from compose_batch_2026_10_26_images import OUT_DIR, square, value

CACHE = OUT_DIR / "_cache_2026_11_03"
CACHE.mkdir(exist_ok=True)
AE = "https://ae01.alicdn.com/kf/"


def src(name, ext="png"):
    path = CACHE / f"venturi_{name}.{ext}"
    if not path.exists() or path.stat().st_size == 0:
        subprocess.run(["curl", "-sS", "--retry", "3", "-A", "Mozilla/5.0", "-o", str(path), f"{AE}{name}.{ext}"],
                       check=True)
    return Image.open(path).convert("RGB")


def pad(im, out):
    """Product shot on its own white ground: padded to the square, never cropped through the product."""
    s = max(im.size)
    c = Image.new("RGB", (s, s), (255, 255, 255))
    c.paste(im, ((s - im.width) // 2, (s - im.height) // 2))
    square(c, out)


def venturi():
    pad(src("S770503e32e174e8ab50dd3245e8886289"), "venturi_injector_hero.png")      # the T with its 3 parts below
    value(src("Sca95c5ff322f45098c8a8b60b2b977827", "jpg"), "venturi_injector_value.png",
          "2 IN VENTURI INJECTOR", "Draws fertilizer into the water line", [
              ("2 IN BSP THREADS", "male, both ends; not US NPT"),
              ("ABOUT 11.6 IN LONG", "29.5 cm, the supplier's figure"),
              ("CHECK VALVE + FILTER", "on the suction side"),
              ("POM PLASTIC", "the supplier's spec"),
          ], "In the pack: injector, check valve, filter, hose barb",
          note="Suction hose and bucket not included.")
    pad(src("S8b4a2d4c202a45abb230b17d3c70d05fn"), "venturi_injector_set.png")       # the 1set option photo
    pad(src("S51d4696c01cc4422988628cd20f19c3b5"), "venturi_injector_size.png")      # the size diagram, cm
    pad(src("S0ca661ba36804e848df794c09dcb48deI", "jpg"), "venturi_injector_valve.png")  # check valve
    pad(src("S8795f79488394a02a4ceea6aa350c3f5N", "jpg"), "venturi_injector_filter.png")  # filter


def frame(t):
    """One frame of the supplier's own video (5000639538316.mp4, 11 s, 720 x 1280), the only real
    footage of the projector: every supplier picture is computer-made, so none is used."""
    vid = CACHE / "tree_projector_5000639538316.mp4"
    if not vid.exists() or vid.stat().st_size == 0:
        subprocess.run(["curl", "-sS", "--retry", "3", "-A", "Mozilla/5.0", "-o", str(vid),
                        "https://video.aliexpress-media.com/play/5000639538316.mp4"], check=True)
    out = CACHE / f"tree_projector_{t}.png"
    if not out.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(vid), "-frames:v", "1", str(out)],
                       check=True)
    return Image.open(out).convert("RGB")


def projector():
    """Owner "List it", 2026-11-03, after seeing the computer-made pictures against the video."""
    plugged = frame(4.6)
    square(plugged.crop((0, 420, 720, 1140)), "tree_projector_hero.png")          # the tree in a wall charger
    value(plugged.crop((0, 420, 720, 1140)), "tree_projector_value.png",
          "USB TREE PROJECTOR", "Shines a Christmas picture on the ceiling", [
              ("USB PLUG", "any USB port or USB wall plug"),
              ("BENDY STEM", "aim it at the ceiling or wall"),
              ("1 PICTURE SHOWN", "Merry Christmas, as in the video"),
              ("SMALL TREE", "about the size of a wall plug"),
          ], "In the pack: 1 tree projector",
          note="The wall plug in the photos is not included. Photos: the supplier's video.")
    square(frame(9.5).crop((0, 230, 720, 950)), "tree_projector_ceiling.png")     # the projected picture
    square(frame(10.5).crop((0, 300, 720, 1020)), "tree_projector_room.png")      # in the corner of a room
    square(frame(5.0).crop((150, 450, 510, 810)), "tree_projector_close.png")     # the tree head, closer
    square(frame(3.6).crop((40, 640, 520, 1120)), "tree_projector_side.png")       # another angle


if __name__ == "__main__":
    venturi()
    projector()
