#!/usr/bin/env python3
"""lane_screen.py - rank CANDIDATE lanes by measured demand, before building anything.

WHY THIS EXISTS
---------------
The 16 live lanes were each hand-picked one at a time from a Terapeak window, and
docs/competitor-research.md later measured 5 of them DEAD (zero or near-zero sellers who
have ever sold). That is a 69% hit rate on the single decision that governs everything
downstream, and it was the slowest decision in the whole pipeline.

The same research found the fix: `GET /buy/browse/v1/item/{id}` returns
`estimatedSoldQuantity`, so DEMAND is readable without Terapeak and without a browser.
This script points that at lanes we have NOT built in, so a build decision starts from
measured sold-through instead of from a guess.

WHAT IT MEASURES PER LANE
-------------------------
  soldShare   share of ranked listings that have EVER sold a unit. The headline.
  bestPerMo   best single listing's units per 30 days. Is there a real winner to beat.
  medSold     median units/30d among the listings that sell at all.
  sellers     distinct sellers in the sample, a crude competition read.
  medPrice    median asking price AFTER title filtering.

HONEST LIMITS, AND THEY MATTER
------------------------------
- `estimatedSoldQuantity` is eBay's ESTIMATE, cumulative over listing life. It is
  normalised per 30 days by itemCreationDate, which flatters short-lived listings.
- This reads the Best Match HEAD of each lane, so absolute levels are flattered. It is a
  comparison BETWEEN lanes read the identical way, never an absolute market size.
- A high soldShare says people buy in this lane. It says nothing about whether WE can
  source it at a margin, which is still a BOM question and still needs a rendered cart.
- CLAUDE.md's title-filter rule applies: keyword search drags in adjacent junk, so every
  lane declares must / must_not and the script PRINTS how many rows the filter dropped so
  the filter itself can be judged rather than trusted.

    python lane_screen.py                    # screen every candidate lane
    python lane_screen.py --lanes a b c      # just these
    python lane_screen.py --per-lane 15      # sample depth
"""
import argparse
import datetime as dt
import json
import statistics as st
from pathlib import Path

import competitor_scout as CS
import jev_filter

import list as L

HERE = Path(__file__).parent

# THE PRICE GATE. soldShare answers "do people buy here". This answers "could we make money
# here", and the two DISAGREE OFTEN, because the highest-demand lanes are the cheapest and this
# account's cost structure punishes cheap. Measured 2026-09-17: luggage-scale has a 100%
# soldShare and a $10.99 median, which leaves $5.37 for goods while keeping a 20% net margin,
# and swim-cap leaves $3.79. Neither is buildable.
PROMO_FOR_GATE = 0.12   # every ad has run at a uniform 12% since 2026-09-15
KEEP_MARGIN = 0.20      # the net margin the goods budget is computed AFTER
GOODS_PASS = 8.00       # above this, a real product fits with room
GOODS_TIGHT = 5.00      # between the two, it needs a very cheap component

