#!/usr/bin/env python3
"""autopilot.py - decide what the store needs today, then do the parts it may do.

WHAT THIS IS. A decision engine, not a content generator. It reads the store, applies
rules to find what is wrong, ranks the candidates by how much they matter and by what
past attempts of the same kind actually achieved, puts every one through
autonomy.authorize, and executes the ones with a mechanical executor. Judgment work
(writing a title, drafting a buyer reply) comes out as a fully specified WORK ORDER
for the agent session that runs this, under exactly the same gate.

BEING STRAIGHT ABOUT THE THREE EXECUTION TIERS, BECAUSE PRETENDING OTHERWISE IS HOW A
SYSTEM LIKE THIS QUIETLY DOES NOTHING:

    SCRIPT   a real command exists and autopilot runs it unattended under a grant.
    AGENT    needs judgment. Autopilot emits the diagnosis, the evidence and the
             constraints; the agent writes the copy and commits through the same gate.
             This is NOT a stub. The work order is the deliverable, and the reason it
             is not scripted is that generating a title from lane research is not a
             transform, it is a decision.
    BLOCKED  cannot run in this environment. Says which environment it needs and why,
             rather than failing silently at 3am.

RANKING IS PRIORITY TIMES LEARNED WEIGHT. Priority is how much the problem costs the
store. Weight comes from learn.py and starts at 1.0 for every play, so on day one this
is pure priority. As outcomes land, plays that keep working get proposed more and
plays that keep failing get proposed less. That is the whole self-improvement
mechanism, and it is deliberately small and legible rather than clever.

WHAT IT WILL NOT DO. It never proposes a PURCHASE, never accepts terms, never touches
credentials or account policy: those classes are owner-only in autonomy.py and would
be refused even if a rule here asked for them. It stops at the cart on fulfilment.

    python autopilot.py                  # dry run, the full plan, changes nothing
    python autopilot.py --commit         # execute what it may, journal everything
    python autopilot.py --limit 1        # only the single most valuable action
    python autopilot.py --explain        # show every candidate including refused ones
    python autopilot.py --selftest
"""
import argparse
import contextlib
import datetime as dt
import io
import json
import os
import subprocess
import sys
from collections import namedtuple
from pathlib import Path

import autonomy
import charter
import clock
import journal
import learn
import list as L
import metrics
import write_gate

HERE = Path(__file__).parent

SCRIPT, AGENT, BLOCKED = "SCRIPT", "AGENT", "BLOCKED"

Candidate = namedtuple("Candidate", [
    "cls", "key", "item_id", "play", "action", "reason", "priority", "metric",
    "window_days", "executor", "command", "reversal", "correction", "margin_after",
    "evidence", "note", "goal"])


def goal_for(cls, play):
    """Which goal in the owner's charter a candidate serves. Every candidate names one, so
    that retiring a goal retires its work (docs/goal-driven-design.md section 9, rule 6).
    Listing-traffic plays serve the sales goal, because a sale on any listing counts."""
    if cls == "FULFILMENT":
        return "orders-arrive"
    if play == "PRICING/blocked-thin":
        return "no-loss"
    if play == "COPY/systemic-ctr":
        return "feedback-runway"  # the kit readout goal was retired 2026-10-20 (owner)
    return "feedback-runway"


def cand(cls, key, item_id, play, action, reason, priority, executor,
         metric=None, window_days=None, command=None, reversal=None, correction=None,
         margin_after=None, evidence=None, note=None, goal=None):
    if window_days is None and metric:
        window_days = metrics.DEFAULT_WINDOWS.get(metric, 30)
    return Candidate(cls, key, item_id, play, action, reason, priority, metric,
                     window_days, executor, command, reversal, correction,
                     margin_after, evidence, note, goal or goal_for(cls, play))


# ------------------------------------------------------------------- reading state

def _quiet(fn, *a, **kw):
    """Run fn capturing stdout, treating SystemExit as the return value.

    Lifted from store_status.py, and for the reason recorded there: several scripts
    here end in sys.exit(main()), SystemExit does not derive from Exception, and the
    first version of that file was killed mid-run and reported success with no output.
    """
    buf = io.StringIO()
    rv = 0
    try:
        with contextlib.redirect_stdout(buf):
            rv = fn(*a, **kw)
    except SystemExit as e:
        rv = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"
    return rv, buf.getvalue()


