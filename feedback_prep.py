#!/usr/bin/env python3
"""feedback_prep.py - find delivered orders that are ripe for a feedback request
and print the buyers to nudge plus a ready-to-paste message.

READ-ONLY. Talks to eBay Trading GetOrders + GetFeedback only. Writes nothing,
sends nothing. This tool tells you WHO to request and hands you the copy.

THE LAST STEP CANNOT BE AUTOMATED, and that is eBay's limit, not a policy
choice here. Checked 2026-08-04: Trading answers ErrorCode 2 "Unsupported API
call" for both RequestFeedback and SendFeedbackReminder, the same answer an
invented verb gets, while GetFeedback succeeds and LeaveFeedback returns a
validation error (10009) proving a real verb behind it. There is no REST
feedback API either. Nor is there a "Request feedback" button: the owner looked
through every Seller Hub order menu on 2026-10-13 and found none, so the request
is a Seller Hub "Message buyer" with the paste message below, sent by the owner.
Unlike offers-to-watchers, which looked browser-bound and turned out to have a
complete API (see watchers_send.py), this one really is browser-bound.
Do not go looking for it again.

    python feedback_prep.py                 # default window
    python feedback_prep.py --ship-min 10   # loosen "likely delivered" cutoff
    python feedback_prep.py --json          # also emit machine-readable list
    python feedback_prep.py sent <order id> # record a request the owner sent, so it is never asked twice

Candidate rule (per order line):
  * order has a ShippedTime (it left the door), no more than --ship-max days ago, AND
  * it ARRIVED at least ARRIVED_MIN day ago, by eBay's delivery date or the supplier's tracking
    (order_guard.py keeps both in product data/deliveries.json), so the ask lands while the buyer
    is happiest (owner "Yes all", 2026-10-27). Only when no arrival is known does the old proxy
    apply: shipped at least --ship-min days ago, AND
  * the buyer has NOT already left feedback on that item (cross-checked against
    GetFeedback: a FeedbackDetail whose CommentingUser == the buyer and ItemID
    matches = already reviewed -> skip).

DELIVERY CAVEAT: an order with no recorded arrival falls back to "days since ship", a proxy;
China-ship transit is long, hence the --ship-min of 12. Each row says which one it used.
"""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import list as L
import active_listings as A

DEFAULT_LOOKBACK = 30   # days of orders to scan: GetOrders answers Failure past 30 (2026-10-12)
DEFAULT_SHIP_MIN = 12   # min days since ship to assume delivered + used
DEFAULT_SHIP_MAX = 60   # don't nag orders older than this
ARRIVED_MIN = 1         # days after arrival before asking (owner: "1 to 2 days after it arrives")
SENT = Path(__file__).with_name("product data") / "feedback_requests.json"   # order id -> date the owner asked

REQUEST_MESSAGE = (
    "Hi, thanks for your order from wavebreak8. Hope it is working out well. "
    "If you have a minute, a quick feedback rating really helps a "
    "small shop like ours. Any issue at all, reply here first and we will make "
    "it right, no hassle."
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
        d = datetime.fromisoformat(s)
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)   # a bare day from deliveries.json
    except ValueError:
        # eBay sometimes has milliseconds without offset handling above
        try:
            return datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
        except ValueError:
            return None


def days_ago(dt, now):
    if not dt:
        return None
    return (now - dt).days


def get_orders(token, days):
    xml = A.trading("GetOrders", token,
                    f"<NumberOfDays>{days}</NumberOfDays><OrderStatus>All</OrderStatus>")
    if tagval("Ack", xml) == "Failure":   # a failed read, never "nothing to request"
        sys.exit(f"GetOrders failed: {tagval('ShortMessage', xml)}")
    return re.findall(r"<Order>(.*?)</Order>", xml, re.S)


def parse_order(o):
    ship_name = tagval("Name", g1(r"<ShippingAddress>(.*?)</ShippingAddress>", o))
    lines = []
    ship_times = []
    arrived = ""
    for tr in re.findall(r"<Transaction>(.*?)</Transaction>", o, re.S):
        st = tagval("ShippedTime", tr)
        if st:
            ship_times.append(st)
        arrived = tagval("ActualDeliveryTime", tr) or arrived
        lines.append({
            "itemId": tagval("ItemID", tr),
            "title": tagval("Title", tr),
            "qty": int(tagval("QuantityPurchased", tr) or "1"),
            "shippedTime": st,
        })
    latest_ship = max(ship_times) if ship_times else ""
    return {
        "orderId": tagval("OrderID", o),
        "buyer": tagval("BuyerUserID", o),
        "shipName": ship_name,
        "createdTime": tagval("CreatedTime", o),
        "shippedTime": latest_ship,
        "arrivedTime": arrived,
        "lines": lines,
    }


