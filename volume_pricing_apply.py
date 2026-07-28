#!/usr/bin/env python3
"""volume_pricing_apply.py - create a VOLUME_DISCOUNT ("volume pricing") promotion on
all 7 live listings via the eBay Marketing API. Free promo type (not Store-gated).
Tiers: buy 2 = 5% off, buy 3+ = 10% off. Discount triggers ONLY on multi-qty purchase,
so it costs nothing until a buyer takes 2+. All 7 stay net-positive even at buy-3 -10%
(see verify.py margins).

REQUIRES sell.marketing scope. Without it the API returns 403 -> run
marketing_scope_grant.py first (owner OAuth re-consent).

SAFE BY DEFAULT: dry-run prints the exact POST body + any existing promotions, writes
nothing. Live create only with --commit, then GET-verifies by listing promotions.
Owner runs --commit (auto-classifier blocks live writes as owner-only).

NOTE ON SCHEMA: body follows eBay Marketing createItemPromotion for VOLUME_DISCOUNT.
If a field is rejected, the --commit response prints the full 400 detail -> adjust and
re-run (no promotion is created on a 400, so retries are safe).

    python volume_pricing_apply.py            # dry-run: print body + existing promos
    python volume_pricing_apply.py --commit    # create LIVE + verify
"""
import json
import sys
from datetime import datetime, timedelta, timezone

import list as L

MARKETPLACE = "EBAY_US"
PROMO_NAME = "WB8 Volume Pricing - buy more save more"

LISTING_IDS = [
    "157159947957",  # pro-dive-kit
    "158086617150",  # snorkel-care-kit
    "158091394019",  # kids-snorkel-set
    "158092139802",  # family-bundle
    "158106701694",  # beach-dry-set-v3
    "158112804122",  # dive-nav-kit
    "158117343063",  # cruise-kit
    # added 2026-07-28 - the 7 listings built after the original promo was created.
    # Per-unit net stays positive at every tier (thinnest = pool-swim 9.2% at 3+,
    # and absolute profit still rises vs a single-unit sale).
    "158119731817",  # pool-swim-kit      THINNEST: 15.8% -> 12.7% @2 -> 9.2% @3+
    "158121294734",  # adventure-drybag-kit
    "158124328784",  # swim-buoy-kit
    "158124480574",  # dive-light-kit
    "158124606956",  # kayak-deck-bag-kit
    "158125441569",  # scuba-mesh-gear-bag-kit
    "158128630249",  # surf-changing-mat-kit
]

# (minQuantity, percentOffOrder) as STRINGS. eBay volume pricing REQUIRES a baseline
# rule at qty 1 / 0%, then ascending tiers (each % strictly higher than the last).
# buy 1 = 0%, buy 2 = 5%, buy 3+ = 10%.
TIERS = [("1", "0"), ("2", "5"), ("3", "10")]


def _iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def build_body():
    # VOLUME_DISCOUNT schema (confirmed via API 400s): discountRules (not
    # selectedInventoryDiscounts), inventoryCriterion at TOP level, start/end dates
    # required, promotionStatus SCHEDULED (RUNNING is a runtime-only status).
    now = datetime.now(timezone.utc) + timedelta(minutes=5)  # startDate must be >= now
    end = now + timedelta(days=365)
    rules = []
    for i, (minq, pct) in enumerate(TIERS, start=1):
        rules.append({
            "ruleOrder": str(i),
            "discountBenefit": {"percentageOffOrder": pct},
            "discountSpecification": {"minQuantity": minq},
        })
    return {
        "marketplaceId": MARKETPLACE,
        "name": PROMO_NAME,
        "promotionType": "VOLUME_DISCOUNT",
        "promotionStatus": "SCHEDULED",
        "startDate": _iso(now),
        "endDate": _iso(end),
        "inventoryCriterion": {
            "inventoryCriterionType": "INVENTORY_BY_VALUE",
            "listingIds": LISTING_IDS,
        },
        "discountRules": rules,
    }


def existing(token):
    # getPromotions lists ALL promotion types; /item_promotion has no collection GET.
    ok, r = L.api("GET",
                  f"/sell/marketing/v1/promotion?marketplace_id={MARKETPLACE}",
                  token)
    if not ok:
        return None, r  # r holds error detail (e.g. 403 no scope)
    return (r.get("promotions") or []), None