def registry():
    return json.loads((HERE / "listings.json").read_text(encoding="utf-8"))


def net_margin(price, cost, promoted_pct, cat=None):
    """Net and margin for a buyer at the charter's highest US tax (the worst case, since
    2026-09-24, owner go). cost is the tier's costBeforeTax; the tax lands on it and on
    eBay's fee basis (list.net_at_tax). Reproduces verify.py's WORST column exactly
    (pro-dive complete: 54.99 / 33.30 / 12% -> 0.01). Fees come from list.fees_basis(), which
    hard-exits rather than defaulting: a silent fallback to a wrong fee rate is the failure
    that made every margin in this repo 2 points optimistic for months."""
    price = float(price)
    net = L.net_at_tax(price, float(cost), charter.limit("buyer_tax_ceiling"), float(promoted_pct or 0), cat=cat)
    return net, (net / price if price else 0.0)


def gather(days=30):
    """Everything the rules need, read once. Reports failures as failures."""
    state = {"errors": [], "days": days}
    reg = registry()
    state["listings"] = reg["listings"]

    ids = [x["itemId"] for x in reg["listings"] if x.get("itemId")]
    traffic, err = metrics.traffic(ids, days=days)
    if err:
        state["errors"].append(f"traffic: {err}")
        state["traffic"] = {}
    else:
        state["traffic"] = traffic

    # Ages. A young listing with no traffic is cold start, not a dead lane, and
    # CLAUDE.md records that misreading it once nearly condemned 13 healthy kits.
    state["ages"] = {}
    try:
        import analytics_report as AR
        state["ages"] = {i: age for i, (_t, age) in
                         AR.all_active(L.mint_access_token()).items()}
    except Exception as e:
        state["errors"].append(f"ages: {type(e).__name__}: {e}")

    # Unshipped orders. Exit 10 means something is waiting on us.
    try:
        import new_orders
        rc, out = _quiet(new_orders.main)
        state["unshipped"] = (rc == 10)
        state["unshipped_out"] = out or ""
        if rc == 1 or rc is None:
            state["errors"].append("unshipped: could not determine")
            state["unshipped"] = None
    except Exception as e:
        state["errors"].append(f"unshipped: {type(e).__name__}: {e}")
        state["unshipped"] = None

    state["lessons"] = learn.load_lessons()
    return state


# ------------------------------------------------------ memory: decisions, cooldowns

DECISIONS = HERE / "product data" / "autonomy" / "decisions.json"
CALENDAR = HERE / "product data" / "autonomy" / "calendar.json"


def _calendar():
    """Dated obligations. A missing or broken file yields nothing, never an exception:
    an unreadable diary must not take the whole run down with it."""
    try:
        return json.loads(CALENDAR.read_text(encoding="utf-8")).get("obligations") or []
    except (OSError, ValueError):
        return []


def decisions():
    try:
        return json.loads(DECISIONS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"suppress": []}


def suppressed(key, play, today=None):
    """(True, reason) when a standing decision says do not propose this.

    An expired suppression lifts on its own. That is deliberate: this file freezes
    decisions, not thinking, and a suppression with no expiry would let a decision
    made under one set of facts govern a different set two months later.
    """
    if today is None:
        today, _ = clock.today_str()
    for s in decisions().get("suppress", []):
        if s.get("key") not in (key, None):
            continue
        if play not in (s.get("plays") or []):
            continue
        review = s.get("review_on")
        if review and today and today >= review:
            continue
        until = f" until {review}" if review else " indefinitely"
        return True, f"standing decision{until}: {s.get('reason')}"
    return False, ""


def in_cooldown(key, play, today=None):
    """(True, reason) while an earlier action of this kind is still being measured.

    WITHOUT THIS THE LOOP EATS ITSELF. An agent that retitles a listing on Monday and
    sees no improvement on Tuesday will retitle it again, and again, and the outcome
    window never closes on any of them. Worse, each change forces a fresh eBay
    re-index dip, so the listing gets permanently worse while the agent works harder.
    Nothing may be re-tried on a listing until the previous attempt has been scored.
    """
    if today is None:
        today, _ = clock.today_str()
    done = journal.outcomes_by_action()
    for e in journal.actions(key=key):
        if e.get("play") != play or e["id"] in done:
            continue
        if not (e.get("date") and e.get("window_days")):
            continue
        ends = journal._plus(e["date"], e["window_days"])
        if today and today < ends:
            return True, (f"an earlier {play} on this listing ({e['date']}) is still "
                          f"being measured until {ends}. Re-acting now would destroy "
                          f"the measurement and force a second re-index dip.")
    return False, ""


