#!/usr/bin/env python3
"""lifecycle.py - which stage each live listing is in: TEST, FIX, KEEP or END.

THE RULE IS THE OWNER'S (docs/owner-decisions.md TENTH amendment, 2026-09-28). Its numbers
live in the charter (lifecycle_* limits), not here:
  TEST   the first 28 days after publishing. Nothing changes, so the result can be read.
  FIX    no sale by the end of a step: change ONE thing, then wait another 28 days.
           offer       3+ page views or a watcher (interest, no buy), or shown 100+ times in
                       search but not clicked: change the price or the first photo.
           visibility  shown under 100 times in search: change the title or the category.
  KEEP   a sale within the last 56 days. A kept listing whose margin is under the charter's
         autonomous_min_margin (12%) gets an offer fix proposed.
  END    3 fix steps and still no sale, and the number the last fix aimed at did not at
         least double against the step before it (views for an offer fix, times shown for a
         visibility fix; a count of 0 is treated as 1, so 0 -> 2 counts, 0 -> 1 does not).
         An improving listing gets another fix step instead. Ending asks the owner (LISTING
         dial), and so does every fix (PRICING, COPY, MEDIA dials). A freeze beats all of it.

    python lifecycle.py              # OFFLINE: the last recorded read
    python lifecycle.py --live       # read eBay (orders, views, times shown, watchers), record
    python lifecycle.py fixed <key> <offer|visibility> "<what changed>"
                                     # record a fix JUST MADE: starts its 28 days and saves the
                                     # 28-day numbers before it, which END's doubling test needs
    python lifecycle.py --selftest

A FIX THAT IS NOT RECORDED IS INVISIBLE: the listing keeps reading "FIX DUE". Every tool that
makes a fix does not call this yet, so record it by hand the same day.

THE FIELD. `lifecycle.fixes` on a listings.json listing, written only by `fixed`:
    {"date", "kind", "what", "before": {"views", "impressions"}, "before_window"}
Checked by this script: a malformed row is reported, never guessed around.

READ-ONLY toward eBay. --live writes only `product data/lifecycle_status.json`.
Exit codes: 0 nothing due, 10 a fix or an end is due, 1 could not check.
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
LISTINGS = HERE / "listings.json"
STATE = HERE / "product data" / "lifecycle_status.json"
KINDS = ("offer", "visibility")
MIN_VIEWS, MIN_SHOWN = 3, 100   # the fix-kind split, from the draft the owner approved

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass


def rules():
    import charter
    r = {k: charter.limit(f"lifecycle_{k}") for k in
         ("cycle_days", "fix_cycles", "improve_factor", "keep_days")}
    r["min_margin"] = charter.limit("autonomous_min_margin")
    return r


def fix_kind(views, shown, watchers):
    if views >= MIN_VIEWS or watchers >= 1:
        return "offer"
    return "visibility" if shown < MIN_SHOWN else "offer"


def doubled(before, after, factor):
    return after >= factor * max(before, 1)


def stage(today, published, last_sale, fixes, last28, cycle, watchers, margin, frozen, r):
    """(stage, words). Pure: every input is passed in, so --selftest can pin each branch.

    last28  {"views","impressions"} over the 28 days to yesterday (which fix to try)
    cycle   {"views","impressions"} over the running fix step (the doubling test)
    """
    n_days, cap, factor, keep = r["cycle_days"], r["fix_cycles"], r["improve_factor"], r["keep_days"]
    if frozen:
        return "FROZEN", f"frozen until {frozen}: no change, so no verdict until then"
    if last_sale and (today - last_sale).days <= keep:
        if margin is not None and margin < r["min_margin"]:
            return "FIX DUE", (f"KEEP (sold {last_sale}), but margin {margin:.1%} is under "
                               f"{r['min_margin']:.0%}: "
                               "propose an offer fix (price)")
        return "KEEP", f"sold {last_sale}, within {keep} days"
    live = [f for f in fixes if not last_sale or dt.date.fromisoformat(f["date"]) > last_sale]
    kind = fix_kind(last28["views"], last28["impressions"], watchers)
    seen = (f"{last28['views']} views, shown {last28['impressions']} times, "
            f"{watchers} watcher(s) in 28 days")
    if not live:
        age = (today - published).days
        if not last_sale and age < n_days:
            return "TEST", f"day {age} of {n_days}"
        why = f"no sale in {keep} days" if last_sale else f"no sale in its first {n_days} days"
        return "FIX DUE", f"step 1 of {cap}: {kind} fix ({why}; {seen})"
    last = live[-1]
    since = (today - dt.date.fromisoformat(last["date"])).days
    if since < n_days:
        return "FIXING", (f"step {len(live)} of {cap}, day {since} of {n_days}: "
                          f"{last['kind']} fix, {last['what']}")
    if len(live) < cap:
        return "FIX DUE", f"step {len(live) + 1} of {cap}: {kind} fix ({seen})"
    metric = "views" if last["kind"] == "offer" else "impressions"
    b, a = last["before"][metric], cycle[metric]
    if doubled(b, a, factor):
        return "FIX DUE", (f"step {len(live) + 1} (past {cap}, improving: {metric} {b} -> {a}): "
                           f"{kind} fix")
    return "END DUE", (f"{len(live)} fix steps, no sale, {metric} {b} -> {a} (not doubled): "
                       "propose ending it, owner's yes")


def check(listing):
    """Problems with a listing's lifecycle.fixes rows, as text."""
    out = []
    for f in (listing.get("lifecycle") or {}).get("fixes", []):
        try:
            dt.date.fromisoformat(f["date"])
            assert f["kind"] in KINDS and f["what"]
            int(f["before"]["views"]), int(f["before"]["impressions"])
        except (KeyError, TypeError, ValueError, AssertionError):
            out.append(f"{listing['key']}: malformed lifecycle.fixes row {f}")
    return out


