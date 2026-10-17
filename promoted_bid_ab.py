#!/usr/bin/env python3
"""promoted_bid_ab.py - run (and later read out) the Promoted Listings bid A/B.

WHY THIS SCRIPT EXISTS, AND WHY promoted_apply.py COULD NOT DO IT
-----------------------------------------------------------------
promoted_apply.py is ADD-ONLY. It resolves the listings already advertised in the
campaign and SKIPS them (`plan = [t for t in targets if ... not in already]`), which is
correct for its job (enrol a new kit after a relist mints a new ItemID) and useless for
this one. All 16 kits are already enrolled at 12%, so promoted_apply.py has nothing left
to do for any of them. Changing a live bid is a different endpoint:
`bulk_update_ads_bid_by_listing_id`.

THE EXPERIMENT
--------------
Aug-4 conversion read, run early on 2026-08-03, found the store's binding constraint is
DISTRIBUTION, not conversion: 15 of 16 kits produced 4 views combined in 30 days, and
impressions/day DECAY with listing age toward roughly 1.5/day (17-18d cohort: 1.4, 1.8,
1.9). The single measured lever is promotion. When the neck fan's ad was removed its
impressions fell 1253 -> 865 over five days, implying ~45% lift from 12% Promoted
General. That is an ACCIDENT, not an experiment: the windows overlap, the days differ,
and the sunglasses fell too while staying promoted. This script turns it into a real one.

WHY ARMS AND NOT ONE LISTING. A settled kit runs ~1.9 impressions/day. Over 14 days that
is 27 impressions, and 45% of 27 is indistinguishable from noise. Five listings per arm
over 30 days gives ~450 baseline impressions per arm, where a 45% lift reads as 661 vs
438. That is resolvable. The CONTROL arm exists because both cohorts are still decaying
off their launch boost, so a test-arm rise (or fall) means nothing without a matched
group falling at the same time.

ARM SELECTION, and the three exclusion rules
--------------------------------------------
1. MARGIN. Only the TEST arm moves, so only the TEST arm needs headroom. Promoted is a
   percentage of PRICE, so +13pp of bid costs 13pp of margin almost exactly. Excluded on
   this rule: family-bundle (18.9% -> 5.9), pool-swim (15.8 -> 2.8), dive-nav (16.8 ->
   3.8), pro-dive (12.3 -> negative). These are FINE as controls, since a control does
   not move.
2. AGE CONFOUND. fishing-tool-kit and beach-dry-set-v4 are 1 day old and running 15.0 and
   8.0 impressions/day on pure launch boost. That boost decays steeply over the exact
   window this test runs, so either arm containing them would be dominated by decay
   rather than by bid. Excluded from BOTH arms.
3. SEASONAL. ski-snowboard-travel-kit is deliberately parked until ~October (CLAUDE.md).
   Its traffic is expected near-zero for reasons unrelated to bid. Excluded from BOTH.

Arms were matched on baseline impressions/day (test 15.2, control 14.6) and on age spread,
not hand-picked for margin comfort.

ARM CHANGED MID-FLIGHT, 2026-08-03, ON THE SAME DAY THE TEST STARTED. adventure-drybag-kit
was PULLED hours after going live: it had been selected on the old 13.5% fee model showing
14.3% at a 25% bid, and the corrected model (15.54% effective, measured off Sell Finances)
puts it at 12.2%, only 2.2 points over MIN_MARGIN. surf-changing-mat-kit, held back as the
spare precisely for this, was SWAPPED IN. Arms are re-matched at test 16.0 vs control 14.6.

WHY THE SWAP COSTS NOTHING, which was NOT obvious and was argued the wrong way first. The
objection to using the spare was that a listing whose bid rises later has a measurement
window starting later than the rest of its arm, and an arm with ragged start dates is worse
than an arm one listing short. That objection is real IN GENERAL and simply does not apply
HERE: the test went live 2026-08-03 and the swap happened 2026-08-03, so every test-arm
member still starts on the same day. Zero windows are ragged. If a swap is ever considered
again on a LATER day, the objection comes back and the spare should be refused.

AGE. surf-changing-mat is 5 days old, which sounds like the launch-boost confound that
excluded fishing-tool-kit and beach-dry-set-v4. It is not: those two are 1 day old and
running 15.0 and 8.0 impr/day. At 5 days and 3.2/day it sits inside the same cohort as
scuba-mesh (6d) in the test arm and kayak-deck (6d) and dive-light (7d) in the control, so
its decay is matched by decay on the other side. That is exactly what the control is for.

SAFETY
------
Dry-run by default, prints the full per-listing margin table, and REFUSES to build a
commit plan if any test-arm listing would fall under MIN_MARGIN. Owner runs --commit.
This is a bid change, NOT a listing revise, so the rehab velocity rule (one listing at a
time) does not formally apply. Say so out loud rather than assuming: five bids move at
once, and that is a deliberate choice because the experiment does not resolve otherwise.
Fully reversible: `python promoted_bid_ab.py --revert --commit` puts every test-arm ad
back to 12%.

    python promoted_bid_ab.py                 # dry-run: margin table + plan
    python promoted_bid_ab.py --commit        # raise TEST arm to 25% (owner)
    python promoted_bid_ab.py --pull --commit # walk PULLED listings back to 12% (owner)
    python promoted_bid_ab.py --baseline      # record the pre-test traffic snapshot
    python promoted_bid_ab.py --readout       # compare arms (run >= 30 days after start)
    python promoted_bid_ab.py --revert --commit
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

import list as L

HERE = Path(__file__).parent
CAMPAIGN = "92119803014"          # WB8 COST_PER_SALE campaign
MARKETPLACE = "EBAY_US"
STATE_FILE = HERE / "product data" / "promoted_bid_ab.json"

TEST_BID = "25.0"
BASE_BID = "12.0"
MIN_MARGIN = 0.10                 # refuse any test-arm listing that lands under 10% net

# key -> baseline impressions/day, measured 30d window 20260703..20260802
TEST_ARM = {
    "scuba-mesh-gear-bag-kit": 7.2,
    # Swapped in 2026-08-03 to replace the pulled adventure-drybag. 16 impressions over a
    # 5-day life = 3.2/day, measured the same way as every other entry here (30d traffic
    # report impressions / AGEd, NOT impressions / 30, which would understate every listing
    # younger than the window). Margin headroom is 3.2 points at a 25% bid, better than the
    # 2.2 that got adventure-drybag pulled.
    "surf-changing-mat-kit": 3.2,
    "swim-buoy-kit": 2.0,
    "snorkel-care-kit": 1.9,
    "cruise-kit": 1.7,
}

# WITHDRAWN FROM THE TEST ARM AFTER IT WENT LIVE. key -> (baselineImprPerDay, why).
#
# THIS DICT EXISTS BECAUSE DELETING A KEY FROM TEST_ARM IS NOT A PULL, IT IS A LEAK.
# Every bid function here iterates TEST_ARM. A listing deleted from it while its live bid
# is still 25% becomes unreachable: --revert would put the remaining arm back to 12% and
# walk straight past the one that was removed, leaving it burning a 25% bid forever with
# nothing in the repo pointing at it. Same shape as the ENDED Beach v3 lingering in the
# volume promo, and as the neck fan quietly re-promoting itself. So a pulled listing stays
# NAMED here, `--pull` walks it back to 12%, and check_pulled() re-reads the live bid on
# every run and prints STRANDED until eBay agrees it is actually back down.
PULLED = {
    "adventure-drybag-kit": (2.4,
        "corrected fee model 2026-08-03: 12.2% at a 25% bid, only 2.2pp over MIN_MARGIN. "
        "It was selected into the arm on the old 13.5% model that read 14.3%."),
}
CONTROL_ARM = {
    "kayak-deck-bag-kit": 6.0,
    "dive-light-kit": 3.6,
    "family-bundle": 1.8,
    "pool-swim-kit": 1.8,
    "kids-snorkel-set": 1.4,
}
EXCLUDED = {
    "fishing-tool-kit": "1 day old, 15.0 impr/day is launch boost, would dominate either arm",
    "beach-dry-set-v4": "1 day old, 8.0 impr/day is launch boost, would dominate either arm",
    "ski-snowboard-travel-kit": "seasonal, parked until ~October, traffic unrelated to bid",
    # Margins restated 2026-08-03 under the corrected fee model (15.54% effective, not
    # 13.5%). The old numbers here read 12.3% and 16.8% and were computed against a fee
    # rate eBay does not charge. Both exclusions get STRONGER, not weaker: pro-dive goes
    # to -2.7% at 25% rather than merely negative, and dive-nav lands at 1.7%.
    "pro-dive-kit": "10.3% margin, -2.7% at 25%; also the only listing with a sale",
    "dive-nav-kit": "14.7% margin -> 1.7% at 25%",
}


def load_listings():
    d = json.loads((HERE / "listings.json").read_text(encoding="utf-8"))
    return {r["key"]: r for r in d["listings"]}


def net_at(row, bid_pct):
    """Worst-tier (price, net, margin) for this listing at the given bid fraction.

    Fee model is READ FROM listings.json, not hardcoded. It was hardcoded at 13.5% + $0.40
    until 2026-08-03, when Sell Finances showed the true effective rate on price is 15.54%
    (eBay bills FVF on a tax-inclusive basis and adds INTERNATIONAL_FEE, neither modelled).
    Every margin this table printed was therefore about 2 percentage points optimistic,
    including the numbers that decided which listings went into the 25% test arm.

    Worst tier is used because a multi-variation listing discounts every tier and the
    thinnest one governs. Since 2026-09-24 (owner go) each tier is also judged for a buyer at
    the charter's highest US tax, from its costBeforeTax (list.net_at_tax): the ad is charged
    on price plus that tax, so a higher bid costs more on exactly those buyers.
    """
    import charter
    tax = charter.limit("buyer_tax_ceiling")
    worst = None
    for t in row.get("tiers") or []:
        price = float(t["price"])
        net = L.net_at_tax(price, float(t["costBeforeTax"]), tax, bid_pct)
        margin = net / price
        if worst is None or margin < worst[2]:
            worst = (price, net, margin, t.get("tier", ""))
    return worst


def margin_table(listings):
    """Print the test-arm margin impact. Returns list of keys that FAIL MIN_MARGIN."""
    print(f"TEST ARM at {BASE_BID}% -> {TEST_BID}%  (worst tier per listing)")
    print(f"  {'listing':<26}{'price':>8}{'net@12':>9}{'m@12':>8}{'net@25':>9}{'m@25':>8}  tier")
    fails = []
    for k in TEST_ARM:
        row = listings.get(k)
        if not row:
            print(f"  {k:<26}  NOT IN listings.json")
            fails.append(k)
            continue
        p, n0, m0, tier = net_at(row, 0.12)
        _, n1, m1, _ = net_at(row, 0.25)
        flag = "" if m1 >= MIN_MARGIN else "   <-- UNDER FLOOR"
        print(f"  {k:<26}{p:>8.2f}{n0:>9.2f}{m0*100:>7.1f}%{n1:>9.2f}{m1*100:>7.1f}%  "
              f"{tier}{flag}")
        if m1 < MIN_MARGIN:
            fails.append(k)
    return fails


def get_ads(token):
    ok, r = L.api("GET", f"/sell/marketing/v1/ad_campaign/{CAMPAIGN}/ad?limit=500", token)
    if not ok:
        sys.exit("Stopped: could not read campaign ads.")
    return {str(a["listingId"]): a for a in (r.get("ads") or []) if a.get("listingId")}


def show_arms(listings, ads):
    t_sum = sum(TEST_ARM.values())
    c_sum = sum(CONTROL_ARM.values())
    for label, arm in (("TEST (-> %s%%)" % TEST_BID, TEST_ARM),
                       ("CONTROL (stays %s%%)" % BASE_BID, CONTROL_ARM)):
        print(f"\n{label}")
        for k, ipd in arm.items():
            row = listings.get(k, {})
            iid = str(row.get("itemId", "?"))
            ad = ads.get(iid)
            live = ad.get("bidPercentage") if ad else "NOT ADVERTISED"
            print(f"  {k:<26} {iid:<14} {ipd:>5.1f} impr/day   live bid {live}")
    print(f"\n  baseline impr/day: test {t_sum:.1f}  vs  control {c_sum:.1f}")
    print(f"  projected 30d impressions at baseline: test {t_sum*30:.0f}  "
          f"control {c_sum*30:.0f}")
    print(f"  a 45% lift would read as test {t_sum*30*1.45:.0f} vs control {c_sum*30:.0f}")
    print("\nEXCLUDED from both arms:")
    for k, why in EXCLUDED.items():
        print(f"  {k:<26} {why}")


def check_pulled(listings, ads):
    """Print PULLED listings and whether eBay agrees their bid is back at BASE_BID.

    Returns the keys still sitting above base. A pull is not done when the dict is edited,
    it is done when the live bid reads 12%, and only a GET can say that.
    """
    if not PULLED:
        return []
    print("\nPULLED from the test arm (must be back at %s%%):" % BASE_BID)
    stranded = []
    for k, (ipd, why) in PULLED.items():
        iid = str(listings.get(k, {}).get("itemId", "?"))
        live = (ads.get(iid) or {}).get("bidPercentage")
        ok = str(live) == str(BASE_BID)
        if not ok:
            stranded.append(k)
        print(f"  {k:<26} {iid:<14} {ipd:>5.1f} impr/day   live bid {live}   "
              f"{'OK' if ok else 'STRANDED'}")
        print(f"      {why}")
    if stranded:
        print(f"\n  STRANDED: {stranded} still above {BASE_BID}%. These are in NO arm and no\n"
              f"  other command touches them. Run: python promoted_bid_ab.py --pull --commit")
    return stranded


def sync_registry(bid, keys=None):
    """Write the new bid back into listings.json promotedPct for `keys` (default TEST_ARM).

    THIS WAS MISSING ON THE FIRST LIVE RUN AND IT SHOWED IMMEDIATELY. On 2026-08-03 the
    test arm went live at 25%, all five GET-verified, and the very next `verify.py` still
    printed "12%" and a net/margin for those five computed at 12%. It also printed
    "IN SYNC. No drift." verify.py diffs PRICE against the live offer; it does not know
    what a promoted bid is, so an overstated margin on five listings reads as green.

    Same failure shape as the stale `title` field found the same day: a listings.json
    field that nothing writes back to and nothing verifies. CLAUDE.md calls listings.json
    the single source of truth, and it can only be that for fields something maintains.

    CONSEQUENCE IF LEFT UNSYNCED: every margin in the repo would be 13 points optimistic
    on the test arm, and the 6% offers-to-buyers floor and the volume-pricing guard both
    read promotedPct to decide whether a discount is safe. A stale 12% there is not a
    cosmetic error, it is a guard computing on a number that is not true.
    """
    keys = TEST_ARM if keys is None else keys
    p = HERE / "listings.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    frac = float(bid) / 100.0
    n = 0
    for row in d["listings"]:
        if row.get("key") in keys and row.get("promotedPct") != frac:
            print(f"  listings.json {row['key']}: promotedPct "
                  f"{row.get('promotedPct')} -> {frac}")
            row["promotedPct"] = frac
            n += 1
    if n:
        import registry  # the product files own the rows (2026-10-01); this rebuilds listings.json
        registry.save_listings(d)
        # The record's money block holds its own copy, which products.py check compares: it was
        # left at the old bid on all four ads moved 2026-10-15 and 10-17.
        for k in keys:
            f = registry.DIR / f"{k}.json"
            r = registry._read(f) if f.exists() else {}
            if "promotedPct" in r.get("money", {}):
                r["money"]["promotedPct"] = frac
                registry._write(f, r)
    print(f"  listings.json: {n} promotedPct values synced to {bid}%")


def write_state(listings, action):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    prior = {}
    if STATE_FILE.exists():
        prior = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    prior.setdefault("experiment", "promoted bid 12% -> 25%, matched arms")
    prior.setdefault("why", "Aug-4 read 2026-08-03: distribution is the binding constraint, "
                            "not conversion. Neck fan accident implied ~45% lift from 12%.")
    prior.setdefault("readAfter", "30 days. analytics_report.py --all --days 30")
    prior.setdefault("startedOn", str(date.today()))
    prior["lastAction"] = {"action": action, "on": str(date.today())}
    prior["testArm"] = {k: {"itemId": listings[k]["itemId"], "baselineImprPerDay": v}
                        for k, v in TEST_ARM.items() if k in listings}
    prior["controlArm"] = {k: {"itemId": listings[k]["itemId"], "baselineImprPerDay": v}
                           for k, v in CONTROL_ARM.items() if k in listings}
    prior["excluded"] = EXCLUDED
    # Recorded so the readout knows the test arm CHANGED MID-FLIGHT and does not silently
    # compare a 4-listing arm against a 5-listing baseline.
    prior["pulled"] = {k: {"itemId": listings[k]["itemId"], "baselineImprPerDay": v,
                           "why": why}
                       for k, (v, why) in PULLED.items() if k in listings}
    STATE_FILE.write_text(json.dumps(prior, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")
    print(f"\nstate written -> {STATE_FILE.relative_to(HERE)}")


def apply_bids(token, listings, bid, commit, keys=None):
    keys = TEST_ARM if keys is None else keys
    reqs = [{"listingId": str(listings[k]["itemId"]), "bidPercentage": bid}
            for k in keys if k in listings]
    if not reqs:
        print("\nNothing to do: no resolvable targets.")
        return
    print(f"\nPLAN: set bidPercentage={bid} on {len(reqs)} listings")
    for r in reqs:
        print(f"    {r['listingId']} -> {bid}%")
    if not commit:
        print("\n--- DRY RUN. Nothing changed. --commit to apply. ---")
        return
    ok, resp = L.api("POST",
                     f"/sell/marketing/v1/ad_campaign/{CAMPAIGN}"
                     "/bulk_update_ads_bid_by_listing_id",
                     token, {"requests": reqs})
    if not ok:
        print(json.dumps(resp, ensure_ascii=False)[:900])
        sys.exit("Stopped: bulk bid update FAILED.")
    for r in (resp.get("responses") or []):
        print(f"  {r.get('listingId')}: {r.get('statusCode')} {r.get('errors') or ''}")

    # GET-VERIFY. A 200 is not proof: volume_pricing_apply.py learned that eBay can
    # accept a body and silently store something else.
    ads = get_ads(token)
    print("\nGET-VERIFY:")
    bad = 0
    for k in keys:
        if k not in listings:
            continue
        iid = str(listings[k]["itemId"])
        live = (ads.get(iid) or {}).get("bidPercentage")
        match = str(live) == str(bid)
        if not match:
            bad += 1
        print(f"  {k:<26} live bid {live}  match={match}")
    if bad:
        sys.exit(f"VERIFY MISMATCH on {bad} listings. Inspect Seller Hub -> Advertising.")
    print(f"\nAll {len(reqs)} bid(s) confirmed live at {bid}%.")
    sync_registry(bid, keys)
    write_state(listings, f"set {len(reqs)} listing(s) to {bid}%")


def main():
    ap = argparse.ArgumentParser(description="Promoted Listings bid A/B")
    ap.add_argument("--commit", action="store_true", help="apply live (else dry-run)")
    ap.add_argument("--revert", action="store_true", help="put test arm back to 12%")
    ap.add_argument("--pull", action="store_true",
                    help="put PULLED listings back to 12% (withdraw from the test arm)")
    ap.add_argument("--baseline", action="store_true", help="write the pre-test snapshot only")
    ap.add_argument("--reopen-closed-test", action="store_true",
                    help="REQUIRED to apply the test arm. The A/B is CLOSED; see CLAUDE.md.")
    args = ap.parse_args()

    if L.env_name() != "production":
        print(f"WARN env={L.env_name()} (expected production).")

    listings = load_listings()
    token = L.mint_access_token()
    ads = get_ads(token)

    missing = [k for k in list(TEST_ARM) + list(CONTROL_ARM) + list(PULLED)
               if k not in listings]
    if missing:
        sys.exit(f"Stopped: not in listings.json: {missing}")
    unadvertised = [k for k in list(TEST_ARM) + list(CONTROL_ARM)
                    if str(listings[k]["itemId"]) not in ads]
    if unadvertised:
        sys.exit(f"Stopped: not advertised, cannot A/B: {unadvertised}. "
                 "Run promoted_apply.py first.")

    show_arms(listings, ads)
    stranded = check_pulled(listings, ads)
    print()
    fails = margin_table(listings)

    if args.baseline:
        write_state(listings, "baseline snapshot")
        return

    if args.pull:
        # Walk withdrawn listings back to the base bid. Deliberately does NOT touch the
        # arms: a pull is a correction to one listing, not a restart of the experiment.
        if not stranded:
            print("\nNothing to pull: every PULLED listing already reads "
                  f"{BASE_BID}% live.")
            return
        apply_bids(token, listings, BASE_BID, args.commit, keys=stranded)
        return

    if stranded:
        sys.exit(f"\nREFUSED. {stranded} is PULLED but still above {BASE_BID}% live. "
                 "Finish the pull first: python promoted_bid_ab.py --pull --commit")

    # THE TEST IS CLOSED, SO THIS REFUSES RATHER THAN WARNS. A bare `--commit` with no
    # flags still applied TEST_BID to five listings, which means a closed experiment could
    # be re-armed by a command someone runs from muscle memory: 13 points of bid on five
    # listings, silently, with nothing downstream expecting it. The A/B was read out
    # 2026-09-15 and came back INCONCLUSIVE, CLAUDE.md says DO NOT RE-RUN IT, and all 17
    # ads are back at a uniform 12%.
    # --revert and --pull are deliberately NOT gated. Both walk listings DOWN to BASE_BID,
    # which is the direction that cannot overspend, and --pull is the documented repair for
    # a stranded listing.
    if args.commit and not args.revert and not args.reopen_closed_test:
        sys.exit(
            f"\nREFUSED. Applying the test arm ({TEST_BID}%) would re-open a CLOSED "
            "experiment.\n"
            "The promoted-bid A/B was read out on 2026-09-15 and returned INCONCLUSIVE.\n"
            "  look, no write:    python promoted_bid_ab.py\n"
            "  repair a pull:     python promoted_bid_ab.py --pull --commit\n"
            "  lower the arm:     python promoted_bid_ab.py --revert --commit\n"
            "  genuinely re-run:  add --reopen-closed-test, and update CLAUDE.md first."
        )

    bid = BASE_BID if args.revert else TEST_BID
    if not args.revert and fails:
        sys.exit(f"\nREFUSED. Under the {MIN_MARGIN*100:.0f}% floor at {TEST_BID}%: {fails}. "
                 "Drop them from TEST_ARM or lower TEST_BID.")

    apply_bids(token, listings, bid, args.commit)


if __name__ == "__main__":
    main()
