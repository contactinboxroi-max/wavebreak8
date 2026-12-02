#!/usr/bin/env python3
"""charter.py - the owner's goals, limits, freezes and approval dials, read from ONE file.

WHY THIS EXISTS. Until 2026-09-24 the owner's decisions lived in CLAUDE.md prose (five
amendments to one freeze), in constants scattered across scripts, and in nothing at all (the
$1.00 profit floor was in no code). Prose does not run, and a rule kept in three places goes
stale in two of them. docs/goal-driven-design.md sections 8 and 9 have the evidence.

So `product data/autonomy/charter.json` is the one home, and this module is the one reader.
It REFUSES to load a charter that breaks its own rules rather than guessing:
  - every entry names a source and a review date (review_on null only for a 'never' dial),
  - the four owner-only kinds (PURCHASE, TERMS, CREDENTIAL, ACCOUNT) are 'never',
  - every dial is one of auto / batch / ask / never.
A caller that gets CharterError must refuse the action it was about to take.

THE DIALS, in plain words:
  auto   may run without a per-action yes. Every check in autonomy.py still runs.
  batch  needs the owner's yes; one reply may approve several cards (tickets.py).
  ask    needs the owner's yes, one card at a time.
  never  owner-only. Nothing in this repo may do it.
A FREEZE BEATS A DIAL: a frozen listing is refused for the frozen kinds whatever the dial says.

    python charter.py               # the charter in plain words, and what is due for review
    python charter.py --selftest
"""
import datetime as dt
import functools
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
PATH = HERE / "product data" / "autonomy" / "charter.json"

DIALS = ("auto", "batch", "ask", "never")
OWNER_ONLY = ("PURCHASE", "TERMS", "CREDENTIAL", "ACCOUNT")
GAUGES = ("orders", "no_loss", "sales", "manual_read", "obligation", "pin_metrics", "meta_metrics", "profit", "etsy_sales", "listing_sales", "brand_account")
# The fields of a goal's `work`, by gauge, and what each must be.
WORK = {"orders": {"pay_within_hours": "count"},
        "sales": {"checked_per_day": "count", "pass_rate_days": "count", "pass_min": "count"},
        "pin_metrics": {"pins_per_day": "count", "waits_on": "text"}}

# Names that USED to hold a charter value in code. A literal re-definition of any of them is a
# second home for a rule, which is cause C in docs/goal-driven-design.md section 8.
MOVED_NAMES = ("MIN_MARGIN_AUTONOMOUS", "MIN_MARGIN_OFFER", "SCOPED_GRANTS", "MARGIN_FLOOR",
               "GOAL_SALES", "GOAL_DATE", "PLAN_START", "FROZEN_POS0", "DAILY_STORE_WIDE_CAP")


class CharterError(Exception):
    """The charter is missing, unreadable or breaks its own rules. Refuse, never guess."""


def _path():
    return Path(os.environ.get("WAVEBREAK_CHARTER", PATH))


def _date(v):
    try:
        return dt.date.fromisoformat(str(v))
    except ValueError:
        return None


