#!/usr/bin/env python3
"""lifecycle.py - which stage each live listing is in: TEST, FIX, KEEP or END.

THE RULE IS THE OWNER'S (docs/owner-decisions.md TENTH amendment, 2026-09-28). Its numbers
live in the charter (lifecycle_* limits), not here:
  TEST   the first 28 days after publishing. Nothing changes, so the result can be read.
  FIX    no sale by the end of a step: change ONE thing, then wait another 28 days.
           visibility  shown under 100 times in search: change the title or the category.
           offer       shown 100+ times: change the price or the first photo.
         How often eBay showed it decides, not views or watchers (owner "Yes 1 to 3",
         2026-10-28): a photo or a price cannot sell a listing almost nobody is shown.
  KEEP   a sale within the last 56 days. A kept listing whose margin is under the charter's
         autonomous_min_margin (12%) gets an offer fix proposed.
  END    3 fix steps and still no sale, and the number the last fix aimed at did not at
         least double against the step before it (views for an offer fix, times shown for a
         visibility fix; a count of 0 is treated as 1, so 0 -> 2 counts, 0 -> 1 does not).
         An improving listing gets another fix step instead. Ending asks the owner (LISTING
         dial), and so does every fix (PRICING, COPY, MEDIA dials). A freeze beats all of it.
  HELD   a due fix on a listing inside a running test that holds it (due.test_hold, the test's
         `holds` in product data/brand_ab.json). The report says so under the line and
         tickets.py refuses its card: on 2026-11-10, 11 of 13 due fixes sat in test t5 unseen.

    python lifecycle.py              # OFFLINE: the last recorded read
    python lifecycle.py --live       # read eBay (orders, views, times shown, watchers), record
    python lifecycle.py fixed <key> <offer|visibility> "<what changed>"
                                     # record a fix JUST MADE: starts its 28 days and saves the
                                     # 28-day numbers before it, which END's doubling test needs
    python lifecycle.py --selftest

A FIX IS FOUND EVEN WHEN NOBODY RECORDS IT (2026-09-28, owner go). Each --live read keeps a
snapshot of every listing's price(s), title, category and first photo, and a change since the
last read is recorded as a fix dated the day it was FOUND: a price or photo change is an offer
fix, a title or category change a visibility fix. It catches every tool and a hand edit in
Seller Hub alike. The routine reads weekly, so a found fix can be dated up to 7 days late, which
starts its 28 days late by as much; `fixed` on the day of the change is still the exact record,
and a read after it does not record the same change twice.

THE FIELD. `lifecycle.fixes` on a listings.json listing, written only by `fixed`:
    {"date", "kind", "what", "before": {"views", "impressions"}, "before_window"}
Checked by this script: a malformed row is reported, never guessed around.

WHERE IT RANKS (owner "Yes 1 to 3", 2026-10-28). From day 3, each --live read also searches eBay
(Browse, Best Match, new fixed-price items) for the listing's own main words, once in RANK_DAYS,
and keeps its place in the first 200 results under `rank` in the status file. In the 28 days to
2026-10-27, 39 of 73 listings were shown under 50 times, and nothing said whether eBay could find
them: a listing not in the first 200 for its own words is a visibility problem whatever its photo.
Best Match without a buyer's sign-in is the organic skeleton of the page, not a screenshot of it.

WHAT ITS RIVALS' TITLES SAY (owner "Yes, build it", 2026-11-10). With that rank read, a listing shown
under 100 times in 28 days gets one more search: the words at least half of its rivals' titles carry
and its own title lacks (rival_gap), kept under `rank.gap` and printed beside a due fix. It is what
a title fix starts from. A lead for the eye, never a check: see GAP_Q below for its one known limit.

READ-ONLY toward eBay. --live writes only `product data/lifecycle_status.json`.
Exit codes: 0 nothing due, 10 a fix or an end is due, 1 could not check.
"""
import argparse
import collections
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
LISTINGS = HERE / "listings.json"
STATE = HERE / "product data" / "lifecycle_status.json"
KINDS = ("offer", "visibility")
MIN_SHOWN = 100   # the fix-kind split, from the draft the owner approved
RANK_FROM, RANK_DAYS, RANK_DEPTH = 3, 7, 200   # first read on day 3, again weekly, 200 deep
# Words a buyer does not search by: kept short, as ctr_scout.STOP is, plus colours and units.
NOT_SEARCHED = set("""a an the and or for with to of in on at by from is are this that it your you
new set kit pcs pc piece pack pk free ship shipping us usa men's women's mens womens gift cm mm in ft
black white red blue green pink grey gray gold silver yellow brown beige coffee purple orange navy
ivory multicolor multicolour colors colours tone""".split())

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


