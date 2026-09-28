#!/usr/bin/env python3
"""goals.py - where the store stands against each goal in the owner's charter. READ-ONLY.

The charter (product data/autonomy/charter.json) holds WHAT the owner wants. This works out
WHERE WE ARE, fresh, every run, from the same checks the rest of the repo already trusts
(store_status.py, verify.py, suppliers.py, scorecard.py, the calendar). It keeps no copy of any
number, because a written copy of a live fact is how this repo has gone stale most often
(docs/goal-driven-design.md section 8).

Each goal reads one of:
    ok       met, or on pace
    behind   not met and not on pace, or something needs doing now
    unknown  could not be read. NEVER a clean bill of health, and never an old number.

Then one FRESHNESS line, which should read all zeros:
    charter entries due for review, gauges that could not read, recent branches holding work
    that master does not have, rules re-defined outside the charter, open diary items tied to
    no goal.

    python goals.py            # every goal, then the freshness line
    python goals.py --selftest

Exit 0 all ok, 10 something is behind or stale, 1 something could not be read.
"""
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

import charter
import clock

HERE = Path(__file__).parent
CALENDAR = HERE / "product data" / "autonomy" / "calendar.json"
BATCH_LOG = HERE / "product data" / "batch_log.md"

OK, BEHIND, UNKNOWN = "ok", "behind", "unknown"
RECENT_BRANCH_DAYS = 14
VERDICT = re.compile(r"(PASS|FAIL|LIVE|DROPPED)\b")


def _calendar():
    try:
        return {o["id"]: o for o in json.loads(CALENDAR.read_text(encoding="utf-8"))["obligations"]}
    except (OSError, ValueError, KeyError):
        return None


def _status_rows(rows):
    """store_status rows are (line, needs_action, ok). Fold them into one gauge reading."""
    failed = [line for line, _, ok in rows if not ok]
    if failed:
        return UNKNOWN, "; ".join(failed)
    acting = [line for line, needs, _ in rows if needs]
    if acting:
        return BEHIND, "; ".join(acting)
    return OK, "; ".join(line for line, _, _ in rows)


# ------------------------------------------------------------------------- gauges

def g_orders(goal, today):
    """Orders to buy, bought orders in transit, and buyers waiting on a reply. With no_loss this
    covers every line of store_status.py, which is what lets inbox.py be the one start command."""
    import store_status as S
    return _status_rows([S.check_orders(), S.check_deliveries(), S.check_messages()])


def losing_tiers(listings, tax):
    """Every registry tier that nets under $0 at its registry price for a buyer paying `tax`
    (the charter's buyer_tax_ceiling: the worst case), fees and ad included. The tax lands on
    the tier's costBeforeTax AND on eBay's fee basis (list.net_at_tax). A tier with no
    costBeforeTax raises KeyError, which the caller reads as could-not-check, never as fine."""
    import list as L
    out = []
    for ls in listings:
        promo = float(ls.get("promotedPct") or 0)
        for t in ls.get("tiers") or []:
            price = float(t["price"])
            net = L.net_at_tax(price, float(t["costBeforeTax"]), tax, promo)
            if net < 0:
                out.append(f"{ls['key']} ${price:.2f} nets ${net:.2f}")
    return out


def g_no_loss(goal, today):
    import store_status as S
    state, text = _status_rows([S.check_drift(), S.check_suppliers()])
    if state == UNKNOWN:
        return state, text
    try:
        reg = json.loads((HERE / "listings.json").read_text(encoding="utf-8"))["listings"]
        losing = losing_tiers(reg, charter.limit("buyer_tax_ceiling"))
    except (OSError, ValueError, KeyError, TypeError, SystemExit, charter.CharterError) as e:
        return UNKNOWN, f"could not price the registry: {e!r}"
    if losing:
        return BEHIND, "losing money: " + "; ".join(losing)
    if state == BEHIND:
        return BEHIND, text
    return OK, (f"every listing nets $0 or more a sale at the price on file, even for a buyer at "
                f"the highest US tax; {text}")


def pace(n, target, since, by, today):
    """(state, words) for a count goal with a deadline, on a straight line from `since`."""
    left = max(target - n, 0)
    days_left = (by - today).days
    if n >= target:
        return OK, f"met: {n} of {target}"
    if days_left < 0:
        return BEHIND, f"missed: {n} of {target} by {by}"
    expected = target * max((today - since).days, 0) / max((by - since).days, 1)
    per_week = left / max(days_left, 1) * 7
    words = (f"{n} of {target}, {days_left} days left to {by}, "
             f"need about {per_week:.1f} a week")
    return (OK, f"on pace: {words}") if n >= expected else (BEHIND, f"behind pace: {words}")


