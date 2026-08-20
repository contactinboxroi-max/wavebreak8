#!/usr/bin/env python3
"""metrics.py - one measurement function, used on both sides of every action.

WHY THIS IS A SEPARATE FILE. The feedback loop compares a listing BEFORE an action
against the same listing AFTER it. If the snapshot and the measurement are taken by
two different pieces of code, the comparison measures the difference between the two
pieces of code as much as the difference the action made. So autopilot's pre-action
snapshot and learn.py's post-action reading both come from here, and neither has its
own copy.

METRIC NAMES COME FROM analytics_report.py RATHER THAN BEING RESTATED. That file
already carries the hard-won detail (QUANTITY_SOLD is not a valid traffic metric, use
TRANSACTION; eBay returns metrics in its own order so they must be mapped by key, not
by position). Duplicating the list here would give this repo two definitions of the
same thing, which is the failure mode CLAUDE.md keeps naming.

TWO WINDOW FACTS THAT MATTER FOR HONEST COMPARISON:

  1. eBay rejects TODAY as an end date (errorId 50018), because the day is not closed.
     Windows end YESTERDAY.
  2. CLAUDE.md records that `--days N` actually returns N+1 days, because the range is
     inclusive at both ends. That is harmless HERE, because the before window and the
     after window are built by the same call with the same N, so the bias is identical
     on both sides and cancels in the comparison. It is NOT harmless if you divide by N
     to get a per-day rate, so this module returns totals and a window_days field and
     lets the caller decide.

WHAT THESE NUMBERS CAN AND CANNOT SETTLE. At the time of writing the store has zero
kit sales, so CVR and TRANSACTION are almost always zero and carry no signal. The
loop is therefore learning about TRAFFIC (impressions, views, CTR), which is a
genuine but partial proxy for the thing that matters. learn.py labels its confidence
accordingly and is not allowed to claim more. Treating a traffic win as a profit win
would be the same error as reading Browse ACTIVE listings as demand.
"""
import datetime as dt
import json
import sys

import list as L

VIEWS = "LISTING_VIEWS_TOTAL"
IMPR = "LISTING_IMPRESSION_TOTAL"
CTR = "CLICK_THROUGH_RATE"
CVR = "SALES_CONVERSION_RATE"
TXN = "TRANSACTION"

# The metric a play is judged on, and how long before it can be judged. Windows are
# not arbitrary: a title change forces an eBay re-index dip, so reading its traffic
# too early books a real win as a loss. CLAUDE.md says of the scuba retitle
# "re-read traffic ~2026-09-15", which is 30 days after the 2026-08-16 change.
DEFAULT_WINDOWS = {
    "ctr": 30,          # title and gallery work: needs the re-index dip to pass
    "impressions": 21,  # promoted bid and category work
    "views": 21,
    "cvr": 30,          # price work, and it needs volume this store does not have yet
    "sales": 45,
}


def window(days, end=None):
    """(startYYYYMMDD, endYYYYMMDD) ending YESTERDAY unless told otherwise."""
    if end is None:
        import clock
        d, _ = clock.today()
        end = (d or dt.date.today()) - dt.timedelta(days=1)
    start = end - dt.timedelta(days=days)
    return start.strftime("%Y%m%d"), end.strftime("%Y%m%d")


def traffic(item_ids, days=30, end=None, token=None):
    """{itemId: {views, impressions, ctr, cvr, txn, window_days, start, end}}.

    Returns ({}, error) on failure. A failed read is reported as a failure and NEVER
    as a listing with zero traffic. Those look identical in a table and only one of
    them means anything, which is the same trap as the '0 aspects' store-wide false
    alarm and GetItem's phantom missing video.
    """
    import analytics_report as AR

    item_ids = [str(i) for i in item_ids if i]
    if not item_ids:
        return {}, "no listing ids given"
    start, endstr = window(days, end)
    try:
        tok = token or AR.mint_analytics_token()
    except SystemExit as e:
        return {}, f"could not mint an analytics token: {e}"
    except Exception as e:
        return {}, f"could not mint an analytics token ({type(e).__name__}: {e})"

    mp = L.cfg("EBAY_MARKETPLACE_ID", default="EBAY_US")
    flt = (f"marketplace_ids:{{{mp}}},date_range:[{start}..{endstr}],"
           f"listing_ids:{{{'|'.join(item_ids)}}}")
    q = (f"/sell/analytics/v1/traffic_report?dimension=LISTING&filter={flt}"
         f"&metric={','.join(AR.METRICS)}&sort={VIEWS}")
    try:
        ok, resp = L.api("GET", q, tok)
    except Exception as e:
        return {}, f"traffic_report call failed ({type(e).__name__}: {e})"
    if not ok:
        return {}, f"traffic_report returned an error: {json.dumps(resp)[:200]}"

    keys = [m.get("key") for m in resp.get("header", {}).get("metrics", [])]
    out = {}
    for rec in resp.get("records", []):
        dv = [x.get("value") for x in rec.get("dimensionValues", [])]
        iid = str(dv[0]) if dv else None
        if not iid:
            continue
        mv = {keys[i]: x.get("value") for i, x in enumerate(rec.get("metricValues", []))
              if i < len(keys)}

        def num(k):
            v = mv.get(k)
            try:
                return float(v)
            except (TypeError, ValueError):
                return 0.0

        out[iid] = {"views": num(VIEWS), "impressions": num(IMPR), "ctr": num(CTR),
                    "cvr": num(CVR), "txn": num(TXN),
                    "window_days": days, "start": start, "end": endstr}
    # Listings with no record had no traffic in the window. That IS a real zero, unlike
    # a failed call, and it is only safe to say so because the call itself succeeded.
    for iid in item_ids:
        out.setdefault(iid, {"views": 0.0, "impressions": 0.0, "ctr": 0.0, "cvr": 0.0,
                             "txn": 0.0, "window_days": days, "start": start,
                             "end": endstr, "no_record": True})
    return out, None


