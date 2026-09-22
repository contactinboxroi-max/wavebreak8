#!/usr/bin/env python3
"""pro_dive_reprice_apply.py - cut pro-dive's price at least 5% so eBay alerts its watchers.

WHY (2026-09-22, owner go). pro-dive 157159947957 has 16 watchers and no sale since
2026-07-04. eBay's Send Offers tool refuses multi-variation listings (watchers_prep.py prints
it BLOCKED), so a price drop is the ONLY channel that reaches those watchers. eBay community
reports quote an eBay prompt, "drop the price 5% or more and we'll notify your watchers". That
is NOT in eBay's help pages, buyers can opt out of the alert, and nobody here has verified it
fires on a multi-variation listing. BOTH tiers move at least 5%, so the alert gets its chance
whichever price eBay compares.

FREEZE. pro-dive is in NEITHER live test (the 14-kit CTR read and the dive-nav hero), so this
does not muddy the 2026-10-16 readout. It is still an owner override of the freeze, the same
shape as the 2026-09-19 re-skin override.

MARGIN. 6% per tier, CLAUDE.md's offers floor, used here as the owner's bar for a deliberate
attended cut. autonomy.MIN_MARGIN_AUTONOMOUS (12%) would refuse this, and pro-dive already
sits under it at 11.9% / 10.3%. That floor governs UNATTENDED writes; this one is attended.

Same write path as reprice_apply.py on 2026-07-17 (offer GET, set price, PUT, re-GET), on these
same offers. An offer PUT re-publishes from the inventory record, and pro-dive's video lives on
the GROUP, so run video_audit.py after a commit anyway.

    python pro_dive_reprice_apply.py                     # dry run, writes nothing
    python pro_dive_reprice_apply.py --commit            # LIVE
    python pro_dive_reprice_apply.py --revert --commit   # back to 39.99 / 57.99
"""
import argparse
import json
import re
import sys
from pathlib import Path

import list as L
from active_listings import trading, tag

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

HERE = Path(__file__).parent
REGISTRY = HERE / "listings.json"
KEY = "pro-dive-kit"
CUT = {"Mask + Mount Only": "36.99", "Complete Pro Dive Kit": "54.99"}
BACK = {"Mask + Mount Only": "39.99", "Complete Pro Dive Kit": "57.99"}
FLOOR = 0.06
MIN_CUT = 0.05          # the reported watcher-alert threshold
READ_ONLY = ("offerId", "sku", "listing", "status")   # as reprice_apply.py


def margin(price, landed, promo):
    fp, fx = L.fees_model()
    net = float(price) * (1 - fp - promo) - fx - landed
    return net, net / float(price)


def live_price(off):
    return off.get("pricingSummary", {}).get("price", {}).get("value")


def main():
    ap = argparse.ArgumentParser(description="Cut pro-dive's price so eBay alerts watchers")
    ap.add_argument("--commit", action="store_true", help="LIVE. Default is a dry run.")
    ap.add_argument("--revert", action="store_true", help="restore 39.99 / 57.99")
    a = ap.parse_args()
    target = BACK if a.revert else CUT

    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    row = next((r for r in data["listings"] if r["key"] == KEY), None)
    if row is None:
        sys.exit(f"Stopped: {KEY} not in listings.json")
    tiers = {t["tier"]: t for t in row["tiers"]}
    if set(tiers) != set(target):
        sys.exit(f"Stopped: registry tiers {sorted(tiers)} != script tiers {sorted(target)}")
    promo = float(row["promotedPct"])

    # Offline checks first, so a bad plan never reaches eBay.
    print(f"{'TIER':<24}{'NOW':>8}{'NEW':>8}{'CUT':>7}{'NET':>8}{'MARGIN':>8}")
    for name, new in target.items():
        t = tiers[name]
        cut = 1 - float(new) / float(t["price"])
        net, m = margin(new, t["landed"], promo)
        print(f"{name:<24}{t['price']:>8}{new:>8}{cut:>7.1%}{net:>8.2f}{m:>8.1%}")
        if m < FLOOR:
            sys.exit(f"Stopped: {name} at ${new} is {m:.1%}, under the {FLOOR:.0%} floor.")
        if not a.revert and cut < MIN_CUT and t["price"] != new:
            sys.exit(f"Stopped: {name} cut {cut:.1%} is under {MIN_CUT:.0%}; "
                     f"the watcher alert is reported not to fire below that.")

    token = L.mint_access_token()
    xml = trading("GetItem", token, f"<ItemID>{row['itemId']}</ItemID>"
                                    f"<IncludeWatchCount>true</IncludeWatchCount>")
    status = tag(xml, "ListingStatus")
    print(f"\nitem {row['itemId']}  status {status}  watchers {tag(xml, 'WatchCount') or 0}")
    if status != "Active":
        sys.exit("Stopped: listing is not Active.")

    # Re-read every offer LIVE. Never write on stale local belief.
    plan = []   # (tier, offerId, body, new)
    for name, new in target.items():
        t = tiers[name]
        for oid in t["offers"]:
            ok, off = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
            if not ok:
                sys.exit(f"Stopped: GET offer {oid} failed.")
            now = live_price(off)
            if now == new:
                print(f"    {name} offer {oid} already {new}, skip")
                continue
            if now != t["price"]:
                sys.exit(f"Stopped: offer {oid} is live at {now}, registry says "
                         f"{t['price']}. Run verify.py and reconcile first.")
            plan.append((name, oid, off, new))

    if not a.commit:
        print(f"\nDRY RUN. Nothing sent. Would PUT {len(plan)} offer(s), GET-verify each, "
              f"re-read the listing, then write the new prices into listings.json.")
        return

    done = []
    for name, oid, off, new in plan:
        for k in READ_ONLY:
            off.pop(k, None)
        off.setdefault("pricingSummary", {})["price"] = {"value": new, "currency": "USD"}
        ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{oid}", token, off)
        ok2, v = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
        got = live_price(v) if ok2 else None
        if got != new:
            print(f"\nFAILED on offer {oid}: PUT ok={ok}, live now {got}. Changed so far: "
                  f"{[d[1] for d in done]}")
            sys.exit("Stopped mid-run. Undo with: python pro_dive_reprice_apply.py "
                     + ("--commit" if a.revert else "--revert --commit"))
        done.append((name, oid))

    # A 2xx on the offer is not proof. Re-read the LISTING's variation prices.
    xml = trading("GetItem", token, f"<ItemID>{row['itemId']}</ItemID>")
    want = {sku: target[t["tier"]] for t in row["tiers"] for sku in t["skus"]}
    seen = {}
    for var in re.findall(r"<Variation>(.*?)</Variation>", xml, re.S):
        sku, price = tag(var, "SKU"), re.search(r"<StartPrice[^>]*>([\d.]+)<", var)
        if sku in want and price:
            seen[sku] = f"{float(price.group(1)):.2f}"
    bad = {s: (seen.get(s), p) for s, p in want.items() if seen.get(s) != p}
    print(f"\nlisting check: {len(want) - len(bad)}/{len(want)} variations at the new price")
    if bad:
        print(f"  MISMATCH (live, wanted): {bad}. Offers are verified; re-read in a few "
              f"minutes before assuming this failed. listings.json NOT updated.")
        return

    for name, new in target.items():
        tiers[name]["price"] = new
    REGISTRY.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("listings.json updated. Next: python verify.py and python video_audit.py")


if __name__ == "__main__":
    main()
