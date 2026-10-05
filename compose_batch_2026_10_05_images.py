#!/usr/bin/env python3
"""compose_batch_2026_10_05_images.py - galleries for the cards approved 2026-10-05 (owner
"Yes 1 to 5"): funny face balaclava (401ac4e3), 3 in 1 steam hair brush (b5582461), toilet
flapper kit (bcf589f1), travel underwear bag (0c8a2aeb), solar dragon garden light (25811e77).

SOURCE FRAMES are each supplier's own photos of the OPTION WE BUY, read 2026-10-05:
  - balaclava: only the option 2 photo shows the toothless grin face; every gallery frame shows
    the moustache face or both, so its five photos are that one frame: whole, a close-up crop,
    and three cards built on it.
  - steam brush: the With Box Beige option photo (gallery 1), gallery 3 and 4 (beige), and the
    beige retractable bristle description frame, cropped to drop a YUFAN bottle at its left.
    LEFT OUT: gallery 2 (its handle tip is pink: another option), gallery 5 and the purple
    description frame (purple), gallery 6 (its tip reads pink too). The supplier's clip shows
    purple, blue and white brushes with a red light, so this listing has no video.
  - toilet flapper: gallery 1 (the kit), gallery 2 (the seals), gallery 4 (in place over grey
    valve parts that do not ship; the card says so). LEFT OUT: gallery 3 ("Perfect Seal Every
    Time", a claim), gallery 5 (the same scene inside a tank), gallery 6 (another, installed
    assembly with a brand name painted out).
  - underwear bag: gallery 4 (the Lemon Yellow option photo, with the supplier's size) and
    gallery 3 (inside the yellow bag), whole and cropped. LEFT OUT: gallery 1 (three bags, one
    with a HO-ZUN label), gallery 2 (a blue bag overlaps the yellow one), gallery 5 (grey, HO-ZUN
    label), gallery 6 (blue-grey), and the description frames showing two yellow bags.
  - dragon: gallery 1 (no text), gallery 3 (the 2-step stake fitting) and gallery 6 (outdoor
    spaces). LEFT OUT: gallery 2 ("up to 8-10 hours"), gallery 4 ("weather-resistant resin";
    the spec says plastic), gallery 5 ("waterproof, rust-resistant metal stake"). The size card
    is the owner's call (2026-10-05, "publish it with the size"): about 15 x 15 x 9 cm, the size
    six other sellers of this design state, which our supplier's 27 x 24 x 11 cm box and 334 g
    fit; our supplier states none.

NOT CLAIMED, though a supplier title, a frame or the copied listing does: wool (the copied
listing says wool blend; the spec says polyester), windproof, waterproof, warm to any degree. Brush: heat, hot steam, red light, ionic, a USB
cable (the record never says one is in the box), any number of functions above the three the
supplier's frames show (mist spray, vibration massage, one click self-cleaning). Flapper:
universal fit, fits all toilets, OEM or genuine American Standard, a perfect seal, water saving
figures, the flush valves (grey in gallery 4). Bag: any material (the spec says silk, which the photos
do not support), waterproof, dustproof, more than one bag. Dragon: waterproof, rust-resistant, resin, metal, hours of glow, "#1".

    python compose_batch_2026_10_05_images.py [balaclava|brush|flapper|bag|dragon]
"""
import sys

from PIL import Image

import compose_batch_2026_09_30_images as C

