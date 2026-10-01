#!/usr/bin/env python3
"""promoted_apply.py - enroll listing(s) into a Promoted Listings STANDARD campaign
(cost-per-sale) via the eBay Marketing API. Bid % per listing is read from
listings.json (promotedPct, a fraction e.g. 0.12 -> "12.0"). Primary use: after a
relist yields a NEW ItemID, add that ad instead of the manual Seller Hub reminder.

REQUIRES sell.marketing scope. Without it the API 403s (or 400/2004 ACCESS) -> run
marketing_scope_grant.py first.

PLS Standard = pay-per-SALE: the bid % costs nothing until a promoted sale lands, so
enrolling is safe. Ads are added into an EXISTING COST_PER_SALE campaign (eBay groups
ads under a campaign). If none exists, create one in Seller Hub first, or pass
--create-campaign to make a bare one here.

SAFE BY DEFAULT: dry-run prints the campaign + the exact ad plan (listingId -> bid%),
writes nothing. Live create only with --commit, when the owner's charter allows it (dial PROMO), then GET-verifies.

    python promoted_apply.py                        # dry-run: all listings, auto campaign
    python promoted_apply.py "Cruise"               # dry-run: one listing
    python promoted_apply.py --campaign 123456       # target a specific campaign id
    python promoted_apply.py "Cruise" --commit       # add the ad LIVE
    python promoted_apply.py --create-campaign --commit  # make a campaign, then add ads
"""
import json
import sys
from pathlib import Path

import list as L

MARKETPLACE = "EBAY_US"
CAMPAIGN_NAME = "WB8 Promoted Standard"


def load_targets():
    """Return [{name, itemId, bid}] from listings.json (bid = promotedPct*100 as str)."""
    d = json.loads(Path(__file__).with_name("listings.json").read_text(encoding="utf-8"))
    out = []

    def walk(o):
        if isinstance(o, dict):
            if "itemId" in o:
                pct = o.get("promotedPct")
                bid = f"{float(pct) * 100:.1f}" if pct is not None else None
                out.append({"name": o.get("key") or o.get("name") or o["itemId"],
                            "itemId": str(o["itemId"]), "bid": bid})
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(d)
    # de-dupe by itemId (multi-variation kits appear once per variation)
    seen, uniq = set(), []
    for t in out:
        if t["itemId"] not in seen:
            seen.add(t["itemId"])
            uniq.append(t)
    return uniq


def get_campaigns(token):
    ok, r = L.api("GET",
                  f"/sell/marketing/v1/ad_campaign?marketplace_id={MARKETPLACE}",
                  token)
    return (r.get("campaigns") or []) if ok else None


def cost_per_sale(c):
    return (c.get("fundingStrategy") or {}).get("fundingModel") == "COST_PER_SALE"


def get_ad_listing_ids(token, cid):
    """listingIds already advertised in this campaign."""
    ok, r = L.api("GET",
                  f"/sell/marketing/v1/ad_campaign/{cid}/ad?limit=500",
                  token)
    if not ok:
        return set()
    return {str(a.get("listingId")) for a in (r.get("ads") or []) if a.get("listingId")}


def add_ad(token, item_id, pct):
    """One ad on one listing, in the store's one COST_PER_SALE campaign. (ok, text). products.py
    calls it right after publishing, under the NEW_LISTING card that already showed the ad rate
    (owner, 2026-10-01: one yes covers the listing and its ad)."""
    cps = [c for c in (get_campaigns(token) or []) if cost_per_sale(c)]
    if len(cps) != 1:
        return False, f"{len(cps)} COST_PER_SALE campaigns; add it with promoted_apply.py --campaign <id>"
    cid = cps[0]["campaignId"]
    if str(item_id) in get_ad_listing_ids(token, cid):
        return True, "already advertised"
    body = {"requests": [{"listingId": str(item_id), "bidPercentage": f"{float(pct) * 100:.1f}"}]}
    ok, resp = L.api("POST", f"/sell/marketing/v1/ad_campaign/{cid}/bulk_create_ads_by_listing_id",
                     token, body)
    r = (resp.get("responses") or [{}])[0] if ok else {}
    if ok and str(r.get("statusCode")) == "201":
        return True, f"adId {r.get('adId')} at {float(pct):.0%}"
    return False, f"refused: {r.get('errors') or resp}"


