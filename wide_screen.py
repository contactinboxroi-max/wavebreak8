#!/usr/bin/env python3
"""wide_screen.py - does US-stocked supply that clears cost exist OUTSIDE our niche?

WHY THIS EXISTS (2026-09-23). The owner asked whether to build our own Spocket/Doba-style
system. That system is worth building only if supply that clears cost exists, and every screen
so far (three AliExpress, one CJ) was inside the snorkel/beach niche. This screen widens to
about 200 product types. The build/stop rule was committed BEFORE it ran (docs/lanes.md,
"WIDE SCREEN, PRE-REGISTERED"); this file applies that rule and nothing else.

THREE STAGES, CHEAPEST FIRST
  A. eBay asking price: ONE Browse search per lane, lane title filter, median asking price.
  B. CJ US stock: `cj_screen.screen_lane` (one-word search, lane filter, ROUTED lane match,
     per-variant US stock, US-to-US freight). It is handed the asking median x STAGE_B_SLACK so
     it detail-reads a little above the gate: the asking median is not the selling median, and a
     product rejected here never reaches the stage that measures the real price.
  C. eBay sales read (`lane_deep.read_lane`, n=30) ONLY for lanes with a CJ candidate, then the
     pre-registered rule: 20% at the selling median (5+ selling listings needed), net above $0 at
     the top seller's price, in season, 20+ US units. Survivors still get a by-eye check that the
     CJ product IS the product the lane sells (the hammock trap), which this file cannot do.

ROUTING: stage B's lane match is `route.ask("junk-filter")` with a completeness check, same as
cj_screen. Nothing else is routed: search and stock are data, margin is `money`.

    python wide_screen.py                  # all lanes, writes product data/wide_screen.json
    python wide_screen.py --lanes yoga-mat dash-cam
"""
import argparse
import datetime as dt
import json
import statistics as st
from pathlib import Path

import cj_screen as C
import competitor_scout as CS
import lane_deep as LD
import lane_screen as LS
import list as L

OUT = Path(__file__).parent / "product data" / "wide_screen.json"
STAGE_B_SLACK = 1.25
MIN_SELLING = 5
MIN_US_UNITS = 20
IN_SEASON = {"all", "autumn", "winter", "holiday"}