def fix_kind(shown):
    return "visibility" if shown < MIN_SHOWN else "offer"


def main_words(title, n=4):
    """The first n words of a title a buyer would type: no numbers, sizes, colours or filler.
    Short on purpose: Browse ANDs every word, and a six-word query once matched nothing."""
    # html.unescape: eBay's GetItem sends Men&apos;s, which read as "Men apos s" (2026-10-28)
    return " ".join([w for w in re.findall(r"[A-Za-z][A-Za-z'-]*", html.unescape(title or ""))
                     if w.lower() not in NOT_SEARCHED and len(w) > 1][:n])


def rank_read(tok, iid, title, today):
    """{date, q, total, rank} for one listing; rank None = not in the first RANK_DEPTH."""
    import ctr_scout as C
    q = main_words(title)
    total, rows = C.search(tok, q, limit=RANK_DEPTH)
    return {"date": str(today), "q": q, "total": total, "rank": C.our_rank(rows, iid)}


def rank_words(rk):
    if not rk:
        return ""
    where = f"#{rk['rank']}" if rk["rank"] else f"not in the first {RANK_DEPTH}"
    g = rk.get("gap") or {}
    lacks = (f"; of {g['of']} rival titles for {g['q']!r} most say "
             + ", ".join(f"{w} ({c})" for w, c in g["lacks"][:6]) + ", this title does not") if g.get("lacks") else ""
    return f"ranks {where} of {rk['total']} for {rk['q']!r} ({rk['date']}){lacks}"


# THE TITLE WORDS CHECK (owner "Yes, build it", 2026-11-10). The balaclava's title lacked "Old Man"
# and "Realistic", which most rival titles carry (docs/balaclava-research-2026-11-09.md), and nothing
# compared a title with its rivals'. The numbers below were set on that one listing, read 2026-11-10:
# eBay's first 60 results for its first 3 main words ("Funny Face Balaclava") were 27 different titles,
# of which 17 say realistic, 16 old, 16 man and 14 winter. Its first 4 words (the rank query) gave 29
# different titles and none of those words reached half, and 200 results deep none did either, which
# is why the query is 3 words and 60 deep. A lead from one listing, never a check: only words that are
# true of the item and that its record backs go into a title.
GAP_Q, GAP_TOP, GAP_MIN, GAP_SHARE = 3, 60, 10, 0.5


def _stems(title):
    """{stem: word} for the words of a title a buyer could search by; a plural counts as its singular."""
    ws = re.findall(r"[a-z][a-z'-]+", html.unescape(title or "").lower())
    return {w[:-1] if len(w) > 3 and w.endswith("s") else w: w for w in ws if w not in NOT_SEARCHED}


def title_gap(title, rivals):
    """([(word, titles carrying it)], different rival titles): the words at least GAP_SHARE of the
    rival titles carry and `title` lacks, most used first. A title repeated word for word counts
    once (a listing with options comes back once per option). Under GAP_MIN titles it says nothing."""
    rivals = list(dict.fromkeys(t.strip().lower() for t in rivals if t))
    if len(rivals) < GAP_MIN:
        return [], len(rivals)
    ours, n, shown = _stems(title), collections.Counter(), {}
    for t in rivals:
        for s, w in _stems(t).items():
            n[s] += 1
            shown.setdefault(s, w)
    return [(shown[s], c) for s, c in n.most_common()
            if c >= GAP_SHARE * len(rivals) and s not in ours], len(rivals)


