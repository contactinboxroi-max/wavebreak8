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
import functools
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

def pay_clock(orders, links, now):
    """[(order id, hours since the sale or None)] for orders sold but not yet paid on
    AliExpress: not cancelled, not shipped, not linked. Paying is the owner's step and
    `order_guard.py link` records it, so an unlinked open order is an unpaid one."""
    return [(o["id"], int((now - o["created"]).total_seconds() // 3600) if o.get("created") else None)
            for o in orders
            if o["status"] not in ("Cancelled", "Inactive") and not o["shipped"]
            and not links.get(o["id"])]


def pay_words(unpaid, limit):
    if not unpaid:
        return "Every open order is paid"
    return "To pay: " + "; ".join(
        f"order {oid}: sale time not given by eBay" if h is None
        else f"order {oid} sold {h} hours ago, over the {limit}-hour limit" if h > limit
        else f"order {oid} sold {h} hours ago, {limit - h} hours left of {limit}"
        for oid, h in unpaid)


def g_orders(goal, today):
    """Orders to buy, bought orders in transit, and buyers waiting on a reply. With no_loss this
    covers every line of store_status.py, which is what lets inbox.py be the one start command.
    With an order waiting, it adds each unpaid order's hours since the sale against the owner's
    limit (THIRTEENTH amendment). No order waiting costs no extra eBay call."""
    import store_status as S
    rows = [S.check_orders(), S.check_deliveries(), S.check_messages()]
    state, words = _status_rows(rows)
    if not rows[0][1]:
        return state, words
    import order_guard as OG
    try:
        unpaid = pay_clock(OG.ebay_orders(), OG.load_links(), dt.datetime.now(dt.timezone.utc))
    except (Exception, SystemExit) as e:
        return UNKNOWN, f"{words}. Could not time the unpaid orders ({type(e).__name__}: {str(e)[:60]})"
    return state, f"{words}. {pay_words(unpaid, goal['work']['pay_within_hours'])}"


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
            net = L.net_at_tax(price, float(t["costBeforeTax"]), tax, promo, cat=L.category_of(ls["key"]))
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
    if w.get("paused_since"):   # owner "Yes both", 2026-11-18: the general search stops, the masks' search place is the work
        return OK, (f"The daily search for new general products is paused since {w['paused_since']} (the owner's "
                    f"word); the main work is the Old Man Winter mask brand (from 2026-11-23), with the eBay search "
                    f"work on the mask listings beside it again from 2026-11-26 (the owner's word)")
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
        if c and p < w["pass_min"]:
            state = BEHIND
            words += (f". Only {p} of {c} passed in the {n} days to {day}, under {w['pass_min']}: "
                      f"Claude proposes a change to where products are looked for, never a lower "
                      f"profit floor")
    return state, words


def limit_words(cap, live, sold, today):
    """eBay's monthly selling limit (Account API getPrivileges `sellingLimit`) against what eBay
    counts toward it: the units on every live listing at their price, plus what sold this month
    (eBay help page id=4107 and developer KB 5104, read 2026-10-04). The owner asked for it in the
    daily message on 2026-10-04, after Claude found 5 new listings a day would fill it in about a
    month. Words only: it never changes goal 3's state."""
    if not cap:
        return "eBay sets no monthly selling limit on this account"
    # ponytail: the calendar month by the sale's UTC time. eBay's own month may run on Pacific
    # time, so a sale in the hours around a month's edge can land in the other month.
    month = [s for s in sold if (s["at"].year, s["at"].month) == (today.year, today.month)]
    units = sum(l["units"] for l in live) + sum(s["qty"] for s in month)
    value = sum(l["value"] for l in live) + sum(s["qty"] * s["price"] for s in month)
    return (f"eBay's monthly selling limit: ${value:,.2f} of ${float(cap['amount']['value']):,.2f} "
            f"and {units:,} of {cap['quantity']:,} units used (stock on live listings plus this "
            f"month's sales)")


def g_sales(goal, today):
    import list as L
    import requests
    import scorecard as SC
    try:
        now = dt.datetime.now(dt.timezone.utc)
        tok = L.mint_access_token()
        sold = SC.sales(tok, now)
    except (Exception, SystemExit) as e:
        state, words = UNKNOWN, f"could not read eBay orders ({type(e).__name__}: {str(e)[:80]})"
    else:
        since = dt.date.fromisoformat(goal["since"])
        n = len({s["order"] for s in sold if s["at"].date() >= since})
        state, words = pace(n, goal["target"], since, dt.date.fromisoformat(goal["by"]), today)
        try:   # requests, not L.api, which prints each call into the message
            r = requests.get(f"{L.base_url()}/sell/account/v1/privilege",
                             headers={"Authorization": f"Bearer {tok}"}, timeout=30)
            r.raise_for_status()
            words += ". " + limit_words(r.json().get("sellingLimit"), SC.live_listings(tok), sold, today)
        except (Exception, SystemExit) as e:
            words += (f". eBay's monthly selling limit: could not check "
                      f"({type(e).__name__}: {str(e)[:60]})")
    work_state, work_words = g_work(goal, today)
    return worst(state, work_state), f"{words}. {work_words}"


def g_etsy_sales(goal, today):
    """Etsy lifetime sales against the goal. The shop row carries `transaction_sold_count`
    publicly, so this gauge needs no OAuth token (etsy.py)."""
    import etsy
    try:
        row = etsy.shop()
        n = int(row.get("transaction_sold_count") or 0)
        live = int(row.get("listing_active_count") or 0)
    except SystemExit as e:
        return UNKNOWN, f"could not read the Etsy shop ({e})"
    except Exception as e:
        return UNKNOWN, f"could not read the Etsy shop ({type(e).__name__}: {str(e)[:80]})"
    state, words = pace(n, goal["target"], dt.date.fromisoformat(goal["since"]),
                        dt.date.fromisoformat(goal["by"]), today)
    return state, f"{words}, on {live} live listing(s)"


def listing_sales_words(n, goal, today):
    """(state, words) for a count of sales on named listings, with the goal's stop rule: after
    stop_days live with 0 sales one thing changes, after twice that with 0 the line stops."""
    since = dt.date.fromisoformat(goal["since"])
    state, words = pace(n, goal["target"], since, dt.date.fromisoformat(goal["by"]), today)
    live, stop = (today - since).days, goal["stop_days"]
    if n == 0 and live >= 2 * stop:
        return BEHIND, f"{words}. STOP RULE: {live} days live with 0 sales, the page comes down"
    if n == 0 and live >= stop:
        return BEHIND, f"{words}. STOP RULE: {live} days live with 0 sales, change one thing (the offer or the traffic, never a lower price)"
    return state, words


def g_listing_sales(goal, today, sold=None):
    """Units sold on the goal's own eBay listings (goal["items"]) since goal["since"]."""
    if sold is None:
        import list as L
        import scorecard as SC
        try:
            sold = SC.sales(L.mint_access_token(), dt.datetime.now(dt.timezone.utc))
        except (Exception, SystemExit) as e:
            return UNKNOWN, f"could not read eBay orders ({type(e).__name__}: {str(e)[:80]})"
    since, items = dt.date.fromisoformat(goal["since"]), {str(i) for i in goal["items"]}
    n = sum(s["qty"] for s in sold if s["item"] in items and s["at"].date() >= since)
    return listing_sales_words(n, goal, today)


def ramp(steps, since, day):
    """Dollars a month the goal asks for at `day`: a straight line from $0 at `since` through each
    step ({"by": date, "usd": n}), flat after the last one."""
    x0, y0 = since, 0.0
    for s in steps:
        x1, y1 = dt.date.fromisoformat(s["by"]), float(s["usd"])
        if day <= x1:
            return y0 + (y1 - y0) * max((day - x0).days, 0) / max((x1 - x0).days, 1)
        x0, y0 = x1, y1
    return y0


AD_FEE_TYPES = {"AD_FEE", "PREMIUM_AD_FEES"}   # eBay Finances feeType of each ad charge


def month_profit(tok, now):
    """{"YYYY-MM": dollars}: what eBay paid on each sale after its own fees (Finances SALE amount),
    minus its ad fees, minus the product record's landed cost for what sold. Ad fees are both kinds
    eBay bills: AD_FEE (the pay-per-sale ad) and PREMIUM_AD_FEES (the pay-per-click Priority ad, which
    this left out until 2026-11-10 and so read November $6.33 too high). The cost is the
    record's, not the AliExpress receipt, which nothing here stores. A sale the record cannot
    price raises, so the month is never quietly short of a cost."""
    import requests
    import list as L
    import scorecard as SC
    reg = {l["itemId"]: l for l in json.loads((HERE / "listings.json").read_text())["listings"]}
    lines = {}
    for s in SC.sales(tok, now):
        lines.setdefault(s["order"], []).append(s)
    out, offset, start = {}, 0, (now - dt.timedelta(days=62)).strftime("%Y-%m-01T00:00:00.000Z")
    while True:
        r = requests.get("https://apiz.ebay.com/sell/finances/v1/transaction?limit=200"
                         f"&offset={offset}&filter=transactionDate:[{start}..{now:%Y-%m-%dT%H:%M:%S.000Z}]",
                         headers={"Authorization": f"Bearer {tok}"}, timeout=30)
        r.raise_for_status()
        j = r.json()
        for x in j.get("transactions") or []:
            month, amt = x["transactionDate"][:7], float(x["amount"]["value"])
            if x["transactionType"] == "SALE":
                cost = 0.0
                for s in lines.get(x.get("orderId"), []):
                    p = SC.profit({**s, "price": 0.0}, reg, 0, 0)   # = -(landed x qty)
                    if p is None:
                        raise RuntimeError(f"order {x.get('orderId')}: no landed cost on file")
                    cost -= p
                out[month] = out.get(month, 0.0) + amt - cost
            elif x["transactionType"] == "NON_SALE_CHARGE" and x.get("feeType") in AD_FEE_TYPES:
                out[month] = out.get(month, 0.0) + (amt if x.get("bookingEntry") == "CREDIT" else -amt)
        offset += 200
        if offset >= int(j.get("total") or 0):
            return out


SPEND = HERE / "product data" / "outside_spend.json"


def usd(x):
    """$12.34, or minus $12.34: a loss is said in a word, never hidden in a sign."""
    return f"minus ${-x:.2f}" if x < -0.004 else f"${max(x, 0.0):.2f}"


def outside_spend(months, meta=None):
    """{"YYYY-MM": (Meta ads, everything else)} in dollars, for each month asked: what was spent
    outside eBay to sell (owner "Yes, as shown", 2026-11-10). Meta ads are read live from the ad
    account in shekels and turned into dollars at the rate in outside_spend.json; the rest is that
    file's rows. `meta(month)` returns shekels and is passed in by the selftest. A failed read
    raises, so the goal reads unknown and never an old number."""
    book = json.loads(SPEND.read_text(encoding="utf-8"))
    rate = float(book["ils_per_usd"])
    if meta is None:
        import calendar as C
        import meta_ad as MA

        def meta(month):
            y, m = int(month[:4]), int(month[5:])
            try:
                rows = MA.get(f"{MA.act()}/insights", fields="spend,account_currency", time_range=json.dumps(
                    {"since": f"{month}-01", "until": f"{month}-{C.monthrange(y, m)[1]:02d}"})).get("data") or []
            except SystemExit as e:                 # meta_ad exits on a refusal or a missing key
                raise RuntimeError(f"Meta ad spend could not be read: {e}") from None
            if rows and rows[0].get("account_currency") != "ILS":
                raise RuntimeError(f"Meta ad account is in {rows[0].get('account_currency')}, the rate on file is for ILS")
            return sum(float(r["spend"]) for r in rows)
    out = {}
    for month in months:
        tools = sum(float(r["usd"]) for r in book["rows"] if r["date"][:7] == month)
        out[month] = (meta(month) / rate, tools)
    return out


def g_profit(goal, today, months=None, spend=None):
    """The owner's money goal (2026-10-20): last full month against the ramp, judged on what the
    store KEPT: eBay profit minus what was spent outside eBay (2026-11-10). `months` and `spend`
    are passed in by the selftest; left out, both are read live."""
    since = dt.date.fromisoformat(goal["since"])
    this = today.strftime("%Y-%m")
    last_end = today.replace(day=1) - dt.timedelta(days=1)
    last = last_end.strftime("%Y-%m")
    if months is None:
        import list as L
        months = month_profit(L.mint_access_token(), dt.datetime.now(dt.timezone.utc))
        if spend is None:
            spend = outside_spend([this] if last_end < since else [last, this])
    spend = spend or {}

    def line(month):
        ebay, (ads, tools) = months.get(month, 0.0), spend.get(month, (0.0, 0.0))
        return ebay - ads - tools, (f"eBay profit {usd(ebay)}, spent outside eBay {usd(ads + tools)} "
                                    f"(Meta ads {usd(ads)}, tools and fees {usd(tools)}), kept {usd(ebay - ads - tools)}")
    words = f"this month so far: {line(this)[1]}"
    if last_end < since:
        return OK, f"{words}; the first full month read is {since:%B %Y}, on {since.replace(day=28) + dt.timedelta(days=4):%Y-%m}-01"
    (got, said), want = line(last), ramp(goal["steps"], since, last_end)
    words = f"{last_end:%B}: {said}, against {usd(want)} on the way to " + ", then ".join(
        f"${s['usd']:,} a month by {s['by']}" for s in goal["steps"]) + f"; {words}"
    return (OK if got >= want else BEHIND), words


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
    words = f"views {v_words}; clicks {c_words}"
    if not goal.get("work"):
        return state, words
    w_state, w_words = pin_work(goal, today)
    return worst(state, w_state), f"{words}. {w_words}"


def pin_work(goal, today, posted=None, cal=None):
    """Goal 6's work (THIRTEENTH amendment): pins posted in the last 7 full days against
    pins_per_day each. While the access diary item is open, nothing can post, so it says that
    instead of counting. A new run is judged only on the days since its first pin."""
    w = goal["work"]
    cal = _calendar() if cal is None else cal
    ob = (cal or {}).get(w["waits_on"])
    if ob is None:
        return UNKNOWN, f"diary item {w['waits_on']} not found"
    if not ob.get("done"):
        return OK, ("Pins: the 2-a-day count is waiting on Pinterest's Standard access; until then pins go "
                    "through Metricool, at most 20 a month (owner 2026-10-03)")
    if posted is None:
        import pinterest_metrics as PM
        try:
            posted = json.loads(PM.STATE.read_text(encoding="utf-8"))["posted"]
        except (OSError, ValueError, KeyError) as e:
            return UNKNOWN, f"could not read the posted pins: {e!r}"
    days = sorted(dt.datetime.fromtimestamp(v["ts"]).date() for v in posted.values() if v.get("ts"))
    end = today - dt.timedelta(days=1)
    start = max(end - dt.timedelta(days=6), days[0]) if days else end - dt.timedelta(days=6)
    if start > end:
        return OK, "Pins: the first ones went up today; the count starts tomorrow"
    n = sum(start <= d <= end for d in days)
    target = w["pins_per_day"] * ((end - start).days + 1)
    return (OK if n >= target else BEHIND,
            f"Pins posted {start} to {end}: {n} (target {target})")


def g_meta_metrics(goal, today, read=None, posted=None, batch=None):
    """Goal 7 (EIGHTH and THIRTEENTH amendments): clicks through to eBay and views, read live
    from Meta (meta_post.stats), counted from the first post. The first `measure_days` only
    measure; targets, once the owner sets them, are paced like goal 6. The 28-day rule: under
    `rule.clicks` in the first 28 days means one thing about the posts changes; under it in the
    next 28 as well means the channel stops. Work: posts made in the last 7 full days against
    the batch posts scheduled in them."""
    import meta_post as MP
    posted = MP.posted() if posted is None else posted
    days = sorted(dt.datetime.fromisoformat(h["at"]).date() for h in posted)
    if not days:
        return OK, "no post yet"
    first, read = days[0], read or functools.partial(MP.stats, memo={})   # each post read once
    day = (today - first).days
    r, w = goal["rule"]["clicks"], goal["rule"]["days"]
    try:
        t = read(first, today + dt.timedelta(days=1))
        win = [read(first + dt.timedelta(days=w * i), first + dt.timedelta(days=w * (i + 1)))["clicks"]
               for i in range(min(day // w, 2))]
    except Exception as e:
        return UNKNOWN, f"could not read Meta statistics ({type(e).__name__}: {str(e)[:80]})"
    words = f"{t['clicks']} clicks and {t['views']} views since the first post on {first}"
    if len(win) == 2 and win[0] < r and win[1] < r:
        state, words = BEHIND, (f"{words}; under {r} clicks in each of two {w}-day stretches "
                                f"({win[0]}, then {win[1]}): the channel stops")
    elif win and win[-1] < r:
        state, words = BEHIND, (f"{words}; {win[-1]} clicks in {w} days, under {r}: change one "
                                f"thing about the posts")
    elif day < goal["measure_days"]:
        state, words = OK, f"measuring, day {day + 1} of {goal['measure_days']}: {words}"
    elif goal.get("targets"):
        by = dt.date.fromisoformat(goal["by"])
        vs, vw = pace(t["views"], goal["targets"]["views"], first, by, today)
        if goal["targets"].get("clicks") is None:   # owner "All 8", 2026-11-15: judged on views, no clicks target
            state, words = vs, f"views {vw}; {t['clicks']} clicks (no clicks target)"
        else:
            cs, cw = pace(t["clicks"], goal["targets"]["clicks"], first, by, today)
            state, words = worst(vs, cs), f"views {vw}; clicks {cw}"
    else:
        state, words = OK, f"{words}; targets not set yet"
    words += MP.gone_note(t)
    if goal.get("stopped"):   # owner, 2026-11-18: no Wavebreak8 post is owed, so none is counted as missed
        return state, f"{words}. Posting stopped on {goal['stopped']}"
    if batch is None:
        batch = MP.load(MP.BATCH, {"posts": []})
    end = today - dt.timedelta(days=1)
    start = max(end - dt.timedelta(days=6), first)
    if start > end:
        return state, f"{words}. Posts: the count starts tomorrow"
    made = sum(start <= d <= end for d in days)
    due = sum(start <= dt.datetime.fromisoformat(x["when"].replace("Z", "+00:00")).date() <= end
              for x in batch.get("posts", []) if not x.get("dropped"))
    return (worst(state, OK if made >= due else BEHIND),
            f"{words}. Posts made {start} to {end}: {made} (scheduled {due})")


def g_brand_account(goal, today, read=None):
    """A brand's own Instagram account (Up Again, owner 2026-12-02): followers and posts, read live from Meta
    through the brand Page's key (brand_post.call). With no target yet it only measures, and says so; once the
    owner sets `targets.followers`, `since` and `by`, it is paced on a straight line like the sales goal."""
    if read is None:
        import brand_post as BP

        def read(brand):
            me = BP.call(brand, "GET", "me", fields="instagram_business_account{username,followers_count,media_count}")
            return me.get("instagram_business_account") or {}
    try:
        a = read(goal["brand"])
    except Exception as e:
        return UNKNOWN, f"could not read the account ({type(e).__name__}: {str(e)[:80]})"
    words = f"@{a.get('username')}: {a.get('followers_count')} followers, {a.get('media_count')} posts"
    t = goal.get("targets") or {}
    if t.get("followers") is None:
        return OK, f"{words}; measuring, no follower target set yet"
    st, pw = pace(a.get("followers_count") or 0, t["followers"], dt.date.fromisoformat(goal["since"]),
                  dt.date.fromisoformat(goal["by"]), today)
    return st, f"{words}; followers {pw}"


GAUGES = {"orders": g_orders, "no_loss": g_no_loss, "sales": g_sales,
          "manual_read": g_manual_read, "obligation": g_obligation,
          "pin_metrics": g_pin_metrics, "meta_metrics": g_meta_metrics, "profit": g_profit,
          "etsy_sales": g_etsy_sales, "listing_sales": g_listing_sales, "brand_account": g_brand_account}


ASIDE = {"meta_metrics", "etsy_sales", "brand_account"}   # gauges that read Meta or Etsy only and print nothing


def read(today=None):
    """[(goal, state, words)] in the owner's order. A gauge that raises reads UNKNOWN.

    The ASIDE gauges run beside the eBay ones (2026-11-10): profiled on the Windows computer, one
    reading took 181 s, 95 of them the Meta post numbers, waiting behind 80 s of eBay reads that
    use a different service. The eBay gauges stay one after another in this thread, because the
    store check captures what verify.py prints and a second printer beside it would land in that
    capture. Same gauges, same calls, same words; only the waiting overlaps."""
    if today is None:
        today, _ = clock.today()

    def one(g):
        try:
            return GAUGES[g["gauge"]](g, today)
        except Exception as e:
            return UNKNOWN, f"gauge failed: {type(e).__name__}: {e}"
    goals = charter.goals()
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as pool:
        aside = {g["id"]: pool.submit(one, g) for g in goals if g["gauge"] in ASIDE}
        got = {g["id"]: one(g) for g in goals if g["gauge"] not in ASIDE}
        got.update({i: f.result() for i, f in aside.items()})
    return [(g, *got[g["id"]]) for g in goals]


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


def _read_selftest():
    """read(): the owner's order is kept, an ASIDE gauge runs beside the others, a crash is UNKNOWN."""
    import threading
    import unittest.mock as um
    seen = {}

    def gauge(name, boom=False):
        def g(goal, today):
            seen[name] = threading.current_thread() is threading.main_thread()
            if boom:
                raise RuntimeError("x")
            return OK, name
        return g
    fake = [{"id": "a", "gauge": "orders"}, {"id": "b", "gauge": "meta_metrics"}, {"id": "c", "gauge": "profit"}]
    with um.patch.object(charter, "goals", lambda: fake), um.patch.dict(
            GAUGES, {"orders": gauge("orders"), "meta_metrics": gauge("meta"), "profit": gauge("profit", True)}):
        r = read(dt.date(2026, 11, 10))
    return ([g["id"] for g, _, _ in r] == ["a", "b", "c"] and r[1][1:] == (OK, "meta")
            and r[2][1] == UNKNOWN and "RuntimeError" in r[2][2]
            and seen == {"orders": True, "meta": False, "profit": True})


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
    lg = {"since": "2026-11-01", "by": "2026-12-24", "target": 5, "stop_days": 14, "items": ["1"]}
    at = dt.datetime(2026, 11, 3, tzinfo=dt.timezone.utc)
    want("listing sales count only the named items", g_listing_sales(lg, d(2026, 11, 3), [
        {"item": "1", "qty": 2, "at": at}, {"item": "2", "qty": 1, "at": at}])[1].startswith("on pace: 2 of 5"))
    want("14 days with 0 sales fires the change rule",
         "change one thing" in g_listing_sales(lg, d(2026, 11, 15), [])[1])
    want("28 days with 0 sales takes the page down",
         "comes down" in g_listing_sales(lg, d(2026, 11, 29), [])[1])
    steps = [{"by": "2027-04-30", "usd": 250}, {"by": "2027-10-31", "usd": 1000}]
    pg = {"since": "2026-10-01", "steps": steps}
    want("the ramp hits each step", round(ramp(steps, d(2026, 10, 1), d(2027, 4, 30))) == 250
         and round(ramp(steps, d(2026, 10, 1), d(2027, 10, 31))) == 1000
         and ramp(steps, d(2026, 10, 1), d(2028, 1, 1)) == 1000)
    want("before the first full month reads ok", g_profit(pg, d(2026, 10, 20), {})[0] == OK)
    want("$12 in October is behind", g_profit(pg, d(2026, 11, 2), {"2026-10": 12.0})[0] == BEHIND)
    want("$40 in October is on the ramp", g_profit(pg, d(2026, 11, 2), {"2026-10": 40.0})[0] == OK)
    want("$40 in October with $10 spent outside eBay is behind, and says so",
         g_profit(pg, d(2026, 11, 2), {"2026-10": 40.0}, {"2026-10": (6.0, 4.0)})[0] == BEHIND
         and "kept $30.00" in g_profit(pg, d(2026, 11, 2), {"2026-10": 40.0}, {"2026-10": (6.0, 4.0)})[1])
    want("a loss is said in a word", "kept minus $59.89" in g_profit(
        pg, d(2026, 11, 10), {"2026-11": -2.67}, {"2026-11": (46.45, 10.77)})[1] and usd(-0.001) == "$0.00")
    book = json.loads(SPEND.read_text(encoding="utf-8"))
    want("outside spend: Meta shekels become dollars at the rate on file, rows are summed by month",
         outside_spend(["2026-10", "2026-09"], lambda m: 31.629 if m == "2026-10" else 0.0)
         == {"2026-10": (31.629 / float(book["ils_per_usd"]),
                         sum(float(r["usd"]) for r in book["rows"] if r["date"].startswith("2026-10"))),
             "2026-09": (0.0, sum(float(r["usd"]) for r in book["rows"] if r["date"].startswith("2026-09")))})
    want("every outside spend row has a date, an amount, a what and a source",
         all(dt.date.fromisoformat(r["date"]) and isinstance(r["usd"], (int, float)) and r["what"] and r["source"]
             for r in book["rows"]))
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
    wg = {"work": {"checked_per_day": 40, "pass_min": 1, "pass_rate_days": 7}}
    card = {"kind": "NEW_LISTING", "state": "redeemed", "closed": "2026-09-26"}
    want("a paused search is not counted as behind",
         g_work({"work": dict(wg["work"], paused_since="2026-11-18")}, d(2026, 11, 19), [], [])[0] == OK)
    st, words = g_work(wg, d(2026, 9, 27), log, [card, dict(card, kind="COPY")])
    want(f"2 checked against a target of 40 is behind, one listing published ({words})",
         st == BEHIND and "2 products checked (target 40), 1 passed, 1 published" in words)

    def week(passes):     # 41 checked a day, 2026-09-24 to 09-30, `passes` of them PASS each day
        return [f"2026-09-{n} | p{n}-{i} | AE | $9 | $5 | $1.10 | {'PASS' if i < passes else 'FAIL'}, x"
                for n in range(24, 31) for i in range(41)]
    st, words = g_work(wg, d(2026, 10, 1), week(0), [])
    want(f"target met but 0 of 287 passing over 7 days is behind ({words[-120:]})",
         st == BEHIND and "Only 0 of 287 passed in the 7 days to 2026-09-30" in words
         and "never a lower profit floor" in words)
    want("passes in the 7 days are on track",
         g_work(wg, d(2026, 10, 1), week(3), []) == (OK, "Work yesterday (2026-09-30): 41 products "
                                                     "checked (target 40), 3 passed, 0 published"))
    want("the pass-rate test waits until the log covers all 7 days",
         g_work(wg, d(2026, 9, 30), week(0), [])[0] == OK)
    want("a missing work reading makes the goal unknown, never ok", worst(OK, UNKNOWN) == UNKNOWN)

    utc = dt.timezone.utc
    now = dt.datetime(2026, 10, 2, 12, tzinfo=utc)
    orders = [{"id": "A", "status": "Completed", "created": dt.datetime(2026, 10, 1, 6, tzinfo=utc),
               "shipped": None},
              {"id": "B", "status": "Completed", "created": dt.datetime(2026, 10, 2, 2, tzinfo=utc),
               "shipped": None},
              {"id": "C", "status": "Completed", "created": dt.datetime(2026, 10, 2, 2, tzinfo=utc),
               "shipped": None},
              {"id": "D", "status": "Cancelled", "created": None, "shipped": None}]
    unpaid = pay_clock(orders, {"C": ["123456789012"]}, now)
    want("a linked (paid) order and a cancelled one are not on the pay clock",
         unpaid == [("A", 30), ("B", 10)])
    want("30 hours is over the limit, 10 hours has 14 left",
         pay_words(unpaid, 24) == "To pay: order A sold 30 hours ago, over the 24-hour limit; "
                                  "order B sold 10 hours ago, 14 hours left of 24")
    want("no unpaid order says so", pay_words([], 24) == "Every open order is paid")

    cap = {"amount": {"value": "13000", "currency": "USD"}, "quantity": 1100}
    sold = [{"qty": 1, "price": 16.99, "at": dt.datetime(2026, 10, 2, tzinfo=utc)},
            {"qty": 2, "price": 9.00, "at": dt.datetime(2026, 9, 30, tzinfo=utc)}]
    words = limit_words(cap, [{"units": 3, "value": 30.0}, {"units": 6, "value": 72.0}], sold,
                        d(2026, 10, 4))
    want(f"the limit counts live stock plus this month's sales only ({words})",
         "$118.99 of $13,000.00 and 10 of 1,100 units used" in words)
    want("no limit on the account is said plainly",
         "no monthly selling limit" in limit_words(None, [], [], d(2026, 10, 4)))
    import scorecard as SC
    multi = ('<Variations><Variation><StartPrice currencyID="USD">10.00</StartPrice><Quantity>3'
             '</Quantity><SellingStatus><QuantitySold>1</QuantitySold></SellingStatus></Variation>'
             '<Variation><StartPrice currencyID="USD">5.00</StartPrice><Quantity>3</Quantity>'
             '</Variation></Variations>')
    want("a listing with options counts each option's units left at its own price",
         SC.stock(multi) == (5, 35.0))
    single = ('<Quantity>4</Quantity><SellingStatus><CurrentPrice currencyID="USD">7.50'
              '</CurrentPrice><QuantitySold>1</QuantitySold></SellingStatus>'
              '<QuantityAvailable>3</QuantityAvailable>')
    want("a single listing counts its available units at its price", SC.stock(single) == (3, 22.5))

    pg6 = {"work": {"pins_per_day": 2, "waits_on": "pins-access"}}
    ts = lambda y, m, dd: dt.datetime(y, m, dd, 12).timestamp()
    st, words = pin_work(pg6, d(2026, 10, 1), {}, {"pins-access": {"done": False}})
    want("before access, pins read waiting, not behind", st == OK and "waiting" in words)
    want("a missing access item reads unknown", pin_work(pg6, d(2026, 10, 1), {}, {})[0] == UNKNOWN)
    open_ = {"pins-access": {"done": True}}
    week = {str(i): {"ts": ts(2026, 10, 3 + i // 2)} for i in range(14)}   # 2 a day, 10-03..09
    want("14 pins in 7 days meets 2 a day",
         pin_work(pg6, d(2026, 10, 10), week, open_) == (OK, "Pins posted 2026-10-03 to 2026-10-09: 14 (target 14)"))
    want("a new run is judged on its own days: 4 pins over 10-03..04 meets 4",
         pin_work(pg6, d(2026, 10, 5), week, open_) == (OK, "Pins posted 2026-10-03 to 2026-10-04: 4 (target 4)"))
    st, words = pin_work(pg6, d(2026, 10, 17), week, open_)
    want(f"a week with no pins after access is behind ({words})", st == BEHIND and ": 0 (target 14)" in words)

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

    # The diary item here is this test's own, never a real id. It used to be
    # "pivot-readout-2026-10-16", so the test stopped testing anything the day that item was
    # marked done (2026-10-17) and read FAIL from then on: a check pinned to live data checks
    # the data, not the code (docs/goal-driven-design.md section 8).
    cal = {"fixture-readout": {"id": "fixture-readout", "due": "2026-10-16",
                               "what": "a fixture readout", "then": "read it"}}
    real_cal, globals()["_calendar"] = _calendar, lambda: cal
    try:
        goal = {"obligation": "fixture-readout"}
        want("the readout reads ok before its date", g_obligation(goal, d(2026, 10, 1))[0] == OK)
        want("the readout reads behind after its date", g_obligation(goal, d(2026, 10, 20))[0] == BEHIND)
        cal["fixture-readout"].update(done=True, last_read="2026-10-17")
        want("once done it reads ok again, however late", g_obligation(goal, d(2026, 10, 20))[0] == OK)
        # Its own fixture too, for the same reason: pinned to the live seller-standards item,
        # this pair would have broken on the next dashboard read.
        cal["fixture-manual"] = {"id": "fixture-manual", "due": "2026-12-19",
                                 "last_read": "2026-09-21", "last_result": "Above Standard"}
        std = {"obligation": "fixture-manual", "target": "Above Standard", "max_age_days": 95}
        want("a fresh manual read is ok", g_manual_read(std, d(2026, 9, 24))[0] == OK)
        want("a manual read older than its limit is unknown, not ok",
             g_manual_read(std, d(2027, 3, 1))[0] == UNKNOWN)
        want("a reading off the target is behind, not ok",
             g_manual_read(dict(std, target="Top Rated"), d(2026, 9, 24))[0] == BEHIND)
    finally:
        globals()["_calendar"] = real_cal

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

    g7 = {"rule": {"clicks": 10, "days": 28}, "measure_days": 14}
    at = lambda day: {"at": f"2026-09-{day:02d}T16:00:00+00:00"}
    sched = {"posts": [{"when": f"2026-09-{day:02d}T15:00:00Z"} for day in (29, 30)]}
    few = lambda a, b: {"clicks": 3, "views": 50}
    st, words = g_meta_metrics(g7, d(2026, 10, 1), few, [at(29), at(30)], sched)
    want(f"goal 7 measures in its first 14 days ({words})",
         st == OK and "day 3 of 14" in words and "2 (scheduled 2)" in words)
    st, words = g_meta_metrics(g7, d(2026, 10, 1), few, [at(29)], sched)
    want("a scheduled post not made reads behind", st == BEHIND)
    dropped = {"posts": [sched["posts"][0], dict(sched["posts"][1], dropped="listing ended")]}
    want("a dropped post is not counted as scheduled",
         g_meta_metrics(g7, d(2026, 10, 1), few, [at(29)], dropped)[0] == OK)
    st, words = g_meta_metrics(g7, d(2026, 10, 28), few, [at(29)], {"posts": []})
    want(f"under 10 clicks in 28 days asks for one change ({words})", st == BEHIND and "change one" in words)
    st, words = g_meta_metrics(g7, d(2026, 11, 25), few, [at(29)], {"posts": []})
    want("two short stretches stop the channel", st == BEHIND and "stops" in words)
    many = lambda a, b: {"clicks": 12, "views": 50}
    want("10 or more clicks in 28 days reads ok",
         g_meta_metrics(g7, d(2026, 10, 28), many, [at(29)], {"posts": []})[0] == OK)
    want("no post yet reads ok", g_meta_metrics(g7, d(2026, 10, 1), few, [], sched)[0] == OK)
    gone = lambda a, b: {"clicks": 3, "views": 50, "gone": 1}
    want("a removed post left out of the numbers is said, never hidden", "1 removed post not counted"
         in g_meta_metrics(g7, d(2026, 10, 1), gone, [at(29), at(30)], sched)[1])

    saved = dict(GAUGES)     # stub every gauge, so this test never touches the network
    GAUGES.update({k: (lambda g, t: (OK, "stub")) for k in GAUGES})
    GAUGES["orders"] = lambda g, t: 1 / 0
    try:
        res = read(d(2026, 9, 24))
        want("a gauge that raises reads unknown", [r[1] for r in res if r[0]["gauge"] == "orders"] == [UNKNOWN])
        want("the other gauges still read", all(r[1] == OK for r in res if r[0]["gauge"] != "orders"))
    finally:
        GAUGES.update(saved)
    want("the daily reading keeps the owner's order, runs Meta beside eBay, and a crash reads unknown",
         _read_selftest())
    acct = lambda b: {"username": "upagaindogs", "followers_count": 12, "media_count": 7}
    ga = {"brand": "up-again"}
    st, words = g_brand_account(ga, d(2026, 12, 2), acct)
    want(f"a brand account with no target measures and says so ({words})",
         st == OK and "12 followers, 7 posts" in words and "no follower target" in words)
    st, words = g_brand_account(dict(ga, targets={"followers": 1000}, since="2026-12-02", by="2027-01-31"),
                                d(2026, 12, 31), acct)
    want(f"a follower target is paced like a sales goal ({words})", st == BEHIND and "behind pace: 12 of 1000" in words)
    want("an account that cannot be read is unknown, never ok",
         g_brand_account(ga, d(2026, 12, 2), lambda b: 1 / 0)[0] == UNKNOWN)
    return ok


if __name__ == "__main__":
    sys.exit(main())