def check(c):
    """Every rule the charter must obey. Returns a list of problems; empty means sound."""
    out = []
    goals = c.get("goals") or []
    if not goals:
        out.append("no goals")
    ranks = [g.get("rank") for g in goals]
    if len(set(ranks)) != len(ranks):
        out.append("two goals share a rank")
    for g in goals:
        gid = g.get("id", "?")
        for f in ("id", "rank", "name", "plain", "gauge", "source", "review_on"):
            if g.get(f) in (None, ""):
                out.append(f"goal {gid} has no {f}")
        if g.get("gauge") not in GAUGES:
            out.append(f"goal {gid} names unknown gauge {g.get('gauge')!r}")
        if g.get("review_on") and not _date(g["review_on"]):
            out.append(f"goal {gid} review_on is not a date")
        need = {"orders": ("work",),
                "sales": ("target", "since", "by", "work"),
                "manual_read": ("obligation", "target", "max_age_days"),
                "obligation": ("obligation",),
                "pin_metrics": ("targets", "since", "by", "work"),
                "meta_metrics": ("measure_days", "rule"),
                "profit": ("since", "steps"),
                "listing_sales": ("target", "since", "by", "items", "stop_days"),
                "brand_account": ("brand",)}.get(g.get("gauge"), ())
        for f in need:
            if g.get(f) in (None, ""):
                out.append(f"goal {gid} ({g['gauge']}) needs {f}")
        w = g.get("work")     # the work behind a goal (TWELFTH and THIRTEENTH amendments)
        for f, kind in (WORK.get(g.get("gauge"), {}).items() if isinstance(w, dict) else ()):
            v = w.get(f)
            fine = {"count": type(v) is int and v > 0,
                    "share": isinstance(v, (int, float)) and 0 < v < 1,
                    "text": isinstance(v, str) and bool(v)}[kind]
            if not fine:
                want = {"count": "a whole number over 0", "share": "a share between 0 and 1",
                        "text": "a name"}[kind]
                out.append(f"goal {gid} work.{f} is not {want}")
    for name, lim in (c.get("limits") or {}).items():
        if not isinstance(lim.get("value"), (int, float)):
            out.append(f"limit {name} has no numeric value")
        for f in ("plain", "source", "review_on"):
            if not lim.get(f):
                out.append(f"limit {name} has no {f}")
        if lim.get("review_on") and not _date(lim["review_on"]):
            out.append(f"limit {name} review_on is not a date")
        step = lim.get("from")
        if step is not None and not (isinstance(step, dict) and isinstance(step.get("value"), (int, float))
                                     and step.get("date") and _date(step["date"])):
            out.append(f"limit {name} from needs a date and a numeric value")
    for fz in c.get("freezes") or []:
        for f in ("id", "plain", "keys", "classes", "until", "source"):
            if not fz.get(f):
                out.append(f"freeze {fz.get('id', '?')} has no {f}")
        if fz.get("until") and not _date(fz["until"]):
            out.append(f"freeze {fz.get('id')} until is not a date")
    dials = c.get("dials") or {}
    for kind, d in dials.items():
        if d.get("dial") not in DIALS:
            out.append(f"dial {kind} is {d.get('dial')!r}, not one of {', '.join(DIALS)}")
        for f in ("plain", "source"):
            if not d.get(f):
                out.append(f"dial {kind} has no {f}")
        if d.get("review_on") is None and d.get("dial") != "never":
            out.append(f"dial {kind} has no review_on (only a 'never' dial may omit it)")
        for f in ("review_on", "until"):
            if d.get(f) and not _date(d[f]):
                out.append(f"dial {kind} {f} is not a date")
        if "daily_cap" in d and not (type(d["daily_cap"]) is int and d["daily_cap"] >= 0):
            out.append(f"dial {kind} daily_cap is not a whole number of 0 or more")
    for kind in OWNER_ONLY:
        if (dials.get(kind) or {}).get("dial") != "never":
            out.append(f"{kind} must be 'never'. It is owner-only and no setting unlocks it")
    return out


def load():
    p = _path()
    try:
        c = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise CharterError(f"cannot read {p.name}: {e}")
    problems = check(c)
    if problems:
        raise CharterError(f"{p.name} breaks its own rules: " + "; ".join(problems))
    return c


def _today(today=None):
    if today:
        return _date(today)
    import clock
    day, _ = clock.today()
    return day


@functools.lru_cache(maxsize=1)
def _today_once():
    """The date, read once a run: limit() is called inside the batch's loops."""
    return _today()


def goals():
    return sorted(load()["goals"], key=lambda g: g["rank"])


def goal(gid):
    return next((g for g in load()["goals"] if g["id"] == gid), None)


def limit(name, today=None):
    """A limit's value today. One with a `from` step {"date", "value"} reads the step's value from
    that date on, and also when the date cannot be read: the raise is the owner's newer word."""
    try:
        lim = load()["limits"][name]
    except KeyError:
        raise CharterError(f"no limit named {name!r} in the charter")
    step = lim.get("from")
    if step:
        day = _today(today) if today else _today_once()
        if day is None or day >= _date(step["date"]):
            return step["value"]
    return lim["value"]