# Candidate lanes we do NOT currently sell in. Deliberately mixes SINGLE PRODUCTS with
# kit-shaped lanes, because the competitor research found the winners in our existing
# lanes are mostly single branded products rather than curated bundles, and that reading
# has never been tested against a lane we picked ourselves.
CANDIDATES = {
    "dry-bag-single":      dict(q="waterproof dry bag roll top", cat=None,
                                must=[("dry bag", "drybag", "dry sack")],
                                must_not=("backpack cover", "phone case only")),
    "phone-pouch-single":  dict(q="waterproof phone pouch floating", cat=None,
                                must=[("pouch", "case", "bag")],
                                must_not=("tripod", "charger", "screen protector")),
    "swim-goggles":        dict(q="swimming goggles anti fog adult", cat="74051",
                                must=[("goggle",)], must_not=("kids only", "ski", "safety glasses")),
    "swim-cap":            dict(q="silicone swim cap adult", cat=None,
                                must=[("swim cap", "swimming cap")], must_not=("shower cap",)),
    "snorkel-fins":        dict(q="snorkeling fins short blade travel", cat=None,
                                must=[("fin", "fins")], must_not=("shark", "costume", "monofin")),
    "wetsuit-gloves":      dict(q="neoprene wetsuit gloves diving", cat=None,
                                must=[("glove",)], must_not=("work glove", "garden")),
    "dive-boots":          dict(q="neoprene dive boots water shoes", cat=None,
                                must=[("boot", "bootie", "water shoe")], must_not=("hiking",)),
    "beach-towel-sand":    dict(q="sand free beach towel microfiber", cat=None,
                                must=[("towel",)], must_not=("bath towel set", "kitchen")),
    "beach-blanket":       dict(q="waterproof beach blanket sand proof", cat=None,
                                must=[("blanket", "mat")], must_not=("picnic basket",)),
    "cooler-bag":          dict(q="insulated cooler bag beach", cat=None,
                                must=[("cooler", "insulated")], must_not=("hard cooler", "wheels")),
    "paddle-leash":        dict(q="kayak paddle leash sup", cat=None,
                                must=[("leash",)], must_not=("dog", "surfboard only")),
    "kayak-seat":          dict(q="kayak seat cushion padded backrest", cat=None,
                                must=[("seat", "cushion")], must_not=("car seat", "office")),
    "life-vest":           dict(q="adult life jacket vest pfd", cat=None,
                                must=[("life jacket", "life vest", "pfd", "buoyancy")],
                                must_not=("dog", "infant only")),
    "waterproof-backpack": dict(q="waterproof backpack roll top 30l", cat=None,
                                must=[("backpack", "rucksack")], must_not=("laptop only", "school")),
    "camping-hammock":     dict(q="camping hammock straps lightweight", cat=None,
                                must=[("hammock",)], must_not=("chair", "swing set")),
    "headlamp":            dict(q="rechargeable led headlamp waterproof", cat=None,
                                must=[("headlamp", "head lamp", "head torch")], must_not=("bike",)),
    "camp-cookset":        dict(q="camping cookware mess kit backpacking", cat=None,
                                must=[("cook", "mess kit", "pot", "pan")], must_not=("bbq grill",)),
    "trekking-poles":      dict(q="trekking poles collapsible hiking", cat=None,
                                must=[("trekking pole", "hiking pole", "walking pole")],
                                must_not=("ski pole", "cane")),
    "packing-cubes":       dict(q="packing cubes travel organizer set", cat=None,
                                must=[("packing cube", "organizer", "organiser")],
                                must_not=("closet", "drawer")),
    "travel-bottles":      dict(q="travel bottle set tsa toiletry silicone", cat=None,
                                must=[("bottle", "toiletry")], must_not=("water bottle", "baby")),
    "compression-socks":   dict(q="compression socks travel flight", cat=None,
                                must=[("sock",)], must_not=("diabetic only",)),
    "luggage-scale":       dict(q="digital luggage scale portable", cat=None,
                                must=[("luggage scale", "baggage scale")], must_not=("kitchen scale",)),
    "neck-pillow":         dict(q="memory foam travel neck pillow", cat=None,
                                must=[("neck pillow", "travel pillow")], must_not=("bed pillow",)),
    "fishing-pliers":      dict(q="fishing pliers stainless split ring", cat="179997",
                                must=[("plier",)], must_not=("electrical", "jewelry")),
    "tackle-box":          dict(q="fishing tackle box tray organizer", cat=None,
                                must=[("tackle box", "tackle tray", "tackle organizer")],
                                must_not=("tool box",)),
    "fish-grip":           dict(q="fish lip gripper stainless", cat=None,
                                must=[("grip", "gripper", "lip")], must_not=("phone",)),
    "landing-net":         dict(q="rubber landing net fishing foldable", cat=None,
                                must=[("landing net", "fishing net")], must_not=("aquarium", "butterfly")),
    "sup-pump":            dict(q="sup paddle board hand pump", cat=None,
                                must=[("pump",)], must_not=("bike pump", "breast")),
    "surf-wax":            dict(q="surfboard wax traction pad", cat=None,
                                must=[("wax", "traction", "grip pad")], must_not=("car wax", "candle")),
    "waterproof-watch-band": dict(q="silicone watch band waterproof sport", cat=None,
                                  must=[("band", "strap")], must_not=("leather", "metal link")),
    "underwater-camera-mount": dict(q="gopro floating hand grip mount", cat=None,
                                    must=[("gopro", "action camera", "mount", "grip")],
                                    must_not=("drone", "tripod only")),
    "snorkel-mask-single": dict(q="full face snorkel mask anti fog", cat="71161",
                                must=[("snorkel", "mask")], must_not=("kids only", "scuba regulator")),
    "pool-float":          dict(q="inflatable pool float lounger adult", cat=None,
                                must=[("float", "lounger", "tube")], must_not=("baby", "life jacket")),
    "water-shoes":         dict(q="quick dry water shoes barefoot aqua", cat=None,
                                must=[("water shoe", "aqua shoe", "swim shoe")], must_not=("hiking boot",)),
    "rash-guard":          dict(q="mens rash guard long sleeve upf swim", cat=None,
                                must=[("rash guard", "rashguard", "swim shirt")], must_not=("wetsuit full",)),
    "waterproof-speaker":  dict(q="waterproof bluetooth shower speaker portable", cat=None,
                                must=[("speaker",)], must_not=("soundbar", "headphone")),
    "beach-umbrella-anchor": dict(q="beach umbrella sand anchor auger", cat=None,
                                  must=[("anchor", "auger", "spike")], must_not=("boat anchor",)),
    "snorkel-gear-bag":    dict(q="mesh dive gear bag drawstring", cat="29576",
                                must=[("bag", "backpack", "sack")], must_not=("regulator bag only",)),
    "swim-training-paddle": dict(q="swim training hand paddles pull buoy", cat=None,
                                 must=[("paddle", "pull buoy", "kickboard")], must_not=("kayak paddle",)),
    "waterproof-case-hard": dict(q="waterproof hard case crushproof small", cat=None,
                                 must=[("case",)], must_not=("phone case", "laptop")),
}