def create_campaign(token, commit):
    body = {
        "campaignName": CAMPAIGN_NAME,
        "marketplaceId": MARKETPLACE,
        "fundingStrategy": {"fundingModel": "COST_PER_SALE"},
    }
    print(f"  would create campaign '{CAMPAIGN_NAME}' (COST_PER_SALE)")
    if not commit:
        return None
    ok, resp = L.api("POST", "/sell/marketing/v1/ad_campaign", token, body)
    if not ok:
        print(f"  create campaign FAILED -> {resp}")
        return None
    # createCampaign returns the id in the Location header; API also echoes campaignId
    cid = resp.get("campaignId") if isinstance(resp, dict) else None
    print(f"  created campaignId={cid}")
    return cid


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    commit = "--commit" in sys.argv[1:]
    do_create = "--create-campaign" in sys.argv[1:]
    camp_id = None
    for a in sys.argv[1:]:
        if a.startswith("--campaign"):
            # supports "--campaign 123" (next token) or "--campaign=123"
            if "=" in a:
                camp_id = a.split("=", 1)[1]
    if "--campaign" in sys.argv[1:]:
        i = sys.argv[1:].index("--campaign")
        rest = sys.argv[1:][i + 1:]
        if rest:
            camp_id = rest[0]
            if camp_id in args:
                args.remove(camp_id)

    mode = "COMMIT (LIVE)" if commit else "DRY-RUN"
    token = L.mint_access_token()
    print(f"ENV {L.env_name()}  mode={mode}\n")

    targets = load_targets()
    if args:
        q = args[0].lower()
        targets = [t for t in targets if q in t["name"].lower()]
        if not targets:
            print(f"'{args[0]}' matched no listing in listings.json.")
            return
    missing_bid = [t for t in targets if not t["bid"]]
    if missing_bid:
        print("WARN no promotedPct for: " + ", ".join(t["name"] for t in missing_bid))

    # resolve campaign
    camps = get_campaigns(token)
    if camps is None:
        print("GET ad_campaign failed (see raw error above).")
        print("403 or 400/2004 ACCESS = sell.marketing scope missing. Run "
              "marketing_scope_grant.py first.")
        return
    print(f"campaigns ({len(camps)}):")
    for c in camps:
        print(f"  - {c.get('campaignName')}  [{c.get('campaignStatus')}]  "
              f"{ (c.get('fundingStrategy') or {}).get('fundingModel') }  "
              f"id={c.get('campaignId')}")

    if camp_id:
        camp = next((c for c in camps if str(c.get("campaignId")) == str(camp_id)), None)
        if not camp:
            print(f"\n--campaign {camp_id} not found.")
            return
    elif do_create:
        cid = create_campaign(token, commit)
        camp = {"campaignId": cid} if cid else None
        if not camp:
            if not commit:
                print("\nDRY-RUN. Would create the campaign, then add ads below.")
            else:
                return
    else:
        cps = [c for c in camps if cost_per_sale(c)]
        if len(cps) == 1:
            camp = cps[0]
        else:
            print(f"\n{len(cps)} COST_PER_SALE campaigns. Pass --campaign <id> "
                  "(or --create-campaign to make one).")
            return

    cid = camp.get("campaignId")
    already = get_ad_listing_ids(token, cid) if cid else set()
    plan = [t for t in targets if t["bid"] and t["itemId"] not in already]
    skip = [t for t in targets if t["itemId"] in already]

    print(f"\ncampaign id={cid}")
    for t in skip:
        print(f"  SKIP {t['name']} ({t['itemId']}) - already advertised")
    print("  ADD plan:")
    for t in plan:
        print(f"    {t['name']} ({t['itemId']}) bid {t['bid']}%")
    if not plan:
        print("    (nothing to add)")
        return

    if not commit:
        print("\nDRY-RUN. Nothing created. Re-run with --commit.")
        return

    # The owner's charter decides (tickets.allowed, dial PROMO); a refused listing is skipped.
    import tickets
    cards = {}
    for t in list(plan):
        ok_, why, card = tickets.allowed("PROMO", t["name"], listing=t["itemId"], bid=t["bid"])
        print(f"  {t['name']}: {'allowed, ' + why if ok_ else 'NOT added: ' + why}")
        if ok_:
            cards[t["itemId"]] = card
        else:
            plan.remove(t)
    if not plan:
        return
    body = {"requests": [{"listingId": t["itemId"], "bidPercentage": t["bid"]} for t in plan]}
    ok, resp = L.api("POST",
                     f"/sell/marketing/v1/ad_campaign/{cid}/bulk_create_ads_by_listing_id",
                     token, body)
    if not ok:
        print(f"\nbulk_create FAILED -> {resp}")
        return
    for r in (resp.get("responses") or []):
        print(f"  {r.get('listingId')}: {r.get('statusCode')} adId={r.get('adId')} "
              f"{r.get('errors') or ''}")
        if str(r.get("statusCode")) == "201" and str(r.get("listingId")) in cards:
            tickets.redeem(cards[str(r.get("listingId"))]["id"])
    print("OK. Verify in Seller Hub -> Advertising.")


if __name__ == "__main__":
    main()
