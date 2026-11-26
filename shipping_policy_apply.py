#!/usr/bin/env python3
"""shipping_policy_apply.py - move ONE listing's offers from the slow shipping policy to the fast one.

WHY (2026-09-22, owner go). The 2026-09-16 delivery fix moved all 32 offers then live onto
policy 424678066022 "WB8 Intl Standard" (StandardShippingFromOutsideUS, rendered 13-33 days).
fishing-pliers 158307060803 was published 2026-09-18, AFTER that, and went live on the old
417882274022 "WB8 Intl Free" (Economy, rendered 2026-10-21 to 2026-11-18), because
EBAY_FULFILLMENT_POLICY_ID in the config still names the old one and the kit template reads it.
Any listing built from the template will need this until that config value changes.
See docs/delivery.md.

HONESTY. 13-33 days must CONTAIN real transit, never promise faster than it. Check the
supplier's delivery window in the kit's block in docs/listings/KITS.md before running this on a
new listing. fishing-pliers' supplier reads "82.8% within 12 days".

Same write path as pro_dive_reprice_apply.py (offer GET, change one field, PUT, re-GET). An
offer PUT re-publishes the listing, so run video_audit.py after a commit.

    python shipping_policy_apply.py fishing-pliers                     # dry run
    python shipping_policy_apply.py fishing-pliers --commit            # LIVE
    python shipping_policy_apply.py fishing-pliers --revert --commit   # back to Economy
    python shipping_policy_apply.py curtain-lights-100 --expedited             # dry run, to Expedited
    python shipping_policy_apply.py curtain-lights-100 --expedited --revert    # Expedited -> Standard
    python shipping_policy_apply.py heart-bracelet-braided-red --expedited5 --commit           # Standard -> Expedited 5d
    python shipping_policy_apply.py heart-bracelet-braided-red --expedited5 --revert --commit  # Expedited 5d -> Standard
"""
import argparse
import json
import sys
from pathlib import Path

import requests

import list as L
from active_listings import trading, tag

HERE = Path(__file__).parent
FAST = "424678066022"   # WB8 Intl Standard, StandardShippingFromOutsideUS
SLOW = "417882274022"   # WB8 Intl Free, EconomyShippingFromOutsideUS
# WB8 Intl Expedited, ExpeditedShippingFromOutsideUS, 4 handling days. Created by the owner in
# Seller Hub on 2026-09-25. At 2 handling days it showed 11-13 days and was reverted; at 4 it
# showed 14-19 days and curtain-lights-100 stays on it (docs/delivery.md). Before moving any
# other listing: read what the buyer sees and keep it only if the latest date covers transit.
EXPEDITED = "426049561022"
# WB8 Intl Expedited 5d: the same policy with 5 handling days, made by the owner in Seller Hub on
# 2026-10-27 (owner "Yes all", item 1) so a 12 to 14 day supplier might show a latest date under
# 20 days instead of Standard's 31. Read 2026-10-27 on heart-bracelet-braided-red: 2026-11-10 to
# 2026-11-13, latest 17 days (4 handling days read 16 the same day), so at 2 spare days it covered a
# supplier of up to 13 days; the 14-day bracelet failed that bar and went straight back to Standard.
# Read again 2026-11-03 (a Tuesday) on the rose and the Roman watch: 2026-11-18 to 2026-11-20, latest
# 17 days; at 1 spare day (owner, 2026-11-03) it covers a 14-day supplier exactly.
EXPEDITED_5 = "430167209022"

