"""The owner's dashboard in the Claude app (owner, 2026-10-19: build it, and "add how many eBay
reads are left and what can be done with it"). Reads what inbox.py reads, plus eBay's own count
of today's Browse reads, and writes five files to product data/dashboard/. The daily operator
uploads them to the dashboard after its new-products step (docs/environments.md, DASHBOARD).

  goals.json    each goal: on track, behind or could not check, with the daily message's words
  numbers.json  this morning's numbers: sales, posts, pins, reads, listing stages
  history.csv   one row a day of numbers.json, kept on master (the morning's row replaces itself)
  batch.csv     products checked and passed per day, the last 30 days of batch_log.md
  needs.json    what needs a yes, what is approved but not done, what only the owner can do,
                and what comes due this week

Exit 1 when a goal or the read count could not be read: the files still say which."""
import csv
import datetime as dt
import json
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import clock
import goals as G
import inbox
import scout
import tickets

HERE = Path(__file__).parent
OUT = HERE / "product data" / "dashboard"
ASKED_LIMIT = 25000   # the Growth Check request, eBay ticket 261002-000054 (2026-10-02)
PACED = {"sales": ["sales"], "meta_metrics": ["meta_views", "meta_clicks"],
         "pin_metrics": ["pin_views", "pin_clicks"]}   # in the order each gauge calls G.pace
COLUMNS = ["date", "sales", "sales_target", "meta_views", "meta_views_target", "meta_clicks",
           "meta_clicks_target", "pin_views", "pin_views_target", "pin_clicks",
           "pin_clicks_target", "reads_used", "reads_left", "test", "fixing", "keep", "frozen"]


def paced_goals(today):
    """goals.read(today), plus {name: (n, target)} caught from each gauge's G.pace calls."""
    seen, pace = [], G.pace

    def spy(n, target, *a):
        seen.append((n, target))
        return pace(n, target, *a)
    G.pace = spy
    nums, results = {}, []
    try:
        for g in G.charter.goals():
            del seen[:]
            try:
                state, words = G.GAUGES[g["gauge"]](g, today)
            except Exception as e:
                state, words = G.UNKNOWN, f"gauge failed: {type(e).__name__}: {e}"
            results.append((g, state, words))
            if state != G.UNKNOWN:
                nums.update(zip(PACED.get(g["gauge"], []), seen))
    finally:
        G.pace = pace
    return results, nums


def reads(checked_today):
    """eBay's own count of today's Browse reads, and what is left of them worth: products that
    can still be checked, at the reads each product checked today cost."""
    out = {"limit": None, "used": None, "left": None, "reset_utc": None, "reset_israel": None,
           "reserve": scout.QUOTA_FLOOR, "checked_today": checked_today, "per_product": None,
           "products_left": None, "asked_limit": ASKED_LIMIT, "error": None}
    try:
        r = scout.requests.get(f"{scout.L.base_url()}/developer/analytics/v1_beta/rate_limit/",
                               headers={"Authorization": f"Bearer {scout.ebay_tok()}"},
                               params={"api_name": "browse"}, timeout=40)
        rate = next(res["rates"][0] for res in scout.A.find(r.json(), "resources") or []
                    if res.get("name") == "buy.browse")
    except Exception as e:   # the page shows this line, never a zero
        out["error"] = f"could not read eBay's count ({type(e).__name__}: {str(e)[:80]})"
        return out
    reset = dt.datetime.fromisoformat(rate["reset"].replace("Z", "+00:00"))
    out.update(limit=rate["limit"], used=rate["count"], left=rate["remaining"],
               reset_utc=reset.strftime("%Y-%m-%d %H:%M"),
               reset_israel=reset.astimezone(ZoneInfo("Asia/Jerusalem")).strftime("%Y-%m-%d %H:%M"))
    if checked_today:
        out["per_product"] = round(rate["count"] / checked_today)
        out["products_left"] = max(rate["remaining"] - scout.QUOTA_FLOOR, 0) // max(out["per_product"], 1)
    return out


def needs(today, results):
    rows = []
    try:
        cards = [c for c in tickets.cards(today) if c["state"] in ("proposed", "approved")]
    except tickets.TicketError as e:
        rows.append({"kind": "Needs your yes", "text": f"Could not read the cards: {e}"})
        cards = []
    rows += [{"kind": "Needs your yes" if c["state"] == "proposed" else "Approved, not done",
              "text": f"{c['kind']} {c['key']} (card {c['id']}, expires {c.get('expires', 'not set')})"} for c in cards]
    rows += [{"kind": "Needs you", "text": t} for t in inbox.needs_owner(today, results)]
    rows += [{"kind": "Coming due", "text": t.split("\n")[0]} for t in inbox.coming_due(today, full=True)]
    return [dict(r, id=i) for i, r in enumerate(rows)]


def main():
    today, _ = clock.today()
    OUT.mkdir(parents=True, exist_ok=True)
    results, nums = paced_goals(today)
    lines = G.BATCH_LOG.read_text(encoding="utf-8").splitlines()
    rd = reads(G.batch_day(lines, today.isoformat())[0])
    try:
        lc = json.loads((HERE / "product data" / "lifecycle_status.json").read_text(encoding="utf-8"))
        stages = [v["stage"] for v in lc["listings"].values()]
    except (OSError, ValueError, KeyError):
        stages = []
    row = {"date": today.isoformat(), "reads_used": rd["used"], "reads_left": rd["left"]}
    for name, (n, target) in nums.items():
        row[name], row[f"{name}_target"] = n, target
    for s in ("test", "fixing", "keep", "frozen"):
        row[s] = stages.count(s.upper()) if stages else None

    goals = [{"rank": g["rank"], "name": g["name"], "state": state, "words": words}
             for g, state, words in results]
    (OUT / "goals.json").write_text(json.dumps(goals, indent=1), encoding="utf-8")
    (OUT / "numbers.json").write_text(json.dumps([dict(row, **{f"r_{k}": v for k, v in rd.items()})],
                                                 indent=1), encoding="utf-8")
    (OUT / "needs.json").write_text(json.dumps(needs(today, results), indent=1), encoding="utf-8")

    hist = OUT / "history.csv"
    old = list(csv.DictReader(hist.open(encoding="utf-8"))) if hist.exists() else []
    with hist.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLUMNS)
        w.writeheader()
        w.writerows([r for r in old if r["date"] != row["date"]] + [row])

    with (OUT / "batch.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "checked", "passed"])
        for i in range(29, -1, -1):
            day = (today - dt.timedelta(days=i)).isoformat()
            w.writerow([day, *G.batch_day(lines, day)])

    bad = [g["name"] for g, state, _ in results if state == G.UNKNOWN] + (["eBay reads"] if rd["error"] else [])
    print(f"DASHBOARD {today}: files written to {OUT.relative_to(HERE)}"
          + (f"; COULD NOT READ: {', '.join(bad)}" if bad else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
