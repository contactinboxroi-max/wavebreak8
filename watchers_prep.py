#!/usr/bin/env python3
"""watchers_prep.py - find live listings ripe for a Send-Offer-to-Watchers nudge
and print each one with its capped offer percent and floor price.

READ-ONLY. Talks to eBay Trading GetItem (IncludeWatchCount) + GetOrders only.
Writes nothing, sends nothing. It tells you WHICH listings qualify, the deepest
discount that still clears the margin floor on EVERY tier, and the copy.

    python watchers_prep.py                 # default: >=3 watchers, no 7d sale
    python watchers_prep.py --min-watchers 5
    python watchers_prep.py --stale-days 10 # widen "no recent sale" window
    python watchers_prep.py --json

Candidate rule (per listing):
  * listing is Active, AND
  * WatchCount >= --min-watchers, AND
  * no order for that item in the last --stale-days days.

Two hard blockers, both learned the expensive way on 2026-07-28:

  1. VARIATIONS. eBay Offers to Buyers does not support multi-variation
     listings. pro-dive (8 variations) returns "Listings not eligible for
     offers" in Seller Hub no matter the depth. Such listings print as
     BLOCKED so nobody burns an afternoon trying to send one.

  2. MARGIN. OFFER_CAP below is a PRICE cap only. It says nothing about
     profit. The 15% cap on pro-dive computes to $0.67 net (1.4%) on the
     complete tier. So the cap is now only a ceiling: the printed depth is
     the deepest whole percent that also keeps EVERY tier at or above
     MARGIN_FLOOR. An offer discounts all tiers, never just the headline one.
"""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import charter
import list as L
import active_listings as A

DEFAULT_MIN_WATCHERS = 3

# The owner's brother watches the store's listings to show support (owner, 2026-09-27: "There
# are no people watching, it's just my little brother showing support."). eBay counts one
# watch per account per listing, so at most ONE watcher on any listing is him. Subtracted
# before any rule reads the count, so a 1-watcher listing is not mistaken for a buyer.
# A listing with more than one watcher still has other people on it (pro-dive read 17).
KNOWN_FRIENDLY_WATCHERS = 1
DEFAULT_STALE_DAYS = 7
ORDER_LOOKBACK = 30  # days of orders to scan for "recent sale"

# Fees come from listings.json through list.net_at_tax, NEVER a constant here. They were
# hardcoded at 0.135 / 0.40 until 2026-08-03 and made every depth about 2 points too
# generous; this is the script that enforces the offers-to-buyers margin floor. Since
# 2026-09-24 (owner go) the floor is judged for a buyer at the charter's highest US tax,
# which lands on the supplier cost (costBeforeTax) and on eBay's fee basis.
BUYER_TAX = charter.limit("buyer_tax_ceiling")
# CLAUDE.md hard floor: no tier may land under this post-discount. The value lives in the
# owner's charter (limit offer_min_margin), so it has one home.
MARGIN_FLOOR = charter.limit("offer_min_margin")

# The owner's ceiling on any offer (charter limit offer_max_pct, 10% from 2026-11-08). A listing
# not named below gets this cap; one named below gets the lower of the two.
OFFER_MAX = charter.limit("offer_max_pct")


def cap_for(key):
    return min(OFFER_CAP.get(key, OFFER_MAX), OFFER_MAX)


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

# Owner "Yes 1 to 4", 2026-10-12: "out on the water" fitted only the water kits, and no record
# backs "Fast tracked shipping" (delivery is eBay's estimate from the shipping policy).
OFFER_MESSAGE = (
    "Thanks for watching. Here is a little off the price if you still want it."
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
            "promotedPct": float(ls.get("promotedPct", 0.0)),
            "cat": L.category_of(ls["key"]),     # its fee rate (list.fees_basis)
            "tiers": [{"tier": t.get("tier", ""),
                       "price": float(t["price"]),
                       "cost": float(t["costBeforeTax"])} for t in ls["tiers"]],
        })
    return out


def net_at(price, cost, promoted_pct, disc, cat=None):
    """Post-discount net dollars and margin for ONE tier, for a buyer at the highest US tax.

    An offer discounts EVERY variation tier, not just the one you had in mind,
    so callers must run this over all tiers and take the worst. cat: the eBay category id.
    """
    buyer = price * (1 - disc)
    net = L.net_at_tax(buyer, cost, BUYER_TAX, promoted_pct, cat=cat)
    return buyer, net, (net / buyer if buyer else 0.0)


def safe_max_discount(ls, price_cap):
    """Deepest whole-percent discount (<= price_cap) keeping EVERY tier >= MARGIN_FLOOR.

    Returns (best_pct, per_tier_rows_at_best). best_pct is 0 when even a 0%
    offer cannot clear the floor, which means the listing has no discount room
    at all and the real fix is cost, not a shallower offer.
    """
    best = 0
    for pct in range(int(price_cap * 100), -1, -1):
        d = pct / 100.0
        if all(net_at(t["price"], t["cost"], ls["promotedPct"], d, ls.get("cat"))[2] >= MARGIN_FLOOR
               for t in ls["tiers"]):
            best = pct
            break
    rows = []
    for t in ls["tiers"]:
        buyer, net, margin = net_at(t["price"], t["cost"], ls["promotedPct"], best / 100.0, ls.get("cat"))
        rows.append({"tier": t["tier"], "buyer": round(buyer, 2),
                     "net": round(net, 2), "margin": round(margin, 4)})
    return best, rows