def sync_listings(pid, token, commit):
    """Add any LISTING_IDS missing from an existing promotion.

    eBay's updateItemPromotion is a full PUT: the body must carry the WHOLE
    promotion, not a patch. So GET it, union the listingIds (never drop one that
    is already enrolled), and PUT the merged result back.
    """
    ok, cur = L.api("GET", f"/sell/marketing/v1/item_promotion/{pid}", token)
    if not ok:
        print("GET promotion detail failed. Nothing changed.")
        return

    live = list((cur.get("inventoryCriterion") or {}).get("listingIds") or [])
    missing = [i for i in LISTING_IDS if i not in live]
    print(f"\nenrolled: {len(live)}   wanted: {len(LISTING_IDS)}   missing: {len(missing)}")
    for i in missing:
        print(f"  + {i}")
    if not missing:
        print("\nAll listings already enrolled. Nothing to do.")
        return

    merged = live + missing  # union, preserving whatever is already live
    body = dict(cur)
    body.pop("promotionId", None)
    body["promotionStatus"] = "SCHEDULED"  # RUNNING is runtime-only, PUT rejects it
    body["inventoryCriterion"] = {
        "inventoryCriterionType": "INVENTORY_BY_VALUE",
        "listingIds": merged,
    }

    print(f"\nPUT /sell/marketing/v1/item_promotion/{pid}  ({len(merged)} listings)")
    if not commit:
        print("\nDRY-RUN. Nothing changed. Owner re-runs with --commit.")
        return

    ok, resp = L.api("PUT", f"/sell/marketing/v1/item_promotion/{pid}", token, body)
    if not ok:
        print(f"\nUPDATE FAILED -> {resp}\nPromotion unchanged.")
        return
    ok, after = L.api("GET", f"/sell/marketing/v1/item_promotion/{pid}", token)
    now = list((after.get("inventoryCriterion") or {}).get("listingIds") or []) if ok else []
    print(f"\nOK updated. verify: {len(now)} listings enrolled, "
          f"status {after.get('promotionStatus') if ok else '?'}")
    still = [i for i in LISTING_IDS if i not in now]
    print("verify: all wanted listings enrolled." if not still
          else f"verify: STILL MISSING {still}")


def main():
    commit = "--commit" in sys.argv[1:]
    mode = "COMMIT (LIVE)" if commit else "DRY-RUN"
    token = L.mint_access_token()
    print(f"ENV {L.env_name()}  mode={mode}\n")

    promos, err = existing(token)
    if err is not None:
        print("GET item_promotion failed (see raw error above).")
        print("A 403, or a 400/errorId 2004 ACCESS 'Invalid request', means the token "
              "lacks sell.marketing. Run marketing_scope_grant.py first, then retry.")
        return
    print(f"existing promotions ({len(promos)}):")
    for p in promos:
        print(f"  - {p.get('name')}  [{p.get('promotionStatus')}]  id={p.get('promotionId')}")
    dup = next((p for p in promos if p.get("name") == PROMO_NAME), None)
    if dup:
        pid = dup.get("promotionId")
        print(f"\nA promotion named '{PROMO_NAME}' already exists (id={pid}).")
        print("Not creating a duplicate. Checking listing coverage instead.")
        return sync_listings(pid, token, commit)

    body = build_body()
    print("\nPOST /sell/marketing/v1/item_promotion body:")
    print(json.dumps(body, indent=2))

    if not commit:
        print("\nDRY-RUN. Nothing created. Re-run with --commit.")
        return

    ok, resp = L.api("POST", "/sell/marketing/v1/item_promotion", token, body)
    if not ok:
        print(f"\nCREATE FAILED -> {resp}")
        print("No promotion created on error; adjust body/scope and re-run.")
        return
    pid = resp.get("promotionId") if isinstance(resp, dict) else None
    print(f"\nOK created promotionId={pid}")
    # verify
    promos, err = existing(token)
    if err is None:
        now = next((p for p in promos if p.get("name") == PROMO_NAME), None)
        print(f"verify: {'FOUND ' + str(now.get('promotionStatus')) if now else 'NOT FOUND'}")


if __name__ == "__main__":
    main()
