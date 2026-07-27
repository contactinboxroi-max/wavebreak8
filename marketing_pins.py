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
    "beach-dry-set-v3": {
        "hook": "Beach Dry Set: 12L Dry Bag + Floating Phone Pouch + Card Pouch",
        "desc": "Keep the sand and surf out of your stuff. A 12L roll-top dry bag, a floating waterproof phone pouch and a cash and card pouch. Beach, boat and kayak ready.",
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
    # scuba-mesh-gear-bag-kit added here when it goes live (draft as of 2026-07-27).
    "scuba-mesh-gear-bag-kit": {
        "hook": "Scuba Gear Bag Kit: Mesh Dive Duffle + Phone Pouch + Anti-Fog",
        "desc": "Haul all your wet gear in one drains-and-dries mesh duffle, keep your phone dry in a floating pouch, and defog your mask for the first descent. Scuba, snorkel and freedive ready.",
        "tags": ["#scubadiving", "#divegear", "#gearbag", "#snorkeling", "#diving", "#scuba"],
        "board": "Snorkel and Dive Gear",
    },
}


def main():
    data = json.loads(LISTINGS.read_text(encoding="utf-8"))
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
    live = [x for x in data["listings"]]
    for i, lst in enumerate(live, 1):
        key = lst["key"]
        c = COPY.get(key)
        if not c:
            continue
        url = f"https://www.ebay.com/itm/{lst['itemId']}"
        lines.append(f"| {i} | {key} | {c['hook']} | {c['board']} | {url} |")

    lines += ["", "---", "", "## Full pin copy (ready to paste)", ""]
    for lst in live:
        key = lst["key"]
        c = COPY.get(key)
        if not c:
            continue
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
        "- Draft listings (e.g. scuba-mesh-gear-bag-kit) have copy staged here but NO live URL",
        "  until published. Skip posting those until they go live.",
        "- Rotate boards so no single board floods. Re-pin evergreen seasonal kits ahead of season",
        "  (cruise + pool swim into winter; snorkel + beach into spring/summer).",
        "- When a Pinterest account is connected, marketing_pins_post.py can push these via API on a",
        "  schedule (owner approves the cadence first).",
    ]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT}  ({sum(1 for l in live if l['key'] in COPY)} pins)")


if __name__ == "__main__":
    main()
