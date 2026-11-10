#!/usr/bin/env python3
"""scorecard.py - the weekly scorecard: is the plan working. READ-ONLY.

Built 2026-09-24 for the owner's "feedback products" plan (docs/owner-decisions.md, FIFTH amendment): list
cheap single products at $1+ profit, get about 20 sales by mid-November, because 8 of the 10
supporting positives age out between 2026-11-27 and 2026-12-30 and only about half of buyers
leave feedback. One page answers: sales and estimated profit, progress to that goal, the
feedback count and its decay, and which new listings have gone 30 days without a sale (the
30-day cleanup: those are PROPOSED for ending; ending one is a LISTING action that wants a go).

    python scorecard.py

Exit 0 printed, 1 could not read eBay (never printed as a clean week).

THREE THINGS THIS CANNOT SEE, stated so nobody reads more into it:
- The FEEDBACK % is a plain 12-month count off GetFeedback (10 positive, 2 negative = 83.3% on
  2026-09-24). eBay's badge uses its own rules and read 81.8% on 2026-09-19. GetFeedback returns
  no percentage field (checked 2026-09-24), so the badge itself is only on the profile page.
- PROFIT is an ESTIMATE from listings.json (landed cost per tier, fees from list.fees_model()),
  and it counts the promoted fee on EVERY sale although eBay charges it only on ad-attributed
  ones, so it errs low. Sell Finances is the authority.
- "New listing" means an eBay StartTime on or after 2026-09-23 (the pivot), read off the live
  listing, so no registry field is added for it.
"""
import json
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import charter
import list as L
import active_listings as A
import order_prep as OP

# The goal lives in the owner's charter (goal feedback-runway), so it has one home.
_GOAL = charter.goal("feedback-runway")
GOAL_SALES, GOAL_DATE = _GOAL["target"], date.fromisoformat(_GOAL["by"])  # from charter.
PLAN_START = datetime.fromisoformat(_GOAL["since"]).replace(tzinfo=timezone.utc)  # from charter.
NEW_SINCE = datetime(2026, 9, 23, tzinfo=timezone.utc)
CLEANUP_DAYS = 30
LISTINGS = Path(__file__).with_name("listings.json")


