#!/usr/bin/env python3
"""marketing_pins.py - generate Pinterest pin specs for every live wavebreak8 listing.

FREE, off-eBay, automatable traffic layer. Each pin targets the LIVE eBay listing URL
(https://www.ebay.com/itm/<itemId>); Pinterest auto-pulls the listing's primary image as
the pin image, so no image upload is needed. Pins are evergreen and compound over months.

Data-driven: reads listings.json (single source of truth) so titles/prices/itemIds stay in
sync - re-run any time a listing changes. Marketing copy (hook/description/hashtags/board)
lives in COPY, keyed by listing key.

Output: docs/marketing/pinterest_pins.md - a ready-to-post spec per listing.

NOTE: creating the Pinterest account + posting are OWNER actions (public publishing). This
script only PREPARES content. A later marketing_pins_post.py could push via the Pinterest API
once the owner connects an account and approves a cadence. NO em dashes anywhere (project rule).

    python marketing_pins.py
"""
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
LISTINGS = ROOT / "listings.json"
OUT = ROOT / "docs" / "marketing" / "pinterest_pins.md"

# per-listing marketing copy. hook = pin title (<=100 char, keep punchy). desc = keyword-rich
# benefit + soft CTA. tags = niche hashtags (Pinterest allows a handful; keep relevant).
# board = suggested Pinterest board to file the pin under.
COPY = {
    "pro-dive-kit": {
        "hook": "Adult Snorkel Set with GoPro Mount + Anti-Fog Dive Mask",
        "desc": "Complete snorkel and dive kit: anti-fog tempered mask, dry-top snorkel, GoPro mount and a mesh carry bag. Everything you need for reef days and clear underwater video.",
        "tags": ["#snorkeling", "#scubadiving", "#snorkelset", "#divemask", "#gopro", "#oceanlife"],
        "board": "Snorkel and Dive Gear",
    },
    "snorkel-care-kit": {
        "hook": "Snorkel Care Kit: Anti-Fog + Mouthpiece + Strap Keeper",
        "desc": "Keep your mask crystal clear and your snorkel comfy. Anti-fog spray, a soft silicone replacement mouthpiece and a strap keeper in one small kit. The dive-day essentials nobody remembers to pack.",
        "tags": ["#snorkeling", "#scubadiving", "#divegear", "#maskdefog", "#snorkel"],
        "board": "Snorkel and Dive Gear",
    },
    "kids-snorkel-set": {
        "hook": "Kids Snorkel Set: Anti-Fog Mask, Dry Snorkel, 4 Colors",
        "desc": "A snorkel set sized for kids: easy-seal anti-fog mask, dry-top snorkel and swim goggles in four bright colors. Safer, clearer first snorkel adventures.",
        "tags": ["#kidssnorkel", "#familytravel", "#beachkids", "#snorkeling", "#poolday"],
        "board": "Family Beach and Pool",
    },
    "family-bundle": {
        "hook": "Family Snorkel Bundle: Adult + Kids Masks with GoPro Mount",
        "desc": "One bundle for the whole family: matched adult and kids snorkel sets with anti-fog masks, dry snorkels and a GoPro mount. Pick your color combo and hit the water together.",
        "tags": ["#familysnorkeling", "#familytravel", "#snorkelset", "#beachvacation", "#oceanadventure"],
        "board": "Family Beach and Pool",
    },
    # v3 ENDED 2026-08-02 and its entry was REPLACED by v4 rather than kept, so a dead
    # listing's copy cannot be posted by mistake. v3 died on a broken BOM (floating pouch
    # DEAD under US ship-to, cash/card pouch lost the photographed Pink and went $3.32 to
    # $7.12), which is the same silent-rot class as the neck fan.
    "beach-dry-set-v4": {
        "hook": "Beach Dry Set: Roll-Top Dry Bag + Floating Pouch + Waist Pack",
        "desc": "Keep the sand and surf out of your stuff. A roll-top dry bag in 6L, 12L or 24L, a floating waterproof phone pouch and a PVC waist pack for the small stuff. Pick your size at checkout.",
        "tags": ["#drybag", "#beachessentials", "#waterproof", "#kayaking", "#boatlife", "#beachday"],
        "board": "Dry Bags and Water Carry",
    },
    "dive-nav-kit": {
        "hook": "Scuba Navigation Kit: Wrist Compass + Slate + Coil Lanyard",
        "desc": "Navigate and take notes underwater. Luminous wrist compass, a write-on dive slate with pencil and a quick-release coil lanyard. Built for divers who plan their dives.",
        "tags": ["#scubadiving", "#divegear", "#underwaternavigation", "#scuba", "#diving"],
        "board": "Snorkel and Dive Gear",
    },
    "cruise-kit": {
        "hook": "Cruise Essentials Kit: Floating Pouch, Cabin Hooks, RFID Wallet",
        "desc": "Everything a cruiser forgets to pack: floating waterproof phone pouch, magnetic cabin hooks, RFID passport wallet, lanyard and a badge reel. One kit, whole cruise sorted.",
        "tags": ["#cruise", "#cruisetips", "#cruiseessentials", "#travelgear", "#cruiselife", "#caribbean"],
        "board": "Cruise and Travel",
    },
    "pool-swim-kit": {
        "hook": "Swim Training Kit: Anti-Fog Goggles, Cap, Ear Plugs, Nose Clip",
        "desc": "Lap-swim ready year round. Anti-fog mirrored goggles, silicone swim cap, ear plugs, nose clip and a quick-dry mesh bag. Indoor pool or open water.",
        "tags": ["#swimming", "#lapswimming", "#swimtraining", "#triathlon", "#poolworkout", "#swimgear"],
        "board": "Swim Training",
    },
    "adventure-drybag-kit": {
        "hook": "Dry Bag Set: 20L + 5 Nesting Bags + Floating Phone Pouch",
        "desc": "Keep every layer of gear dry. A heavy-duty 20L roll-top, a 5-piece nesting dry bag set (2 to 20L) and an IPX8 floating phone pouch. Kayak, fishing, camping and rafting.",
        "tags": ["#drybag", "#kayaking", "#camping", "#fishinggear", "#outdoors", "#waterproof"],
        "board": "Dry Bags and Water Carry",
    },
    "swim-buoy-kit": {
        "hook": "Open Water Swim Buoy: Hi-Vis Tow Float + Phone Pouch + Whistle",
        "desc": "Be seen, stay safe. A hi-vis orange tow float with dry storage and waist belt, a floating phone pouch and an emergency whistle. Open-water swimming and triathlon safety.",
        "tags": ["#openwaterswimming", "#triathlon", "#swimsafety", "#towfloat", "#wildswimming", "#swimming"],
        "board": "Swim Training",
    },
    "dive-light-kit": {
        "hook": "Scuba Dive Light Kit: IP68 100M Torch + Backup Safety Strobe",
        "desc": "Honest specs, real safety. An IP68 100M rechargeable dive torch (battery included) plus a water-activated clip-on marker strobe. Night, wreck and spearfishing dives.",
        "tags": ["#scubadiving", "#divelight", "#nightdiving", "#spearfishing", "#divegear", "#scuba"],
        "board": "Snorkel and Dive Gear",
    },
    "kayak-deck-bag-kit": {
        "hook": "Kayak Deck Bag: Bungee-Mount Mesh Storage + Floating Phone Pouch",
        "desc": "Keep gear on deck and your phone dry. A bungee-mount mesh deck bag that fits any kayak or SUP, plus a floating waterproof phone pouch. Snacks, keys and sunglasses within reach.",
        "tags": ["#kayaking", "#paddleboarding", "#sup", "#kayakfishing", "#paddling", "#watersports"],
        "board": "Dry Bags and Water Carry",
    },
    "scuba-mesh-gear-bag-kit": {
        "hook": "Scuba Gear Bag Kit: Mesh Dive Duffle + Phone Pouch + Anti-Fog",
        "desc": "Haul all your wet gear in one drains-and-dries mesh duffle, keep your phone dry in a floating pouch, and defog your mask for the first descent. Scuba, snorkel and freedive ready.",
        "tags": ["#scubadiving", "#divegear", "#gearbag", "#snorkeling", "#diving", "#scuba"],
        "board": "Snorkel and Dive Gear",
    },
    # THE THREE BELOW WERE MISSING UNTIL 2026-09-17, and the generator SKIPS a listing with no
    # COPY entry SILENTLY, so the sheet looked complete while three live kits were absent from it.
    # The count printed on every run is the check: it must equal the number of live listings.
    "surf-changing-mat-kit": {
        "hook": "Surf Changing Mat: Waterproof-Lined 70cm Mat + Carry Bag",
        "desc": "Change out of a wetsuit without sand or a wet car seat. A 70cm waterproof-LINED mat to stand on, a drawstring bag that holds the dripping suit, and a floating phone pouch. Surf, open water and dive days.",
        "tags": ["#surfing", "#openwaterswimming", "#wetsuit", "#surflife", "#beachday", "#wildswimming"],
        "board": "Dry Bags and Water Carry",
    },
    # HONESTY BAR, and it is the whole product here: the bag is an UNPADDED polyester sleeve and
    # the listing says so on its hero image and in bullet 1. DO NOT add "padded" to this copy,
    # and do not imply airline-grade protection. Same bar as the listing's own guard_copy().
    "ski-snowboard-travel-kit": {
        "hook": "Ski and Snowboard Travel Bag: Unpadded Polyester Sleeve",
        "desc": "Move your skis or board from car to mountain. An unpadded polyester travel sleeve with straps to cinch it down. We say unpadded because it is: this carries your gear, it does not armour it.",
        "tags": ["#skitravel", "#snowboarding", "#skitrip", "#wintertravel", "#snowsports", "#skigear"],
        "board": "Snow Travel and Gear",
    },
    # HONESTY BAR: the piece count is FOUR and must never grow. No sheath, no lanyard, and never
    # "rustproof". fishing_tool_kit_apply.py carries a guard_copy() that hard-fails the build if
    # any of those appear, and this copy has to clear the same line.
    "fishing-tool-kit": {
        "hook": "Fishing Tool Kit: 4 Real Tools, No Padded Piece Count",
        "desc": "The hand-tool layer your tackle box is missing: stainless corrosion-resistant pliers, a fish gripper, braid scissors and a zinger. Four real tools. No padded piece count, no sheath and no lanyard promised.",
        "tags": ["#fishing", "#angling", "#fishinggear", "#tacklebox", "#fishingtools", "#bankfishing"],
        "board": "Fishing and Angling",
    },
    # kayak-seat-kit ENDED 2026-09-22 (docs/listings/KITS.md) and its entry was removed on
    # 2026-09-26, same rule as v3 above: a dead listing's copy cannot be posted by mistake.
    # HONESTY BAR, same as fishing_pliers_apply.py's guard_copy(): the claim is "corrosion
    # resistant", NEVER rustproof, and no steel grade is named because nothing documents one.
    # Black ships; the same tool also comes in red and blue.
    "fishing-pliers": {
        "hook": "Stainless Fishing Pliers: Split Ring, Hook Remover, Braid Cutter",
        "desc": "One pocket tool for the three jobs your hands should not do: opening a split ring, backing a hook out, and cutting braid that clippers only chew. Stainless and corrosion resistant. Rinse it after saltwater and it keeps going.",
        "tags": ["#fishing", "#angling", "#fishinggear", "#fishingtools", "#bassfishing", "#saltwaterfishing"],
        "board": "Fishing and Angling",
    },
    # THE EIGHT SINGLES BELOW, added 2026-09-26. Each line is held to its record's
    # listingCopy._honestyNote in product data/kits/<file>.json; read that note before editing.
    # Ivory, never white; no height, no "fits all remotes"; remotes not included.
    "remote-organizer-4": {
        "hook": "Remote Control Holder: 4 Compartment Ivory Desk Organizer",
        "desc": "Stop losing remotes in the couch. An ivory plastic stand with four compartments that keeps your remotes together on the coffee table or nightstand. Remotes not included.",
        "tags": ["#homeorganization", "#livingroom", "#tidyhome", "#organizationideas", "#remotecontrolholder"],
        "board": "Home Organization",
    },
    # No size, no load rating, no "no marks", no "waterproof". Smooth walls only.
    "mop-holder-6": {
        "hook": "Mop and Broom Holder, 6 Pack: No Drill Wall Mount Clips",
        "desc": "Get mops and brooms off the floor without drilling. Six self-adhesive gripper clips, white on clear pads, for smooth walls in a closet or laundry room. Mop and broom not included.",
        "tags": ["#cleaningcloset", "#laundryroom", "#homeorganization", "#rentalfriendly", "#organizationideas"],
        "board": "Home Organization",
    },
    # The 1 m drop, not the floor-length curtain in the supplier's photos. No UL, waterproof,
    # brightness or timer claim.
    "curtain-lights-100": {
        "hook": "100 LED Curtain Fairy Lights: Warm White, USB, Remote, 8 Modes",
        "desc": "The short size for a window or a wall: 9.8 x 3.3 ft, a 1 m (3.3 ft) drop, 100 warm white LEDs, USB powered, with a remote and 8 modes. Bedroom, dorm or holiday decorating. Remote battery and USB adapter not included.",
        "tags": ["#fairylights", "#bedroomdecor", "#dormdecor", "#christmasdecor", "#cozyhome"],
        "board": "Cozy Home and Holiday Decor",
    },
    # "Micro" on the lid means low profile mini (11 x 10 mm), not Micro2 or Micro3. No puller,
    # no fits-all, no certification.
    "fuse-kit-300": {
        "hook": "300 Car Blade Fuse Assortment: 2A to 40A in a Labeled Case",
        "desc": "A spare for the fuse that just blew. 160 mini, 90 standard and 50 low profile mini blade fuses (11 x 10 mm, not Micro2 or Micro3), 2A to 40A, in one labeled case. Check which size your fuse box takes first.",
        "tags": ["#carmaintenance", "#diycar", "#carcare", "#roadtrip", "#autorepair"],
        "board": "Car Organization and Care",
    },
    # No material, no car make or model, no "fits all", and NOT a phone holder.
    "car_seat_gap_filler_2pc_black": {
        "hook": "Car Seat Gap Filler, 2 Pack: Keep Keys and Coins Out of the Gap",
        "desc": "Two black strips that fill the gap between the front seats and the center console, so coins, keys, cards and a phone stop falling through. 40.9 cm (16.1 in) long. Not a phone holder.",
        "tags": ["#carorganization", "#caraccessories", "#carhacks", "#roadtrip", "#caressentials"],
        "board": "Car Organization and Care",
    },
    # No pest, warmth, cold or sound claim, no soundproofing. Size from the supplier's chart only.
    "door_draft_stopper_36in_black": {
        "hook": "Under Door Draft Stopper, 36.6 in: Slides Under, Covers Both Sides",
        "desc": "One black fabric covered stopper that slides under the door and covers the gap from both sides. 93 cm (36.6 in) long, two tubes of 2.8 cm (1.1 in). Measure your door and the gap before you order.",
        "tags": ["#cozyhome", "#homehacks", "#apartmentliving", "#fallhome", "#winterhome"],
        "board": "Cozy Home and Holiday Decor",
    },
    # No brand, no Germany or German steel, no salon or professional claim, no sterilisation,
    # no rust proofing. 18 tools, green case.
    "manicure_set_18pc_green": {
        "hook": "18 Piece Manicure and Pedicure Set in a Green Case",
        "desc": "Eighteen stainless steel nail tools in one green case with elastic straps, so the clippers and the rest stop getting lost in a drawer. Easy to gift, easy to pack.",
        "tags": ["#selfcare", "#nailcare", "#manicure", "#giftideas", "#stockingstuffers"],
        "board": "Self Care and Gift Ideas",
    },
    # No metal named, no slot named fine or coarse, no angle guide, no "every knife". Not electric.
    "knife_sharpener_4stage_red": {
        "hook": "4 Stage Kitchen Knife Sharpener: Handheld with a Non Slip Base",
        "desc": "A dull knife is a few strokes away from cutting again. One hand-held sharpener, red and black, with four slots and an anti-slip base. Not an electric sharpener.",
        "tags": ["#kitchentools", "#kitchenessentials", "#homecook", "#kitchengadgets", "#cookingtips"],
        "board": "Kitchen Tools",
    },
    "tool_roll_14pocket_black": {
        "hook": "14 Pocket Wrench Roll: Roll Up Tool Storage, Tools Not Included",
        "desc": "An empty roll for your own wrenches: 14 pockets printed with sizes 8 to 24 mm, rolls up for the toolbox or the truck, two hanging holes. Black with red trim. Tools not included.",
        "tags": ["#toolstorage", "#garageorganization", "#diytools", "#mechanic", "#toolbox"],
        "board": "Car Organization and Care",
    },
    "windshield_wand_4pad_blue": {
        "hook": "Windshield Cleaning Wand with 4 Pads: Reach the Inside Glass",
        "desc": "Reach the inside of the windshield from the driver's seat. One long-handled wand and 4 slip-on pads (1 fitted, 3 spare), blue. A hand tool: no cleaning spray is included.",
        "tags": ["#carcleaning", "#carcare", "#cardetailing", "#carhacks", "#caressentials"],
        "board": "Car Organization and Care",
    },
    "bike_mirror_2pack_black": {
        "hook": "Bike Handlebar Mirror, 2 Pack: Bendable Arm, Clamp On",
        "desc": "See behind you without turning around. Two round mirrors on bendable arms that clamp onto the handlebar, with 4 rubber strips and 2 ring shims in the box. Check the clamp against your handlebar before you ride.",
        "tags": ["#cycling", "#bikeaccessories", "#bikecommute", "#cyclinglife", "#bikesafety"],
        "board": "Bike and Cycling",
    },
    "nail_liner_brush_5pc_pink": {
        "hook": "5 Nail Art Liner Brushes: Fine Lines and Detail, Pink",
        "desc": "Five fine liner brushes for stripes, outlines and small detail on nails, short tips to long. Pink plastic handles. Brushes only: no polish, gel or lamp.",
        "tags": ["#nailart", "#naildesign", "#nailsathome", "#diynails", "#nailbrushes"],
        "board": "Self Care and Gift Ideas",
    },
}


