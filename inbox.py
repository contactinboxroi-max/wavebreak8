#!/usr/bin/env python3
"""inbox.py - the one daily message to the owner. READ-ONLY.

The owner's job is to set goals and limits, answer this message, pay for orders and turn dials
(docs/goal-driven-design.md). This puts everything that needs them in one place, in this order:

  GOALS            each charter goal: ok / behind / unknown, from goals.py
  DONE TODAY       actions in the journal, tickets used, products checked (batch_log.md)
  NEEDS YOUR YES   open cards (tickets.py), numbered, so a reply like "yes 1 and 3" works
  NEEDS YOU        things only the owner can do: pay a cart, a signed-in read, a review date
  COMING DUE       diary items within a week. The routine does these unless one names the owner
  FRESHNESS        the staleness line, which should read all zeros

Two views of the same reading, and the store is read once either way:

    python inbox.py            # the session start: every detail an agent acts on (card ids,
                               # the next step of an overdue item, the staleness line)
    python inbox.py --owner    # the same, as the finished message to the owner: plain names,
                               # plain status words, no ids. The daily routine sends it UNCHANGED,
                               # so no model rewrites a number (efficiency item 5, 2026-09-24).
    python inbox.py --selftest

THE OWNER VIEW NEVER ROUNDS OR DROPS ANYTHING. It renames the check labels ("ORDERS" becomes
"Orders") and a few technical words, and it keeps every number, date and caveat as the checks
printed them. A check that could not run reads "could not check", never "on track".

Exit codes as goals.py: 0 all ok, 10 something needs the owner or is stale, 1 could not read.
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

import charter
import clock
import goals as G
import jobs_watch
import journal
import tickets

HERE = Path(__file__).parent
DESKTOP_QUEUE = HERE / "product data" / "desktop_queue.json"
SOON_DAYS = 7


def done_today(today):
    day = today.isoformat()
    out = [f"{e['class']} {e.get('key') or ''}: {e['action'][:90]}"
           for e in journal.actions() if e.get("date") == day]
    try:
        out += [f"ticket {c['id']} used: {c['kind']} {c['key']}" for c in tickets.cards(today)
                if c["state"] == "redeemed" and c.get("closed") == day]
    except tickets.TicketError:
        pass
    try:   # counted the way goal 3's work line counts it, so the two never disagree
        checked, passed = G.batch_day(G.BATCH_LOG.read_text(encoding="utf-8").splitlines(), day)
        if checked:
            out.append(f"Checked {checked} product(s) for the daily listing batch, {passed} passed.")
    except OSError:
        pass
    return out


def needs_owner(today, results):
    out = []
    for g, state, words in results:
        # A paid order waiting on the supplier is not the owner's job (2026-10-08: it read
        # "Paying the cart is yours only" beside "Every open order is paid").
        if g["id"] == "orders-arrive" and state == G.BEHIND and "Every open order is paid" not in words:
            out.append(f"An order needs you: {words}. Paying the cart is yours only.")
    try:
        queue = json.loads(DESKTOP_QUEUE.read_text(encoding="utf-8"))
        out += [f"A signed-in read on your phone or desktop: {q['name']}"
                for q in queue if q.get("status") == "pending"]
    except (OSError, ValueError):
        out.append("Could not read the desktop queue (product data/desktop_queue.json).")
    # Posts about products no longer live (owner, 2026-10-01): Facebook, Instagram, Pinterest.
    try:
        import social_sync
        out += social_sync.read()
    except Exception as e:  # a failed read is said, never read as "nothing to remove"
        out.append(f"Could not check the social posts against the live listings: {e}")
    for section, name, date in charter.due_for_review(today):
        out.append(f"Review the {section} '{name}' (due {date}): keep, change or drop?")
    return out


def coming_due(today, full=False):
    """Diary items overdue or due within SOON_DAYS, with the next step for an overdue one, and
    registered experiments whose read date is inside the window. due.py keeps the 30-day view."""
    import due as D
    out = []
    for e in D.experiments():
        if str(e.get("status", "")).upper() != "REGISTERED":
            continue
        try:
            read = dt.date.fromisoformat(e.get("readAfter"))
        except (TypeError, ValueError):
            out.append(f"Experiment {e.get('id', '?')} has no readable date: check it by hand.")
            continue
        if read <= today + dt.timedelta(days=SOON_DAYS):
            out.append(f"Experiment {e.get('id', '?')} reads after {read}: "
                       f"python _read_experiments.py")
    try:   # the product life cycle (lifecycle.py, owner TENTH amendment): its last recorded read
        lc = json.loads((HERE / "product data" / "lifecycle_status.json").read_text(encoding="utf-8"))
        age = (today - dt.date.fromisoformat(lc["read"])).days
        due = {k: [n for n, v in lc["listings"].items() if v["stage"] == k]
               for k in ("FIX DUE", "END DUE")}
        held = [n for n in due["FIX DUE"] + due["END DUE"] if D.test_hold(n, now=today)]
        if due["FIX DUE"] or due["END DUE"]:
            out.append(f"Life cycle: {len(due['FIX DUE'])} fix(es) and {len(due['END DUE'])} "
                       f"end(s) due" + (f", {len(held)} of them held by a running test"
                                        if held else "") + ": python lifecycle.py")
        if age > 7:
            out.append(f"Life cycle read is {age} days old: python lifecycle.py --live")
    except (OSError, ValueError, KeyError):
        out.append("Life cycle never read: python lifecycle.py --live")
    for ob in sorted((G._calendar() or {}).values(), key=lambda o: o.get("due", "")):
        if ob.get("done"):
            continue
        due = dt.date.fromisoformat(ob["due"])
        if due <= today + dt.timedelta(days=SOON_DAYS):
            when = "overdue" if due < today else ("today" if due == today else f"on {due}")
            out.append(f"Due {when}: " + (f"[TAKEN {D.taken(ob)}] " if D.taken(ob) else "")
                       + f"{ob['what'] if full else ob['what'][:110]}"
                       + (f"\n      next: {ob.get('then', '')[:160]}" if due < today else ""))
    return out


# ------------------------------------------------------------------ the owner's view

STATE_WORDS = {G.OK: "on track", G.BEHIND: "behind", G.UNKNOWN: "could not check (NOT an all-clear)"}
LABELS = {"ORDERS": "Orders", "DELIVERY": "Deliveries", "MESSAGES": "Buyer mail",
          "PRICING": "Prices", "SUPPLIERS": "Suppliers"}
WORDS = [("ACTION: ", "needs attention: "), ("COULD NOT CHECK", "could not check"),
         ("in sync with live eBay", "match eBay"), ("ALIVE", "working")]
KINDS = {"NEW_LISTING": "New listing", "SUPPLIER_EMAIL": "Supplier email", "PRICING": "Price change",
         "PROMO": "Ad change", "COPY": "Wording change", "LISTING": "Listing change",
         "MEDIA": "Photo change", "FULFILMENT": "Tracking upload", "MESSAGE": "Buyer reply",
         "GROWTH": "Offer to watchers", "SOCIAL_POST": "Facebook and Instagram posts",
         "COMMENT_REPLY": "Comment reply"}


def plainly(words):
    """A check's words for the owner: labels renamed, a few terms swapped, numbers untouched."""
    parts = []
    # Split only BETWEEN checks (before a label), never inside one check's own text.
    for part in re.split(r"; (?=(?:%s)\b)" % "|".join(LABELS), str(words)):
        text = re.sub(r"\b(%s)\s+" % "|".join(LABELS), lambda m: LABELS[m.group(1)] + ": ", part)
        for a, b in WORDS:
            text = text.replace(a, b)
        text = text.rstrip(".")
        parts.append(text[:1].upper() + text[1:])
    text = ". ".join(parts)
    return text if text.endswith(("?", "!")) else text + "."


