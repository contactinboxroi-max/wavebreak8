#!/usr/bin/env python3
"""best_offer_apply.py - enable Best Offer on the SINGLE-SKU listings (Snorkel Care,
Beach Dry Kit). eBay does NOT support Best Offer on multi-variation listings, so the
Pro/Kids/Family group listings are skipped.

Best Offer captures price-sensitive convenience buyers WITHOUT cutting the list price
- we auto-decline lowballs below a floor, auto-accept at/above a target, negotiate the
middle. Pure upside, reversible.

Sets offer.listingPolicies.bestOfferTerms { bestOfferEnabled, autoAcceptPrice,
autoDeclinePrice }. Offer PUT syncs to the live listing immediately (GET-verified).

    python best_offer_apply.py            # dry-run
    python best_offer_apply.py --commit    # apply live
"""
import sys
import list as L

# offerId -> (label, listPrice, autoAccept, autoDecline)
TARGETS = {
    "208951241011": ("Snorkel Care", 23.95, 22.00, 19.00),
    "210886499011": ("Beach Dry Kit", 21.99, 20.00, 17.50),
}


def main():
    commit = "--commit" in sys.argv[1:]
    print(f"ENV {L.env_name()}  mode={'COMMIT' if commit else 'DRY-RUN'}\n")
    token = L.mint_access_token()

    for oid, (label, price, acc, dec) in TARGETS.items():
        ok, off = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
        if not ok:
            print(f"  SKIP {label}: GET failed"); continue
        pol = off.get("listingPolicies", {})
        pol["bestOfferTerms"] = {
            "bestOfferEnabled": True,
            "autoAcceptPrice": {"value": f"{acc:.2f}", "currency": "USD"},
            "autoDeclinePrice": {"value": f"{dec:.2f}", "currency": "USD"},
        }
        off["listingPolicies"] = pol
        print(f"{label} [{oid}] list ${price}  auto-accept >=${acc}  auto-decline <${dec}")
        if not commit:
            continue
        # PUT needs the full offer body back; strip read-only fields eBay rejects
        for k in ("offerId", "listing", "status"):
            off.pop(k, None)
        ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{oid}", token, off)
        print(f"  {'OK PUT' if ok else 'FAIL PUT'}")
        if ok:
            ok2, v = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
            bo = v.get("listingPolicies", {}).get("bestOfferTerms", {})
            print(f"  VERIFY bestOfferEnabled={bo.get('bestOfferEnabled')} "
                  f"accept={bo.get('autoAcceptPrice',{}).get('value')} "
                  f"decline={bo.get('autoDeclinePrice',{}).get('value')}")

    if not commit:
        print("\nDRY-RUN. Re-run with --commit to apply.")


if __name__ == "__main__":
    main()