def daily_cap(kind):
    """How many actions of this kind may be committed in one day, from its dial (owner,
    2026-10-28: the caps moved here from autonomy.CLASSES so the owner's numbers have one home).
    None when the dial sets none."""
    return (load()["dials"].get(kind) or {}).get("daily_cap")


def dial(kind, today=None):
    """(value, entry) for this kind of action as of today. An 'auto' dial past its `until`
    date reads as 'ask'. An unknown kind, or an unknown date, reads as 'ask' too: the answer
    that fails closed."""
    d = load()["dials"].get(kind)
    if not d:
        return "ask", None
    if d["dial"] == "auto" and d.get("until"):
        day = _today(today)
        if day is None or day > _date(d["until"]):
            return "ask", d
    return d["dial"], d


def frozen(key, cls, today=None):
    """The freeze covering this listing for this kind of action today, else None. With no
    date reading at all, a freeze is assumed to still hold (fails closed)."""
    day = _today(today)
    for fz in load().get("freezes") or []:
        if key in fz["keys"] and cls in fz["classes"]:
            if day is None or day <= _date(fz["until"]):
                return fz
    return None


def freeze_until(fid):
    fz = next((f for f in load().get("freezes") or [] if f["id"] == fid), None)
    return _date(fz["until"]) if fz else None


def due_for_review(today=None):
    """[(section, id, date)] for every entry whose review date or freeze end has come."""
    day = _today(today)
    if day is None:
        return []
    c, out = load(), []
    for g in c["goals"]:
        if _date(g["review_on"]) <= day:
            out.append(("goal", g["id"], g["review_on"]))
    for name, lim in c["limits"].items():
        if _date(lim["review_on"]) <= day:
            out.append(("limit", name, lim["review_on"]))
    for fz in c.get("freezes") or []:
        if _date(fz["until"]) < day:
            out.append(("freeze ended", fz["id"], fz["until"]))
    for kind, d in c["dials"].items():
        if d.get("review_on") and _date(d["review_on"]) <= day:
            out.append(("dial", kind, d["review_on"]))
    return out


def new_product_net(price, cost, ad=None, tax=None, cat=None):
    """Net per sale for a new single product. cost is the supplier's item plus shipping BEFORE
    sales tax. tax defaults to buyer_tax_ceiling, the worst case, which is what the floor is
    judged at; pass tax=0 for the best case. cat: the eBay category id, for its fee rate
    (list.fees_basis). list.net_at_tax() has the arithmetic."""
    import list as L
    if ad is None:
        ad = limit("new_product_default_ad")
    if tax is None:
        tax = limit("buyer_tax_ceiling")
    return L.net_at_tax(price, cost, tax, ad, cat=cat)


def duplicates(root=HERE):
    """[(file, line)] where a name that moved into the charter is assigned again in code."""
    # Matches `NAME = 1` and tuple forms like `A, NAME = 20, 5`, but not `NAME == x` and not a
    # line that reads the value from the charter.
    pat = re.compile(rf"^[\w ,]*\b({'|'.join(MOVED_NAMES)})\b[\w ,]*=(?!=)(?!.*charter\.)", re.M)
    out = []
    for p in sorted(Path(root).glob("*.py")):
        if p.name == "charter.py":
            continue
        for m in pat.finditer(p.read_text(encoding="utf-8", errors="replace")):
            out.append((p.name, m.group(1)))
    return out


def test_copy(directory, **dials):
    """Write a copy of the real charter with every non-'never' dial set to auto (or to the
    given overrides), point WAVEBREAK_CHARTER at it, and return its path. For selftests that
    exercise the unattended path, so they test the mechanism rather than today's settings."""
    c = json.loads(PATH.read_text(encoding="utf-8"))
    for kind, d in c["dials"].items():
        if d["dial"] != "never":
            d["dial"] = "auto"
            d.pop("until", None)
    for kind, value in dials.items():
        c["dials"].setdefault(kind, {"plain": "test", "source": "test",
                                     "review_on": "2099-01-01"})["dial"] = value
    p = Path(directory) / "charter.json"
    p.write_text(json.dumps(c), encoding="utf-8")
    os.environ["WAVEBREAK_CHARTER"] = str(p)
    return p