def tracked_keys():
    """The live catalogue, in registry order. listings.json is the source of truth for
    what the store sells; a lane dict never is."""
    return [x["key"] for x in json.loads(
        (HERE / "listings.json").read_text(encoding="utf-8"))["listings"]]


def baseline_lanes():
    """Our lanes for --baseline, refusing rather than screening a partial catalogue.

    --baseline exists to give a candidate's soldShare a reference point read the SAME
    way. A baseline silently missing a listing is therefore worse than no baseline,
    because the comparison still prints and still looks complete. That is the failure
    this repo keeps paying for: a failed read wearing a clean result.

    It happened here. competitor_scout.LANES is where our lane specs live, and it went
    4 days without fishing-pliers, so --baseline was screening 16 of 17 and saying
    nothing. ctr_scout had the identical gap and was fixed the same way.

    NOTE the specs come from competitor_scout, NOT ctr_scout. The two files carry
    SEPARATE, DRIFTED definitions of the same 16 lanes (13 of 16 differ, some on cat
    and must_not). They are deliberately not merged here: the recorded baseline in
    `product data/lane_screen.json` was measured against THESE specs, so quietly
    swapping them would invalidate that record rather than improve it.
    """
    tracked = tracked_keys()
    missing = [k for k in tracked if k not in CS.LANES]
    if missing:
        raise SystemExit(
            "REFUSING --baseline: {} tracked listing(s) have no lane in "
            "competitor_scout.LANES:\n  {}\n"
            "A baseline that is missing a listing still prints and still looks\n"
            "complete, so this refuses instead. Add a lane per key there (q / cat /\n"
            "must / must_not) and re-run.".format(
                len(missing), "\n  ".join(missing)))
    return tracked