def first_sentence(item):
    """A diary item for the owner: its date and WHAT, without Claude's internal how-to steps."""
    head = item.split("\n")[0].replace("Due on ", "", 1).replace("Due ", "", 1)
    m = re.match(r"(.+?[.?!])(\s|$)", head)
    return m.group(1) if m else head


def card_line(c):
    f = c["fields"]
    if c["kind"] == "NEW_LISTING":
        head = (f"New listing \"{f['title']}\": price ${float(f['price']):.2f}, costs "
                f"${float(f['cost']):.2f} before the buyer's tax, {float(f['ad']):.0%} ad.")
    else:
        head = f"{KINDS.get(c['kind'], c['kind'])} for {c['key']}: " + ", ".join(
            f"{k} {v}" for k, v in f.items()) + "."
    return head + (f" {c['summary']}" if c.get("summary") else "")


def upkeep(fresh):
    """The staleness line in plain words. It is Claude's work, so it is short when clear."""
    items, _line, detail = fresh
    if not items:
        return ["All clear."]
    say = {"review:": "Review with you:", "not on master:": "Saved but not on the main copy yet:",
           "re-defined:": "A rule written in two places:", "no goal:": "Diary items tied to no goal:",
           "self-check:": "The store's self-check fails:"}
    out = []
    for d in detail:
        for a, b in say.items():
            if d.startswith(a):
                d = b + d[len(a):]
        out.append(d)
    return [f"{items} thing(s) for Claude to tidy."] + out