def describe(today=None):
    c = load()
    day = _today(today)
    lines = [f"CHARTER  {day}", "", "GOALS, in the owner's order"]
    for g in sorted(c["goals"], key=lambda g: g["rank"]):
        lines.append(f"  {g['rank']}. {g['plain']}")
    lines += ["", "LIMITS"]
    for name, lim in c["limits"].items():
        lines.append(f"  {name} = {limit(name, today)}: {lim['plain']}")
    lines += ["", "FREEZES"]
    for fz in c.get("freezes") or []:
        state = "ENDED" if day and day > _date(fz["until"]) else "in force"
        lines.append(f"  {fz['id']} until {fz['until']} ({state}): {fz['plain']}")
    lines += ["", "APPROVAL DIALS (auto = no yes needed, batch = one reply for several, "
                  "ask = one yes each, never = owner only)"]
    for kind, d in c["dials"].items():
        now, _ = dial(kind, today)
        extra = f" until {d['until']}" if d.get("until") else ""
        lines.append(f"  {kind:<15}{d['dial']}{extra}"
                     + (f" (reads '{now}' today)" if now != d["dial"] else "")
                     + (f", at most {d['daily_cap']} a day" if "daily_cap" in d else "")
                     + f": {d['plain']}")
    due = due_for_review(today)
    lines += ["", f"DUE FOR REVIEW ({len(due)})"]
    lines += [f"  {s} {i} ({d}): keep, change or drop?" for s, i, d in due] or ["  none"]
    return "\n".join(lines)


