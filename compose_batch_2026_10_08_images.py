#!/usr/bin/env python3
"""compose_batch_2026_10_08_images.py - galleries for the cards approved 2026-10-08 (owner
"yes 1 to 4"): cross bracelet (02848270), ocean wave projector (51e8b90c), fan blade puller
(e017585a), circuit tester (1f6300d8; its supplier read 482 to the US on 2026-10-01 and ships
again on 2026-10-08, listed on the owner's "Yes all").

SOURCE FRAMES are each supplier's own photos of the OPTION WE BUY, read 2026-10-08:
  - bracelet (AE 3256807466107982, AD122-gold21.5cm): the gold option photo and the two other
    gold-only frames. LEFT OUT: every frame that shows the silver option beside it.
  - projector (AE 3256806884023853, Blue): a bedroom frame, the box frame (projector, remote, USB
    cable) and two single-unit frames. LEFT OUT: the option photo and room frames (a second
    projector stands in the room, which reads as two units), the size drawing (7.8 x 8 cm, one
    picture only, nothing agrees), the CE/RoHS/FC badge frames and the remote's sound-mode chart.
  - puller (AE 3256811603154634, Flywheel Puller Kit): the puller and hex wrench, its measured
    drawing (42 mm inner, 16.5 mm high, 214 g; frames 2, 6, 11 and 17 agree), the 3 steps frame
    and the puller on an impeller. LEFT OUT: "carbon steel forging", "wear-resistant",
    "corrosion-resistant" and "durable" frames (claims, not the spec), and the scraper tools.
  - tester (AE 3256812977783675, Red): the option photo, the spec frame cut above its rows 8 and 9
    ("all" vehicles, "moisture-proof and shock-resistant"), the work light and indicator frames.
    LEFT OUT: the three-colour frame (black and blue do not ship), the "works with all vehicles"
    frame and the black safety frame.

NOT CLAIMED, though a supplier title, frame or the copied listing does: bracelet: magnetic
clasp, genuine leather, solid gold; projector: laser, sound or music modes, waterproof,
outdoor, a size; puller: carbon steel, rust or corrosion resistance, universal fit, scrapers;
tester: Power Probe (a brand), AC voltage, all vehicles, accuracy, moisture or shock proof.

    python compose_batch_2026_10_08_images.py [bracelet|projector|puller|tester]
"""
import sys

from PIL import Image

import compose_batch_2026_09_30_images as C

C.SOURCES.update({
    # bracelet, AD122-gold21.5cm, sku 12000041662306785
    "br_opt": ("_br_opt.jpg", "S289bce172c1a419aa4fa0b6d1cd76e42C.jpg", None),
    "br_side": ("_br_side.jpg", "Secc4b8aef00842db8df3fcc09cb81a69j.jpg", None),
    "br_clasp": ("_br_clasp.jpg", "S9c32c5b5d8d9470c859b7983331dd984z.jpg", None),
    # projector, Blue, sku 12000039307588158
    "pj_bed": ("_pj_bed.jpg", "S431d1b3b960446a58cb3fb96ea5334c9m.jpg", None),
    "pj_box": ("_pj_box.png", "S8a11a39ee7154614af1b50ea4ada4942D.png", None),
    "pj_tiles": ("_pj_tiles.jpg", "S780e7c65a9c54735a4f34185a5d80e04f.jpg", None),
    "pj_night": ("_pj_night.jpg", "S8a1106ac85ad48628af32a65db669284Z.jpg", None),
    # puller, Flywheel Puller Kit, sku 12000056564934860
    "fp_plain": ("_fp_plain.jpg", "S81ca45ce70bc4e1b86006c37885763b2N.jpg", None),
    "fp_size": ("_fp_size.jpg", "Sa2f682499c0e442a84b646798a64af0bS.jpg", None),
    "fp_steps": ("_fp_steps.jpg", "S559a6a71f41d45ed8c72cadf5760ca23G.jpg", None),
    "fp_use": ("_fp_use.jpg", "S0c90f6525d0544a7a28e13d276a75b321.jpg", None),
    # circuit tester, Red, sku 12000060380817421
    "ct_opt": ("_ct_opt.jpg", "S4940a57bb458479ca503ea71f0f37cd7s.jpg", None),
    "ct_spec": ("_ct_spec.jpg", "Sd61b7a272aab4054b7195635f1ca5d22J.jpg", (0, 0, 1920, 1450)),
    "ct_light": ("_ct_light.jpg", "S21b01d378f96463ab1697164096b280bx.jpg", None),
    "ct_leds": ("_ct_leds.jpg", "S652f68cf55694b8b943df3c2b329c777H.jpg", None),
})