def margin_of(listing, m):
    import verify as V
    worst = None
    for t in listing["tiers"]:
        price = float(t["price"])
        net = price - t["landed"] - V.fees(price, m, listing.get("promotedPct", m["promotedPct"]))
        worst = net / price if worst is None else min(worst, net / price)
    return worst


def last_sales(token, today):
    """{itemId: date of the latest order} over the last 90 days (GetOrders' limit)."""
    import sales_report as SR
    import watchers_prep as W
    now = dt.datetime.now(dt.timezone.utc)
    out = {}
    for o in SR.get_orders_window(token, now - dt.timedelta(days=89), now):
        created = W.parse_dt(W.tagval("CreatedTime", o))
        for iid in re.findall(r"<ItemID>(\d+)</ItemID>", o):
            if created and (iid not in out or created.date() > out[iid]):
                out[iid] = created.date()
    return out


def read_live(today):
    import analytics_report as AR
    import charter
    import list as L
    import watchers_prep as W
    data = json.loads(LISTINGS.read_text(encoding="utf-8"))
    ls, m, r = data["listings"], data["feesModel"], rules()
    ids = [str(x["itemId"]) for x in ls]
    tok, atok = L.mint_access_token(), AR.mint_analytics_token()
    ages = {i: a for i, (_, a) in AR.all_active(tok).items()}
    sales = last_sales(tok, today)
    y = today - dt.timedelta(days=1)
    fmt = lambda d: d.strftime("%Y%m%d")
    last28 = AR.traffic(atok, ids, fmt(y - dt.timedelta(days=r["cycle_days"] - 1)), fmt(y))
    rows, problems = {}, []
    for x in ls:
        iid, key = str(x["itemId"]), x["key"]
        problems += check(x)
        fixes = [f for f in (x.get("lifecycle") or {}).get("fixes", []) if not check({"key": key, "lifecycle": {"fixes": [f]}})]
        cycle = last28[iid]
        if fixes:
            start = dt.date.fromisoformat(fixes[-1]["date"])
            end = min(y, start + dt.timedelta(days=r["cycle_days"] - 1))
            if end >= start:
                cycle = AR.traffic(atok, [iid], fmt(start), fmt(end))[iid]
        wc = W.get_watch_count(tok, iid)[0]
        age = ages.get(iid)
        if age is None:
            problems.append(f"{key}: {iid} is not among the active listings eBay returned")
            continue
        fz = charter.frozen(key, "COPY", today)
        st, words = stage(today, today - dt.timedelta(days=age), sales.get(iid), fixes,
                          last28[iid], cycle, wc, margin_of(x, m),
                          fz["until"] if fz else None, r)
        rows[key] = {"itemId": iid, "stage": st, "words": words, "age": age,
                     "last_sale": str(sales[iid]) if iid in sales else None,
                     "last28": last28[iid], "watchers": wc, "fixes": len(fixes)}
    STATE.write_text(json.dumps({
        "_note": "WRITTEN BY lifecycle.py --live, never by hand. Read it with python lifecycle.py.",
        "read": str(today), "listings": rows, "problems": problems}, indent=1) + "\n",
        encoding="utf-8")


