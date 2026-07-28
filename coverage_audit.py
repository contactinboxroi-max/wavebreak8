#!/usr/bin/env python3
"""coverage_audit.py - reconcile LIVE active eBay listings against listings.json.

READ-ONLY. Trading GetMyeBaySelling + GetItem + GetOrders. Writes nothing.

verify.py answers "do the 14 listings I track still match eBay?". It cannot
answer "what is live that I do NOT track?", because it iterates listings.json.
On 2026-07-29 that gap surfaced: Seller Hub showed 22 active listings, the
project tracked 14. The other 8 were pre-rehab Path-1 singles, invisible to
verify.py, promoted_apply.py, volume_pricing_apply.py, feedback_prep.py and
watchers_prep.py alike. Nothing in the repo would ever have flagged them.

An untracked listing is not cosmetic. It has:
  * no landed cost anywhere, so its margin is UNKNOWN (it can sell at a loss
    and no report in this project would notice),
  * no entry in fulfillment.json, so a sale has no supplier map -> the order
    cannot be fulfilled from the documented flow (INR risk on a rehab account),
  * no growth-detector coverage.

Promoted and volume-pricing coverage are QUERIED LIVE below, not assumed. The
first version of this script asserted that untracked listings were unpromoted.
That was false: all 22 are ads in campaign 92119803014. Assert nothing you can
measure.

    python coverage_audit.py              # default 270d sales lookback
    python coverage_audit.py --days 90
    python coverage_audit.py --json
"""
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import list as L
import active_listings as A

# Legacy titles carry an en dash (U+2013); the default Windows cp1252 console
# cannot encode it and raises mid-table.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

DEFAULT_DAYS = 270
ORDER_PAGE_DAYS = 30  # GetOrders NumberOfDays hard cap

LISTINGS = Path(__file__).with_name("listings.json")
FULFILLMENT = Path(__file__).with_name("fulfillment.json")

CAMPAIGN_ID = "92119803014"                    # Promoted General, COST_PER_SALE
VOLUME_PROMO_ID = "1616868090404@EBAY_US"      # WB8 Volume Pricing


def g1(pat, s, flags=re.S):
    m = re.search(pat, s, flags)
    return m.group(1) if m else ""


def tagval(name, s):
    # tolerate attributes e.g. <TransactionPrice currencyID="USD">39.99</...>
    return g1(f"<{name}(?:\\s[^>]*)?>(.*?)</{name}>", s)


def parse_dt(s):
    if not s:
        return None
    s = s.strip().replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(s)
    except ValueError:
        try:
            return datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
        except ValueError:
            return None


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def tracked_item_ids():
    data = json.loads(LISTINGS.read_text(encoding="utf-8"))
    return {str(ls["itemId"]): ls["key"] for ls in data["listings"] if ls.get("itemId")}


def fulfillment_item_ids():
    """ItemIDs that have a supplier map. Missing = a sale cannot be sourced."""
    if not FULFILLMENT.exists():
        return set()
    raw = FULFILLMENT.read_text(encoding="utf-8")
    # fulfillment.json is keyed by ItemID at some level; match any 12-digit id.
    return set(re.findall(r"\b(\d{12})\b", raw))


def promoted_ads(token):
    """listingId -> bid% for every ad in the campaign. Measured, not assumed."""
    ok, d = L.api("GET", f"/sell/marketing/v1/ad_campaign/{CAMPAIGN_ID}/ad?limit=200", token)
    if not ok:
        return None
    return {a.get("listingId"): float(a.get("bidPercentage") or 0)
            for a in d.get("ads", []) if a.get("listingId")}


def volume_priced(token):
    """Set of listingIds enrolled in the volume-pricing promotion."""
    ok, d = L.api("GET", f"/sell/marketing/v1/item_promotion/{VOLUME_PROMO_ID}", token)
    if not ok:
        return None
    ids = set()
    for sel in d.get("inventoryCriterion", {}).get("listingIds", []) or []:
        ids.add(str(sel))
    for r in d.get("discountRules", []) or []:
        for sel in r.get("inventoryCriterion", {}).get("listingIds", []) or []:
            ids.add(str(sel))
    return ids