def check_candidates(tracked):
    """CANDIDATES is defined as lanes we do NOT sell in. Say so when that goes stale.

    A key that is now a live listing breaks the script's one comparison: it would be
    screened twice, once as a candidate and once as OURS, and counted on both sides of
    the candidates-against-ours read that is this script's headline. fishing-pliers did
    exactly that once it went live on 2026-09-18.

    A NOTE rather than a refusal, because which side such a lane belongs on is a
    judgment call about the research question, not something a script should decide.
    """
    live = [k for k in CANDIDATES if k in tracked]
    if live:
        print("NOTE: {} CANDIDATE lane(s) are now LIVE tracked listings: {}.\n"
              "      CANDIDATES means lanes we do NOT sell in. With --baseline these\n"
              "      are screened on BOTH sides of the comparison. Drop them from\n"
              "      CANDIDATES, or read the pair knowing they are double-counted."
              .format(len(live), ", ".join(live)))


def screen_lane(tok, key, spec, n, use_jev=True):
    total, rows = CS.search(tok, q=spec["q"], cat=spec["cat"], limit=100)
    if not rows:
        return None
    kept = [r for r in rows if CS.keep(r.get("title") or "", spec["must"], spec["must_not"])]
    # SECOND OPINION ONLY (2026-09-23). The filter above decides; Jev logs where it
    # disagrees and changes nothing. Read jev_filter.py before changing that.
    titled = [r for r in rows if r.get("title")] if use_jev else []
    if titled:
        jl = jev_filter.line(jev_filter.safe_second_opinion(
            key, spec["q"], titled,
            {r["title"]: CS.keep(r["title"], spec["must"], spec["must_not"]) for r in titled},
            "lane_screen"))
        if jl:
            print(f"  {key}: {jl}")
    dropped = len(rows) - len(kept)
    sellers = {r.get("seller") or "" for r in kept} - {""}
    sold_rates, prices, ever = [], [], 0
    for r in kept[:n]:
        d = CS.detail(tok, r["itemId"])
        if not d:
            continue
        prices.append(d["price"])
        s, age = d["sold"], d["ageDays"]
        if s:
            ever += 1
            if age:
                sold_rates.append(s * 30.0 / age)
    sampled = len([p for p in prices if p])
    if not sampled:
        return None
    return dict(lane=key, active=total or len(rows), kept=len(kept), dropped=dropped,
                sellers=len(sellers), sampled=sampled,
                soldShare=round(100 * ever / sampled, 1),
                bestPerMo=round(max(sold_rates), 1) if sold_rates else 0.0,
                medSold=round(st.median(sold_rates), 1) if sold_rates else 0.0,
                medPrice=round(st.median([p for p in prices if p]), 2))