# key: (eBay query, CJ one-word keywords, must-contain any of, must-not-contain, season)
LANES = {
    # home and organisation
    "drawer-organizer": ("drawer organizer tray", ["drawer"], ("drawer organizer", "drawer divider"), (), "all"),
    "closet-organizer": ("hanging closet organizer shelves", ["closet"], ("closet organizer", "hanging organizer", "hanging shelf"), (), "all"),
    "shoe-rack": ("shoe rack organizer", ["shoe"], ("shoe rack", "shoe organizer", "shoe shelf"), (), "all"),
    "over-door-hooks": ("over the door hooks", ["hooks"], ("hook",), ("fishing", "crochet"), "all"),
    "vacuum-storage-bags": ("vacuum storage bags", ["vacuum"], ("vacuum storage", "vacuum bag", "space saver"), ("vacuum cleaner",), "all"),
    "under-bed-storage": ("under bed storage bag", ["underbed", "storage"], ("under bed", "underbed"), (), "all"),
    "cable-management-box": ("cable management box", ["cable"], ("cable management", "cable organizer", "cord organizer", "cable box"), (), "all"),
    "adhesive-hooks": ("adhesive wall hooks", ["adhesive"], ("hook",), ("fishing",), "all"),
    "lazy-susan": ("lazy susan turntable", ["turntable"], ("lazy susan", "turntable"), ("record",), "all"),
    "spice-rack": ("spice rack organizer", ["spice"], ("spice rack", "spice organizer"), (), "all"),
    "pantry-bins": ("clear pantry storage bins", ["bins"], ("bin",), (), "all"),
    "jewelry-organizer": ("jewelry organizer box", ["jewelry"], ("jewelry box", "jewelry organizer", "jewelry case"), (), "all"),
    "makeup-organizer": ("makeup organizer acrylic", ["makeup"], ("makeup organizer", "cosmetic organizer"), (), "all"),
    "laundry-hamper": ("collapsible laundry hamper", ["hamper", "laundry"], ("hamper", "laundry basket"), (), "all"),
    "towel-rack": ("over door towel rack", ["towel"], ("towel rack", "towel bar", "towel holder"), (), "all"),
    "shower-caddy": ("shower caddy organizer", ["caddy", "shower"], ("shower caddy", "shower shelf", "shower organizer"), (), "all"),
    "key-holder": ("wall key holder", ["key"], ("key holder", "key rack", "key hook"), (), "all"),
    "coat-rack": ("wall mounted coat rack", ["coat"], ("coat rack", "coat hook"), (), "all"),
    "storage-basket": ("woven storage basket", ["basket"], ("basket",), ("bike", "fishing", "basketball"), "all"),
    "blackout-curtains": ("blackout curtains", ["curtain", "curtains"], ("curtain",), ("shower curtain",), "all"),
    "shower-curtain": ("shower curtain liner", ["curtain"], ("shower curtain",), (), "all"),
    # kitchen
    "silicone-utensils": ("silicone cooking utensil set", ["utensil"], ("utensil",), (), "all"),
    "knife-sharpener": ("kitchen knife sharpener", ["sharpener"], ("sharpener",), ("pencil",), "all"),
    "garlic-press": ("garlic press", ["garlic"], ("garlic press", "garlic crusher"), (), "all"),
    "vegetable-chopper": ("vegetable chopper dicer", ["chopper", "dicer"], ("chopper", "dicer"), (), "all"),
    "mandoline-slicer": ("mandoline slicer", ["mandoline", "slicer"], ("mandoline",), (), "all"),
    "food-containers": ("glass food storage containers", ["container"], ("food storage", "container"), (), "all"),
    "baking-mat": ("silicone baking mat", ["baking"], ("baking mat",), (), "all"),
    "measuring-cups": ("measuring cups and spoons set", ["measuring"], ("measuring cup", "measuring spoon"), (), "all"),
    "kitchen-scale": ("digital kitchen scale", ["scale"], ("kitchen scale", "food scale"), ("luggage", "bathroom"), "all"),
    "milk-frother": ("handheld milk frother", ["frother"], ("frother",), (), "all"),
    "french-press": ("french press coffee maker", ["french"], ("french press",), (), "all"),
    "coffee-dripper": ("pour over coffee dripper", ["dripper"], ("dripper", "pour over"), (), "all"),
    "ice-cube-tray": ("silicone ice cube tray", ["ice"], ("ice cube", "ice tray", "ice mold"), (), "all"),
    "oil-sprayer": ("oil sprayer bottle cooking", ["sprayer"], ("oil sprayer", "oil spray", "oil dispenser"), (), "all"),
    "can-opener": ("manual can opener", ["opener"], ("can opener",), ("bottle opener",), "all"),
    "cutting-board": ("bamboo cutting board", ["cutting"], ("cutting board",), (), "all"),
    "dish-rack": ("dish drying rack", ["dish"], ("dish rack", "dish drying", "drying rack"), (), "all"),
    "sink-caddy": ("kitchen sink caddy sponge holder", ["sponge", "sink"], ("sponge holder", "sink caddy", "sink organizer"), (), "all"),
    "bento-box": ("bento lunch box", ["bento"], ("bento", "lunch box"), (), "all"),
    "metal-straws": ("stainless steel straws", ["straws", "straw"], ("straw",), (), "all"),
    "air-fryer-liners": ("air fryer liners silicone", ["fryer"], ("air fryer liner", "air fryer paper", "air fryer basket liner"), (), "all"),
    "oven-mitts": ("silicone oven mitt", ["mitt", "mitts"], ("oven mitt", "pot holder"), (), "all"),
    # pet
    "poop-bags": ("dog poop bags", ["poop"], ("poop bag", "waste bag"), (), "all"),
    "pet-hair-remover": ("pet hair remover roller", ["remover"], ("hair remover", "lint roller", "fur remover"), (), "all"),
    "retractable-leash": ("retractable dog leash", ["leash"], ("leash",), ("paddle", "surf"), "all"),
    "dog-harness": ("no pull dog harness", ["harness"], ("harness",), ("safety harness", "climbing"), "all"),
    "cat-wand": ("cat feather wand toy", ["cat"], ("cat toy", "wand", "teaser"), (), "all"),
    "cat-scratcher": ("cardboard cat scratcher", ["scratcher"], ("scratcher", "scratching"), (), "all"),
    "slow-feeder": ("slow feeder dog bowl", ["bowl", "feeder"], ("slow feeder", "dog bowl", "pet bowl"), (), "all"),
    "pet-fountain": ("cat water fountain", ["fountain"], ("water fountain", "pet fountain", "cat fountain"), ("garden", "bird"), "all"),
    "dog-seat-cover": ("dog car seat cover", ["seat"], ("seat cover",), (), "all"),
    "grooming-glove": ("pet grooming glove", ["grooming"], ("grooming glove", "deshedding glove"), (), "all"),
    "dog-rope-toy": ("dog chew toy rope", ["chew"], ("chew toy", "rope toy", "dog toy"), (), "all"),
    "pet-bed": ("calming pet bed", ["bed"], ("pet bed", "dog bed", "cat bed"), (), "all"),
    "litter-mat": ("cat litter mat", ["litter"], ("litter mat",), (), "all"),
    "led-dog-collar": ("led dog collar", ["collar"], ("collar",), (), "all"),
    "pet-carrier": ("pet carrier bag", ["carrier"], ("pet carrier", "cat carrier", "dog carrier"), (), "all"),
    "bird-feeder": ("hanging bird feeder", ["feeder"], ("bird feeder",), (), "all"),
    "pet-nail-grinder": ("pet nail grinder", ["nail"], ("nail grinder", "nail clipper", "nail trimmer"), (), "all"),
    # car
    "car-phone-mount": ("car phone holder mount", ["holder"], ("phone holder", "phone mount"), (), "all"),
    "car-trash-can": ("car trash can", ["trash"], ("car trash", "car garbage", "trash can"), (), "all"),
    "seat-gap-filler": ("car seat gap filler", ["gap"], ("gap filler",), (), "all"),
    "backseat-organizer": ("backseat car organizer", ["backseat", "organizer"], ("backseat organizer", "car organizer", "seat back organizer"), (), "all"),
    "tire-gauge": ("digital tire pressure gauge", ["gauge"], ("tire pressure", "tire gauge"), (), "all"),
    "car-vacuum": ("handheld car vacuum", ["vacuum"], ("car vacuum", "handheld vacuum"), ("storage bag",), "all"),
    "ice-scraper": ("ice scraper snow brush", ["scraper"], ("ice scraper", "snow brush"), (), "winter"),
    "steering-wheel-cover": ("steering wheel cover", ["steering"], ("steering wheel cover",), (), "all"),
    "seat-cushion": ("car seat cushion memory foam", ["cushion"], ("seat cushion",), (), "all"),
    "trunk-organizer": ("car trunk organizer", ["trunk"], ("trunk organizer",), (), "all"),
    "cup-holder-expander": ("car cup holder expander", ["cup"], ("cup holder",), (), "all"),
    "dash-cam": ("dash cam front", ["dash"], ("dash cam", "dashcam"), (), "all"),
    "car-charger": ("usb car charger fast", ["charger"], ("car charger",), (), "all"),
    # tools
    "tape-measure": ("tape measure 25 ft", ["tape"], ("tape measure",), (), "all"),
    "stud-finder": ("stud finder wall scanner", ["stud"], ("stud finder",), (), "all"),
    "precision-screwdrivers": ("precision screwdriver set", ["screwdriver"], ("screwdriver",), (), "all"),
    "laser-level": ("laser level", ["laser"], ("laser level",), (), "all"),
    "magnetic-wristband": ("magnetic wristband tool holder", ["wristband"], ("magnetic wristband",), (), "all"),
    "tool-bag": ("tool bag organizer", ["tool"], ("tool bag", "tool organizer", "tool pouch"), (), "all"),
    "work-gloves": ("work gloves", ["gloves"], ("work glove",), (), "all"),
    "socket-set": ("socket wrench set", ["socket", "wrench"], ("socket set", "wrench set", "ratchet"), (), "all"),
    "zip-ties": ("cable zip ties", ["ties"], ("zip tie", "cable tie"), (), "all"),
    "hex-keys": ("allen wrench hex key set", ["hex", "allen"], ("hex key", "allen wrench", "allen key"), (), "all"),
    "glue-gun": ("hot glue gun", ["glue"], ("glue gun",), (), "all"),
    "multimeter": ("digital multimeter", ["multimeter"], ("multimeter",), (), "all"),
    "magnetic-pickup": ("telescoping magnetic pickup tool", ["pickup"], ("pickup tool", "magnetic pick"), (), "all"),
    "work-knee-pads": ("knee pads for work", ["knee"], ("knee pad",), (), "all"),
    "led-flashlight": ("rechargeable led flashlight", ["flashlight"], ("flashlight",), (), "all"),
    # garden
    "garden-kneeler": ("garden kneeler seat", ["kneeler"], ("kneeler",), (), "all"),
    "pruning-shears": ("pruning shears", ["pruning", "shears"], ("pruning shear", "pruner", "secateur"), (), "all"),
    "garden-gloves": ("gardening gloves", ["gardening"], ("garden glove", "gardening glove"), (), "all"),
    "plant-pots": ("plastic plant pots", ["planter", "pots"], ("plant pot", "planter", "flower pot"), (), "all"),
    "hose-nozzle": ("garden hose nozzle", ["nozzle"], ("hose nozzle", "spray nozzle"), (), "summer"),
    "solar-path-lights": ("solar pathway lights outdoor", ["solar"], ("solar",), (), "all"),
    "leaf-bags": ("reusable garden leaf bags", ["leaf"], ("leaf bag", "garden bag", "yard waste"), (), "autumn"),
    "grow-light": ("led grow light plant", ["grow"], ("grow light",), (), "winter"),
    # fitness
    "resistance-bands": ("resistance bands set", ["resistance"], ("resistance band",), (), "all"),
    "yoga-mat": ("yoga mat thick", ["yoga"], ("yoga mat",), (), "all"),
    "jump-rope": ("weighted jump rope", ["rope"], ("jump rope", "skipping rope"), (), "all"),
    "foam-roller": ("foam roller muscle", ["roller"], ("foam roller",), (), "all"),
    "ab-roller": ("ab roller wheel", ["wheel"], ("ab roller", "ab wheel"), (), "all"),
    "push-up-board": ("push up board", ["push"], ("push up",), (), "all"),
    "grip-strengthener": ("hand grip strengthener", ["grip", "gripper"], ("hand grip", "grip strength", "gripper"), ("fish", "pool"), "all"),
    "massage-gun": ("massage gun", ["massage"], ("massage gun",), (), "all"),
    "gym-bag": ("gym duffel bag", ["duffel", "gym"], ("gym bag", "duffel"), (), "all"),
    "motivational-bottle": ("motivational water bottle", ["bottle"], ("water bottle",), (), "all"),
    "shaker-bottle": ("protein shaker bottle", ["shaker"], ("shaker",), (), "all"),
    "lifting-straps": ("weight lifting straps", ["lifting"], ("lifting strap", "wrist strap"), (), "all"),
    "pull-up-bar": ("doorway pull up bar", ["pull"], ("pull up bar", "pullup bar", "chin up"), (), "all"),
    "ankle-weights": ("ankle weights", ["ankle"], ("ankle weight",), (), "all"),
    "yoga-block": ("yoga block", ["yoga"], ("yoga block",), (), "all"),
    "sweatband": ("sports headband sweatband", ["headband", "sweatband"], ("headband", "sweatband"), (), "all"),
    # office
    "laptop-stand": ("laptop stand adjustable", ["laptop"], ("laptop stand",), (), "all"),
    "monitor-riser": ("monitor stand riser", ["monitor"], ("monitor stand", "monitor riser"), (), "all"),
    "desk-organizer": ("desk organizer", ["desk"], ("desk organizer",), (), "all"),
    "desk-mat": ("large desk mat mouse pad", ["mouse"], ("mouse pad", "desk mat"), (), "all"),
    "wrist-rest": ("keyboard wrist rest", ["wrist"], ("wrist rest",), (), "all"),
    "phone-stand": ("phone stand for desk", ["stand"], ("phone stand", "phone holder"), ("car", "bike"), "all"),
    "cable-clips": ("cable clips adhesive", ["clips"], ("cable clip", "cord clip"), (), "all"),
    "dry-erase-board": ("dry erase board", ["whiteboard"], ("whiteboard", "dry erase"), (), "all"),
    "footrest": ("under desk footrest", ["footrest"], ("footrest", "foot rest"), (), "all"),
    "lumbar-pillow": ("lumbar support pillow office chair", ["lumbar"], ("lumbar",), (), "all"),
    "book-light": ("rechargeable book light", ["reading"], ("book light", "reading light"), (), "all"),
    "usb-hub": ("usb c hub", ["hub"], ("usb hub", "usb c hub"), (), "all"),
    # phone and tech
    "phone-ring-holder": ("phone ring holder", ["ring"], ("ring holder", "phone ring", "ring stand"), (), "all"),
    "selfie-tripod": ("selfie stick tripod", ["selfie", "tripod"], ("selfie stick", "tripod"), (), "all"),
    "ring-light": ("ring light with stand", ["ring"], ("ring light",), (), "all"),
    "charging-cable": ("usb c cable fast charging", ["cable"], ("charging cable", "usb c cable", "charger cable"), (), "all"),
    "wireless-charger": ("wireless charger pad", ["wireless"], ("wireless charger", "wireless charging"), (), "all"),
    "power-bank": ("portable power bank", ["power"], ("power bank",), (), "all"),
    "earbuds": ("wireless earbuds bluetooth", ["earbuds"], ("earbud",), (), "all"),
    "phone-lanyard": ("phone lanyard crossbody", ["lanyard"], ("lanyard",), (), "all"),
    "tablet-stand": ("tablet stand holder", ["tablet"], ("tablet stand", "tablet holder", "ipad stand"), (), "all"),
    "smart-plug": ("smart plug wifi", ["plug"], ("smart plug",), (), "all"),
    "led-strip": ("led strip lights", ["strip"], ("led strip", "strip light"), (), "all"),
    "night-light": ("plug in night light", ["night"], ("night light",), (), "all"),
    "fairy-lights": ("fairy string lights", ["fairy", "string"], ("fairy light", "string light"), (), "holiday"),
    # travel
    "passport-holder": ("passport holder wallet", ["passport"], ("passport",), (), "all"),
    "luggage-tags": ("luggage tags", ["tag", "tags"], ("luggage tag",), (), "all"),
    "travel-adapter": ("universal travel adapter", ["adapter"], ("travel adapter", "universal adapter"), (), "all"),
    "hanging-toiletry-bag": ("hanging toiletry bag", ["toiletry"], ("toiletry bag", "wash bag"), (), "all"),
    "sleep-mask": ("sleep eye mask", ["sleep"], ("sleep mask", "eye mask"), ("gel", "facial", "steam", "collagen"), "all"),
    "rfid-wallet": ("rfid blocking wallet", ["rfid", "wallet"], ("wallet",), (), "all"),
    "money-belt": ("money belt travel", ["money"], ("money belt", "hidden wallet"), (), "all"),
    "luggage-strap": ("luggage strap", ["strap"], ("luggage strap", "luggage belt"), (), "all"),
    "shoe-bags": ("travel shoe bags", ["shoe"], ("shoe bag",), (), "all"),
    "tech-organizer": ("travel electronics organizer", ["electronics"], ("electronics organizer", "cable organizer bag", "tech organizer"), (), "all"),
    # camping and outdoor
    "camping-lantern": ("led camping lantern", ["lantern"], ("lantern",), (), "all"),
    "mylar-blanket": ("emergency mylar blanket", ["emergency"], ("emergency blanket", "mylar", "thermal blanket"), (), "all"),
    "paracord": ("paracord bracelet", ["paracord"], ("paracord",), (), "all"),
    "fire-starter": ("ferro rod fire starter", ["fire"], ("fire starter", "ferro", "firestarter"), (), "all"),
    "filter-straw": ("water filter straw", ["filter"], ("water filter", "filter straw"), (), "all"),
    "camping-chair": ("folding camping chair", ["chair"], ("camping chair", "folding chair"), (), "all"),
    "sleeping-pad": ("inflatable sleeping pad", ["sleeping"], ("sleeping pad", "sleeping mat"), (), "all"),
    "carabiner": ("carabiner clip", ["carabiner"], ("carabiner",), (), "all"),
    "tactical-backpack": ("tactical backpack molle", ["tactical"], ("tactical backpack", "molle backpack"), (), "all"),
    "binoculars": ("binoculars compact", ["binoculars"], ("binocular",), (), "all"),
    "hiking-compass": ("hiking compass", ["compass"], ("compass",), (), "all"),
    "hand-warmer": ("reusable hand warmer", ["warmer"], ("hand warmer",), (), "winter"),
    "rain-poncho": ("rain poncho reusable", ["poncho"], ("poncho",), (), "all"),
    "insulated-tumbler": ("insulated tumbler with lid", ["tumbler"], ("tumbler",), (), "all"),
    # winter
    "beanie": ("winter beanie hat", ["beanie"], ("beanie",), (), "winter"),
    "neck-warmer": ("fleece neck warmer gaiter", ["neck"], ("neck warmer", "neck gaiter"), (), "winter"),
    "thermal-socks": ("thermal socks winter", ["thermal"], ("thermal sock", "wool sock", "warm sock"), (), "winter"),
    "earmuffs": ("ear muffs winter", ["earmuffs", "ear"], ("earmuff", "ear muff", "ear warmer"), (), "winter"),
    "draft-stopper": ("door draft stopper", ["draft"], ("draft stopper", "draft blocker", "door draft"), (), "winter"),
    "humidifier": ("cool mist humidifier", ["humidifier"], ("humidifier",), (), "winter"),
    "hot-water-bottle": ("hot water bottle with cover", ["hot"], ("hot water bottle",), (), "winter"),
    "wearable-blanket": ("wearable blanket hoodie", ["wearable"], ("wearable blanket", "blanket hoodie"), (), "winter"),
    "fleece-throw": ("fleece throw blanket", ["throw"], ("throw blanket", "fleece blanket"), (), "winter"),
    "slipper-socks": ("fuzzy slipper socks", ["fuzzy", "slipper"], ("slipper sock", "fuzzy sock"), (), "winter"),
    "balaclava": ("ski mask balaclava", ["balaclava"], ("balaclava",), (), "winter"),
    # holiday
    "christmas-ornaments": ("christmas ball ornaments set", ["ornament", "ornaments"], ("ornament",), (), "holiday"),
    "christmas-stocking": ("christmas stocking", ["stocking"], ("stocking",), ("compression",), "holiday"),
    "tree-skirt": ("christmas tree skirt", ["skirt"], ("tree skirt",), (), "holiday"),
    "christmas-lights": ("christmas lights outdoor", ["christmas"], ("christmas light",), (), "holiday"),
    "gift-bags": ("christmas gift bags", ["gift"], ("gift bag",), (), "holiday"),
    "gift-wrap-storage": ("gift wrap storage bag", ["wrapping", "wrap"], ("wrapping paper storage", "gift wrap storage", "wrap organizer"), (), "holiday"),
    "ornament-storage": ("ornament storage box", ["ornament"], ("ornament storage",), (), "holiday"),
    "halloween-decor": ("halloween skeleton decoration", ["halloween", "skeleton"], ("halloween",), (), "holiday"),
    "halloween-lights": ("halloween string lights", ["halloween"], ("halloween light", "halloween string"), (), "holiday"),
    "cookie-cutters": ("christmas cookie cutters", ["cookie"], ("cookie cutter",), (), "holiday"),
    "led-candles": ("flameless led candles", ["flameless", "candles"], ("flameless", "led candle"), (), "holiday"),
    "wreath-hanger": ("wreath hanger door", ["wreath"], ("wreath hanger",), (), "holiday"),
    "santa-hat": ("santa hat", ["santa"], ("santa hat",), (), "holiday"),
    # bathroom and cleaning
    "toilet-brush": ("toilet brush holder", ["toilet"], ("toilet brush",), (), "all"),
    "shower-head": ("high pressure shower head", ["shower"], ("shower head",), (), "all"),
    "drain-catcher": ("drain hair catcher", ["drain"], ("drain",), (), "all"),
    "bath-mat": ("memory foam bath mat", ["bath"], ("bath mat",), (), "all"),
    "microfiber-cloths": ("microfiber cleaning cloths", ["microfiber"], ("microfiber cloth", "cleaning cloth"), (), "all"),
    "drill-brush": ("drill brush attachment", ["drill"], ("drill brush",), (), "all"),
    "fabric-shaver": ("fabric shaver lint remover", ["lint", "shaver"], ("fabric shaver", "lint remover", "sweater shaver"), (), "all"),
    "squeegee": ("shower squeegee", ["squeegee"], ("squeegee",), (), "all"),
    "toothbrush-holder": ("toothbrush holder wall", ["toothbrush"], ("toothbrush holder",), (), "all"),
    "soap-dispenser": ("automatic soap dispenser", ["soap"], ("soap dispenser",), (), "all"),
    # crafts and decor
    "diamond-painting": ("diamond painting kit", ["diamond"], ("diamond painting",), (), "all"),
    "sewing-kit": ("sewing kit", ["sewing"], ("sewing kit",), (), "all"),
    "washi-tape": ("washi tape set", ["washi"], ("washi",), (), "all"),
    "paint-brushes": ("paint brush set artist", ["brushes", "brush"], ("paint brush",), (), "all"),
    "puzzle-mat": ("puzzle mat roll up", ["puzzle"], ("puzzle mat", "puzzle board"), (), "all"),
    "fidget-toys": ("fidget toys pack", ["fidget"], ("fidget",), (), "all"),
    "picture-frame": ("picture frame 8x10", ["frame"], ("picture frame", "photo frame"), (), "all"),
    "wall-clock": ("modern wall clock", ["clock"], ("wall clock",), (), "all"),
    "pillow-covers": ("throw pillow covers 18x18", ["pillow"], ("pillow cover",), (), "all"),
    "artificial-plants": ("artificial plants indoor", ["artificial"], ("artificial plant", "fake plant"), (), "all"),
    "motion-light": ("motion sensor closet light", ["motion"], ("motion sensor light", "motion light"), (), "all"),
    # sports
    "bike-phone-mount": ("bike phone mount", ["bike"], ("bike phone", "bicycle phone", "handlebar phone"), (), "all"),
    "bike-lights": ("bike light set rechargeable", ["bike", "bicycle"], ("bike light", "bicycle light"), (), "all"),
    "pickleball-paddles": ("pickleball paddle set", ["pickleball"], ("pickleball",), (), "all"),
    "ball-pump": ("ball pump with needles", ["pump"], ("ball pump",), (), "all"),
}