# ------------------------------------------------------------------------- the rules

COLD_START_DAYS = 14     # below this, low traffic is expected and means nothing

# How many listings must share one symptom before it is treated as a store-wide cause
# rather than N independent faults.
SYSTEMIC_N = 4


def propose(state):
    """Turn the state into candidate actions. Pure: reads state, returns a list."""
    out = []
    # The owner's floor, from the charter. Unreadable -> no money play can clear it (fails
    # closed): the candidates below then come out as BLOCKED rather than as price cuts.
    try:
        floor = charter.limit("autonomous_min_margin")
    except charter.CharterError:
        floor = 1.0
    traffic = state.get("traffic") or {}
    ages = state.get("ages") or {}
    days = state.get("days", 30)

    # 1. A buyer is waiting. Nothing outranks this.
    if state.get("unshipped"):
        out.append(cand(
            "FULFILMENT", None, None, "FULFILMENT/prep-order",
            "resolve every unshipped order to a supplier cart plan",
            "new_orders.py reports unshipped orders. A buyer has paid and is waiting.",
            100, AGENT,
            reversal="nothing is written to eBay by the prep step",
            note="order_prep.py <buyer> builds the plan. Carting and filling the "
                 "buyer address are allowed. STOP AT PAY: PURCHASE is owner-only."))
    elif state.get("unshipped") is None:
        out.append(cand(
            "FULFILMENT", None, None, "FULFILMENT/unknown",
            "find out whether anything is unshipped",
            "the unshipped check FAILED. That is not a clean bill of health.",
            99, AGENT, reversal="read-only"))

    for ls in state.get("listings", []):
        key, iid = ls.get("key"), ls.get("itemId")
        t = traffic.get(iid) or {}
        age = ages.get(iid)
        impr, views, txn = t.get("impressions", 0), t.get("views", 0), t.get("txn", 0)
        young = age is not None and age < COLD_START_DAYS

        tiers = ls.get("tiers") or []
        promo = float(ls.get("promotedPct") or 0)
        margins = []
        for tr in tiers:
            try:
                _n, m = net_margin(tr["price"], tr["costBeforeTax"], promo, cat=L.category_of(ls["key"]))
                margins.append(m)
            except (KeyError, TypeError, ValueError):
                pass
        worst = min(margins) if margins else None

        if young:
            continue

        # 2. Impressions but nobody clicks. eBay is showing it and buyers are
        #    scrolling past: a title, gallery or price-position problem, not a
        #    demand problem. This is the exact shape of the scuba bag finding.
        if impr >= 40 and views == 0:
            out.append(cand(
                "COPY", key, iid, "COPY/retitle-for-ctr",
                f"diagnose and rewrite the title for CTR",
                f"{impr:.0f} impressions and {views:.0f} views in {days}d. eBay is "
                f"surfacing it and buyers are scrolling past.",
                70, AGENT, metric="ctr",
                reversal=f"python title_set.py {key} \"<old>\" --commit",
                evidence=f"impr={impr:.0f} views={views:.0f} age={age}",
                note="Run ctr_scout.py first. Check the lane's dominant spelling and "
                     "whether comps lead with a size word. Do NOT add a claim the "
                     "registry cannot cite: autonomy.NEVER_CLAIM is enforced."))

        # 3. Barely surfaced at all, and old enough that cold start is not the reason.
        elif impr < 20 and age is not None and age >= 21:
            if worst is not None and worst >= floor + 0.03:
                out.append(cand(
                    "PROMO", key, iid, "PROMO/bid-up",
                    "raise the promoted bid one step to buy visibility",
                    f"only {impr:.0f} impressions in {days}d at {age}d old. It is not "
                    f"being surfaced.",
                    60, SCRIPT, metric="impressions",
                    command=["python", "promoted_bid_ab.py", "--commit"],
                    reversal="python promoted_bid_ab.py --pull --commit",
                    margin_after=worst - 0.03,
                    evidence=f"impr={impr:.0f} age={age} worst_margin={worst:.1%}",
                    note="Bid changes go through promoted_bid_ab.py. promoted_apply.py "
                         "is ADD-ONLY and cannot change a bid."))
            else:
                out.append(cand(
                    "COPY", key, iid, "COPY/keyword-reach",
                    "widen keyword reach in the title and aspects",
                    f"only {impr:.0f} impressions in {days}d at {age}d old, and margin "
                    f"({worst:.1%} worst tier) has no room to buy visibility."
                    if worst is not None else
                    f"only {impr:.0f} impressions in {days}d at {age}d old.",
                    58, AGENT, metric="impressions",
                    reversal=f"python title_set.py {key} \"<old>\" --commit",
                    evidence=f"impr={impr:.0f} age={age}",
                    note="Margin is too thin to buy impressions with bid, so the lever "
                         "is reach, not spend."))

        # 4. People look and nobody buys. Price or trust, once the sample is real.
        if views >= 15 and txn == 0:
            if worst is not None and worst - 0.05 >= floor:
                out.append(cand(
                    "PRICING", key, iid, "PRICING/step-down",
                    "cut price one step (max 10%)",
                    f"{views:.0f} views and no sales in {days}d.",
                    50, AGENT, metric="cvr",
                    reversal=f"python reprice_apply.py {key} --price <old> --commit",
                    margin_after=worst - 0.05,
                    evidence=f"views={views:.0f} txn=0 worst_margin={worst:.1%}"))
            else:
                out.append(cand(
                    "PRICING", key, iid, "PRICING/blocked-thin",
                    "no price room: the fix is landed cost, not price",
                    f"{views:.0f} views and no sales, but the worst tier is already at "
                    f"{worst:.1%}." if worst is not None else "no margin data",
                    35, BLOCKED,
                    evidence=(f"worst_margin={worst:.1%}" if worst is not None
                              else "no margin data"),
                    note="Cutting here would breach the autonomous margin floor. The "
                         "real lever is a cheaper BOM, which needs a supplier check."))

    # 4b. Dated obligations. Everything else in this file is REACTIVE: it watches numbers
    #     move and responds. A commitment like "read the A/B at 30 days" is invisible to
    #     that, because no number changes when it comes due. It lived in CLAUDE.md prose
    #     and in whoever remembered it, and prose does not fire. An unattended agent
    #     needs its diary in a file it reads.
    today, _ = clock.today_str()
    for ob in _calendar():
        if ob.get("done") or not ob.get("due") or not today or today < ob["due"]:
            continue
        overdue = (dt.date.fromisoformat(today) - dt.date.fromisoformat(ob["due"])).days
        out.append(cand(
            "COPY", None, None, f"CALENDAR/{ob.get('id')}",
            ob.get("what", "a dated obligation is due"),
            (f"due {ob['due']}" + (f", {overdue} days overdue" if overdue > 0 else "")
             + ". " + ob.get("why", "")),
            # Overdue obligations climb, so a forgotten one becomes impossible to ignore
            # rather than sitting quietly below the daily noise forever.
            min(95, 62 + overdue), AGENT,
            reversal="reading and deciding writes nothing by itself",
            note=ob.get("then"), goal=ob.get("goal") or "none",
            evidence=f"obligation {ob.get('id')} due {ob['due']}"))

    # 5. Missing video.
    try:
        vids = json.loads((HERE / "product data" / "video_ids.json").read_text(encoding="utf-8"))
        have = {v.get("itemId") for v in (vids.values() if isinstance(vids, dict) else [])
                if isinstance(v, dict)}
        for ls in state.get("listings", []):
            if ls.get("itemId") and ls["itemId"] not in have:
                out.append(cand(
                    "MEDIA", ls["key"], ls["itemId"], "MEDIA/attach-video",
                    "compose and attach a listing video",
                    "no video staged for this listing.",
                    40, AGENT, metric="views",
                    reversal="detach is not scripted; a video is additive",
                    correction="re-attach or replace the video",
                    note="video_audit.py is the ONLY proof a listing carries video. "
                         "Check it before concluding one is missing."))
                break
    except (OSError, ValueError):
        pass

    return _systemic(out, state) if state.get("listings") else out