def price_gate(med_price, fvf_pct, fvf_fixed, promo_pct=PROMO_FOR_GATE,
               keep_margin=KEEP_MARGIN):
    """What is left for GOODS after fees, at the lane's median asking price.

    Returns (net_after_fees, goods_budget). The budget is what remains once the fees AND a
    keep_margin net margin are taken out of the median price, so it is the most a component
    can land for and still leave that margin. Fees come from list.fees_model(), never a
    constant written here, because CLAUDE.md forbids a new script hardcoding a fee rate and
    the effective rate is 0.1554 rather than eBay's headline 13.5%.
    """
    net = med_price * (1 - fvf_pct - promo_pct) - fvf_fixed
    return net, net - keep_margin * med_price


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lanes", nargs="*", default=list(CANDIDATES))
    ap.add_argument("--per-lane", type=int, default=15)
    ap.add_argument("--json", default="product data/lane_screen.json")
    ap.add_argument("--no-jev", action="store_true",
                    help="skip the logged Jev second opinion on the title filter")
    ap.add_argument("--baseline", action="store_true",
                    help="ALSO screen every lane we already sell in, through this exact "
                         "code path. Without it a candidate's soldShare has no reference "
                         "point read the same way, and a number with no baseline is how "
                         "this repo has talked itself into a lane before.")
    a = ap.parse_args()

    # Resolve the roster BEFORE minting a token, so a refusal spends no API call.
    pool = dict(CANDIDATES)
    lanes = list(a.lanes)
    if a.baseline:
        tracked = baseline_lanes()
        check_candidates(tracked)
        for k in tracked:
            pool[f"OURS:{k}"] = CS.LANES[k]
            lanes.append(f"OURS:{k}")

    tok = CS.token()

    out = []
    for key in lanes:
        spec = pool.get(key)
        if not spec:
            print(f"  skip {key}: not a candidate lane")
            continue
        try:
            row = screen_lane(tok, key, spec, a.per_lane, use_jev=not a.no_jev)
        except Exception as exc:                       # one bad lane must not kill the run
            print(f"  ERROR {key}: {exc}")
            continue
        if not row:
            print(f"  {key:26} NO READ (no results or no priced sample)")
            continue
        out.append(row)
        print(f"  {row['lane']:26} sold {row['soldShare']:5.1f}%  best/mo {row['bestPerMo']:6.1f}  "
              f"sellers {row['sellers']:4}  ${row['medPrice']:7.2f}  (filter dropped {row['dropped']})")

    out.sort(key=lambda r: (-r["soldShare"], -r["bestPerMo"]))
    print(f"\n{'LANE':26}{'SOLD%':>7}{'BEST/MO':>9}{'MED/MO':>8}{'SELLERS':>9}{'MEDPRICE':>10}")
    for r in out:
        print(f"{r['lane']:26}{r['soldShare']:>7}{r['bestPerMo']:>9}{r['medSold']:>8}"
              f"{r['sellers']:>9}{r['medPrice']:>10}")

    # THE SECOND HALF OF THE DECISION, and the half that kills most high-demand lanes. Sorted by
    # goods budget rather than by demand, because the shortlist is "demand AND buildable".
    fvf_pct, fvf_fixed = L.fees_model()
    print(f"\nPRICE GATE at the lane median. Fees {fvf_pct:.4f} on price + ${fvf_fixed:.2f} "
          f"+ {PROMO_FOR_GATE:.0%} promoted; GOODS$ is what is left after keeping a "
          f"{KEEP_MARGIN:.0%} net margin.")
    print(f"{'LANE':26}{'SOLD%':>7}{'MEDPRICE':>10}{'NET$':>8}{'GOODS$':>9}  GATE")
    for r in sorted(out, key=lambda r: -price_gate(r["medPrice"], fvf_pct, fvf_fixed)[1]):
        net, budget = price_gate(r["medPrice"], fvf_pct, fvf_fixed)
        verdict = "PASS" if budget >= GOODS_PASS else ("tight" if budget >= GOODS_TIGHT else "FAIL")
        print(f"{r['lane']:26}{r['soldShare']:>7}{r['medPrice']:>10.2f}{net:>8.2f}"
              f"{budget:>9.2f}  {verdict}")

    # REFUSE to write an empty result over the record. Every lane returning NO READ is
    # a failed RUN (bad token, eBay down, a stubbed call in a test), not a measurement
    # that every lane is dead, and the old code overwrote lane_screen.json either way.
    # That is this repo's standing failure shape, a failed read wearing a clean result,
    # and here it destroys evidence rather than merely misreporting it.
    if not out:
        raise SystemExit(
            "NOT WRITING {}: every lane returned NO READ, so this run measured nothing.\n"
            "The existing record is left untouched. Check the token and the network, "
            "then re-run.".format(a.json))

    path = HERE / a.json
    path.write_text(json.dumps(
        {"measured": dt.date.today().isoformat(), "perLane": a.per_lane, "lanes": out},
        indent=1), encoding="utf-8")
    print(f"\nwrote {path}")
    print("ACTIVE-SIDE SOLD ESTIMATES. A high soldShare says people buy here.")
    print("THE GATE IS THE FIRST HALF OF THE MONEY QUESTION, NOT THE ANSWER. It says what a")
    print("component may land for at the lane median while keeping the margin. Whether a real")
    print("supplier fits inside that budget is still a rendered-cart BOM question.")


if __name__ == "__main__":
    main()