# The owner's call, 2026-09-26: no new pins point at the 16 frozen kits until the kit read on
# 2026-10-16, so pin traffic cannot muddy that read. The keys and the end date come from the
# charter freeze, one home, so this hold ends when the freeze does.
KIT_FREEZE = "kits-2026-10-16"


def held_keys(today=None):
    """The listing keys no new pin may point at today. Empty once the kit freeze has ended."""
    import charter
    until = charter.freeze_until(KIT_FREEZE)
    day = today or date.today()
    if until is None or day > until:
        return set()
    fz = next(f for f in charter.load()["freezes"] if f["id"] == KIT_FREEZE)
    return set(fz["keys"])


def check_coverage(live):
    """Hard-fail on a live listing with no COPY entry, and on a COPY key that is not live.

    WHY THIS EXISTS: the generator used to SKIP a listing with no COPY entry SILENTLY, so the
    sheet looked complete while three live kits were absent from it (found 2026-09-17). A
    printed count nobody checks is not a check. This makes the gap an error instead.

    The reverse direction matters too: a COPY key with no live listing is a pin that would
    point at an ENDED item (the beach-dry-set-v3 shape), so it is reported as well.
    """
    live_keys = {x["key"] for x in live}
    missing = sorted(live_keys - set(COPY))
    stale = sorted(set(COPY) - live_keys)
    if missing:
        print("ERROR: live listing(s) with NO COPY entry, so their pins cannot be generated:")
        for k in missing:
            print(f"  {k}")
        print("Add a COPY entry for each (hook / desc / tags / board), then re-run.")
    if stale:
        print("ERROR: COPY key(s) that are NOT live listings, so their pins would point at a "
              "dead item:")
        for k in stale:
            print(f"  {k}")
        print("Remove or rename each, then re-run.")
    if missing or stale:
        sys.exit(1)