def worst(*states):
    return UNKNOWN if UNKNOWN in states else (BEHIND if BEHIND in states else OK)


def batch_day(lines, day):
    """(checked, passed) on one day of product data/batch_log.md. A product counts as checked
    once it has a verdict: PASS or LIVE (passed), FAIL or DROPPED. A day's VERDICT summary, a
    VOIDED card and a product the eBay limit stopped before judging (NOT EVALUATED) do not."""
    checked = passed = 0
    for line in lines:
        f = [x.strip() for x in line.split(" | ")]
        if f[0] != day or len(f) < 3 or f[1].startswith("VERDICT"):
            continue
        v = next((m.group(1) for m in (VERDICT.match(x) for x in f[2:]) if m), None)
        if v:
            checked += 1
            passed += v in ("PASS", "LIVE")
    return checked, passed


def g_work(goal, today, lines=None, cards=None):
    """Goal 3's daily work (owner, 2026-09-28, TWELFTH amendment): yesterday's products checked
    against the target, with passes and listings published beside it, then the pass rate over
    the last `pass_rate_days` together. Yesterday, because the batch runs through the day and
    today's count is still growing. The pass-rate test waits until the log covers its window."""
    w = goal["work"]
    if lines is None:
        try:
            lines = BATCH_LOG.read_text(encoding="utf-8").splitlines()
        except OSError as e:
            return UNKNOWN, f"could not read the batch log: {e}"
    if cards is None:
        import tickets
        try:
            cards = tickets.cards(today)
        except tickets.TicketError as e:
            return UNKNOWN, f"could not read the cards: {e}"
    day = today - dt.timedelta(days=1)
    checked, passed = batch_day(lines, day.isoformat())
    published = sum(1 for c in cards if c["kind"] == "NEW_LISTING" and c["state"] == "redeemed"
                    and c.get("closed") == day.isoformat())
    words = (f"Work yesterday ({day}): {checked} products checked (target "
             f"{w['checked_per_day']}), {passed} passed, {published} published")
    state = OK if checked >= w["checked_per_day"] else BEHIND
    n = w["pass_rate_days"]
    start = day - dt.timedelta(days=n - 1)
    logged = sorted(l[:10] for l in lines if re.match(r"\d{4}-\d\d-\d\d \|", l))
    if logged and logged[0] <= start.isoformat():
        days = [batch_day(lines, (start + dt.timedelta(days=i)).isoformat()) for i in range(n)]
        c, p = sum(d[0] for d in days), sum(d[1] for d in days)
        if c and p / c < w["pass_rate_floor"]:
            state = BEHIND
            words += (f". Only {p} of {c} passed in the {n} days to {day}, under 1 in "
                      f"{round(1 / w['pass_rate_floor'])}: Claude proposes a change to where "
                      f"products are looked for, never a lower profit floor")
    return state, words


def g_sales(goal, today):
    import list as L
    import scorecard as SC
    try:
        now = dt.datetime.now(dt.timezone.utc)
        sold = SC.sales(L.mint_access_token(), now)
    except (Exception, SystemExit) as e:
        state, words = UNKNOWN, f"could not read eBay orders ({type(e).__name__}: {str(e)[:80]})"
    else:
        since = dt.date.fromisoformat(goal["since"])
        n = len({s["order"] for s in sold if s["at"].date() >= since})
        state, words = pace(n, goal["target"], since, dt.date.fromisoformat(goal["by"]), today)
    work_state, work_words = g_work(goal, today)
    return worst(state, work_state), f"{words}. {work_words}"


def g_manual_read(goal, today):
    cal = _calendar()
    ob = (cal or {}).get(goal["obligation"])
    if not ob:
        return UNKNOWN, f"diary item {goal['obligation']} not found"
    last, result = ob.get("last_read"), ob.get("last_result")
    if not (last and result):
        return UNKNOWN, "never recorded"
    age = (today - dt.date.fromisoformat(last)).days
    if age > goal["max_age_days"]:
        return UNKNOWN, f"last read {last}, {age} days ago: too old to trust"
    if result != goal["target"]:
        return BEHIND, f"read {result!r} on {last}, target {goal['target']!r}"
    return OK, f"{result} as of {last} (a manual read; next due {ob.get('due')})"


