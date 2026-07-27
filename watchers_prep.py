#!/usr/bin/env python3
"""watchers_prep.py - find live listings ripe for a Send-Offer-to-Watchers nudge
and print each one with its capped offer percent and floor price.

READ-ONLY. Talks to eBay Trading GetItem (IncludeWatchCount) + GetOrders only.
Writes nothing, sends nothing. The actual "Send offer to buyers" click is
OWNER-only (project rule: offers are buyer-visible; auto-sending on a rehab
account is exactly what trips a velocity flag). This tool just tells you WHICH
listings qualify, how much you may discount, and hands you the copy.

    python watchers_prep.py                 # default: >=3 watchers, no 7d sale
    python watchers_prep.py --min-watchers 5
    python watchers_prep.py --stale-days 10 # widen "no recent sale" window
    python watchers_prep.py --json

Candidate rule (per listing):
  * listing is Active, AND
  * WatchCount >= --min-watchers, AND
  * no order for that item in the last --stale-days days.

Offer cap comes from docs/marketing/growth_sop.md section 1 (floor table). The
cap protects net margin >= ~20% at 12% promoted. NEVER exceed the max % shown.
Floor price = current price * (1 - max%). Owner sends at or above the floor.
"""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import list as L
import active_listings as A

DEFAULT_MIN_WATCHERS = 3
DEFAULT_STALE_DAYS = 7
ORDER_LOOKBACK = 30  # days of orders to scan for "recent sale"

# Max offer % per listing - SOURCE: docs/marketing/growth_sop.md section 1.
# Keep in sync if that table changes. Protects >=20% net at 12% promoted.
OFFER_CAP = {
    "pro-dive-kit": 0.15,
    "snorkel-care-kit": 0.12,
    "kids-snorkel-set": 0.15,
    "family-bundle": 0.12,
    "beach-dry-set-v3": 0.10,
    "dive-nav-kit": 0.05,
    "cruise-kit": 0.08,
    "pool-swim-kit": 0.05,
    "adventure-drybag-kit": 0.10,
    "swim-buoy-kit": 0.10,
    "dive-light-kit": 0.10,
    "kayak-deck-bag-kit": 0.07,
    "scuba-mesh-gear-bag-kit": 0.12,
}

OFFER_MESSAGE = (
    "Thanks for watching. Here is a little off to get you out on the water. "
    "Fast tracked shipping."
)


def g1(pat, s, flags=re.S):
    m = re.search(pat, s, flags)
    return m.group(1) if m else ""


def tagval(name, s):
    return g1(f"<{name}>(.*?)</{name}>", s)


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


def load_listings():
    data = json.loads(Path("listings.json").read_text(encoding="utf-8"))
    out = []
    for ls in data["listings"]:
        t0 = ls["tiers"][0]
        out.append({
            "key": ls["key"],
            "itemId": ls["itemId"],
            "title": ls.get("title", ""),
            "price": float(t0["price"]),
        })
    return out


def get_watch_count(token, item_id):
    """Return (watchCount:int, active:bool). GetItem IncludeWatchCount is seller-visible."""
    xml = A.trading("GetItem", token,
                    f"<ItemID>{item_id}</ItemID><IncludeWatchCount>true</IncludeWatchCount>")
    wc = tagval("WatchCount", xml)
    state = tagval("ListingStatus", xml)  # Active / Completed / Ended
    return (int(wc) if wc.isdigit() else 0, state == "Active")


def last_sale_by_item(token, days):
    """Map itemId -> most recent order datetime within the lookback window."""
    xml = A.trading("GetOrders", token,
                    f"<NumberOfDays>{days}</NumberOfDays><OrderStatus>All</OrderStatus>")
    latest = {}
    for o in re.findall(r"<Order>(.*?)</Order>", xml, re.S):
        created = parse_dt(tagval("CreatedTime", o))
        if not created:
            continue
        for tr in re.findall(r"<Transaction>(.*?)</Transaction>", o, re.S):
            iid = tagval("ItemID", tr)
            if not iid:
                continue
            if iid not in latest or created > latest[iid]:
                latest[iid] = created
    return latest


def main():
    flags = [a for a in sys.argv[1:] if a.startswith("--")]

    def opt(name, default):
        if name in flags:
            i = sys.argv.index(name)
            try:
                return int(sys.argv[i + 1])
            except (IndexError, ValueError):
                sys.exit(f"{name} needs an integer")
        return default

    min_watchers = opt("--min-watchers", DEFAULT_MIN_WATCHERS)
    stale_days = opt("--stale-days", DEFAULT_STALE_DAYS)
    want_json = "--json" in flags

    now = datetime.now(timezone.utc)
    token = L.mint_access_token()

    listings = load_listings()
    sales = last_sale_by_item(token, ORDER_LOOKBACK)

    candidates = []
    for ls in listings:
        wc, active = get_watch_count(token, ls["itemId"])
        if not active or wc < min_watchers:
            continue
        last = sales.get(ls["itemId"])
        days_since_sale = (now - last).days if last else None
        if days_since_sale is not None and days_since_sale < stale_days:
            continue  # sold recently, leave it alone
        cap = OFFER_CAP.get(ls["key"], 0.05)
        floor = round(ls["price"] * (1 - cap), 2)
        candidates.append({
            "key": ls["key"],
            "itemId": ls["itemId"],
            "title": ls["title"],
            "watchers": wc,
            "daysSinceSale": days_since_sale,
            "price": ls["price"],
            "maxOfferPct": cap,
            "floorPrice": floor,
        })

    candidates.sort(key=lambda c: c["watchers"], reverse=True)

    print(f"ENV {L.env_name()}   send-offer-to-watchers candidates")
    print(f"rule: >= {min_watchers} watchers AND no sale in last {stale_days} days\n")

    if not candidates:
        print("No ripe candidates. Either nothing has >= "
              f"{min_watchers} watchers, or every watched listing sold within "
              f"{stale_days} days. Nothing to offer.")
        return

    print(f"{len(candidates)} listing(s) to send an offer on:\n")
    for c in candidates:
        sale = ("no sale in window" if c["daysSinceSale"] is None
                else f"last sale {c['daysSinceSale']}d ago")
        print("=" * 60)
        print(f"{c['key']}   ({c['watchers']} watchers, {sale})")
        print(f"  item {c['itemId']}  {c['title'][:52]}")
        print(f"  price ${c['price']:.2f}   max offer {int(c['maxOfferPct']*100)}%"
              f"   floor ${c['floorPrice']:.2f}  (do NOT go below floor)")
    print("=" * 60)
    print("\nOWNER STEPS (per listing above):")
    print("  1. Seller Hub > Marketing (or the listing's 'Send offer to buyers').")
    print("  2. Set discount so the buyer price stays >= the floor above.")
    print("  3. CADENCE GUARD (rehab): send on at most 2 to 3 listings per day,")
    print("     not all at once. Looks organic, avoids a velocity flag.")
    print("\nPASTE MESSAGE:")
    print(f"  {OFFER_MESSAGE}")

    if want_json:
        print("\nJSON:")
        print(json.dumps(candidates, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