def main():
    data = json.loads(LISTINGS.read_text(encoding="utf-8"))
    live = [x for x in data["listings"]]
    check_coverage(live)
    held = held_keys()
    held_live = [x["key"] for x in live if x["key"] in held]
    live = [x for x in live if x["key"] not in held]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Pinterest pin specs - wavebreak8",
        "",
        "Generated by `marketing_pins.py` from listings.json. FREE, evergreen, off-eBay traffic.",
        "Each pin links to the live eBay listing (Pinterest auto-pulls the listing image).",
        "Owner posts (public publishing = owner action). Suggested cadence: 2 to 3 pins/day,",
        "spread across boards, so it looks organic and does not spike. No em dashes (project rule).",
        "",
        "| # | Listing | Pin title (hook) | Board | Destination URL |",
        "|---|---------|------------------|-------|-----------------|",
    ]
    for i, lst in enumerate(live, 1):
        key = lst["key"]
        c = COPY[key]
        url = f"https://www.ebay.com/itm/{lst['itemId']}"
        lines.append(f"| {i} | {key} | {c['hook']} | {c['board']} | {url} |")

    lines += ["", "---", "", "## HAND POSTING ORDER (owner, 2026-09-27): 2 to 3 a day", ""]
    lines += [
        "**BY HAND, BY THE OWNER, FROM 2026-09-27.** The owner reversed the 2026-09-26 wait for",
        "Standard access. The first ten pins are the registered photo test `pin-photo-2026-09`",
        "(product data/brand_ab.json), in this order so neither arm gets the earlier days. Each",
        "image is `kit images/pins/<listing>__<arm>.png`; board, link, title and description are",
        "in the full pin copy below. After each post, the pin's link goes into",
        "docs/marketing/pinterest_posted.json. When the tenth posts, set the test's readAfter.",
        "",
    ]
    try:
        from marketing_pins_post import PHOTO_TEST
    except Exception:                                        # noqa: BLE001
        PHOTO_TEST = []
    for n, (key, arm) in enumerate(PHOTO_TEST, 1):
        if key in COPY:
            lines.append(f"{n}. `{key}__{arm}.png` to {COPY[key]['board']}: {COPY[key]['hook']}")
    lines += ["", "Then the singles without a test pin, one pin each, from the full copy below.", "",
              "## POST THESE NEXT", ""]
    first = [k for k in ("car_seat_gap_filler_2pc_black", "door_draft_stopper_36in_black",
                         "manicure_set_18pc_green", "knife_sharpener_4stage_red") if k in COPY]
    for n, key in enumerate(first, 1):
        lst = next((x for x in live if x["key"] == key), None)
        if not lst:
            continue
        c = COPY[key]
        url = f"https://www.ebay.com/itm/{lst['itemId']}"
        lines += [
            f"### Pin {n}: {c['hook']}",
            f"- **Board:** {c['board']}",
            f"- **Destination URL:** {url}",
            f"- **Description:** {c['desc']}",
            f"- **Tags:** {' '.join(c['tags'])}",
            "",
        ]

    lines += ["", "---", "", "## Full pin copy (ready to paste)", ""]
    for lst in live:
        key = lst["key"]
        c = COPY[key]
        url = f"https://www.ebay.com/itm/{lst['itemId']}"
        price = lst["tiers"][0]["price"]
        lines += [
            f"### {c['hook']}",
            f"- **Listing:** {key} (item {lst['itemId']}, ${price})",
            f"- **Board:** {c['board']}",
            f"- **Link:** {url}",
            f"- **Description:** {c['desc']}",
            f"- **Tags:** {' '.join(c['tags'])}",
            "",
        ]
    lines += [
        "## Notes",
        f"- HELD, {len(held_live)} kit listing(s) left off this sheet until the kit freeze ends"
        f" ({KIT_FREEZE}): no new pin points at a frozen kit before the 2026-10-16 read"
        " (owner, 2026-09-26). Pins already live stay up. Re-run after the freeze ends and"
        " they come back.",
        "- EVERY live listing must have a COPY entry. The generator SKIPS a listing that has none,",
        "  silently, so the printed pin count is the check: it must equal the number of live",
        "  listings. THREE kits were missing from this sheet until 2026-09-17 for exactly that",
        "  reason, and one of its rows pointed at an ENDED listing.",
        "- Rotate boards so no single board floods. Re-pin evergreen seasonal kits ahead of season",
        "  (cruise + pool swim into winter; snorkel + beach into spring/summer).",
        "- FIVE MORE BOARDS ARE NEW (2026-09-26) FOR THE SINGLES AND MUST EXIST BEFORE THEIR PINS",
        "  CAN POST: \"Home Organization\", \"Cozy Home and Holiday Decor\", \"Car Organization and",
        "  Care\", \"Kitchen Tools\" and \"Self Care and Gift Ideas\".",
        "- TWO BOARDS ARE NEW AND MUST EXIST BEFORE THOSE PINS CAN POST: \"Snow Travel and Gear\"",
        "  (ski kit) and \"Fishing and Angling\" (fishing kit). An empty board_id in the BOARDS dict",
        "  of marketing_pins_post.py means that board's pins are SKIPPED, not failed.",
        "- HONESTY BAR APPLIES TO PIN COPY EXACTLY AS IT DOES TO THE LISTINGS. The ski sleeve is",
        "  unpadded and this copy says so. The fishing kit is 4 pieces with no sheath and no",
        "  lanyard. Do not soften either to make a better hook.",
        "- READ BEFORE POSTING, about the 2026-10-16 read: a pin visitor lands on the listing page",
        "  and COUNTS AS A VIEW. The read's primary metric is CTR (search impressions to clicks),",
        "  which Pinterest does not touch, but VIEWS AND SALES become joint between the delivery",
        "  change and this channel. Record the first post date so the split can be bounded.",
        "- marketing_pins_post.py pushes these via the Pinterest API once an account is connected",
        "  (owner approves the cadence first). It is dry-run by default.",
    ]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT}  ({len(live)} pins, one per live listing; {len(held_live)} kit(s) held"
          f" until the {KIT_FREEZE} freeze ends)")


if __name__ == "__main__":
    main()