def spec(key):
    q, kw, must, must_not, season = LANES[key]
    return dict(q=q, cat=None, kw=kw, must=[must], must_not=must_not, season=season)


def asking(tok, key):
    """Stage A: one search, lane filter, median asking price."""
    s = spec(key)
    total, rows = CS.search(tok, q=s["q"], limit=100)
    kept = [r for r in rows if CS.keep(r["title"], s["must"], s["must_not"])]
    return total, len(kept), (round(st.median(r["price"] for r in kept), 2) if kept else None)


def judge(read, cost_row, fvf_pct, fvf_fixed, season):
    """Stage C: the pre-registered rule, nothing added."""
    n_sell = round(read["sampled"] * (read["soldShare"] or 0) / 100)
    typical = read["medPriceSelling"] if n_sell >= MIN_SELLING else None
    leader = read["top"][0]["price"] if read["top"] and read["top"][0]["perMo"] > 0 else None
    landed = cost_row["landed"]
    out = dict(nSelling=n_sell, typical=typical, leader=leader, landed=landed,
               usUnits=cost_row["usUnits"], season=season)
    if typical:
        net = LS.price_gate(typical, fvf_pct, fvf_fixed)[0] - landed
        out.update(netTypical=round(net, 2), marginTypical=round(100 * net / typical, 1))
    if leader:
        out["netLeader"] = round(LS.price_gate(leader, fvf_pct, fvf_fixed)[0] - landed, 2)
    tests = {
        "20% at typical": bool(typical) and out["marginTypical"] >= 100 * LS.KEEP_MARGIN,
        "profit at leader": bool(leader) and out["netLeader"] > 0,
        "in season": season in IN_SEASON,
        "20+ US units": cost_row["usUnits"] >= MIN_US_UNITS,
    }
    out["tests"] = tests
    out["pass"] = all(tests.values())
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lanes", nargs="*", default=list(LANES))
    ap.add_argument("--json", default=str(OUT))
    a = ap.parse_args()
    fvf_pct, fvf_fixed = L.fees_model()
    etok = CS.token()
    cj = C.CJ(C.token())
    results = []
    for key in a.lanes:
        s = spec(key)
        row = dict(lane=key, q=s["q"], season=s["season"])
        total, kept, ask = asking(etok, key)
        row.update(active=total, kept=kept, askMedian=ask)
        if not ask:
            row["stage"] = "A: no eBay listings after filter"
            results.append(row); print(f"{key:24s} A: none"); continue
        C.SELLS[key] = f"a {s['q']}"
        try:
            b = C.screen_lane(cj, key, s, ask * STAGE_B_SLACK, fvf_pct, fvf_fixed)
        except RuntimeError as e:
            row["stage"] = f"B: CJ error {e}"
            results.append(row); print(f"{key:24s} B ERROR {e}"); continue
        cands = [r for r in b["reads"] if "landed" in r]
        row.update(cjUS=b["searched"], cjOnTopic=b["onTopic"], cjRouterMatched=b["routerMatched"],
                   cjRejected=sum(1 for r in b["reads"] if r.get("match") == "junk"),
                   cjCandidates=cands)
        cands = [r for r in cands if r["landed"] < LS.price_gate(ask * STAGE_B_SLACK, fvf_pct, fvf_fixed)[0]]
        if not cands:
            row["stage"] = "B: no CJ US-stocked match near cost"
            results.append(row)
            print(f"{key:24s} ask {ask:6.2f}  CJ US {b['searched']:4d} on-topic {b['onTopic']:3d}  no candidate")
            continue
        LD.CANDIDATES[key] = spec(key)
        read = LD.read_lane(etok, key, 30, use_jev=False)
        row["ebay"] = {k: v for k, v in read.items() if k != "nonUSSellers"}
        row["judged"] = [dict(pid=c["pid"], title=c["title"], **judge(read, c, fvf_pct, fvf_fixed, s["season"]))
                         for c in cands]
        row["stage"] = "C: judged"
        results.append(row)
        best = max(row["judged"], key=lambda j: j.get("marginTypical") or -999)
        print(f"{key:24s} ask {ask:6.2f}  selling {read['medPriceSelling']}  sold {read['soldShare']}%  "
              f"{len(cands)} CJ cand  best {best.get('marginTypical')}%  PASS {sum(j['pass'] for j in row['judged'])}")
    passed = [(r["lane"], j) for r in results for j in r.get("judged", []) if j["pass"]]
    doc = dict(measured=dt.date.today().isoformat(), rule="docs/lanes.md WIDE SCREEN, PRE-REGISTERED",
               lanes=len(results), passes=len(passed), cjCalls=cj.calls, results=results)
    Path(a.json).write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\n{len(passed)} product(s) pass the rule across {len(results)} lanes. {cj.calls} CJ calls.")
    for lane, j in passed:
        print(f"  PASS {lane:22s} landed {j['landed']}  typical {j['typical']} ({j['marginTypical']}%)  "
              f"leader {j['leader']} (net {j['netLeader']})  US {j['usUnits']}  {j['title'][:60]}")


if __name__ == "__main__":
    main()