def bracelet():
    C.hero("br_opt", "cross_bracelet_hero.png")
    C.value("br_opt", "cross_bracelet_value.png", "CROSS BRACELET",
            "Braided leather, gold tone", [
                ("21.5 CM LONG", "about 8.5 in, the option we ship"),
                ("BRAIDED LEATHER", "black, the supplier's material"),
                ("STAINLESS STEEL", "cross, beads and clasp, gold tone"),
                ("CROSS CHARM", "set in the middle"),
            ], "In the pack: 1 bracelet")
    C.hero("br_side", "cross_bracelet_side.png")
    C.hero("br_clasp", "cross_bracelet_clasp.png")
    C.value("br_side", "cross_bracelet_size.png", "21.5 CM",
            "Measure your wrist first", [
                ("LENGTH 21.5 CM", "about 8.5 in end to end"),
                ("HAND MEASURED", "allow about 1 cm either way"),
                ("ONE SIZE SHIPS", "21.5 cm only"),
                ("GOLD TONE", "plated, the supplier's description"),
            ], "In the pack: 1 bracelet")


def projector():
    C.hero("pj_bed", "ocean_projector_hero.png")
    C.value("pj_box", "ocean_projector_value.png", "OCEAN WAVE PROJECTOR",
            "Night light with remote", [
                ("USB POWERED", "5 V, cable included"),
                ("REMOTE INCLUDED", "with its button cell battery"),
                ("7 COLOUR SETTINGS", "red, green, blue and mixes"),
                ("ROTATING DOME", "slow or fast, from the remote"),
            ], "In the pack: 1 projector, 1 remote, 1 USB cable",
            note="No power adapter: plug into any USB port.")
    C.hero("pj_box", "ocean_projector_box.png")
    C.hero("pj_tiles", "ocean_projector_tiles.png")
    C.hero("pj_night", "ocean_projector_night.png")


def puller():
    C.hero("fp_plain", "fan_puller_hero.png")
    C.value("fp_plain", "fan_puller_value.png", "FAN BLADE PULLER",
            "Impeller wheel removal tool", [
                ("42 MM INNER RING", "16.5 mm high, 214 g"),
                ("4 HEX SCREWS", "3 short clamp screws, 1 long centre"),
                ("HEX WRENCH", "turns every screw"),
                ("RANGE HOOD FANS", "pulls the wheel off the motor shaft"),
            ], "In the pack: 1 puller and 1 hex wrench")
    C.hero("fp_size", "fan_puller_size.png")
    C.hero("fp_steps", "fan_puller_steps.png")
    C.hero("fp_use", "fan_puller_use.png")


def tester():
    C.hero("ct_opt", "circuit_tester_red_hero.png")
    C.value("ct_opt", "circuit_tester_red_value.png", "CIRCUIT TESTER",
            "2 in 1 circuit and relay tester, red", [
                ("12 V AND 24 V", "vehicle circuits, DC 3.5 to 36 V"),
                ("RELAY TEST", "4 pin and 5 pin automotive relays"),
                ("RED AND GREEN LIGHTS", "positive or negative at the probe"),
                ("LED WORK LIGHT", "and a digital voltage display"),
            ], "In the pack: 1 tester with leads",
            note="DC vehicle circuits only. Never household AC power.")
    C.hero("ct_spec", "circuit_tester_red_spec.png")
    C.hero("ct_leds", "circuit_tester_red_leds.png")
    C.hero("ct_light", "circuit_tester_red_light.png")


PRODUCTS = {"bracelet": bracelet, "projector": projector, "puller": puller, "tester": tester}


def main():
    names = sys.argv[1:] or list(PRODUCTS)
    for n in names:
        PRODUCTS[n]()
    for p in sorted(C.OUT_DIR.glob("*.png")):
        if any(p.name.startswith(s) for s in ("cross_bracelet", "ocean_projector", "fan_puller", "circuit_tester_red")):
            print(f"  {p.name:32} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
