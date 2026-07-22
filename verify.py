#!/usr/bin/env python3
"""verify.py - diff listings.json (source of truth) against LIVE eBay, flag drift.

Read-only: only GETs offers. Writes nothing. Run any time to catch stale state
(price changed on eBay but not in listings.json, or vice-versa; wrong itemId; etc).

    python verify.py            # check every offer, print drift + profit table
    python verify.py --quiet    # only print DRIFT rows (silent when all OK)

Exit code 0 = all in sync; 1 = at least one drift/error (usable in scripts).
"""
import json
import sys
from pathlib import Path

import list as L

STATE = Path(__file__).with_name("listings.json")


def fees(price, m, promoted_pct=None):
    pp = m["promotedPct"] if promoted_pct is None else promoted_pct
    return round(m["fvfPct"] * price + m["fvfFixed"] + pp * price, 2)


def main():
    quiet = "--quiet" in sys.argv[1:]
    state = json.loads(STATE.read_text(encoding="utf-8"))
    m = state["feesModel"]
    token = L.mint_access_token()

    print(f"ENV {L.env_name()}  verify listings.json vs LIVE\n")
    drift = 0
    rows = []  # (label, expected, live, status)
    profit = []  # (label, price, landed, net)

    for lst in state["listings"]:
        item_id = lst["itemId"]
        for t in lst["tiers"]:
            want = t["price"]
            label = f"{lst['key']} / {t['tier']}"
            live_prices = set()
            for oid in t["offers"]:
                ok, off = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
                if not ok:
                    rows.append((f"{label} [{oid}]", want, "GET-FAIL", "ERROR"))
                    drift += 1
                    continue
                p = off.get("pricingSummary", {}).get("price", {}).get("value")
                live_prices.add(p)
                lid = off.get("listing", {}).get("listingId")
                # listingId should match the listing's itemId (single) or be the
                # group's published id; flag only if present and clearly mismatched.
                st = "OK" if p == want else "DRIFT"
                if p != want:
                    drift += 1
                if not quiet or st != "OK":
                    rows.append((f"{label} [{oid}]", want, p, st))
                if lid and lid != item_id and lst["groupKey"] == "":
                    rows.append((f"{label} [{oid}] listingId", item_id, lid, "ID-DRIFT"))
                    drift += 1
            # profit at the intended price
            price = float(want)
            pp = lst.get("promotedPct", m["promotedPct"])
            net = round(price - t["landed"] - fees(price, m, pp), 2)
            profit.append((label, want, t["landed"], net, round(100 * net / price, 1), round(100 * pp)))

    if rows:
        w = max(len(r[0]) for r in rows)
        print(f"{'OFFER':<{w}}  {'WANT':>7}  {'LIVE':>7}  STATUS")
        for lbl, want, live, st in rows:
            print(f"{lbl:<{w}}  {str(want):>7}  {str(live):>7}  {st}")
    elif quiet:
        print("All offers in sync (quiet mode).")

    print("\nPROFIT @ intended price (fees: FVF 13.5%+$0.40, promoted per-listing)")
    w2 = max(len(p[0]) for p in profit)
    print(f"{'LISTING':<{w2}}  {'PRICE':>7}  {'LANDED':>7}  {'PROMO':>5}  {'NET':>7}  MARGIN")
    for lbl, price, landed, net, marg, promo in profit:
        print(f"{lbl:<{w2}}  {price:>7}  {landed:>7}  {promo:>4}%  {net:>7}  {marg}%")

    print(f"\n{'DRIFT: ' + str(drift) + ' issue(s).' if drift else 'IN SYNC. No drift.'}")
    sys.exit(1 if drift else 0)


if __name__ == "__main__":
    main()
