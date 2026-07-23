#!/usr/bin/env python3
"""sales_report.py - READ-ONLY store-wide sales tally.

order_prep.py resolves ONE buyer's order into a supplier prep plan; it can't
summarize the whole store. This walks Trading GetOrders across the full history
window and aggregates units sold + gross revenue per ItemID (mapped to the
listing titles in listings.json), so you can see which SKU actually converts.

Writes nothing, orders nothing. Just prints.

    python sales_report.py            # default: last ~270 days
    python sales_report.py --days 90  # custom lookback
"""
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import list as L
import active_listings as A

LISTINGS = Path(__file__).with_name("listings.json")


def g1(pat, s, flags=re.S):
    m = re.search(pat, s, flags)
    return m.group(1) if m else ""


def tagval(name, s):
    # tolerate attributes e.g. <TransactionPrice currencyID="USD">39.99</...>
    return g1(f"<{name}(?:\\s[^>]*)?>(.*?)</{name}>", s)


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def get_orders_window(token, t_from, t_to):
    """One GetOrders call for a <=90-day window, paginated."""
    orders = []
    page = 1
    while True:
        inner = (f"<CreateTimeFrom>{iso(t_from)}</CreateTimeFrom>"
                 f"<CreateTimeTo>{iso(t_to)}</CreateTimeTo>"
                 f"<OrderStatus>All</OrderStatus>"
                 f"<Pagination><EntriesPerPage>100</EntriesPerPage>"
                 f"<PageNumber>{page}</PageNumber></Pagination>")
        xml = A.trading("GetOrders", token, inner)
        ack = tagval("Ack", xml)
        if ack not in ("Success", "Warning"):
            print("  ! GetOrders error:", (tagval("LongMessage", xml) or xml[:400]))
            break
        orders += re.findall(r"<Order>(.*?)</Order>", xml, re.S)
        more = tagval("HasMoreOrders", xml)
        if (more or "").lower() != "true":
            break
        page += 1
    return orders


def main():
    days = 90   # eBay Trading GetOrders HARD CAP: orders >90 days are not retrievable
    argv = sys.argv[1:]
    for i, a in enumerate(argv):
        if a == "--days" and i + 1 < len(argv):
            days = min(90, int(argv[i + 1]))

    lj = json.loads(LISTINGS.read_text(encoding="utf-8"))
    title_by_id = {l["itemId"]: l["title"] for l in lj["listings"]}

    token = L.mint_access_token()
    now = datetime.now(timezone.utc)
    start = now - timedelta(days=days)

    # walk back in <=90-day windows (Trading cap)
    all_orders = []
    seen = set()
    w_to = now
    while w_to > start:
        w_from = max(start, w_to - timedelta(days=89))
        got = get_orders_window(token, w_from, w_to)
        for o in got:
            oid = tagval("OrderID", o)
            if oid not in seen:
                seen.add(oid)
                all_orders.append(o)
        w_to = w_from - timedelta(seconds=1)

    print(f"ENV {L.env_name()}   window {start.date()} .. {now.date()}   "
          f"{len(all_orders)} order(s)\n")

    # aggregate per ItemID
    agg = {}   # itemId -> {units, revenue, orders, statuses}
    variants = {}  # itemId -> {variantLabel -> units}
    total_units = total_rev = 0
    for o in all_orders:
        ostatus = tagval("OrderStatus", o)
        for tr in re.findall(r"<Transaction>(.*?)</Transaction>", o, re.S):
            iid = tagval("ItemID", tr)
            qty = int(tagval("QuantityPurchased", tr) or "1")
            price = float(tagval("TransactionPrice", tr) or "0")
            a = agg.setdefault(iid, {"units": 0, "rev": 0.0, "orders": 0,
                                     "title": tagval("Title", tr)})
            a["units"] += qty
            a["rev"] += price * qty
            a["orders"] += 1
            total_units += qty
            total_rev += price * qty
            # variant label
            vs = g1(r"<VariationSpecifics>(.*?)</VariationSpecifics>", tr)
            parts = []
            for nv in re.findall(r"<NameValueList>(.*?)</NameValueList>", vs, re.S):
                parts.append(f"{tagval('Name', nv)}={tagval('Value', nv)}")
            if parts:
                lbl = " ".join(parts)
                variants.setdefault(iid, {})
                variants[iid][lbl] = variants[iid].get(lbl, 0) + qty

    if not agg:
        print("No orders in window. (Try a bigger --days, or account may have "
              "no sales in this range.)")
        return

    rows = sorted(agg.items(), key=lambda kv: kv[1]["units"], reverse=True)
    print(f"{'ItemID':<14} {'units':>5} {'orders':>6} {'gross$':>9}  listing")
    print("-" * 78)
    for iid, a in rows:
        title = title_by_id.get(iid) or a["title"] or "(unknown/ended listing)"
        live = "" if iid in title_by_id else "  [not in listings.json]"
        print(f"{iid:<14} {a['units']:>5} {a['orders']:>6} {a['rev']:>9.2f}  "
              f"{title[:40]}{live}")
        for lbl, u in sorted(variants.get(iid, {}).items(),
                             key=lambda kv: kv[1], reverse=True):
            print(f"{'':<14} {u:>5} {'':>6} {'':>9}    - {lbl}")
    print("-" * 78)
    print(f"{'TOTAL':<14} {total_units:>5} {'':>6} {total_rev:>9.2f}")
    print("\nNote: gross = sum(TransactionPrice x qty), pre-fees/shipping. "
          "'units' = the real conversion signal for winner-concentration.")


if __name__ == "__main__":
    main()