def _systemic(cands, state):
    """Collapse a shared symptom into one store-wide candidate.

    WHY THIS EXISTS. On the first live run, SIX of sixteen listings came back with
    impressions and zero views. Emitted as six separate "rewrite this title" jobs that
    reads like six independent copywriting faults, and an agent working the list would
    dutifully rewrite six titles. But six of sixteen sharing one symptom is evidence
    about the STORE, not about six titles: gallery style, price position against the
    lane, or category placement are all likelier causes than six coincidental bad
    titles, and rewriting them one at a time would burn the rehab velocity budget for
    a fortnight while testing the wrong theory.

    So the pattern is raised as its own higher-priority candidate, and the individual
    ones are kept but demoted, because after the systemic cause is investigated some
    of them will still be real.
    """
    ctr_hits = [c for c in cands if c.play == "COPY/retitle-for-ctr"]
    if len(ctr_hits) < SYSTEMIC_N:
        return cands

    keys = ", ".join(sorted(c.key for c in ctr_hits if c.key))
    total = len(state.get("listings") or [])
    out = [c._replace(priority=max(10, c.priority - 30),
                      note=(c.note or "") + " NOTE: this symptom is store-wide right "
                           "now, so investigate the systemic cause before spending the "
                           "velocity budget on individual titles.")
           for c in cands if c.play == "COPY/retitle-for-ctr"]
    out += [c for c in cands if c.play != "COPY/retitle-for-ctr"]
    out.append(cand(
        "COPY", None, None, "COPY/systemic-ctr",
        "investigate a store-wide impressions-without-clicks problem",
        f"{len(ctr_hits)} of {total} tracked listings show impressions and ZERO views. "
        f"That many at once points at a shared cause (gallery style, price position "
        f"against the lane, category placement), not at that many independent bad "
        f"titles.",
        85, AGENT, metric="ctr",
        reversal="diagnosis only, nothing is written",
        evidence=f"affected: {keys}",
        note="Start with ctr_scout.py on the two worst. Compare OUR gallery hero and "
             "asking price against the lane median before touching any title. If the "
             "cause really is per-listing, the individual candidates are still here."))
    return out