def rival_gap(tok, title, like=None, own=None):
    """{q, lacks, of}: title_gap against eBay's first GAP_TOP Best Match results for the first GAP_Q
    main words of `like` (the listing a new card is priced on) or of the title itself. One Browse read.
    ponytail: the rivals are whoever eBay ranks for those 3 words, so a title whose first words are
    the wrong ones is compared with the wrong rivals; a hand-picked search is the upgrade."""
    import ctr_scout as C
    q = main_words(like or title, GAP_Q)
    _, rows = C.search(tok, q, limit=GAP_TOP)
    lacks, of = title_gap(title, [r["title"] for r in rows if str(r["itemId"]).split("|")[1:2] != [str(own)]])
    return {"q": q, "lacks": lacks, "of": of}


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
    kind = fix_kind(last28["impressions"])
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


FIELDS = {"price": "offer", "photo": "offer", "title": "visibility", "category": "visibility"}


def item_snapshot(token, iid):
    """(watchers, snapshot) from ONE GetItem: every price (a multi-variation listing has one
    per variation), the title, the category and the first gallery photo. A field that could
    not be read is None, and a snapshot with a None is never compared."""
    import active_listings as A
    import watchers_prep as W
    xml = A.trading("GetItem", token,
                    f"<ItemID>{iid}</ItemID><IncludeWatchCount>true</IncludeWatchCount>")
    wc = W.tagval("WatchCount", xml)
    photo = re.search(r"<PictureDetails>.*?<PictureURL>(.*?)</PictureURL>", xml, re.S)
    cat = re.search(r"<PrimaryCategory>\s*<CategoryID>(\d+)</CategoryID>", xml)
    title = re.search(r"<Title>(.*?)</Title>", xml, re.S)
    prices = sorted(set(re.findall(r"<StartPrice[^>]*>([\d.]+)</StartPrice>", xml)), key=float)
    snap = {"price": " / ".join(prices) or None, "title": title.group(1) if title else None,
            "category": cat.group(1) if cat else None, "photo": photo.group(1) if photo else None}
    return max(0, (int(wc) if wc.isdigit() else 0) - W.KNOWN_FRIENDLY_WATCHERS), snap


def changes(old, new):
    """[(field, before, after)] between two complete snapshots; [] if either is incomplete."""
    if not old or not new or None in old.values() or None in new.values():
        return []
    return [(f, old[f], new[f]) for f in FIELDS if old.get(f) != new.get(f)]


def detected_fix(diff, today, before):
    """The fix row for changes found between two reads. Several changes at once are one step
    (the rule wants one): it is named by the first, and says so, because its result cannot
    be pinned on either."""
    words = "; ".join(f"{f} {a!r} -> {b!r}" if f != "photo" else "first photo replaced"
                      for f, a, b in diff)
    kind = FIELDS[diff[0][0]]
    note = " (MORE THAN ONE CHANGE: the step cannot say which worked)" if len(diff) > 1 else ""
    return {"date": str(today), "kind": kind, "what": f"detected by lifecycle.py --live: "
            f"{words}{note}", "before": before, "before_window": "the 28 days to yesterday"}