# The latest delivery date buyers were SHOWN, in days from the order, read live 2026-09-25
# (docs/delivery.md). Economy is never picked: it shows 27-55 days for the same parcel.
# Expedited re-read 2026-09-29 on all 13 live product records: 2026-10-14 to 2026-10-16, latest
# 17 days (it was 19 on 2026-09-25). check_shown() caught it on the emotional support turtle.
# Re-read 2026-10-04 (a Sunday) on all 17 Expedited listings: 2026-10-16 to 2026-10-20, latest
# 16 days. check_shown() caught it on leather-bracelet-braided-black-21cm (supplier max 12).
# Re-read 2026-10-07 on every Expedited listing: 2026-10-19 to 2026-10-21, latest 15 days.
# Expedited 5d read 2026-10-27 (a Tuesday): latest 17 days.
SHOWN_LATEST = {EXPEDITED: 15, EXPEDITED_5: 17, FAST: 32}
BUY_DAYS = 2      # sale to our order on AliExpress
MARGIN = 1        # spare days (owner 2026-11-03 "Just cut one spare day": 1; 2 from 2026-10-07, 3 before); the supplier's quote is an estimate: 82.8% within 12 days on a "6-11" supplier


def policy_for(supplier_max_days):
    """The fastest policy whose shown latest date still covers the supplier's own max quote,
    the days to buy and MARGIN. Used by every builder instead of EBAY_FULFILLMENT_POLICY_ID,
    which named Economy and put four new listings at 27-55 days on 2026-09-24/25."""
    need = int(supplier_max_days) + BUY_DAYS + MARGIN
    for pid in (EXPEDITED, EXPEDITED_5, FAST):
        if need <= SHOWN_LATEST[pid]:
            return pid
    sys.exit(f"Stopped: a {supplier_max_days}-day supplier fits no shipping policy honestly.")


def check_shown(item_id, supplier_max_days, need=None):
    """After a publish: does the latest date buyers are shown cover real delivery? SHOWN_LATEST
    is a reading, not a promise from eBay, so this is what catches it drifting. True, False, or
    None when eBay shows no dates yet (a fresh listing can lag). `need` overrides the store rule
    for a listing the owner kept on Expedited (its product file's ebay.minLatestDays)."""
    import clock
    r = rendered(item_id)
    if isinstance(r, int):   # 2026-10-24: a 429 read as "no dates yet" hid that nothing was read
        print(f"SHIPPING CHECK: eBay refused the read (HTTP {r}{', the daily limit' if r == 429 else ''}), "
              f"so nothing was read for {item_id}. Re-read once the limit resets:\n"
              f"  python -c \"import shipping_policy_apply as S; S.check_shown('{item_id}', {supplier_max_days})\"")
        return None
    if not r or not r[2]:
        print(f"SHIPPING CHECK: eBay shows no dates yet for {item_id}. Re-read in a few minutes:\n"
              f"  python -c \"import shipping_policy_apply as S; S.check_shown('{item_id}', {supplier_max_days})\"")
        return None
    import datetime as dt
    days = (dt.date.fromisoformat(r[2]) - clock.today()[0]).days
    why = "the owner's exception" if need else \
        f"supplier {supplier_max_days} + buy {BUY_DAYS} + margin {MARGIN}"
    need = need or int(supplier_max_days) + BUY_DAYS + MARGIN
    ok = days >= need
    print(f"SHIPPING CHECK {'OK' if ok else 'FAIL'}: buyers see {r[0]}, {r[1]} to {r[2]}, latest "
          f"{days} days; needs {need} ({why})")
    return ok


def selftest():
    assert policy_for(10) == EXPEDITED and policy_for(12) == EXPEDITED
    assert policy_for(13) == EXPEDITED_5 and policy_for(14) == EXPEDITED_5
    assert policy_for(15) == FAST and policy_for(SHOWN_LATEST[FAST] - BUY_DAYS - MARGIN) == FAST
    try:
        policy_for(SHOWN_LATEST[FAST] - BUY_DAYS - MARGIN + 1)   # was a fixed 28, stale once Standard read 32
        raise AssertionError("a supplier slower than Standard's latest date must fit nothing")
    except SystemExit:
        pass
    print("selftest ok")
READ_ONLY = ("offerId", "sku", "listing", "status")   # as pro_dive_reprice_apply.py


def policy(off):
    return (off.get("listingPolicies") or {}).get("fulfillmentPolicyId")