def when(s):
    return datetime.strptime(s.strip()[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)


def trading(call, inner, tok):
    xml = A.trading(call, tok, inner)
    if not re.search(r"<Ack>(Success|Warning)</Ack>", xml):
        raise RuntimeError(f"{call} failed: {OP.tagval('LongMessage', xml) or xml[:150]}")
    return xml


def sales(tok, now):
    """Every sold line in the last 89 days (GetOrders' reach): item, sku, qty, price, time."""
    iso = lambda t: t.strftime("%Y-%m-%dT%H:%M:%S.000Z")
    out, page = [], 1
    while True:
        xml = trading("GetOrders", f"<CreateTimeFrom>{iso(now - timedelta(days=89))}</CreateTimeFrom>"
                      f"<CreateTimeTo>{iso(now)}</CreateTimeTo><OrderRole>Seller</OrderRole>"
                      "<OrderStatus>All</OrderStatus><Pagination><EntriesPerPage>100</EntriesPerPage>"
                      f"<PageNumber>{page}</PageNumber></Pagination>", tok)
        for o in re.findall(r"<Order>(.*?)</Order>", xml, re.S):
            if OP.tagval("OrderStatus", o) in ("Cancelled", "CancelPending", "Inactive"):
                continue
            t = when(OP.tagval("CreatedTime", o))
            for tr in re.findall(r"<Transaction>(.*?)</Transaction>", o, re.S):
                price = re.search(r"<TransactionPrice[^>]*>(.*?)</TransactionPrice>", tr)
                out.append({"item": OP.tagval("ItemID", tr), "sku": OP.tagval("SKU", tr),
                            "qty": int(OP.tagval("QuantityPurchased", tr) or 1),
                            "price": float(price.group(1)) if price else 0.0, "at": t,
                            "order": OP.tagval("OrderID", o)})
        if OP.tagval("HasMoreOrders", xml).lower() != "true":
            return out
        page += 1


def feedback(tok):
    """(time, 'Positive'|'Negative'|'Neutral') for every feedback received as SELLER."""
    xml = trading("GetFeedback", "<DetailLevel>ReturnAll</DetailLevel><Pagination>"
                  "<EntriesPerPage>200</EntriesPerPage><PageNumber>1</PageNumber></Pagination>", tok)
    # ponytail: one page of 200. Paginate when lifetime feedback passes 200 (29 on 2026-09-24).
    return [(when(OP.tagval("CommentTime", f)), OP.tagval("CommentType", f))
            for f in re.findall(r"<FeedbackDetail>(.*?)</FeedbackDetail>", xml, re.S)
            if OP.tagval("Role", f) == "Seller"]


def stock(it):
    """(units, value) one live listing offers: each option's units listed minus sold at its own
    price, or a single listing's available units at its price. eBay counts these toward the
    monthly selling limit (goals.limit_words). A missing quantity or price raises, never 0."""
    price = lambda name, s: float(re.search(rf"<{name}(?:\s[^>]*)?>([^<]*)</{name}>", s).group(1))
    rows = [(int(OP.tagval("Quantity", v)) - int(OP.tagval("QuantitySold", v) or 0),
             price("StartPrice", v)) for v in re.findall(r"<Variation>(.*?)</Variation>", it, re.S)]
    rows = rows or [(int(OP.tagval("QuantityAvailable", it)), price("CurrentPrice", it))]
    return sum(q for q, _ in rows), sum(q * p for q, p in rows)


def live_listings(tok):
    out, page = [], 1
    while True:
        xml = trading("GetMyeBaySelling", "<ActiveList><Include>true</Include><Pagination>"
                      f"<EntriesPerPage>200</EntriesPerPage><PageNumber>{page}</PageNumber>"
                      "</Pagination></ActiveList>", tok)
        for it in re.findall(r"<Item>(.*?)</Item>", xml, re.S):
            units, value = stock(it)
            out.append({"item": OP.tagval("ItemID", it), "title": OP.tagval("Title", it),
                        "start": when(OP.tagval("StartTime", it)), "units": units, "value": value})
        pages = re.search(r"<TotalNumberOfPages>(\d+)</TotalNumberOfPages>", xml)
        if not pages or page >= int(pages.group(1)):
            return out
        page += 1


def profit(line, reg, fee_pct, fee_fixed):
    """Estimated net for one sold line, or None when the registry cannot price it."""
    l = reg.get(line["item"])
    if not l:
        return None
    tiers = l.get("tiers") or []
    t = next((t for t in tiers if line["sku"] and line["sku"] in (t.get("skus") or [])),
             tiers[0] if len(tiers) == 1 else None)
    if not t or t.get("landed") is None:
        return None
    unit = line["price"] * (1 - fee_pct - float(l.get("promotedPct") or 0)) - t["landed"]
    return unit * line["qty"] - fee_fixed


def window(fb, at):
    """Positive and negative counts inside eBay's 12-month window as of `at`."""
    inside = [k for t, k in fb if at - timedelta(days=365) < t <= at]
    return inside.count("Positive"), inside.count("Negative")


def pct(p, n):
    return f"{100 * p / (p + n):.1f}%" if p + n else "no feedback"


def runway(fb, now, until, per_month):
    """[(day, positives, negatives)] for `now` and for every later day to `until` on which the
    12-month count changes, if `per_month` new positives arrive from now on (evenly spaced, the
    first one 30 / per_month days from now) and no new negative does. A count by eBay's 12-month
    window as window() reads it, each day taken at its end; eBay's own badge has matched this
    count since the 2026-11-08 read (docs/account-standing.md) but is eBay's to compute."""
    year = timedelta(days=365)
    end = lambda d: d.replace(hour=23, minute=59, second=59, microsecond=0)
    new, step = [], (timedelta(days=30) / per_month if per_month else None)
    t = now + step if step else None
    while t and t <= until:
        new.append((t, "Positive"))
        t += step
    rows = list(fb) + new
    days = {end(now), end(until)} | {end(t) for t, _ in new}
    days |= {end(t + year) for t, _ in rows if now < t + year <= until}
    out, last = [], None
    for d in sorted(days):
        got = window(rows, d)
        if got != last or d == end(until):
            out.append((d.date(), *got))
        last = got
    return out


def runway_report(until_s="2027-04-27"):
    """python scorecard.py runway [YYYY-MM-DD]: the feedback percentage on each date it changes,
    with 0, 1 and 2 new positives a month, from today's real rows."""
    now = datetime.now(timezone.utc)
    until = datetime.fromisoformat(until_s).replace(tzinfo=timezone.utc)
    try:
        fb = feedback(L.mint_access_token())
    except (Exception, SystemExit) as e:
        print(f"RUNWAY COULD NOT READ eBay: {type(e).__name__}: {e}")
        return 1
    p, n = window(fb, now)
    print(f"FEEDBACK RUNWAY {now:%Y-%m-%d} to {until:%Y-%m-%d}. Today: {p} positive, {n} negative = {pct(p, n)} "
          f"({len(fb)} ratings as seller in all).")
    inside = sorted((t, k) for t, k in fb if now - timedelta(days=365) < t <= now)
    print("Ratings in the 12 months, with the day each stops counting:")
    for t, k in inside:
        print(f"  {t:%Y-%m-%d} {k:<8} stops counting {t + timedelta(days=365):%Y-%m-%d}")
    for k in (0, 1, 2):
        print(f"\nWith {k} new positive(s) a month and no new negative:")
        for d, pos, neg in runway(fb, now, until, k):
            print(f"  {d}  {pos} positive, {neg} negative = {pct(pos, neg)}")
    print("\nA projection from today's rows, not a forecast of sales. A new negative is not modelled.")
    return 0


def main():
    now = datetime.now(timezone.utc)
    try:
        tok = L.mint_access_token()
        sold, fb, live = sales(tok, now), feedback(tok), live_listings(tok)
    except (Exception, SystemExit) as e:
        print(f"SCORECARD COULD NOT READ eBay: {type(e).__name__}: {e}")
        print("Nothing is proven about this week. Do NOT read it as a quiet week.")
        return 1
    reg = {l["itemId"]: l for l in json.loads(LISTINGS.read_text())["listings"]}
    fee_pct, fee_fixed = L.fees_model()

    print(f"SCORECARD {now:%Y-%m-%d}\n")
    for label, days in (("last 7 days ", 7), ("last 30 days", 30)):
        rows = [s for s in sold if s["at"] > now - timedelta(days=days)]
        est = [profit(s, reg, fee_pct, fee_fixed) for s in rows]
        unknown = sum(e is None for e in est)
        print(f"SALES      {label}: {len({s['order'] for s in rows})} order(s), "
              f"{sum(s['qty'] for s in rows)} unit(s), ${sum(s['price'] * s['qty'] for s in rows):.2f}, "
              f"est. profit ${sum(e for e in est if e is not None):.2f}"
              + (f" ({unknown} line(s) not priceable from listings.json)" if unknown else ""))

    since = len({s["order"] for s in sold if s["at"] >= PLAN_START})
    left = (GOAL_DATE - now.date()).days
    print(f"GOAL       {since} of {GOAL_SALES} sales since {PLAN_START:%Y-%m-%d}, "
          f"{left} days left to {GOAL_DATE}")

    p, n = window(fb, now)
    week = [k for t, k in fb if t > now - timedelta(days=7)]
    print(f"FEEDBACK   12 months: {p} positive, {n} negative = {pct(p, n)} (a count; the figure buyers "
          f"see is eBay's own, read it on a live listing). New this week: {len(week)}")
    ahead = "  ".join(f"{d}d: {pct(*window(fb, now + timedelta(days=d)))}" for d in (30, 60, 100))
    print(f"           if no new feedback arrives:  {ahead}")

    units = {}
    for s in sold:
        units[s["item"]] = units.get(s["item"], 0) + s["qty"]
    new = sorted((x for x in live if x["start"] >= NEW_SINCE), key=lambda x: x["start"])
    print(f"LISTINGS   {len(live)} live, {len(new)} new since {NEW_SINCE:%Y-%m-%d}")
    for x in new:
        key = reg.get(x["item"], {}).get("key") or x["title"][:40]
        print(f"             {key}  {x['item']}  age {(now - x['start']).days}d  "
              f"sold {units.get(x['item'], 0)}")
    stale = [x for x in new if (now - x["start"]).days >= CLEANUP_DAYS and not units.get(x["item"])]
    print("NO SALE IN 30 DAYS (propose ending, needs the owner's go): "
          + (", ".join(reg.get(x["item"], {}).get("key") or x["item"] for x in stale) or "none"))
    best = sorted(((u, i) for i, u in units.items()), reverse=True)[:5]
    print("SELLING (89 days): " + (", ".join(
        f"{reg.get(i, {}).get('key') or i} x{u}" for u, i in best) or "nothing"))
    return 0


def selftest():
    now = datetime(2026, 9, 24, tzinfo=timezone.utc)
    fb = [(datetime(2025, 12, 1, tzinfo=timezone.utc), "Positive"),
          (datetime(2026, 4, 27, tzinfo=timezone.utc), "Negative"),
          (datetime(2026, 9, 1, tzinfo=timezone.utc), "Positive")]
    assert window(fb, now) == (2, 1)
    assert window(fb, now + timedelta(days=100)) == (1, 1)     # the December positive aged out
    assert pct(2, 1) == "66.7%" and pct(0, 0) == "no feedback"
    reg = {"1": {"tiers": [{"landed": 4.85, "skus": ["a"]}], "promotedPct": 0.02},
           "2": {"tiers": [{"landed": 10, "skus": ["x"]}, {"landed": 20, "skus": ["y"]}]}}
    line = {"item": "1", "sku": "", "qty": 1, "price": 7.99}
    assert round(profit(line, reg, 0.1554, 0.40), 2) == 1.34   # the organizer's documented $1.34
    assert profit({**line, "item": "2", "sku": "zzz"}, reg, 0.1554, 0.40) is None
    assert profit({**line, "item": "2", "sku": "y", "price": 30}, reg, 0.1554, 0.40) < 5
    assert profit({**line, "item": "9"}, reg, 0.1554, 0.40) is None
    # The runway: one December positive and one April negative, read on 2026-11-10.
    d = lambda y, m, dd: datetime(y, m, dd, 12, tzinfo=timezone.utc)
    fb2 = [(d(2025, 12, 1), "Positive"), (d(2026, 4, 27), "Negative"), (d(2026, 10, 21), "Positive")]
    r0 = runway(fb2, d(2026, 11, 10), d(2027, 4, 27), 0)
    assert r0[0] == (d(2026, 11, 10).date(), 2, 1), r0
    assert (d(2026, 12, 1).date(), 1, 1) in r0, r0                 # the December positive stops counting
    assert r0[-1] == (d(2027, 4, 27).date(), 1, 0), r0             # the negative ages out on the last day
    r1 = runway(fb2, d(2026, 11, 10), d(2027, 4, 27), 1)
    assert (d(2026, 12, 10).date(), 2, 1) in r1, r1                # the first new positive lands 30 days on
    assert r1[-1][1] == 1 + 5, r1                                  # 5 arrivals by 2027-04-27, one a month
    r2 = runway(fb2, d(2026, 11, 10), d(2027, 4, 27), 2)
    assert r2[-1][1] == 1 + 11 and r2[-1][2] == 0, r2              # 11 arrivals at one every 15 days
    assert all(a[0] < b[0] for a, b in zip(r2, r2[1:])), "days in order, each once"
    print("scorecard selftest: OK")
    return 0


if __name__ == "__main__":
    if "runway" in sys.argv[1:2]:
        sys.exit(runway_report(*sys.argv[2:3]))
    sys.exit(selftest() if "--selftest" in sys.argv else main())