def get_watch_count(token, item_id):
    """Return (watchCount:int, active:bool, hasVariations:bool).

    hasVariations matters: eBay's Offers to Buyers does NOT support
    multi-variation listings. Seller Hub answers "Listings not eligible for
    offers" and there is no way through. Confirmed live 2026-07-28 on pro-dive
    (8 variations, rejected) vs snorkel-care (single SKU, Eligible (1)).
    """
    xml = A.trading("GetItem", token,
                    f"<ItemID>{item_id}</ItemID><IncludeWatchCount>true</IncludeWatchCount>")
    wc = tagval("WatchCount", xml)
    state = tagval("ListingStatus", xml)  # Active / Completed / Ended
    has_var = "<Variations>" in xml
    raw = int(wc) if wc.isdigit() else 0
    return (max(0, raw - KNOWN_FRIENDLY_WATCHERS), state == "Active", has_var)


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
        wc, active, has_var = get_watch_count(token, ls["itemId"])
        if not active or wc < min_watchers:
            continue
        last = sales.get(ls["itemId"])
        days_since_sale = (now - last).days if last else None
        if days_since_sale is not None and days_since_sale < stale_days:
            continue  # sold recently, leave it alone
        cap = cap_for(ls["key"])
        floor = round(ls["price"] * (1 - cap), 2)
        safe_pct, tier_rows = safe_max_discount(ls, cap)
        candidates.append({
            "key": ls["key"],
            "itemId": ls["itemId"],
            "title": ls["title"],
            "watchers": wc,
            "daysSinceSale": days_since_sale,
            "price": ls["price"],
            "maxOfferPct": cap,
            "floorPrice": floor,
            "hasVariations": has_var,
            "sendable": (not has_var) and safe_pct > 0,
            "safeMaxPct": safe_pct,
            "tiers": tier_rows,
        })

    # Sendable first, then most watchers. Blocked ones still print, with the reason.
    candidates.sort(key=lambda c: (c["sendable"], c["watchers"]), reverse=True)

    print(f"ENV {L.env_name()}   send-offer-to-watchers candidates")
    print(f"rule: >= {min_watchers} watchers AND no sale in last {stale_days} days\n")

    if not candidates:
        print("No ripe candidates. Either nothing has >= "
              f"{min_watchers} watchers, or every watched listing sold within "
              f"{stale_days} days. Nothing to offer.")
        return

    sendable = [c for c in candidates if c["sendable"]]
    blocked = [c for c in candidates if not c["sendable"]]

    print(f"{len(candidates)} watched listing(s): "
          f"{len(sendable)} sendable, {len(blocked)} blocked\n")
    for c in candidates:
        sale = ("no sale in window" if c["daysSinceSale"] is None
                else f"last sale {c['daysSinceSale']}d ago")
        print("=" * 62)
        mark = "SENDABLE" if c["sendable"] else "BLOCKED"
        print(f"[{mark}] {c['key']}   ({c['watchers']} watchers, {sale})")
        print(f"  item {c['itemId']}  {c['title'][:52]}")
        if c["hasVariations"]:
            print("  BLOCKED: multi-variation listing. eBay Offers to Buyers does not")
            print("           support variations. Seller Hub returns 'Listings not")
            print("           eligible for offers'. No depth makes this sendable.")
        elif c["safeMaxPct"] == 0:
            print(f"  BLOCKED: no depth clears the {int(MARGIN_FLOOR*100)}% margin floor.")
            print("           Landed cost is the problem, not the offer size.")
        else:
            print(f"  send at up to {c['safeMaxPct']}% off "
                  f"(price cap {int(c['maxOfferPct']*100)}%, margin-checked)")
        # Suppress the tier table on a variation block: printing buyer prices
        # for a send that can never happen just invites someone to try it.
        if not c["hasVariations"]:
            for t in c["tiers"]:
                print(f"    {t['tier'][:28]:<28} buyer ${t['buyer']:>6.2f}  "
                      f"net ${t['net']:>6.2f}  {t['margin']*100:>5.1f}%")
    print("=" * 62)

    if not sendable:
        print("\nNothing sendable today. Do NOT hand-drive a blocked listing.")
        return

    print("\nSTEPS (per SENDABLE listing above):")
    print("  API PATH (preferred, works from any device):")
    for c in sendable:
        print(f"    python watchers_send.py {c['key']} --commit")
    print("    Dry-run first by dropping --commit. It re-checks eBay's own")
    print("    eligibility list and every tier's margin before it will send,")
    print("    and it has NO 'automated offer' concept: one call, one offer.")
    print("  SELLER HUB FALLBACK (only if the API path fails):")
    print("    1. Seller Hub > Listings > tick the row > Sell it faster > Send offers.")
    print("    2. Type = Percent off. Use the % field, never a flat dollar amount:")
    print("       a percent scales every tier, a dollar amount does not.")
    print("    3. UNCHECK 'Send automated offer'. It is ON by default and turns a")
    print("       one-time send into a 7-day standing auto-offer rule.")
    print("    4. Ignore eBay's suggested depth. It is not margin-aware.")
    print("  CADENCE GUARD (rehab): at most 2 to 3 listings per day,")
    print("  not all at once. Looks organic, avoids a velocity flag.")
    print("\nPASTE MESSAGE:")
    print(f"  {OFFER_MESSAGE}")

    if want_json:
        print("\nJSON:")
        print(json.dumps(candidates, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