def report():
    if not STATE.exists():
        print("LIFECYCLE  never read. Run: python lifecycle.py --live")
        return 1
    s = json.loads(STATE.read_text(encoding="utf-8"))
    order = ["END DUE", "FIX DUE", "FIXING", "TEST", "KEEP", "FROZEN"]
    rows = sorted(s["listings"].items(), key=lambda kv: (order.index(kv[1]["stage"]), kv[0]))
    counts = {k: sum(1 for _, v in rows if v["stage"] == k) for k in order}
    print(f"LIFECYCLE  read {s['read']}: " + ", ".join(f"{v} {k}" for k, v in counts.items() if v))
    for key, v in rows:
        print(f"  {v['stage']:<8} {key:<36} {v['words']}")
    for p in s.get("problems", []):
        print(f"  PROBLEM  {p}")
    if counts["FIX DUE"] or counts["END DUE"]:
        print("\nAfter making a fix: python lifecycle.py fixed <key> <offer|visibility> \"<what>\"")
    return 1 if s.get("problems") else (10 if counts["FIX DUE"] or counts["END DUE"] else 0)


def fixed(key, kind, what, today):
    import analytics_report as AR
    if kind not in KINDS:
        print(f"kind must be one of {KINDS}")
        return 1
    data = json.loads(LISTINGS.read_text(encoding="utf-8"))
    x = next((x for x in data["listings"] if x["key"] == key), None)
    if x is None:
        print(f"no listing {key!r} in listings.json")
        return 1
    y = today - dt.timedelta(days=1)
    start = y - dt.timedelta(days=rules()["cycle_days"] - 1)
    iid = str(x["itemId"])
    before = AR.traffic(AR.mint_analytics_token(), [iid], start.strftime("%Y%m%d"),
                        y.strftime("%Y%m%d"))[iid]
    x.setdefault("lifecycle", {}).setdefault("fixes", []).append(
        {"date": str(today), "kind": kind, "what": what, "before": before,
         "before_window": f"{start}..{y}"})
    LISTINGS.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Recorded a {kind} fix on {key} ({what}). Before: {before}. Its 28 days start today.")
    return 0