def g_obligation(goal, today):
    cal = _calendar()
    ob = (cal or {}).get(goal["obligation"])
    if not ob:
        return UNKNOWN, f"diary item {goal['obligation']} not found"
    if ob.get("done"):
        return OK, f"done {ob.get('last_read')}: {(ob.get('outcome') or '')[:90]}"
    due = dt.date.fromisoformat(ob["due"])
    if due > today:
        return OK, f"due {due}, in {(due - today).days} days"
    late = (today - due).days
    return BEHIND, f"due {due}" + (f", {late} days overdue" if late else ", due today")


def g_pin_metrics(goal, today):
    """Views and outbound clicks across the store's pins, read live in one account-level call.
    The owner's floor: under 500 views across a full 28 days of batches running is a verdict
    about the PINS (hooks, images), not about Pinterest, which is treated as working."""
    import pinterest_metrics as PM
    since = dt.date.fromisoformat(goal["since"])
    by = dt.date.fromisoformat(goal["by"])
    try:
        t = PM.totals(since, today)
    except (Exception, SystemExit) as e:
        return UNKNOWN, f"could not read Pinterest pin metrics ({type(e).__name__}: {str(e)[:80]})"
    v_state, v_words = pace(t["views"], goal["targets"]["views"], since, by, today)
    c_state, c_words = pace(t["clicks"], goal["targets"]["clicks"], since, by, today)
    fl = goal.get("floor") or {}
    start = PM.batch_start()
    if start and (today - start).days >= fl.get("days", 28):
        try:
            fv = PM.totals(start, today)["views"]
        except (Exception, SystemExit):
            fv = None
        if fv is not None and fv < fl.get("views", 500):
            return BEHIND, (f"pins verdict: {fv} views in the {fl.get('days', 28)} days since "
                            f"the first batch, under {fl.get('views', 500)}: hooks and images "
                            f"are the fix, not a new platform")
    state = BEHIND if BEHIND in (v_state, c_state) else OK
    return state, f"views {v_words}; clicks {c_words}"


GAUGES = {"orders": g_orders, "no_loss": g_no_loss, "sales": g_sales,
          "manual_read": g_manual_read, "obligation": g_obligation,
          "pin_metrics": g_pin_metrics}


def read(today=None):
    """[(goal, state, words)] in the owner's order. A gauge that raises reads UNKNOWN."""
    if today is None:
        today, _ = clock.today()
    out = []
    for g in charter.goals():
        try:
            state, words = GAUGES[g["gauge"]](g, today)
        except Exception as e:
            state, words = UNKNOWN, f"gauge failed: {type(e).__name__}: {e}"
        out.append((g, state, words))
    return out


# ----------------------------------------------------------------------- freshness

def _git(*args):
    return subprocess.run(["git", *args], cwd=HERE, capture_output=True, text=True,
                          timeout=30).stdout.strip()


def recent_unmerged(today, days=RECENT_BRANCH_DAYS):
    """Branches touched in the last `days` that hold commits master does not. None when this
    clone cannot tell (shallow, no remote refs): unknown, never an empty all-clear."""
    try:
        if _git("rev-parse", "--is-shallow-repository") != "false":
            return None
        refs = _git("for-each-ref", "--format=%(refname:short) %(committerdate:short)",
                    "refs/remotes/origin").splitlines()
        if not any(r.startswith("origin/master ") for r in refs):
            return None
        cutoff = today - dt.timedelta(days=days)
        out = []
        for line in refs:
            ref, day = line.rsplit(" ", 1)
            if ref in ("origin/master", "origin/HEAD", "origin") or dt.date.fromisoformat(day) < cutoff:
                continue
            # A branch that shares no history with master is storage by construction (the
            # AliExpress token vault is one), not work waiting to merge.
            if not _git("merge-base", "origin/master", ref):
                continue
            if int(_git("rev-list", "--count", f"origin/master..{ref}") or 0):
                out.append(ref.replace("origin/", ""))
        return out
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def freshness(results, today):
    """(items, words). items counts things that are stale; words is the one-line summary."""
    due = charter.due_for_review(today)
    unknown = [g["id"] for g, state, _ in results if state == UNKNOWN]
    branches = recent_unmerged(today)
    dup = charter.duplicates()
    cal = _calendar() or {}
    live = {g["id"] for g in charter.goals()}
    untied = [i for i, o in cal.items() if not o.get("done") and o.get("goal") not in live]
    parts = [f"{len(due)} charter entr{'y' if len(due) == 1 else 'ies'} due for review",
             f"{len(unknown)} unknown",
             (f"{len(branches)} recent branch(es) not on master" if branches is not None
              else "branches not checked here (shallow clone)"),
             f"{len(dup)} rule(s) re-defined outside the charter",
             f"{len(untied)} open diary item(s) tied to no goal"]
    detail = []
    if due:
        detail.append("review: " + ", ".join(f"{s} {i} ({d})" for s, i, d in due))
    if branches:
        detail.append("not on master: " + ", ".join(branches))
    if dup:
        detail.append("re-defined: " + ", ".join(f"{f} {n}" for f, n in dup))
    if untied:
        detail.append("no goal: " + ", ".join(untied))
    items = len(due) + len(unknown) + len(branches or []) + len(dup) + len(untied)
    return items, "; ".join(parts), detail