def render_owner(today, src, results, open_cards, done, owner, fresh, soon=()):
    when = str(today) if src == clock.EXTERNAL else f"{today} (date not verified)"
    out = [f"Your store today, {when}", "", "YOUR GOALS"]
    for g, state, words in results:
        out.append(f"{g['rank']}. {g['name']}: {STATE_WORDS[state]}. {plainly(words)}")
    out += ["", "DONE TODAY"] + ([f"- {d}" for d in done] or ["- Nothing yet."])
    waiting = [c for c in open_cards if c["state"] == "proposed"]
    out += ["", "NEEDS YOUR YES (reply with the numbers, for example \"yes 1 and 3\")"]
    out += [f"[{i}] {card_line(c)}" for i, c in enumerate(waiting, 1)] or ["Nothing today."]
    ready = [c for c in open_cards if c["state"] == "approved"]
    if ready:
        out += ["", "APPROVED, NOT DONE YET"]
        out += [f"- {card_line(c)} Approved until {c['expires']}." for c in ready]
    out += ["", "ONLY YOU CAN DO"] + ([f"- {plainly(o)}" for o in owner] or ["- Nothing."])
    out += ["", "CLAUDE WILL DO THIS WEEK"] + ([f"- {first_sentence(o)}" for o in soon]
                                              or ["- Nothing due."])
    out += ["", "UPKEEP"] + [f"- {u}" for u in upkeep(fresh)]
    return "\n".join(out)


def render(today, src, results, open_cards, done, owner, fresh, soon=()):
    items, line, detail = fresh
    # The goal's short name, not its whole charter text (2026-11-10): the seven texts were 6,977 of
    # this view's 13,626 characters, loaded at every session start and by every routine, and they
    # change only when the owner changes the charter. The full text is one command away.
    out = [f"DAILY MESSAGE  {today} ({src})", "", "GOALS (each goal's full text and rule: python charter.py)"]
    for g, state, words in results:
        out.append(f"  {g['rank']}. {state.upper():<8}{g['name']}")
        out.append(f"             {words}")
    out += ["", "DONE TODAY"] + ([f"  - {d}" for d in done] or ["  nothing yet"])
    waiting = [c for c in open_cards if c["state"] == "proposed"]
    out += ["", "NEEDS YOUR YES (reply with the numbers, for example \"yes 1 and 3\")"]
    out += [f"  [{i}] {c['kind']} {c['key']}: "
            + ", ".join(f"{k} {v}" for k, v in c["fields"].items())
            + (f"\n      {c['summary']}" if c.get("summary") else "") + f"\n      card {c['id']}"
            for i, c in enumerate(waiting, 1)] or ["  nothing"]
    ready = [c for c in open_cards if c["state"] == "approved"]
    if ready:
        out += ["", "APPROVED, NOT YET DONE"]
        out += [f"  {c['kind']} {c['key']} (card {c['id']}, expires {c['expires']})" for c in ready]
    out += ["", "NEEDS YOU"] + ([f"  - {o}" for o in owner] or ["  nothing"])
    out += ["", "COMING DUE"] + ([f"  - {o}" for o in soon] or ["  nothing this week"])
    out += ["", f"FRESHNESS  {line}"] + [f"           {d}" for d in detail]
    return "\n".join(out)


def with_selfcheck(fresh):
    """The freshness tuple plus selfcheck.py's failures, so one is seen the day it appears: the
    goal-order selftest failed from 2026-10-24 (goal 9) to 2026-10-28 and nobody saw it. Run here,
    not in goals.freshness, because selfcheck runs inbox.py's and goals.py's own selftests."""
    import contextlib
    import io
    items, line, detail = fresh
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            import selfcheck
            fails = [r["msg"] for r in selfcheck.findings().failed()]
    except Exception as e:   # could not run: say so, never read it as fine
        return items + 1, line + "; self-check could not run", detail + [
            f"self-check: could not run ({type(e).__name__})"]
    line += f"; {len(fails)} self-check failure(s)"
    if fails:
        detail = detail + ["self-check: " + "; ".join(m[:90] for m in fails[:3])
                           + " (python selfcheck.py)"]
    return items + len(fails), line, detail