C.SOURCES.update({
    # balaclava, option 2 (toothless grin), sku 12000060836292657
    "fb_opt": ("_fb_opt.jpg", "Sbfe0e444e1bf4bb686742d697cddf7cdB.jpg", None),
    "fb_face": ("_fb_face.jpg", "Sbfe0e444e1bf4bb686742d697cddf7cdB.jpg", (190, 230, 850, 890)),
    # steam brush, With Box Beige, sku 12000058797160174
    "sb_opt": ("_sb_opt.jpg", "Sab5ccb2d5be44847abedddc33524fcd6Z.jpg", None),
    "sb_hair": ("_sb_hair.jpg", "S938276dfd9de431180a22b06f8963d70i.jpg", None),
    "sb_clean": ("_sb_clean.jpg", "S3e37d8788b824b679641e2104cbe1cfcK.jpg", None),
    "sb_retract": ("_sb_retract.jpg", "Sbeb11298f57046a3813a4fb57f651779i.jpg", (210, 0, 800, 725)),
    # toilet flapper kit, As Shown, sku 12000059609120101
    "tf_kit": ("_tf_kit.jpg", "S96c2bef505a64718bf51deb1e8b2f992J.jpg", None),
    "tf_seal": ("_tf_seal.jpg", "Sb13ee467d64c487bad5f72e9e1849bb6u.jpg", None),
    "tf_place": ("_tf_place.jpg", "S0ebed7c913b64031a73c1cc684420642X.jpg", None),
    # underwear bag, Color 2 (Lemon Yellow), sku 12000058237597695; PNGs saved as JPEG by hand
    "ub_size": ("_ub_S654d81597eb140a5b9297faa466b94dfY.jpg", "S654d81597eb140a5b9297faa466b94dfY.png", None),
    "ub_open": ("_ub_S873eda1e9c1f491fb688d8954c4b4e55M.jpg", "S873eda1e9c1f491fb688d8954c4b4e55M.png", None),
    "ub_close": ("_ub_S873eda1e9c1f491fb688d8954c4b4e55M.jpg", "S873eda1e9c1f491fb688d8954c4b4e55M.png",
                 (120, 60, 720, 660)),
    # solar dragon, black, sku 12000060404789775
    "sd_main": ("_sd_main.jpg", "Sd503adf0105c4e8f931fa6941e714c21a.jpg", None),
    "sd_fit": ("_sd_fit.jpg", "Se8957075c3bd481d80b361365f687ff0d.jpg", None),
    "sd_spaces": ("_sd_spaces.jpg", "S2b9b049108ee44cd97ec2accbb366b97Q.jpg", None),
})


def balaclava():
    C.hero("fb_opt", "funny_balaclava_hero.png")
    C.hero("fb_face", "funny_balaclava_face.png")
    C.value("fb_opt", "funny_balaclava_value.png", "FUNNY FACE BALACLAVA",
            "Full face cover, toothless grin print", [
                ("FULL FACE", "head, face and neck"),
                ("GRIN PRINT", "the face shown"),
                ("EYE PANEL", "a light fabric panel"),
                ("POLYESTER", "the supplier's material"),
            ], "In the pack: 1 balaclava")
    C.value("fb_face", "funny_balaclava_size.png", "ONE SIZE",
            "Fits most adults, stretchy", [
                ("ADULT SIZE", "one size, unisex"),
                ("STRETCHY", "pulls over the head"),
                ("NECK COVER", "the print runs down it"),
            ], "One size fits most adults")
    C.value("fb_opt", "funny_balaclava_pack.png", "IN THE PACK",
            "Exactly what arrives", [
                ("1 x BALACLAVA", "the grin face shown"),
                ("NO GOGGLES", "the mask only"),
                ("PRINTED FABRIC", "colours vary a little"),
            ], "1 balaclava, grin face")


def brush():
    C.hero("sb_opt", "steam_brush_hero.png")
    C.hero("sb_retract", "steam_brush_retract.png")
    C.hero("sb_hair", "steam_brush_clean.png")
    C.hero("sb_clean", "steam_brush_tank.png")
    C.value("sb_opt", "steam_brush_value.png", "3 IN 1 STEAM BRUSH",
            "Mist spray, massage, self-cleaning", [
                ("MIST SPRAY", "fill the tank with water"),
                ("VIBRATION", "press power for scalp massage"),
                ("SELF-CLEANING", "one click lifts out hair"),
                ("USB-C CHARGING", "rechargeable, cordless"),
            ], "In the pack: 1 brush, beige, boxed")
    C.value("sb_retract", "steam_brush_size.png", "21.7 x 7.8 CM",
            "8.5 x 3.1 in, 138 g, the supplier's size", [
                ("LENGTH 21.7 CM", "about 8.5 in"),
                ("HEAD 7.8 CM WIDE", "about 3.1 in"),
                ("WEIGHT 138 G", "about 4.9 oz"),
            ], "Beige with a yellow handle tip")