def snapshot(item_id, days=30, token=None):
    """One listing's numbers, or (None, error)."""
    got, err = traffic([item_id], days=days, token=token)
    if err:
        return None, err
    return got.get(str(item_id)), None


def delta(before, after, metric):
    """(change, pct_change) for one metric, or (None, None) if either side is missing."""
    if not before or not after:
        return None, None
    b, a = before.get(metric), after.get(metric)
    if b is None or a is None:
        return None, None
    change = a - b
    pct = (change / b) if b else (1.0 if a else 0.0)
    return change, pct


def selftest():
    """Offline. Proves the window arithmetic and the delta maths without a network.

    The live path is exercised by `python metrics.py`, which is a read-only call. What
    is worth pinning here is the part that would silently corrupt every comparison:
    a before window and an after window of different lengths.
    """
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    end = dt.date(2026, 9, 20)
    s1, e1 = window(30, end=end)
    want("window ends where it is told", e1 == "20260920")
    want("window spans the requested days", s1 == "20260821")

    # THE ONE THAT MATTERS: both sides of a comparison must be the same length, or the
    # after reading is measured over more days than the baseline and every action
    # looks like a win.
    s2, e2 = window(30, end=dt.date(2026, 10, 20))
    span1 = (dt.date(2026, 9, 20) - dt.date.fromisoformat("2026-08-21")).days
    span2 = (dt.date(2026, 10, 20) - dt.date.fromisoformat(
        f"{s2[:4]}-{s2[4:6]}-{s2[6:]}")).days
    want("before and after windows are the same length", span1 == span2 == 30)

    b = {"impressions": 100.0, "views": 10.0}
    want("delta computes a rise", delta(b, {"impressions": 150.0}, "impressions") == (50.0, 0.5))
    want("delta computes a fall", delta(b, {"impressions": 50.0}, "impressions") == (-50.0, -0.5))
    want("delta from zero does not divide by zero",
         delta({"views": 0.0}, {"views": 4.0}, "views") == (4.0, 1.0))
    want("delta with a missing side is None, not zero",
         delta(None, {"views": 4.0}, "views") == (None, None))

    want("every default window is a positive number of days",
         all(isinstance(v, int) and v > 0 for v in DEFAULT_WINDOWS.values()))
    return ok


def main():
    import argparse
    ap = argparse.ArgumentParser(description="Traffic numbers for tracked listings")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--key", default=None, help="one listings.json key")
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest() else 1

    reg = json.loads((L.Path(__file__).with_name("listings.json")).read_text(encoding="utf-8"))
    rows = [(x["key"], x["itemId"]) for x in reg["listings"]
            if not a.key or x["key"] == a.key]
    got, err = traffic([i for _, i in rows], days=a.days)
    if err:
        print(f"COULD NOT MEASURE: {err}")
        return 1
    print(f"{'LISTING':<32}{'IMPR':>8}{'VIEWS':>7}{'CTR%':>8}{'CVR%':>8}{'TXN':>5}")
    for key, iid in rows:
        m = got.get(iid, {})
        print(f"{key[:30]:<32}{m.get('impressions',0):>8.0f}{m.get('views',0):>7.0f}"
              f"{m.get('ctr',0):>8.2f}{m.get('cvr',0):>8.2f}{m.get('txn',0):>5.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