def rank(cands, lessons):
    """The owner's goal order first, then priority x learned weight, highest first. A
    candidate whose goal is not in the charter sorts last and says so."""
    try:
        order = {g["id"]: g["rank"] for g in charter.goals()}
    except charter.CharterError:
        order = {}

    def key(c):
        return (order.get(c.goal, 99), -c.priority * learn.weight_for(c.play, lessons))
    return sorted(cands, key=key)


# --------------------------------------------------------------------- execution

def execute(c, commit, days):
    """Authorize, then run. Returns (status, detail)."""
    # Memory checks first. Both are cheap, and both describe a reason NOT to act that
    # no amount of reading live data would ever reveal.
    sup, why = suppressed(c.key, c.play)
    if sup:
        return "SETTLED", why
    cool, why = in_cooldown(c.key, c.play)
    if cool:
        return "COOLDOWN", why
    # The owner's freeze. Checked here so a frozen listing drops out of the plan quietly,
    # and checked again inside autonomy.authorize, which is where it is enforced.
    try:
        fz = charter.frozen(c.key, c.cls)
    except charter.CharterError as e:
        return "REFUSED", f"the charter could not be read ({e})"
    if fz:
        return "FROZEN", f"frozen until {fz['until']} by the owner ({fz['id']})"

    # A blocked executor is a fact about this ENVIRONMENT, not about permission, so it
    # is reported before the policy check. Otherwise "we cannot do this here" hides
    # behind "you are not allowed to yet" and the real constraint never surfaces.
    if c.executor == BLOCKED:
        return "BLOCKED", c.note or "no executor in this environment"

    facts = {}
    if c.margin_after is not None:
        facts["margin_after"] = c.margin_after

    # A refusal is only worth recording when a real attempt was made. Journalling one
    # per candidate per dry run would bury the actual history under thousands of
    # "SUPERVISED until 2026-09-19" lines and make the ledger useless as evidence.
    d = autonomy.authorize(c.cls, c.key, action=c.action, reversal=c.reversal,
                           correction=c.correction, journal_refusal=bool(commit),
                           **facts)
    if not d.ok:
        return "REFUSED", d.reason

    if c.executor == AGENT:
        return "WORK ORDER", "needs judgment. See the order below."
    if not commit:
        return "WOULD RUN", " ".join(c.command or [])

    baseline = None
    if c.item_id and c.metric:
        snap, err = metrics.snapshot(c.item_id, days=days)
        if err:
            # No baseline means the outcome can never be scored, which makes the
            # action unlearnable. Refuse rather than act blind.
            return "REFUSED", f"could not snapshot a baseline ({err}), so the result "\
                              f"could never be measured. Not acting blind."
        baseline = dict(snap or {})
        baseline["itemId"] = c.item_id

    try:
        with write_gate.acting(c.cls, c.key, action=c.action, reason=c.reason,
                               reversal=c.reversal, correction=c.correction,
                               metric=c.metric, window_days=c.window_days,
                               play=c.play, baseline=baseline, **facts) as act:
            env = dict(os.environ)
            env.update(write_gate.grant_env(c.cls, c.key))
            env["WAVEBREAK_UNATTENDED"] = "1"
            r = subprocess.run(c.command, capture_output=True, text=True,
                               timeout=600, env=env, cwd=str(HERE))
            if r.returncode != 0:
                raise RuntimeError(f"exit {r.returncode}: {(r.stderr or r.stdout)[:300]}")
        return "DONE", f"journalled {act.entry['id']}"
    except write_gate.Refused as e:
        return "REFUSED", str(e)
    except Exception as e:
        return "FAILED", f"{type(e).__name__}: {e}"