def get_reviewed_pairs(token):
    """Return a set of (buyer_lower, itemId) the buyer has already left feedback on."""
    xml = A.trading("GetFeedback", token,
                    "<DetailLevel>ReturnAll</DetailLevel>"
                    "<Pagination><EntriesPerPage>200</EntriesPerPage>"
                    "<PageNumber>1</PageNumber></Pagination>")
    pairs = set()
    for fd in re.findall(r"<FeedbackDetail>(.*?)</FeedbackDetail>", xml, re.S):
        user = (tagval("CommentingUser", fd) or "").lower()
        item = tagval("ItemID", fd)
        if user and item:
            pairs.add((user, item))
    return pairs


def main():
    if sys.argv[1:2] == ["sent"]:
        if len(sys.argv) != 3 or not re.fullmatch(r"\d{2}-\d{5}-\d{5}", sys.argv[2]):
            sys.exit("usage: python feedback_prep.py sent <order id, like 10-15236-15568>")
        sent = json.loads(SENT.read_text(encoding="utf-8")) if SENT.exists() else {}
        sent[sys.argv[2]] = datetime.now(timezone.utc).date().isoformat()
        SENT.write_text(json.dumps(sent, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        return print(f"recorded: order {sys.argv[2]} asked for feedback on {sent[sys.argv[2]]}; it will not be listed again")
    flags = [a for a in sys.argv[1:] if a.startswith("--")]

    def opt(name, default):
        if name in flags:
            i = sys.argv.index(name)
            try:
                return int(sys.argv[i + 1])
            except (IndexError, ValueError):
                sys.exit(f"{name} needs an integer")
        return default

    ship_min = opt("--ship-min", DEFAULT_SHIP_MIN)
    ship_max = opt("--ship-max", DEFAULT_SHIP_MAX)
    lookback = opt("--days", DEFAULT_LOOKBACK)
    want_json = "--json" in flags

    now = datetime.now(timezone.utc)
    token = L.mint_access_token()

    sent = json.loads(SENT.read_text(encoding="utf-8")) if SENT.exists() else {}
    orders = [parse_order(o) for o in get_orders(token, lookback)]
    reviewed = get_reviewed_pairs(token)
    import order_guard
    arrivals = order_guard.load_deliveries()

    candidates = []
    for o in orders:
        if not o["shippedTime"]:
            continue
        d = days_ago(parse_dt(o["shippedTime"]), now)
        if d is None or d > ship_max:
            continue
        arrived = parse_dt(o["arrivedTime"]) or parse_dt((arrivals.get(o["orderId"]) or {}).get("arrived"))
        a = days_ago(arrived, now)
        if (a < ARRIVED_MIN) if a is not None else (d < ship_min):
            continue
        if o["orderId"] in sent:   # asked once already; never ask a buyer twice
            continue
        # skip if buyer already left feedback on every line item
        unreviewed = [ln for ln in o["lines"]
                      if (o["buyer"].lower(), ln["itemId"]) not in reviewed]
        if not unreviewed:
            continue
        candidates.append({"order": o, "daysSinceShip": d, "daysSinceArrival": a, "unreviewed": unreviewed})

    candidates.sort(key=lambda c: c["daysSinceShip"], reverse=True)

    print(f"ENV {L.env_name()}   feedback-request candidates")
    print(f"window: arrived {ARRIVED_MIN}+ days ago (or, with no arrival on record, shipped {ship_min}+ days ago),"
          f" shipped at most {ship_max} days ago, buyer has not left feedback yet\n")

    if not candidates:
        print("No ripe candidates. Either nothing shipped in the window, or every "
              "shipped order already has buyer feedback. Nothing to request.")
        return

    print(f"{len(candidates)} order(s) to request feedback on:\n")
    for c in candidates:
        o = c["order"]
        print("=" * 60)
        print(f"BUYER {o['buyer']}   ({o['shipName']})")
        print(f"  order {o['orderId']}   shipped {c['daysSinceShip']}d ago, "
              + (f"arrived {c['daysSinceArrival']}d ago" if c["daysSinceArrival"] is not None
                 else "arrival unknown: check the tracking before asking"))
        for ln in c["unreviewed"]:
            print(f"  item {ln['itemId']}  {ln['title'][:52]}")
    print("=" * 60)
    print("\nOWNER STEPS (per buyer above):")
    print("  1. Seller Hub > Orders > the order's three-dot menu > Message buyer, and paste the message.")
    print("     (eBay has no Request feedback button. Offer nothing in return.)")
    print("  2. (optional) Leave the buyer a positive - reciprocity nudges them back.")
    print("  3. If any buyer messages a complaint, refund-first via the guarantee.")
    print("  4. Then: python feedback_prep.py sent <order id>, so the buyer is never asked twice.")
    print("\nPASTE MESSAGE:")
    print(f"  {REQUEST_MESSAGE}")

    if want_json:
        print("\nJSON:")
        print(json.dumps([
            {"buyer": c["order"]["buyer"], "order": c["order"]["orderId"],
             "daysSinceShip": c["daysSinceShip"],
             "items": [{"itemId": ln["itemId"], "title": ln["title"]}
                       for ln in c["unreviewed"]]}
            for c in candidates], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