def read_live(today):
    import analytics_report as AR
    import charter
    import list as L
    data = json.loads(LISTINGS.read_text(encoding="utf-8"))
    prior = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    ls, m, r = data["listings"], data["feesModel"], rules()
    ids = [str(x["itemId"]) for x in ls]
    tok, atok, btok = L.mint_access_token(), AR.mint_analytics_token(), None
    ages = {i: a for i, (_, a) in AR.all_active(tok).items()}
    sales = last_sales(tok, today)
    y = today - dt.timedelta(days=1)
    fmt = lambda d: d.strftime("%Y%m%d")
    last28 = AR.traffic(atok, ids, fmt(y - dt.timedelta(days=r["cycle_days"] - 1)), fmt(y))
    rows, problems, found = {}, [], []
    # Rank reads spend eBay Browse reads; they stop short of what the calendar's due checks need
    # (due.reads_owed), so a weekly rank never starves a must-do check (2026-10-28).
    import scout
    left = scout.quota()
    room = 10 ** 6 if left is None else left - scout.floor()
    for x in ls:
        iid, key = str(x["itemId"]), x["key"]
        problems += check(x)
        wc, snap = item_snapshot(tok, iid)
        was = (prior.get("listings") or {}).get(key) or {}
        diff = changes(was.get("snap"), snap)
        recorded = [f for f in (x.get("lifecycle") or {}).get("fixes", [])
                    if f.get("date", "") >= prior.get("read", "9999")]
        if diff and not recorded:   # a change nobody recorded: record it now
            x.setdefault("lifecycle", {}).setdefault("fixes", []).append(
                detected_fix(diff, today, last28[iid]))
            found.append(key)
        if None in snap.values():
            problems.append(f"{key}: could not read {[k for k, v in snap.items() if v is None]}"
                            " from eBay, so a change to it would go unseen")
        fixes = [f for f in (x.get("lifecycle") or {}).get("fixes", []) if not check({"key": key, "lifecycle": {"fixes": [f]}})]
        cycle = last28[iid]
        if fixes:
            start = dt.date.fromisoformat(fixes[-1]["date"])
            end = min(y, start + dt.timedelta(days=r["cycle_days"] - 1))
            if end >= start:
                cycle = AR.traffic(atok, [iid], fmt(start), fmt(end))[iid]
        age = ages.get(iid)
        if age is None:
            problems.append(f"{key}: {iid} is not among the active listings eBay returned")
            continue
        fz = charter.frozen(key, "COPY", today)
        st, words = stage(today, today - dt.timedelta(days=age), sales.get(iid), fixes,
                          last28[iid], cycle, wc, margin_of(x, m),
                          fz["until"] if fz else None, r)
        rk = was.get("rank")
        if age >= RANK_FROM and snap["title"] and room <= 0 and (
                not rk or (today - dt.date.fromisoformat(rk["date"])).days >= RANK_DAYS):
            problems.append(f"{key}: rank not re-read, the eBay reads left are kept for due checks")
        elif age >= RANK_FROM and snap["title"] and (
                not rk or (today - dt.date.fromisoformat(rk["date"])).days >= RANK_DAYS):
            room -= 1
            try:
                btok = btok or L.app_token()
                rk = rank_read(btok, iid, snap["title"], today)
                if room > 0 and fix_kind(last28[iid]["impressions"]) == "visibility":
                    room -= 1     # rarely shown: one more read, for the words its rivals' titles carry
                    rk["gap"] = rival_gap(btok, snap["title"], own=iid)
            except (Exception, SystemExit) as e:   # a failed search keeps the last read, says so
                problems.append(f"{key}: the rank search failed ({type(e).__name__}: {str(e)[:80]})")
        rows[key] = {"itemId": iid, "stage": st, "words": words, "age": age, "rank": rk,
                     "last_sale": str(sales[iid]) if iid in sales else None,
                     "last28": last28[iid], "watchers": wc, "fixes": len(fixes), "snap": snap}
    if found:
        __import__("registry").save_listings(data)   # rows live in the product files
        print(f"Recorded a fix found by comparing with the last read: {', '.join(found)}")
    try:                               # where the day's eBay reads went (scout.reads_ledger)
        scout.reads_ledger("lifecycle --live", left, scout.quota())
    except Exception:                  # noqa: BLE001, the ledger never fails a read
        pass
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
    import due
    held = {k: h for k, v in rows if v["stage"] in ("FIX DUE", "END DUE") for h in [due.test_hold(k)] if h}
    print(f"LIFECYCLE  read {s['read']}: " + ", ".join(f"{v} {k}" for k, v in counts.items() if v)
          + (f". {len(held)} of the due are HELD by a running test: do not fix those yet" if held else ""))
    words = HERE / "product data" / "buyer_words.json"   # review_watch.py worries (owner, 2026-11-03)
    worry = json.loads(words.read_text(encoding="utf-8"))["products"] if words.exists() else {}
    for key, v in rows:
        rk = rank_words(v.get("rank")) if v["stage"] in ("FIX DUE", "END DUE", "TEST") else ""
        print(f"  {v['stage']:<8} {key:<36} {v['words']}" + (f"; {rk}" if rk else ""))
        if key in held:
            print(f"           HELD until {held[key]['until']} by test {held[key]['id']}: {held[key]['plain']}")
        open_ = [w for w, x in (worry.get(key) or {}).get("worries", {}).items() if x["answered"] is False]
        if open_ and v["stage"] in ("FIX DUE", "FIXING", "TEST"):
            print(f"           buyers' worry the copy does not answer: {', '.join(open_)} "
                  f"(docs/marketing/buyer-words.md): answer it in this listing's next copy or photo fix")
    read = [v["rank"] for _, v in rows if v.get("rank")]
    if read:
        print(f"RANK  {sum(1 for x in read if not x['rank'])} of {len(read)} listings read are not in "
              f"the first {RANK_DEPTH} eBay results for their own main words")
    for p in s.get("problems", []):
        print(f"  PROBLEM  {p}")
    if counts["FIX DUE"] or counts["END DUE"]:
        print("\nAfter making a fix: python lifecycle.py fixed <key> <offer|visibility> \"<what>\"")
    return 1 if s.get("problems") else (10 if counts["FIX DUE"] + counts["END DUE"] > len(held) else 0)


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
    __import__("registry").save_listings(data)   # rows live in the product files
    print(f"Recorded a {kind} fix on {key} ({what}). Before: {before}. Its 28 days start today.")
    return 0


