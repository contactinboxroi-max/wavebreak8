#!/usr/bin/env python3
"""compose_batch_2026_11_11_images.py - gallery for the card approved 2026-11-11: the Christmas
projection night light, white, USB plug in (95680790, owner "yes 95680790").

SOURCE FRAMES are the supplier's own pictures (item 3256813330957948, product.get, read 2026-11-11).
All 14 were looked at. What they show about the option sold (White-USB plug in):
- One frame holds two real photographs of the unit, side by side: the rechargeable version with a
  Type-C jack, and the plug-in version, which "comes with a built-in cable". The plug-in photograph
  is used, cropped clear of the frame's text. It is the only real photo of what ships.
- The option picture shows the unit beside a loose USB cable and a printed leaflet. Only the unit is
  cropped out of it: the loose cable belongs to the rechargeable version by the frame above, and the
  supplier's pack list names no leaflet.
- Every room picture is computer-made. One is used (snowflakes on a wall, no words on it) and the
  description says it is the supplier's computer-made picture. Left out: the Santa sleigh rooms (a
  picture no record backs), the "Two Ways to Power" and "Rechargeable" frames (the other version),
  the size frame (its Type-C port is the other version's; the size goes on our own card) and the
  hands pressing a button.

    python compose_batch_2026_11_11_images.py
"""
import cards
from compose_batch_2026_11_06_images import src
from compose_batch_2026_10_26_images import OUT_DIR, square


def night_light():
    unit = src("Sc16336e16b464444916039467124881eI").crop((25, 0, 655, 630))   # the unit only
    square(unit, "xmas_night_light_hero.png")
    cards.value(OUT_DIR / "xmas_night_light_hero.png", "Christmas night light",
                ["3.2 x 3.4 in", "USB plug in", "Indoor use"],
                "In the pack: 1 projector with its USB cable", OUT_DIR / "xmas_night_light_value.png")
    square(src("S14991a6e472f4373bae3a6ca91de7588M").crop((530, 385, 890, 745)), "xmas_night_light_real.png")
    square(src("S5854aa3228314efda07d0754e62f8b646"), "xmas_night_light_lens.png")
    square(src("S28f7abf41dec4774bcd7ecbabcf95fb9Q"), "xmas_night_light_close.png")
    square(src("S6fc6f9fca3aa4ebfbfc43bfc16069560k"), "xmas_night_light_room.png")


if __name__ == "__main__":
    night_light()