def main():
    if "--selftest" in sys.argv[1:]:
        return 0 if selftest() else 1
    today, src = clock.today()
    try:
        results = read(today)
    except charter.CharterError as e:
        print(f"GOALS COULD NOT BE READ: {e}")
        return 1
    print(f"GOALS  {today} ({src})\n")
    for g, state, words in results:
        print(f"  {g['rank']}. [{state.upper():^7}] {g['plain']}")
        print(f"               {words}")
        if state != OK and g.get("playbook"):
            print(f"               what to do: {g['playbook']}")
    items, line, detail = freshness(results, today)
    print(f"\nFRESHNESS  {line}")
    for d in detail:
        print(f"           {d}")
    if any(state == UNKNOWN for _, state, _ in results):
        return 1
    return 10 if items or any(state == BEHIND for _, state, _ in results) else 0


def selftest():
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    d = dt.date
    want("day one with no sales is on pace", pace(0, 20, d(2026, 9, 24), d(2026, 11, 15),
                                                   d(2026, 9, 24))[0] == OK)
    st, words = pace(0, 20, d(2026, 9, 24), d(2026, 11, 15), d(2026, 10, 10))
    want(f"no sales by 2026-10-10 is behind ({words})", st == BEHIND)
    want("20 sales is met", pace(20, 20, d(2026, 9, 24), d(2026, 11, 15), d(2026, 10, 1))[0] == OK)
    want("short after the deadline is missed",
         pace(3, 20, d(2026, 9, 24), d(2026, 11, 15), d(2026, 11, 20))[1].startswith("missed"))
    want("a weekly need of about 2.7 on day one",
         "2.7 a week" in pace(0, 20, d(2026, 9, 24), d(2026, 11, 15), d(2026, 9, 24))[1])

    log = ["2026-09-26 | a | AE 1 | $9 | $4 | $2 at 2% | PASS, card x | C | 10",
           "2026-09-26 | b | AE 2 | $9 | $8 | loss | FAIL, no demand | C | 10",
           "2026-09-26 | VERDICT OF THE DAY | 2 checked, 1 passed | x | y | z | ZERO PASSES | A | n/a",
           "2026-09-26 | c | AE 3 | $9 | $4 | $2 at 2% | VOIDED, category gated | - | 13",
           "2026-09-26 | d | AE 4 | not read | $5 | n/a | NOT EVALUATED, eBay daily limit",
           "2026-09-24 | e | AE 5 | $7.99 | $4.85 | $1.34 at 2% | LIVE 158334005127"]
    want("a day's count skips its VERDICT line, a void and a product never judged",
         batch_day(log, "2026-09-26") == (2, 1))
    want("a product listed the same day (LIVE) counts as passed", batch_day(log, "2026-09-24") == (1, 1))
    wg = {"work": {"checked_per_day": 40, "pass_rate_floor": 0.05, "pass_rate_days": 7}}
    card = {"kind": "NEW_LISTING", "state": "redeemed", "closed": "2026-09-26"}
    st, words = g_work(wg, d(2026, 9, 27), log, [card, dict(card, kind="COPY")])
    want(f"2 checked against a target of 40 is behind, one listing published ({words})",
         st == BEHIND and "2 products checked (target 40), 1 passed, 1 published" in words)

    def week(passes):     # 41 checked a day, 2026-09-24 to 09-30, `passes` of them PASS each day
        return [f"2026-09-{n} | p{n}-{i} | AE | $9 | $5 | $1.10 | {'PASS' if i < passes else 'FAIL'}, x"
                for n in range(24, 31) for i in range(41)]
    st, words = g_work(wg, d(2026, 10, 1), week(0) + [week(1)[-41]], [])
    want(f"target met but 1 of 288 passing over 7 days is behind ({words[-120:]})",
         st == BEHIND and "Only 1 of 288 passed in the 7 days to 2026-09-30" in words
         and "never a lower profit floor" in words)
    want("3 of 41 passing a day is over 1 in 20 and on track",
         g_work(wg, d(2026, 10, 1), week(3), []) == (OK, "Work yesterday (2026-09-30): 41 products "
                                                     "checked (target 40), 3 passed, 0 published"))
    want("the pass-rate test waits until the log covers all 7 days",
         g_work(wg, d(2026, 9, 30), week(0), [])[0] == OK)
    want("a missing work reading makes the goal unknown, never ok", worst(OK, UNKNOWN) == UNKNOWN)

    rows = [("A line", False, True), ("B line", True, True)]
    want("a needed action reads behind", _status_rows(rows)[0] == BEHIND)
    want("a failed check reads unknown, never ok",
         _status_rows(rows + [("C failed", False, False)])[0] == UNKNOWN)

    reg = [{"key": "k", "promotedPct": 0.02, "tiers": [{"price": "7.99", "costBeforeTax": 4.51},
                                                       {"price": "7.99", "costBeforeTax": 8.00}]}]
    want("a tier under $0 at the worst-case tax is found, a profitable one is not",
         losing_tiers(reg, 0.135) == ["k $7.99 nets $-2.92"])
    want("with no buyer tax the same tier still loses, by less",
         losing_tiers(reg, 0.0) == ["k $7.99 nets $-1.66"])

    goal = {"obligation": "pivot-readout-2026-10-16"}
    want("the readout reads ok before its date", g_obligation(goal, d(2026, 10, 1))[0] == OK)
    want("the readout reads behind after its date", g_obligation(goal, d(2026, 10, 20))[0] == BEHIND)
    std = {"obligation": "seller-standards-check", "target": "Above Standard", "max_age_days": 95}
    want("a fresh manual read is ok", g_manual_read(std, d(2026, 9, 24))[0] == OK)
    want("a manual read older than its limit is unknown, not ok",
         g_manual_read(std, d(2027, 3, 1))[0] == UNKNOWN)

    import pinterest_metrics as PM
    save_pm = (PM.totals, PM.batch_start)
    try:
        pg = {"since": "2026-09-26", "by": "2026-11-15",
              "targets": {"views": 5000, "clicks": 50}, "floor": {"views": 500, "days": 28}}
        PM.batch_start = lambda: None
        PM.totals = lambda s, e: {"views": 100, "saves": 0, "clicks": 1}
        st, words = g_pin_metrics(pg, d(2026, 10, 10))
        want("a pin count behind both straight lines is behind", st == BEHIND and "views" in words)
        PM.totals = lambda s, e: {"views": 2600, "saves": 4, "clicks": 26}
        want("pin counts on both straight lines are on pace",
             g_pin_metrics(pg, d(2026, 10, 20))[0] == OK)
        PM.totals = lambda s, e: {"views": 400, "saves": 0, "clicks": 0}
        PM.batch_start = lambda: d(2026, 9, 1)
        st, words = g_pin_metrics(pg, d(2026, 10, 10))
        want("under 500 views 28+ days into batches is the pins verdict",
             st == BEHIND and words.startswith("pins verdict"))
        PM.totals = lambda s, e: (_ for _ in ()).throw(RuntimeError("down"))
        want("an unreadable Pinterest reads unknown, never zero",
             g_pin_metrics(pg, d(2026, 10, 1))[0] == UNKNOWN)
    finally:
        PM.totals, PM.batch_start = save_pm

    saved = dict(GAUGES)     # stub every gauge, so this test never touches the network
    GAUGES.update({k: (lambda g, t: (OK, "stub")) for k in GAUGES})
    GAUGES["orders"] = lambda g, t: 1 / 0
    try:
        res = read(d(2026, 9, 24))
        want("a gauge that raises reads unknown", res[0][1] == UNKNOWN)
        want("the other gauges still read", all(r[1] == OK for r in res[1:]))
    finally:
        GAUGES.update(saved)
    return ok


if __name__ == "__main__":
    sys.exit(main())