# ----------------------------------------------------------------------- reporting

def render(c, status, detail):
    lines = [f"  [{status:^10}] {c.priority:>3}  {c.cls:<11}{c.key or '-'}",
             f"               {c.action}",
             f"               goal: {c.goal}",
             f"               why: {c.reason}"]
    if c.evidence:
        lines.append(f"               evidence: {c.evidence}")
    if status == "WORK ORDER":
        lines.append(f"               metric: {c.metric} over {c.window_days}d")
        if c.note:
            lines.append(f"               how: {c.note}")
        lines.append(f"               undo: {c.reversal or c.correction}")
    elif detail:
        lines.append(f"               {detail}")
    return "\n".join(lines)


def run(commit=False, limit=3, explain=False, days=30):
    day, src = clock.today_str()
    print(f"AUTOPILOT  {day} ({src})  mode={autonomy.mode()}"
          f"{'  COMMIT' if commit else '  dry run'}")

    ok, lines = autonomy.preflight()
    print("\nPREFLIGHT")
    print("\n".join(lines))
    if not ok:
        print("\n  BLOCKED. Nothing will be committed while a gate is red.")
        if commit:
            return 10
        print("  Continuing in dry run so the plan is still visible.")
        commit = False

    print("\nREADING STORE")
    state = gather(days=days)
    for e in state["errors"]:
        print(f"  COULD NOT READ  {e}")
    print(f"  {len(state['listings'])} tracked listings, "
          f"{len(state.get('traffic') or {})} with traffic data")

    cands = rank(propose(state), state["lessons"])
    print(f"\nCANDIDATES ({len(cands)})")
    if not cands:
        print("  nothing needs doing. That is a legitimate result, not a failure.")

    done, quiet = 0, []
    results = {}
    for c in cands:
        if done >= limit and c.executor == SCRIPT:
            results[id(c)] = ("OVER LIMIT", f"--limit {limit} reached")
            quiet.append(c)
            continue
        status, detail = execute(c, commit and done < limit, days)
        results[id(c)] = (status, detail)
        # SETTLED and COOLDOWN are the system remembering, not the system failing.
        # Printing them in full every run trains the reader to skim, so they are
        # summarised unless --explain asks for the reasoning.
        if status in ("SETTLED", "COOLDOWN", "FROZEN") and not explain:
            quiet.append(c)
            continue
        print(render(c, status, detail))
        if status == "DONE":
            done += 1

    if quiet:
        print(f"\n  {len(quiet)} candidate(s) not shown "
              f"(already decided, frozen by the owner, still being measured, or over the run "
              f"limit). "
              f"Use --explain to see them and why.")

    orders = [c for c in cands
              if c.executor == AGENT and results.get(id(c), ("",))[0] not in
              ("SETTLED", "COOLDOWN", "FROZEN")]
    if orders:
        print(f"\nWORK ORDERS FOR THIS SESSION ({len(orders)})")
        print("  These need judgment, not a script. Do them in order, and commit each "
              "through write_gate.acting so the same floors apply.")
        for i, c in enumerate(orders[:limit], 1):
            print(f"  {i}. {c.cls}/{c.key or 'store'}: {c.action}")

    print(f"\n  {done} action(s) committed" if commit else
          f"\n  dry run. Re-run with --commit to execute.")
    return 0