def selftest():
    import tempfile
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    real = load()
    want("the real charter loads and obeys its own rules", not check(real))
    want("the owner's goal order holds: up-again, orders, no-loss, sales, standing, profit, meta, etsy "
         "(pins and Amazon left the charter 2026-11-10, owner 'Yes, stop all four'; Up Again first, owner "
         "'yes go ahead', 2026-12-02)",
         [g["id"] for g in goals()] == ["up-again", "orders-arrive", "no-loss", "feedback-runway",
                                        "standing", "profit", "meta-clicks", "etsy-first-sale"])
    want("the kits freeze is lifted (owner, 2026-10-20), so it no longer holds pro-dive-kit",
         frozen("pro-dive-kit", "LISTING", "2026-10-20") is None)

    bad = json.loads(json.dumps(real))
    bad["dials"]["PURCHASE"]["dial"] = "auto"
    want("PURCHASE set to auto is refused", any("PURCHASE" in p for p in check(bad)))
    bad = json.loads(json.dumps(real))
    bad["limits"]["new_product_min_net_usd"].pop("review_on")
    want("a limit with no review date is refused", bool(check(bad)))
    bad = json.loads(json.dumps(real))
    bad["dials"]["PRICING"]["dial"] = "sometimes"
    want("a dial outside auto/batch/ask/never is refused", bool(check(bad)))
    want("the sales goal keeps its daily work target (40 checked, 1 pass over 7 days), paused since 2026-11-18",
         goal("feedback-runway")["work"] == {"checked_per_day": 40, "pass_min": 1, "pass_rate_days": 7,
                                             "paused_since": "2026-11-18"})
    want("the new-card floor is $3.00 through 2026-11-09 and $7.00 from 2026-11-10",
         limit("new_product_min_net_usd", "2026-11-09") == 3.0
         and limit("new_product_min_net_usd", "2026-11-10") == 7.0)
    want("the 2% ad fallback ends on 2026-11-10", limit("new_product_fallback_ad", "2026-11-09") == 0.02
         and limit("new_product_fallback_ad", "2026-11-10") == 0.12)
    bad = json.loads(json.dumps(real))
    bad["limits"]["new_product_min_net_usd"]["from"] = {"date": "soon", "value": 7.0}
    want("a limit step with no real date is refused", bool(check(bad)))
    bad = json.loads(json.dumps(real))
    next(g for g in bad["goals"] if g["id"] == "feedback-runway").pop("work")
    want("a sales goal with no work target is refused", any("needs work" in p for p in check(bad)))
    bad = json.loads(json.dumps(real))
    next(g for g in bad["goals"] if g["id"] == "feedback-runway")["work"]["pass_min"] = 0.5
    want("a minimum passes count that is not a whole number is refused", bool(check(bad)))
    want("orders carry a 24-hour pay limit", goal("orders-arrive")["work"]["pay_within_hours"] == 24)
    want("cold emails are stopped and Etsy work is marked stopped (owner 'Yes, stop all four', 2026-11-10)",
         dial("OUTREACH_EMAIL")[0] == "never" and goal("etsy-first-sale").get("stopped") == "2026-11-10"
         and limit("social_posts_max_per_day") == 0)
    want("the Wavebreak8 daily post is stopped and the brand account's dial is not (owner 'no', 2026-11-18; "
         "at most 8 brand Reels a day from 2026-11-30, owner 'Yes' to the pace test)",
         goal("meta-clicks").get("stopped") == "2026-11-18" and dial("SOCIAL_POST")[0] == "auto"
         and limit("brand_reels_per_day") == 8)

    # The real charter holds no freeze since 2026-10-20, so these read a test freeze.
    fake = json.loads(json.dumps(real))
    fake["freezes"] = [{"id": "test", "plain": "test", "keys": ["cruise-kit"], "classes": ["COPY"],
                        "until": "2026-11-15", "source": "test"}]
    saved = globals()["load"]
    globals()["load"] = lambda: fake
    try:
        want("a listing is frozen for COPY up to its end date",
             frozen("cruise-kit", "COPY", "2026-10-17") is not None)
        want("a freeze ends after its end date", frozen("cruise-kit", "COPY", "2026-11-16") is None)
        want("a freeze does not touch FULFILMENT", frozen("cruise-kit", "FULFILMENT", "2026-10-01") is None)
        want("a listing outside the freeze is not frozen",
             frozen("remote-organizer-4", "COPY", "2026-10-01") is None)
    finally:
        globals()["load"] = saved

    want("MEDIA reads auto inside its window", dial("MEDIA", "2026-10-01")[0] == "auto")
    # The day after MEDIA's own `until`, read from the charter: the owner moves that date.
    after = (_date(load()["dials"]["MEDIA"]["until"]) + dt.timedelta(days=1)).isoformat()
    want("MEDIA reads ask once its window ends", dial("MEDIA", after)[0] == "ask")
    want("an unknown kind reads ask", dial("NO_SUCH_KIND")[0] == "ask")
    want("PURCHASE reads never", dial("PURCHASE")[0] == "never")

    # The remote organizer: $7.99, $2.52 + $1.99 before tax, 2% ad (2026-09-24 figures).
    worst, best = new_product_net(7.99, 4.51, 0.02), new_product_net(7.99, 4.51, 0.02, tax=0)
    want("the organizer's worst case ($1.04) is under its no-tax case ($1.83)",
         round(worst, 2) == 1.04 and round(best, 2) == 1.83)
    want("the buyer's tax moves eBay's fee too, not only the cost",
         round(best - worst - 4.51 * limit("buyer_tax_ceiling"), 2) > 0)
    want("no charter value is re-defined in code", not duplicates())

    with tempfile.TemporaryDirectory() as td:
        saved = os.environ.get("WAVEBREAK_CHARTER")
        test_copy(td)
        want("the test copy sets PRICING to auto", dial("PRICING")[0] == "auto")
        want("the test copy keeps PURCHASE never", dial("PURCHASE")[0] == "never")
        (Path(td) / "charter.json").write_text("{not json", encoding="utf-8")
        try:
            load()
            want("a broken charter raises", False)
        except CharterError:
            want("a broken charter raises", True)
        if saved is None:
            os.environ.pop("WAVEBREAK_CHARTER", None)
        else:
            os.environ["WAVEBREAK_CHARTER"] = saved
    return ok


def main():
    if "--selftest" in sys.argv[1:]:
        return 0 if selftest() else 1
    try:
        print(describe())
    except CharterError as e:
        print(f"CHARTER COULD NOT LOAD: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