def main():
    if "--selftest" in sys.argv[1:]:
        return 0 if selftest() else 1
    today, src = clock.today()
    try:
        results = G.read(today)
        fresh = G.freshness(results, today)
    except charter.CharterError as e:
        print(f"THE DAILY MESSAGE COULD NOT BE BUILT: {e}")
        return 1
    fresh = with_selfcheck(fresh)
    try:
        open_cards = [c for c in tickets.cards(today) if c["state"] in ("proposed", "approved")]
    except tickets.TicketError as e:
        print(f"COULD NOT READ THE CARDS: {e}")
        return 1
    owner = needs_owner(today, results)
    view = render_owner if "--owner" in sys.argv[1:] else render
    print(view(today, src, results, open_cards, done_today(today), owner, fresh,
               coming_due(today, full=view is render_owner)))
    try:
        jobs = jobs_watch.summary()
    except Exception as e:   # no git history here: say so, never read it as fine
        jobs = f"could not read the job marks ({type(e).__name__})"
    print(f"\nSCHEDULED JOBS\n- {jobs[:1].upper() + jobs[1:]}." if view is render_owner
          else f"\nJOBS       {jobs}")
    try:   # the research machine (research/CLAUDE.md): what it answered, and what waits on the owner
        import research
        decide = [f"- {rest}" for _, rest in research.owner_lines(research.findings())]
        print(f"\nRESEARCH\n- {research.summary(today)}" + "".join("\n" + d for d in decide[:5])
              if view is render_owner else f"RESEARCH   {research.summary(today)}")
    except Exception as e:   # could not read: say so, never read it as fine
        print(f"RESEARCH   could not read ({type(e).__name__})")
    try:   # the rule of 100 (owner, 2026-11-22): yesterday's primary actions against 100
        import hundred
        said = hundred.line(str(today - dt.timedelta(days=1)))
    except Exception as e:
        said = f"could not count ({type(e).__name__})"
    print(f"\nRULE OF 100\n- {said}" if view is render_owner else f"RULE OF 100  {said}")
    try:   # the brand's Reels at the charter's pace (owner, 2026-11-29: 10 a day on each platform, new films and the best again)
        import brand_post
        films = brand_post.supply_line("old-man-winter")
    except Exception as e:
        films = f"could not count ({type(e).__name__})"
    print(f"\nFILMS LEFT\n- {films.split(' (python')[0]}." if view is render_owner else f"FILMS LEFT   {films}")
    try:   # every channel side by side (owner, 2026-11-29: "I feel like it's unsynced")
        chans = brand_post.board_line("old-man-winter")
    except Exception as e:
        chans = f"could not count ({type(e).__name__})"
    print(f"\nCHANNELS\n- {chans.split(' (python')[0]}." if view is render_owner else f"CHANNELS     {chans}")
    if any(state == G.UNKNOWN for _, state, _ in results):
        return 1
    behind = any(state == G.BEHIND for _, state, _ in results)
    return 10 if (behind or owner or fresh[0] or open_cards or not jobs.startswith("all")) else 0