def rendered(item_id):
    """What the BUYER sees, off Browse, or the HTTP status when Browse refused the read.
    Multi-variation listings return no shippingOptions."""
    r = requests.get(f"{L.base_url()}/buy/browse/v1/item/v1%7C{item_id}%7C0",
                     headers={"Authorization": f"Bearer {L.app_token()}",
                              "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"}, timeout=40)
    if r.status_code != 200:
        return r.status_code
    for so in r.json().get("shippingOptions") or []:
        return (so.get("shippingServiceCode"), (so.get("minEstimatedDeliveryDate") or "")[:10],
                (so.get("maxEstimatedDeliveryDate") or "")[:10])
    return None


def main():
    if "--selftest" in sys.argv:
        return selftest()
    ap = argparse.ArgumentParser()
    ap.add_argument("key")
    ap.add_argument("--commit", action="store_true")
    ap.add_argument("--revert", action="store_true")
    ap.add_argument("--expedited", action="store_true",
                    help="to Expedited from Economy, Standard or Expedited 5d; with --revert, Expedited -> Standard")
    ap.add_argument("--expedited5", action="store_true",
                    help="Standard or Expedited -> Expedited with 5 handling days; with --revert, back to Standard")
    a = ap.parse_args()
    # 2026-11-26: Expedited <-> Expedited 5d both ways, for a 4-day listing whose supplier slowed
    # (peacock-figurine-metal, supplier 12 -> 14 days, shown latest 15). Undo: --expedited --commit.
    if a.expedited5:
        src, dst = ((EXPEDITED_5,), FAST) if a.revert else ((FAST, EXPEDITED), EXPEDITED_5)
    elif a.expedited:
        src, dst = ((EXPEDITED,), FAST) if a.revert else ((SLOW, FAST, EXPEDITED_5), EXPEDITED)
    else:
        src, dst = ((FAST,), SLOW) if a.revert else ((SLOW,), FAST)

    rows = {x["key"]: x for x in json.loads((HERE / "listings.json").read_text(encoding="utf-8"))["listings"]}
    if a.key not in rows:
        sys.exit(f"Stopped: {a.key!r} is not in listings.json. No default target, on purpose.")
    row = rows[a.key]
    offers = [o for t in row["tiers"] for o in t.get("offers") or []]

    token = L.mint_access_token()
    xml = trading("GetItem", token, f"<ItemID>{row['itemId']}</ItemID>")
    status = tag(xml, "ListingStatus")
    print(f"\n{a.key} item {row['itemId']}  status {status}  offers {len(offers)}")
    if status != "Active":
        sys.exit("Stopped: listing is not Active.")
    print(f"  buyer sees now: {rendered(row['itemId'])}")

    plan = []
    for oid in offers:
        ok, off = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
        if not ok:
            sys.exit(f"Stopped: GET offer {oid} failed.")
        now = policy(off)
        if now == dst:
            print(f"    offer {oid} already on {dst}, skip")
            continue
        if now not in src:
            sys.exit(f"Stopped: offer {oid} is on {now}, expected one of {src}. Not guessing.")
        plan.append((oid, off))

    if not a.commit:
        print(f"\nDRY RUN. Nothing sent. Would move {len(plan)} offer(s) {'/'.join(src)} -> {dst}, "
              f"GET-verify each, then re-read what the buyer sees.")
        return

    for oid, off in plan:
        for k in READ_ONLY:
            off.pop(k, None)
        off["listingPolicies"]["fulfillmentPolicyId"] = dst
        ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{oid}", token, off)
        ok2, v = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
        got = policy(v) if ok2 else None
        if got != dst:
            print(f"\nFAILED on offer {oid}: PUT ok={ok}, offer now on {got}.")
            flag = " --expedited5" if a.expedited5 else " --expedited" if a.expedited else ""
            sys.exit(f"Stopped. Undo: python shipping_policy_apply.py {a.key}{flag} "
                     + ("--commit" if a.revert else "--revert --commit"))
        print(f"    offer {oid} verified on {got}")

    # A 2xx on the offer is not proof of what the buyer sees. Re-read the listing.
    print(f"\n  buyer sees after: {rendered(row['itemId'])}")
    print("Next: python verify.py and python video_audit.py")


if __name__ == "__main__":
    main()