def selftest():
    import tempfile
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    # The margin formula must reproduce verify.py's WORST column exactly.
    net, m = net_margin("54.99", 33.30, 0.12)
    want(f"worst-case margin matches verify.py for pro-dive ({net:.2f}, {m:.1%})",
         abs(net - 0.01) < 0.01)
    net, m = net_margin("29.99", 10.05, 0.12)
    want(f"worst-case margin matches verify.py for beach 24L ({net:.2f}, {m:.1%})",
         abs(net - 9.03) < 0.01 and abs(m - 0.301) < 0.001)

    # Rules fire on the shapes they are meant to fire on.
    state = {"days": 30, "unshipped": True, "errors": [], "lessons": {"plays": {}},
             "ages": {"1": 40, "2": 5, "3": 40},
             "traffic": {"1": {"impressions": 109, "views": 0, "txn": 0},
                         "2": {"impressions": 0, "views": 0, "txn": 0},
                         "3": {"impressions": 300, "views": 40, "txn": 0}},
             "listings": [
                 {"key": "scuba", "itemId": "1", "promotedPct": 0.25,
                  "tiers": [{"price": "34.99", "costBeforeTax": 13.63}]},
                 {"key": "brand-new", "itemId": "2", "promotedPct": 0.12,
                  "tiers": [{"price": "24.99", "costBeforeTax": 10.78}]},
                 {"key": "looked-at", "itemId": "3", "promotedPct": 0.12,
                  "tiers": [{"price": "39.99", "costBeforeTax": 17.34}]}]}
    cands = propose(state)
    plays = {c.play for c in cands}
    want("unshipped order outranks everything",
         cands and max(cands, key=lambda c: c.priority).cls == "FULFILMENT")
    want("impressions-no-views raises a CTR candidate", "COPY/retitle-for-ctr" in plays)
    want("a 5-day-old listing is left alone as cold start",
         not any(c.key == "brand-new" for c in cands))
    want("views-no-sales raises a pricing candidate",
         any(p.startswith("PRICING/") for p in plays))

    # Six listings with one symptom is one finding, not six.
    many = {"days": 30, "unshipped": False, "errors": [], "lessons": {"plays": {}},
            "ages": {str(i): 40 for i in range(1, 7)},
            "traffic": {str(i): {"impressions": 60, "views": 0, "txn": 0}
                        for i in range(1, 7)},
            "listings": [{"key": f"k{i}", "itemId": str(i), "promotedPct": 0.12,
                          "tiers": [{"price": "24.99", "costBeforeTax": 10.78}]}
                         for i in range(1, 7)]}
    mc = propose(many)
    top = max(mc, key=lambda c: c.priority)
    want("a shared symptom raises ONE systemic candidate",
         top.play == "COPY/systemic-ctr")
    want("the systemic candidate outranks the individual ones",
         all(top.priority > c.priority for c in mc if c.play == "COPY/retitle-for-ctr"))
    want("individual candidates survive, demoted rather than deleted",
         len([c for c in mc if c.play == "COPY/retitle-for-ctr"]) == 6)

    # A standing decision is remembered.
    s, why = suppressed("ski-snowboard-travel-kit", "MEDIA/attach-video",
                        today="2026-08-20")
    want("a deliberate decision suppresses its candidate", s and "seasonal" in why.lower())
    s2, _ = suppressed("ski-snowboard-travel-kit", "MEDIA/attach-video",
                       today="2026-12-01")
    want("the suppression lifts on its review date", not s2)
    s3, _ = suppressed("scuba-mesh-gear-bag-kit", "COPY/retitle-for-ctr",
                       today="2026-08-20")
    want("a listing already retitled is not retitled again mid-window", s3)

    # A losing play must sink below a winning one of equal priority.
    lessons = {"plays": {"COPY/retitle-for-ctr": {"weight": 0.5},
                         "COPY/keyword-reach": {"weight": 1.5}}}
    a = cand("COPY", "x", "1", "COPY/retitle-for-ctr", "a", "r", 70, AGENT)
    b = cand("COPY", "y", "2", "COPY/keyword-reach", "b", "r", 70, AGENT)
    want("learned weight reorders equal priorities",
         rank([a, b], lessons)[0].play == "COPY/keyword-reach")

    # Owner-only classes can never be produced by a rule and are refused if faked.
    with tempfile.TemporaryDirectory() as td:
        os.environ["WAVEBREAK_JOURNAL"] = str(Path(td) / "j.jsonl")
        os.environ["WAVEBREAK_FAKE_TODAY"] = autonomy.ACTIVATION.isoformat()
        autonomy.STOP_FILE = Path(td) / "STOP"
        autonomy.STATE_FILE = Path(td) / "state.json"
        autonomy.STATE_FILE.write_text(
            json.dumps({"activated_on": autonomy.ACTIVATION.isoformat()}), encoding="utf-8")
        buy = cand("PURCHASE", "k", "1", "PURCHASE/pay", "pay the cart", "r", 100,
                   SCRIPT, command=["true"], reversal="none")
        st, _ = execute(buy, True, 30)
        want("a PURCHASE candidate is refused even if a rule produces one", st == "REFUSED")

        # Cooldown: an unmeasured action of the same play blocks a repeat.
        journal.record("COPY", "cooling", "retitle", "r", "u", metric="ctr",
                       window_days=30, play="COPY/retitle-for-ctr",
                       baseline={"itemId": "9"})
        # Both probe dates are DERIVED from ACTIVATION, which is the date the record above
        # was stamped with, and the window is 30 days. Hardcoding them made this test pass or
        # fail purely on where the activation date happened to sit.
        cool, why = in_cooldown("cooling", "COPY/retitle-for-ctr",
                                today=(autonomy.ACTIVATION + dt.timedelta(days=5)).isoformat())
        want("an unmeasured action blocks a repeat on the same listing", cool)
        gone, _ = in_cooldown("cooling", "COPY/retitle-for-ctr",
                              today=(autonomy.ACTIVATION + dt.timedelta(days=40)).isoformat())
        want("cooldown clears once the window closes", not gone)
        want("no rule in this file ever produces PURCHASE, TERMS, CREDENTIAL or ACCOUNT",
             not ({c.cls for c in cands} & {"PURCHASE", "TERMS", "CREDENTIAL", "ACCOUNT"}))

        # The owner's charter: goals and freezes.
        live = {g["id"] for g in charter.goals()}
        want("every candidate names a goal in the charter",
             all(c.goal in live for c in cands + mc))
        order = rank([cand("COPY", "x", "1", "COPY/retitle-for-ctr", "a", "r", 90, AGENT),
                      cand("FULFILMENT", None, None, "FULFILMENT/prep-order", "b", "r", 10, AGENT,
                           reversal="read-only")], {"plays": {}})
        want("the owner's goal order beats raw priority", order[0].cls == "FULFILMENT")
        os.environ["WAVEBREAK_FAKE_TODAY"] = "2026-10-01"
        saved_frozen = charter.frozen    # no real freeze since 2026-10-20, so a test one
        charter.frozen = lambda key, cls, today=None: {"id": "test", "until": "2026-11-15"} if key == "cruise-kit" else None
        try:
            st, why = execute(cand("COPY", "cruise-kit", "1", "COPY/retitle-for-ctr", "retitle",
                                   "r", 70, AGENT, reversal="u"), False, 30)
        finally:
            charter.frozen = saved_frozen
        want("a frozen listing drops out of the plan as FROZEN", st == "FROZEN")
        st, _ = execute(cand("COPY", "remote-organizer-4", "1", "COPY/retitle-for-ctr",
                             "retitle", "r", 70, AGENT, reversal="u"), False, 30)
        want("a listing outside the freeze is not marked FROZEN", st != "FROZEN")
        for k in ("WAVEBREAK_JOURNAL", "WAVEBREAK_FAKE_TODAY"):
            os.environ.pop(k, None)
    return ok


def main():
    ap = argparse.ArgumentParser(description="Decide what the store needs, and do it")
    ap.add_argument("--commit", action="store_true", help="execute (default is a dry run)")
    ap.add_argument("--limit", type=int, default=3, help="max actions to commit this run")
    ap.add_argument("--explain", action="store_true", help="show refused candidates too")
    ap.add_argument("--days", type=int, default=30, help="traffic window")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest() else 1
    if a.commit:
        write_gate.arm()
    try:
        return run(commit=a.commit, limit=a.limit, explain=a.explain, days=a.days)
    finally:
        write_gate.disarm()


if __name__ == "__main__":
    sys.exit(main())