def active_listings(token):
    """[(itemId, title)] for every ACTIVE listing on the account."""
    out = []
    page = 1
    while True:
        inner = ("<ActiveList><Include>true</Include>"
                 "<Pagination><EntriesPerPage>200</EntriesPerPage>"
                 f"<PageNumber>{page}</PageNumber></Pagination></ActiveList>")
        xml = A.trading("GetMyeBaySelling", token, inner)
        if tagval("Ack", xml) not in ("Success", "Warning"):
            sys.exit("GetMyeBaySelling failed:\n" + xml[:1200])
        items = re.findall(r"<Item>(.*?)</Item>", xml, re.S)
        for it in items:
            iid = tagval("ItemID", it)
            if iid:
                out.append((iid, tagval("Title", it) or ""))
        total_pages = tagval("TotalNumberOfPages", xml)
        if not total_pages.isdigit() or page >= int(total_pages):
            break
        page += 1
    return out


def item_detail(token, item_id):
    """Live per-listing facts that decide whether a listing is worth keeping."""
    xml = A.trading("GetItem", token,
                    f"<ItemID>{item_id}</ItemID><IncludeWatchCount>true</IncludeWatchCount>")
    var_blocks = re.findall(r"<Variation>(.*?)</Variation>", xml, re.S)
    if var_blocks:
        qty = sum(int(tagval("Quantity", v) or 0) for v in var_blocks)
        sold = sum(int(tagval("QuantitySold", v) or 0) for v in var_blocks)
        prices = [float(tagval("StartPrice", v) or 0) for v in var_blocks]
        price = min(p for p in prices if p) if any(prices) else 0.0
        avail = qty - sold
    else:
        qty = int(tagval("Quantity", xml) or 0)
        sold = int(tagval("QuantitySold", xml) or 0)
        price = float(tagval("StartPrice", xml) or 0)
        avail = qty - sold
    wc = tagval("WatchCount", xml)
    start = parse_dt(tagval("StartTime", xml))
    return {
        "watchers": int(wc) if wc.isdigit() else 0,
        "variations": len(var_blocks),
        "price": round(price, 2),
        "available": avail,
        "soldAllTime": sold,
        "startTime": start.isoformat() if start else None,
        "ageDays": (datetime.now(timezone.utc) - start).days if start else None,
        "active": tagval("ListingStatus", xml) == "Active",
    }


def units_sold(token, days):
    """itemId -> (units, gross, lastSale) over the window.

    GetOrders caps NumberOfDays at 30, so walk the window in explicit
    CreateTimeFrom/To pages instead of asking for one huge span.
    """
    now = datetime.now(timezone.utc)
    tally = {}
    start = now - timedelta(days=days)
    cur = start
    while cur < now:
        nxt = min(cur + timedelta(days=ORDER_PAGE_DAYS), now)
        xml = A.trading("GetOrders", token,
                        f"<CreateTimeFrom>{iso(cur)}</CreateTimeFrom>"
                        f"<CreateTimeTo>{iso(nxt)}</CreateTimeTo>"
                        f"<OrderStatus>All</OrderStatus>")
        for o in re.findall(r"<Order>(.*?)</Order>", xml, re.S):
            created = parse_dt(tagval("CreatedTime", o))
            for tr in re.findall(r"<Transaction>(.*?)</Transaction>", o, re.S):
                iid = tagval("ItemID", tr)
                if not iid:
                    continue
                q = int(tagval("QuantityPurchased", tr) or 0)
                p = float(tagval("TransactionPrice", tr) or 0)
                rec = tally.setdefault(iid, {"units": 0, "gross": 0.0, "last": None})
                rec["units"] += q
                rec["gross"] += p * q
                if created and (rec["last"] is None or created > rec["last"]):
                    rec["last"] = created
        cur = nxt
    return tally