def flapper():
    C.hero("tf_kit", "toilet_flapper_hero.png")
    C.hero("tf_seal", "toilet_flapper_seals.png")
    C.hero("tf_place", "toilet_flapper_place.png")
    C.value("tf_kit", "toilet_flapper_value.png", "DUAL FLAPPER KIT",
            "For American Standard Vormax 3 inch", [
                ("2 FLAPPERS", "black and red, as shown"),
                ("SILICONE SEALS", "on both flappers"),
                ("TEETER BAR", "with chains and floats"),
                ("NO TOOLS", "the supplier's word"),
            ], "In the pack: 1 flapper kit")
    C.value("tf_place", "toilet_flapper_pack.png", "IN THE PACK",
            "Exactly what arrives", [
                ("1 x KIT", "bar, 2 chains, 2 floats, 2 flappers"),
                ("GREY PARTS", "flush valves NOT included"),
                ("CHECK FIRST", "match your old part to the photos"),
            ], "Replacement for 7381657-200.0070A")


def bag():
    C.hero("ub_size", "underwear_bag_hero.png")
    C.hero("ub_open", "underwear_bag_open.png")
    C.hero("ub_close", "underwear_bag_inside.png")
    C.value("ub_open", "underwear_bag_value.png", "3 IN 1 TRAVEL BAG",
            "Bras, underwear and socks in one", [
                ("ELASTIC POCKETS", "a row inside, for rolled items"),
                ("BRA SPACE", "in the middle"),
                ("ZIP AROUND", "opens flat to pack"),
                ("LEMON YELLOW", "with a blue zip"),
            ], "In the pack: 1 bag")
    C.value("ub_size", "underwear_bag_size.png", "27 x 11 x 17.5 CM",
            "10.6 x 4.3 x 6.9 in, the supplier's size", [
                ("1 x BAG", "the yellow one shown"),
                ("NO CONTENTS", "bras and socks not included"),
                ("SIZE MAY VARY", "measured by hand, 1 to 2 cm"),
            ], "1 bag, lemon yellow")


def dragon():
    C.hero("sd_main", "solar_dragon_hero.png")
    C.hero("sd_fit", "solar_dragon_fit.png")
    C.hero("sd_spaces", "solar_dragon_spaces.png")
    C.value("sd_main", "solar_dragon_value.png", "SOLAR DRAGON LIGHT",
            "Fire breathing garden stake", [
                ("SOLAR PANEL", "on its back, no wiring"),
                ("FIBRE OPTIC FLAME", "glows from the mouth"),
                ("GARDEN STAKE", "push it into the soil"),
                ("BLACK DRAGON", "finish can differ a little"),
            ], "In the pack: 1 dragon light and stake")
    C.value("sd_main", "solar_dragon_size.png", "ABOUT 15 CM",
            "About 5.9 in, the dragon only", [
                ("ABOUT 15 x 15 x 9 CM", "5.9 x 5.9 x 3.5 in"),
                ("STAKE EXTRA", "not counted in the size"),
                ("A SMALL ORNAMENT", "for a bed or a path edge"),
            ], "Size is approximate")


JOBS = {"dragon": (dragon, "solar_dragon"), "bag": (bag, "underwear_bag"), "flapper": (flapper, "toilet_flapper"), "balaclava": (balaclava, "funny_balaclava"), "brush": (brush, "steam_brush")}


def main():
    want = sys.argv[1:] or list(JOBS)
    for name in want:
        fn, prefix = JOBS[name]
        fn()
        for p in sorted(C.OUT_DIR.glob(prefix + "*.png")):
            print(f"  {p.name:40} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
