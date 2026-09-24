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

A daily routine runs this, does the work the dials allow, and sends the result in plain words.

    python inbox.py
    python inbox.py --selftest

Exit codes as goals.py: 0 all ok, 10 something needs the owner or is stale, 1 could not read.
"""
import datetime as dt
import json
import sys
from pathlib import Path

import charter
import clock
import goals as G
import journal
import tickets

HERE = Path(__file__).parent
BATCH_LOG = HERE / "product data" / "batch_log.md"
DESKTOP_QUEUE = HERE / "product data" / "desktop_queue.json"
SOON_DAYS = 7


def done_today(today):
    day = today.isoformat()
    out = [f"{e['class']} {e.get('key') or ''}: {e['action'][:90]}"
           for e in journal.actions() if e.get("date") == day]
    try:
        out += [f"ticket {c['id']} used: {c['kind']} {c['key']}" for c in tickets.cards(today)
                if c["state"] == "redeemed" and c.get("date") == day]
    except tickets.TicketError:
        pass
    try:
        checked = [l for l in BATCH_LOG.read_text(encoding="utf-8").splitlines()
                   if l.startswith(day + " |")]
        if checked:
            out.append(f"{len(checked)} product(s) checked for the daily batch (batch_log.md)")
    except OSError:
        pass
    return out


def needs_owner(today, results):
    out = []
    for g, state, words in results:
        if g["id"] == "orders-arrive" and state == G.BEHIND:
            out.append(f"An order needs you: {words}. Paying the cart is yours only.")
    try:
        queue = json.loads(DESKTOP_QUEUE.read_text(encoding="utf-8"))
        out += [f"A signed-in read on your phone or desktop: {q['name']}"
                for q in queue if q.get("status") == "pending"]
    except (OSError, ValueError):
        out.append("Could not read the desktop queue (product data/desktop_queue.json).")
    for section, name, date in charter.due_for_review(today):
        out.append(f"Review the {section} '{name}' (due {date}): keep, change or drop?")
    return out


def coming_due(today):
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
    for ob in sorted((G._calendar() or {}).values(), key=lambda o: o.get("due", "")):
        if ob.get("done"):
            continue
        due = dt.date.fromisoformat(ob["due"])
        if due <= today + dt.timedelta(days=SOON_DAYS):
            when = "overdue" if due < today else ("today" if due == today else f"on {due}")
            out.append(f"Due {when}: {ob['what'][:110]}"
                       + (f"\n      next: {ob.get('then', '')[:160]}" if due < today else ""))
    return out


def render(today, src, results, open_cards, done, owner, fresh, soon=()):
    items, line, detail = fresh
    out = [f"DAILY MESSAGE  {today} ({src})", "", "GOALS"]
    for g, state, words in results:
        out.append(f"  {g['rank']}. {state.upper():<8}{g['plain']}")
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
    try:
        open_cards = [c for c in tickets.cards(today) if c["state"] in ("proposed", "approved")]
    except tickets.TicketError as e:
        print(f"COULD NOT READ THE CARDS: {e}")
        return 1
    owner = needs_owner(today, results)
    print(render(today, src, results, open_cards, done_today(today), owner, fresh,
                 coming_due(today)))
    if any(state == G.UNKNOWN for _, state, _ in results):
        return 1
    behind = any(state == G.BEHIND for _, state, _ in results)
    return 10 if (behind or owner or fresh[0] or open_cards) else 0


def selftest():
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    today = dt.date(2026, 9, 25)
    g = charter.goals()
    results = [(g[0], G.BEHIND, "ORDERS     ACTION: 1 order waiting"),
               (g[2], G.OK, "on pace: 0 of 20")]
    card = {"id": "abc12345", "state": "proposed", "kind": "NEW_LISTING", "key": "org",
            "fields": {"price": 7.99}, "summary": "nets $1.34 a sale."}
    owner = needs_owner(today, results)
    want("an order waiting becomes a job only the owner can do",
         any("Paying the cart is yours only" in o for o in owner))
    want("the pivot readout shows up once it is within a week",
         any("STOP-OR-PIVOT" in o for o in coming_due(dt.date(2026, 10, 12))))
    later = coming_due(dt.date(2026, 10, 12))
    want("a registered experiment shows up in its week",
         any(o.startswith("Experiment pin-layout-2026-09") for o in later))
    want("an overdue item carries its next step",
         any("next:" in o for o in coming_due(dt.date(2026, 10, 20))))
    want("a diary item is not listed as the owner's job",
         not any("STOP-OR-PIVOT" in o for o in needs_owner(dt.date(2026, 10, 12), results)))
    text = render(today, "test", results, [card], ["x"], owner, (0, "all zero", []))
    want("an open card is numbered for a one-line reply", "[1] NEW_LISTING org" in text)
    want("the message keeps its five sections in order",
         [s for s in ("GOALS", "DONE TODAY", "NEEDS YOUR YES", "NEEDS YOU\n", "FRESHNESS")
          if s in text] == ["GOALS", "DONE TODAY", "NEEDS YOUR YES", "NEEDS YOU\n", "FRESHNESS"])
    return ok


if __name__ == "__main__":
    sys.exit(main())