def main():
    argv = sys.argv[1:]
    days = DEFAULT_DAYS
    if "--days" in argv:
        try:
            days = int(argv[argv.index("--days") + 1])
        except (IndexError, ValueError):
            sys.exit("--days needs an integer")
    want_json = "--json" in argv

    token = L.mint_access_token()
    tracked = tracked_item_ids()
    sourced = fulfillment_item_ids()

    print(f"ENV {L.env_name()}   coverage audit   sales window {days}d\n")

    live = active_listings(token)
    live_ids = {iid for iid, _ in live}

    untracked = [(iid, t) for iid, t in live if iid not in tracked]
    ghosts = [iid for iid in tracked if iid not in live_ids]

    print(f"{len(live)} active on eBay   {len(tracked)} tracked in listings.json   "
          f"{len(untracked)} UNTRACKED   {len(ghosts)} tracked-but-not-live")

    if ghosts:
        print("\nTRACKED BUT NOT LIVE (ended or unsold-out, listings.json is stale):")
        for iid in ghosts:
            print(f"  {iid}  {tracked[iid]}")

    if not untracked:
        print("\nFull coverage. Every active listing is tracked.")
        return

    sales = units_sold(token, days)
    ads = promoted_ads(token)
    vol = volume_priced(token)

    rows = []
    for iid, title in untracked:
        d = item_detail(token, iid)
        s = sales.get(iid, {"units": 0, "gross": 0.0, "last": None})
        rows.append({
            "promotedBid": (ads.get(iid) if ads is not None else None),
            "volumePriced": (iid in vol) if vol is not None else None,
            "itemId": iid,
            "title": title,
            "price": d["price"],
            "variations": d["variations"],
            "watchers": d["watchers"],
            "available": d["available"],
            "soldAllTime": d["soldAllTime"],
            "unitsInWindow": s["units"],
            "grossInWindow": round(s["gross"], 2),
            "lastSale": s["last"].date().isoformat() if s["last"] else None,
            "ageDays": d["ageDays"],
            "hasSupplierMap": iid in sourced,
            "offerEligible": d["variations"] == 0,
        })
    rows.sort(key=lambda r: (-r["watchers"], -r["unitsInWindow"]))

    print(f"\nUNTRACKED ({len(rows)}). No landed cost, so margin is unknown. No "
          "growth-detector\ncoverage. src = supplier map in fulfillment.json.  "
          "ad = promoted bid%.  vol = volume pricing.\n")
    print(f"{'ItemID':<14}{'watch':>6}{'var':>5}{'price':>8}{'avail':>7}"
          f"{'sold':>6}{'src':>5}{'ad':>6}{'vol':>5}{'offer':>7}  title")
    print("-" * 104)
    for r in rows:
        bid = "-" if r["promotedBid"] in (None, 0) else f"{r['promotedBid']:.0f}%"
        v = "?" if r["volumePriced"] is None else ("yes" if r["volumePriced"] else "NO")
        print(f"{r['itemId']:<14}{r['watchers']:>6}{r['variations']:>5}"
              f"{r['price']:>8.2f}{r['available']:>7}{r['unitsInWindow']:>6}"
              f"{'yes' if r['hasSupplierMap'] else 'NO':>5}{bid:>6}{v:>5}"
              f"{'yes' if r['offerEligible'] else 'no':>7}  {r['title'][:30]}")
    print("-" * 104)

    watchers_total = sum(r["watchers"] for r in rows)
    stock_total = sum(max(r["available"], 0) for r in rows)
    dead = [r for r in rows if r["unitsInWindow"] == 0]
    unsourced = [r for r in rows if not r["hasSupplierMap"]]
    offerable = [r for r in rows if r["offerEligible"] and r["watchers"] > 0]

    print(f"\n{watchers_total} watcher(s) and {stock_total} unit(s) of stated stock sit "
          "outside every tracking mechanism in this project.")
    print(f"{len(dead)}/{len(rows)} sold NOTHING in {days}d.")

    promoted_n = sum(1 for r in rows if r["promotedBid"])
    if promoted_n:
        print(f"NOTE: {promoted_n}/{len(rows)} ARE promoted (campaign {CAMPAIGN_ID}). "
              "Untracked does not\n  mean unpromoted: eBay is spending ad placement on "
              "listings this project cannot source.")
    if unsourced:
        print(f"{len(unsourced)}/{len(rows)} have NO supplier map in fulfillment.json: a sale "
              "cannot be\n  sourced from the documented order flow. On a rehab account that is "
              "INR risk.")
    if offerable:
        print(f"{len(offerable)} are single-SKU AND watched -> offer-eligible "
              "(watchers_prep only scans tracked listings):")
        for r in offerable:
            print(f"    {r['itemId']}  {r['watchers']} watchers  {r['title'][:40]}")
    else:
        print("0 are both single-SKU and watched, so none is offer-eligible. "
              "Watched ones all\n  have variations (eBay refuses offers on those); "
              "single-SKU ones have no watchers.")

    print("\nDecide per listing: bring into listings.json + fulfillment.json (needs a real "
          "landed\ncost), or end it. Both are OWNER actions. This script only reports.")

    if want_json:
        print("\nJSON:")
        print(json.dumps(rows, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
