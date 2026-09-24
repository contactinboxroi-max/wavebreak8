#!/usr/bin/env python3
"""new_orders.py - store-wide UNSHIPPED order check.

The gap this fills: order_prep.py resolves ONE named buyer's order into a
supplier prep plan, and sales_report.py tallies history. Neither answers the
question a monitor actually needs to ask, which is "is there anything sitting
unshipped RIGHT NOW". Without that, a sale is only noticed when someone
remembers to look.

READ-ONLY. Trading GetOrders only. Writes nothing, orders nothing.

    python new_orders.py             # unshipped orders in the last 30 days
    python new_orders.py --days 60   # wider window
    python new_orders.py --quiet     # print only when something needs action

EXIT CODES (so a scheduled run can branch without parsing text):
    0  nothing unshipped, no action needed
   10  at least one unshipped order, action needed
    1  could not be determined (credentials missing, API error)

Exit 1 matters as much as exit 10: a check that cannot run must never look
like a clean bill of health. Same principle as audit_specifics.py refusing to
print a failed read as "0 aspects".

Handling time is TARGET_DAYS=2 (handling_time_apply.py), so an order older
than that is already eating into the dispatch window and is flagged LATE RISK.
Late shipment rate is currently 0.00% (0/8) and worth keeping there.
"""
import sys
from datetime import datetime, timezone

import list as L
import order_prep as OP

HANDLING_DAYS = 2


def order_age_days(o):
    """Age in days from <CreatedTime>, or None if eBay did not give one."""
    ct = OP.tagval("CreatedTime", o)
    if not ct:
        return None
    try:
        t = datetime.strptime(ct.strip(), "%Y-%m-%dT%H:%M:%S.%fZ")
    except ValueError:
        try:
            t = datetime.strptime(ct.strip(), "%Y-%m-%dT%H:%M:%SZ")
        except ValueError:
            return None
    return (datetime.now(timezone.utc) - t.replace(tzinfo=timezone.utc)).days


def main():
    argv = sys.argv[1:]
    quiet = "--quiet" in argv
    days = 30
    if "--days" in argv:
        try:
            days = int(argv[argv.index("--days") + 1])
        except (IndexError, ValueError):
            print("--days needs a number")
            return 1

    try:
        raw = OP.get_orders(days=days, status="All")
    except Exception as e:
        # Never let an unreadable store render as an empty one.
        print(f"COULD NOT CHECK ORDERS: {type(e).__name__}: {e}")
        print("Nothing is proven about the store. Do NOT read this as 'no orders'.")
        return 1

    pending = []
    for o in raw:
        parsed = OP.parse_order(o)
        unshipped = [ln for ln in parsed["lines"] if not ln["shipped"]]
        if unshipped:
            parsed["age"] = order_age_days(o)
            parsed["unshipped"] = unshipped
            pending.append(parsed)

    if not pending:
        if not quiet:
            print(f"ENV {L.env_name() if hasattr(L, 'env_name') else ''}".rstrip())
            print(f"No unshipped orders in the last {days} days. Nothing to do.")
        return 0

    print(f"{len(pending)} UNSHIPPED ORDER(S) in the last {days} days.")
    print()
    for p in pending:
        age = p["age"]
        agestr = "age unknown" if age is None else f"{age}d old"
        late = age is not None and age >= HANDLING_DAYS
        flag = "  <-- LATE RISK, handling window is 2d" if late else ""
        print(f"  Order {p['orderId']}  buyer {p['buyer']}  ({agestr}){flag}")
        for ln in p["unshipped"]:
            # Show every axis, not just Color/Package Option: beach-dry-set-v4
            # varies on Capacity and would otherwise print as variation-less.
            var = " / ".join(f"{k}={v}" for k, v in (ln.get("variation") or {}).items() if v)
            print(f"      x{ln['qty']}  {ln['itemId']}  {ln['title'][:52]}"
                  + (f"  [{var}]" if var else ""))
        print(f"      next: python order_prep.py {p['buyer']}")
        print()

    print("order_prep.py turns any of these into an AliExpress prep plan.")
    print("Placing the order is a PURCHASE: show the cart and confirm before paying.")
    print("After paying: python order_guard.py link <eBay order> <AliExpress order>, so its")
    print("tracking reaches eBay and its delivery is watched.")
    return 10


if __name__ == "__main__":
    sys.exit(main())