def _s(**kw):
    return {**{"price": "29.99", "title": "T", "category": "1", "photo": "u"}, **kw}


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
        ("rarely shown, even with views and a watcher -> visibility", stage(T, T - dt.timedelta(days=40), None, [], {"views": 7, "impressions": 36}, z, 1, .2, None, r)[1].split(": ")[1][:10], "visibility"),
        ("shown 100+ -> offer", stage(T, T - dt.timedelta(days=40), None, [], {"views": 0, "impressions": 100}, z, 0, .2, None, r)[1].split(": ")[1][:5], "offer"),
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
        ("price change -> offer fix", detected_fix(changes(_s(), _s(price="27.99")), T, z)["kind"], "offer"),
        ("main words drop sizes, colours and filler", main_words("Men's Braided Leather Cross Bracelet Gold Tone 21.5 cm"), "Braided Leather Cross Bracelet"),
        ("an escaped apostrophe and a lone x are read right", main_words("Men&apos;s Heating Pad 60x30 cm"), "Heating Pad"),
        ("main words keep at most 4", main_words("Fishing Pliers Stainless Steel Split Ring Hook Remover"), "Fishing Pliers Stainless Steel"),
        ("an unranked read says so", rank_words({"date": "2026-11-01", "q": "q", "total": 900, "rank": None})[:26], "ranks not in the first 200"),
        ("words most rival titles carry are named", title_gap("Funny Face Mask", [f"Old Man Masks {i}" for i in "abcdef"] + [f"Face Mask {i}" for i in "ghij"])[0], [("old", 6), ("man", 6)]),
        ("a repeated title counts once, and too few say nothing", title_gap("Mask", ["Old Man Mask"] * 30), ([], 1)),
        ("the daily line names them", rank_words({"date": "d", "q": "q", "total": 9, "rank": 1, "gap": {"q": "g", "lacks": [["old", 6]], "of": 10}}).endswith("; of 10 rival titles for 'g' most say old (6), this title does not"), True),
        ("title change -> visibility fix", detected_fix(changes(_s(), _s(title="New")), T, z)["kind"], "visibility"),
        ("no change, no fix", changes(_s(), _s()), []),
        ("half-read snapshot never compared", changes(_s(), _s(photo=None)), []),
        ("two changes flagged", "MORE THAN ONE" in detected_fix(changes(_s(), _s(price="1", title="N")), T, z)["what"], True),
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