def selftest():
    r = {"cycle_days": 28, "fix_cycles": 3, "improve_factor": 2, "keep_days": 56, "min_margin": .12}
    T = dt.date(2026, 11, 1)
    z = {"views": 0, "impressions": 0}
    def fx(days_ago, kind="offer", v=1, i=10):
        return {"date": str(T - dt.timedelta(days=days_ago)), "kind": kind, "what": "t",
                "before": {"views": v, "impressions": i}}
    cases = [
        ("new listing tests", stage(T, T - dt.timedelta(days=10), None, [], z, z, 0, .2, None, r)[0], "TEST"),
        ("frozen wins", stage(T, T - dt.timedelta(days=90), None, [], z, z, 0, .2, "2026-11-16", r)[0], "FROZEN"),
        ("day 28, no sale", stage(T, T - dt.timedelta(days=28), None, [], z, z, 0, .2, None, r)[0], "FIX DUE"),
        ("unseen -> visibility", stage(T, T - dt.timedelta(days=40), None, [], {"views": 0, "impressions": 20}, z, 0, .2, None, r)[1].split(": ")[1][:10], "visibility"),
        ("a watcher -> offer", stage(T, T - dt.timedelta(days=40), None, [], {"views": 0, "impressions": 20}, z, 1, .2, None, r)[1].split(": ")[1][:5], "offer"),
        ("sold recently keeps", stage(T, T - dt.timedelta(days=90), T - dt.timedelta(days=10), [], z, z, 0, .2, None, r)[0], "KEEP"),
        ("kept but thin margin", stage(T, T - dt.timedelta(days=90), T - dt.timedelta(days=10), [], z, z, 0, .08, None, r)[0], "FIX DUE"),
        ("no sale in 56 days", stage(T, T - dt.timedelta(days=200), T - dt.timedelta(days=60), [], z, z, 0, .2, None, r)[0], "FIX DUE"),
        ("inside a fix step", stage(T, T - dt.timedelta(days=90), None, [fx(5)], z, z, 0, .2, None, r)[0], "FIXING"),
        ("step 2 due", stage(T, T - dt.timedelta(days=90), None, [fx(30)], z, z, 0, .2, None, r)[1][:9], "step 2 of"),
        ("3 steps, flat -> END", stage(T, T - dt.timedelta(days=150), None, [fx(90), fx(60), fx(30, v=3)], z, {"views": 5, "impressions": 0}, 0, .2, None, r)[0], "END DUE"),
        ("3 steps, doubled -> fix", stage(T, T - dt.timedelta(days=150), None, [fx(90), fx(60), fx(30, v=3)], z, {"views": 6, "impressions": 0}, 0, .2, None, r)[0], "FIX DUE"),
        ("0 -> 1 is not doubled", doubled(0, 1, 2), False),
        ("0 -> 2 is doubled", doubled(0, 2, 2), True),
        ("visibility fix doubles on shown", stage(T, T - dt.timedelta(days=150), None, [fx(90), fx(60), fx(30, "visibility", i=40)], z, {"views": 0, "impressions": 80}, 0, .2, None, r)[0], "FIX DUE"),
        ("a sale after fixes keeps", stage(T, T - dt.timedelta(days=150), T - dt.timedelta(days=3), [fx(90), fx(60), fx(30)], z, z, 0, .2, None, r)[0], "KEEP"),
        ("bad row is caught", bool(check({"key": "k", "lifecycle": {"fixes": [{"date": "x"}]}})), True),
    ]
    bad = [(n, got, want) for n, got, want in cases if got != want]
    for n, got, want in cases:
        print(f"  {n:<34} {'OK' if got == want else f'FAIL got {got!r} want {want!r}'}")
    return not bad


def main():
    ap = argparse.ArgumentParser(description="Which stage each live listing is in")
    ap.add_argument("cmd", nargs="?", choices=["fixed"])
    ap.add_argument("key", nargs="?")
    ap.add_argument("kind", nargs="?")
    ap.add_argument("what", nargs="?")
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest() else 1
    import clock
    today = clock.today()[0]
    if today is None:
        print("LIFECYCLE  could not read today's date; not guessing a stage.")
        return 1
    if a.cmd == "fixed":
        if not (a.key and a.kind and a.what):
            ap.error('fixed needs <key> <offer|visibility> "<what changed>"')
        return fixed(a.key, a.kind, a.what, today)
    if a.live:
        try:
            read_live(today)
        except Exception as e:   # a failed read is "could not check", never "fine"
            print(f"LIFECYCLE  COULD NOT CHECK: {type(e).__name__}: {e}")
            return 1
    return report()


if __name__ == "__main__":
    sys.exit(main())