def selftest():
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    today = dt.date(2026, 9, 25)
    by_id = {x["id"]: x for x in charter.goals()}    # by id, not place: a goal put first moves every place
    g = [by_id["orders-arrive"], by_id["no-loss"], by_id["feedback-runway"]]
    results = [(g[0], G.BEHIND, "ORDERS     ACTION: 1 order waiting"),
               (g[2], G.OK, "on pace: 0 of 20")]
    card = {"id": "abc12345", "state": "proposed", "kind": "NEW_LISTING", "key": "org",
            "fields": {"price": 7.99}, "summary": "nets $1.04 to $1.83 a sale, by the buyer's tax."}
    owner = needs_owner(today, results)
    want("an order waiting becomes a job only the owner can do",
         any("Paying the cart is yours only" in o for o in owner))
    # The diary items here are this test's own, never real ids. They used to be the live
    # "pivot-readout-2026-10-16", so the test stopped testing anything the day that item was
    # marked done (2026-10-17) and read FAIL from then on: a check pinned to live data checks
    # the data, not the code (docs/goal-driven-design.md section 8).
    cal = {"fixture-pivot": {"id": "fixture-pivot", "due": "2026-10-16",
                             "what": "STOP-OR-PIVOT fixture readout", "then": "read it"},
           "fixture-overdue": {"id": "fixture-overdue", "due": "2026-10-11",
                               "what": "an overdue fixture item", "then": "python due.py"}}
    real_cal, G._calendar = G._calendar, lambda: cal
    try:
        want("the pivot readout shows up once it is within a week",
             any("STOP-OR-PIVOT" in o for o in coming_due(dt.date(2026, 10, 12))))
        cal["fixture-pivot"]["done"] = True
        want("a done item is not listed as coming due",
             not any("STOP-OR-PIVOT" in o for o in coming_due(dt.date(2026, 10, 12))))
        want("an overdue item carries its next step",
             any("next:" in o for o in coming_due(dt.date(2026, 10, 20))))
        want("a diary item is not listed as the owner's job",
             not any("STOP-OR-PIVOT" in o for o in needs_owner(dt.date(2026, 10, 12), results)))
    finally:
        G._calendar = real_cal
    import due as D   # a live experiment, not a fixed id: meta-time-of-day closed 2026-10-13 and broke this
    reg = next((e for e in D.experiments() if str(e.get("status", "")).upper() == "REGISTERED"
                and e.get("readAfter")), None)
    want("a registered experiment shows up in its week", not reg or any(
        o.startswith(f"Experiment {reg['id']}") for o in coming_due(dt.date.fromisoformat(reg["readAfter"]))))
    text = render(today, "test", results, [card], ["x"], owner, (0, "all zero", []))
    want("an open card is numbered for a one-line reply", "[1] NEW_LISTING org" in text)
    plain = render_owner(today, clock.EXTERNAL, results, [dict(card, fields=dict(
        price=7.99, cost=4.51, ad=0.02, title="Remote Organizer"))], ["x"], owner,
        (1, "", ["not on master: some-branch"]))
    want("the owner view names goals plainly and says behind", "1. Orders arrive safely: behind." in plain)
    want("the owner view renames labels and keeps the number", "Orders: needs attention: 1 order waiting." in plain)
    want("the owner view prints a card in plain words",
         '[1] New listing "Remote Organizer": price $7.99, costs $4.51 before the buyer\'s tax, 2% ad. nets $1.04 to $1.83 a sale, by the buyer\'s tax.' in plain)
    want("the owner view hides ids and check labels",
         not any(w in plain for w in ("abc12345", "ORDERS", "FRESHNESS", "NEW_LISTING")))
    want("a diary item keeps its date and first sentence only",
         first_sentence("Due on 2026-09-28: Check the reply (a, b). If yes, run --stage.")
         == "2026-09-28: Check the reply (a, b).")
    want("a check's own semicolon is not split",
         plainly("Above Standard as of 2026-09-21 (a manual read; next due 2026-12-19)")
         == "Above Standard as of 2026-09-21 (a manual read; next due 2026-12-19).")
    want("a question keeps its question mark", plainly("keep, change or drop?") == "Keep, change or drop?")
    want("upkeep is plain and names what to tidy", "Saved but not on the main copy yet: some-branch" in plain)
    want("a check that failed never reads as on track",
         "could not check (NOT an all-clear)" in render_owner(today, "x", [(g[0], G.UNKNOWN, "ORDERS     COULD NOT CHECK: no token")], [], [], [], (0, "", []))
         and "Orders: could not check: no token." in render_owner(today, "x", [(g[0], G.UNKNOWN, "ORDERS     COULD NOT CHECK: no token")], [], [], [], (0, "", [])))
    want("the session view names each goal in a line and leaves its full text to charter.py",
         f"1. BEHIND  {g[0]['name']}" in text and g[0]["plain"] not in text and "python charter.py" in text)
    want("the message keeps its five sections in order",
         [s for s in ("GOALS", "DONE TODAY", "NEEDS YOUR YES", "NEEDS YOU\n", "FRESHNESS")
          if s in text] == ["GOALS", "DONE TODAY", "NEEDS YOUR YES", "NEEDS YOU\n", "FRESHNESS"])
    return ok


if __name__ == "__main__":
    sys.exit(main())
