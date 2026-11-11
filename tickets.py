#!/usr/bin/env python3
"""tickets.py - the owner's yes, as a record the code checks before it acts.

THE RULE THIS ENFORCES was prose until 2026-09-24 (docs/owner-decisions.md, FIFTH amendment): "The go covers
exactly what was shown; any later change (price, title, supplier) needs a new go." A rule a
session must remember is cause D in docs/goal-driven-design.md section 8. So:

  1. A CARD records what the owner is shown: a kind of action (a dial in the charter), the
     listing key, the checkable FIELDS (price, title, cost, ad) and a free-text summary. cost is
     the supplier's item plus shipping BEFORE sales tax (the buyer's tax is not known yet).
  2. The owner's reply APPROVES named cards. Each approval expires after TICKET_DAYS.
  3. The script that acts CHECKS for an approved, unexpired, unused card whose every field
     matches what it is about to do, and REDEEMS it after the action lands. One yes, one action.
     A changed price or title matches nothing and is refused.

WHAT IT IS NOT. Claude records both the card and the approval, so this is a check against
DRIFT between what the owner saw and what gets published, not a lock against Claude. The
summary (supplier, photo, delivery) is shown but not machine-checked; only FIELDS are.

A NEW_LISTING card must clear the owner's floor (charter limit new_product_min_net_usd at the
card's ad, for a buyer at buyer_tax_ceiling, the worst case) before it can even be proposed, and at most `new_listings_per_day` may be proposed a
day. A kind whose dial reads 'never' cannot be carded at all.

Append-only: product data/autonomy/tickets.jsonl. A card's state is worked out from its
events, never stored, so it cannot go stale.

    python tickets.py propose NEW_LISTING <key> price=7.99 cost=4.51 ad=0.02 title="..." \\
        --summary "supplier AE 1005009905982018, ivory, 6-11 days, stock 110"
    python tickets.py propose PROMO <key> listing=960018601102 bid=12.0 --day 2026-10-19 --summary "..."
    python tickets.py approve <card> --quote "yes 1 and 3"
    python tickets.py void <card> --reason "owner changed their mind"
    python tickets.py list                       # every card that is not finished
    python tickets.py --selftest
"""
import datetime as dt
import hashlib
import json
import os
import sys
from pathlib import Path

import charter
import clock

HERE = Path(__file__).parent
LEDGER = HERE / "product data" / "autonomy" / "tickets.jsonl"
TICKET_DAYS = 3
PLANNED_DAYS = 14   # how far ahead a card's planned day may be, so a yes cannot last for ever
NEW_LISTING_FIELDS = ("price", "cost", "ad", "title")


class TicketError(Exception):
    """No approval covers this, or the card cannot be made. The caller must stop."""


def _path():
    return Path(os.environ.get("WAVEBREAK_TICKETS", LEDGER))


def _today():
    day, _ = clock.today()
    if day is None:
        raise TicketError("no date reading, so no approval can be judged current")
    return day


def _events():
    p = _path()
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def _append(e):
    p = _path()
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(e, sort_keys=True) + "\n")
    return e


def _norm(v):
    try:
        return round(float(v), 4)
    except (TypeError, ValueError):
        return str(v)


def cards(today=None):
    """Every card with its state worked out from its events: proposed, approved, redeemed,
    expired or void. A redeemed or void card also carries `closed`, the day it was used up."""
    today = today or _today()
    out = {}
    for e in _events():
        if e["type"] == "card":
            out[e["id"]] = dict(e, state="proposed")
        elif e.get("card") in out:
            c = out[e["card"]]
            if e["type"] == "approve":
                c.update(state="approved", approved=e["date"], expires=e["expires"],
                         quote=e.get("quote"))
            elif e["type"] in ("redeem", "void"):
                c["state"] = "redeemed" if e["type"] == "redeem" else "void"
                c["closed"] = e["date"]
    for c in out.values():
        if c["state"] == "approved" and dt.date.fromisoformat(c["expires"]) < today:
            c["state"] = "expired"
    return list(out.values())


def _held(key, kind):
    """Words for a refusal when a running test holds this listing for this kind of action, else
    None (due.test_hold; 2026-11-10: 11 of 13 due fixes sat in test t5 and nothing said so)."""
    import due
    h = due.test_hold(key, kind)
    return h and (f"HELD until {h['until']} by the running test {h['id']}: {h['plain']} "
                  f"To change this listing sooner the owner takes it out of the test.")


def propose(kind, key, fields, summary="", day=None):
    """day: the date the action is planned for, when it is not today. Its yes then lasts to the
    day after it (owner \"Yes 6\", 2026-10-18), at most PLANNED_DAYS ahead."""
    value, _ = charter.dial(kind)
    if value == "never":
        raise TicketError(f"{kind} is owner-only: its dial reads 'never' and no card can ask for it")
    fields = {k: _norm(v) for k, v in fields.items()}
    today = _today()
    hold = _held(key, kind)
    if hold:
        raise TicketError(hold)
    if kind == "NEW_LISTING":
        missing = [f for f in NEW_LISTING_FIELDS if f not in fields]
        if missing:
            raise TicketError(f"a NEW_LISTING card needs {', '.join(missing)}")
        # 6 of the 47 voided cards to 2026-10-27 were over eBay's 80, most after the owner's yes.
        if len(fields["title"]) > 80:
            raise TicketError(f"the title is {len(fields['title'])} characters, over eBay's 80")
        net = charter.new_product_net(fields["price"], fields["cost"], fields["ad"], cat=fields.get("cat"))
        best = charter.new_product_net(fields["price"], fields["cost"], fields["ad"], tax=0, cat=fields.get("cat"))
        floor = charter.limit("new_product_min_net_usd")
        if net < floor:
            raise TicketError(f"{key} nets ${net:.2f} a sale at a {fields['ad']:.0%} ad for a buyer at the "
                              f"highest US tax, under the owner's ${floor:.2f} floor. It cannot be proposed.")
        cap = charter.limit("new_listings_per_day")
        # A void card never reaches eBay or the owner, so it does not use up a slot (owner, 2026-09-29).
        n = sum(1 for c in cards(today)
                if c["kind"] == kind and c["date"] == today.isoformat() and c["state"] != "void")
        if n >= cap:
            raise TicketError(f"already {n} NEW_LISTING cards today; the owner's limit is {cap}")
        summary = f"nets ${net:.2f} to ${best:.2f} a sale, by the buyer's tax. " + summary
    if day:
        planned = dt.date.fromisoformat(str(day)[:10])
        if not today <= planned <= today + dt.timedelta(days=PLANNED_DAYS):
            raise TicketError(f"a planned day must be today to {PLANNED_DAYS} days ahead, not {planned}")
    cid = hashlib.sha1(json.dumps([kind, key, fields], sort_keys=True).encode()).hexdigest()[:8]
    if any(c["id"] == cid and c["state"] in ("proposed", "approved") for c in cards(today)):
        raise TicketError(f"card {cid} is already open for exactly this")
    return _append({"type": "card", "id": cid, "kind": kind, "key": key, "fields": fields,
                    "summary": summary, "date": today.isoformat(),
                    **({"day": planned.isoformat()} if day else {})})


def approve(cid, quote):
    """Record the owner's yes on one card. `quote` is the owner's own words."""
    today = _today()
    c = next((c for c in cards(today) if c["id"] == cid), None)
    if not c or c["state"] != "proposed":
        raise TicketError(f"card {cid} is {c['state'] if c else 'unknown'}, not waiting for a yes")
    if not str(quote or "").strip():
        raise TicketError("an approval records the owner's own words; none were given")
    expires = today + dt.timedelta(days=TICKET_DAYS)
    if c["kind"] == "SOCIAL_POST" and c["fields"].get("when"):   # a batch post's yes lasts to the day after its slot; a removal has no slot
        expires = max(expires, dt.date.fromisoformat(c["fields"]["when"][:10]) + dt.timedelta(days=1))
    if c.get("day"):   # any card with a planned day: its yes lasts to the day after it (owner "Yes 6")
        expires = max(expires, dt.date.fromisoformat(c["day"]) + dt.timedelta(days=1))
    return _append({"type": "approve", "card": cid, "quote": quote, "date": today.isoformat(),
                    "expires": expires.isoformat()})


def void(cid, reason):
    return _append({"type": "void", "card": cid, "reason": reason, "date": _today().isoformat()})


def check(kind, key, **fields):
    """The approved, unexpired, unused card that covers exactly this action. Raises otherwise,
    naming what differs from the nearest card so the fix is obvious."""
    want = {k: _norm(v) for k, v in fields.items()}
    mine = [c for c in cards() if c["kind"] == kind and c["key"] == key]
    for c in mine:
        # A card carries `cat` (the fee's category) only when scout.py priced it with one, since
        # 2026-11-08. The build always states its category: it must equal the card's when the card
        # has one, and is not held against a card that never showed one. Until 2026-11-11 the
        # build sent no category, so no card with `cat` could match (95680790, the night light).
        w = want if "cat" in c["fields"] else {k: v for k, v in want.items() if k != "cat"}
        if c["state"] == "approved" and c["fields"] == w:
            return c
    if not mine:
        raise TicketError(f"no card for {kind} {key}. Propose one and get the owner's yes first.")
    near = mine[-1]
    diff = {k: (near["fields"].get(k), want.get(k)) for k in set(near["fields"]) | set(want)
            if near["fields"].get(k) != want.get(k)}
    raise TicketError(f"card {near['id']} is {near['state']}"
                      + (f"; it differs from this action: {diff} (card, now)" if diff else "")
                      + ". A changed price, title, cost or ad needs a new yes.")


def allowed(kind, key, **fields):
    """(ok, reason, card): THE gate every live --commit asks (owner, 2026-10-01: the charter alone
    decides every yes, so one word in charter.json adds or removes one).

    Allowed when an approved, unexpired, unused card matches `fields` exactly, or when the
    charter dial for `kind` reads 'auto'. An 'auto' dial with "after_first_yes": true still waits
    until one card of that kind, approved by the owner's own words, has been redeemed. An 'auto'
    action is recorded as a card approved with the quote "charter dial <KIND>=auto", so every
    write leaves the same trail. 'never', a freeze or an unreadable charter always refuses."""
    try:
        value, entry = charter.dial(kind)
        fz = charter.frozen(key, kind)
    except charter.CharterError as e:
        return False, f"the charter could not be read ({e}); refusing rather than guessing", None
    if value == "never":
        return False, f"{kind} is the owner's alone (charter dial 'never')", None
    if fz:
        return False, f"FROZEN until {fz['until']} by the owner ({fz['id']}): {fz['plain']}", None
    hold = _held(key, kind)
    if hold:
        return False, hold, None
    try:
        return True, "an approved card covers it", check(kind, key, **fields)
    except TicketError:
        pass
    want = {k: _norm(v) for k, v in fields.items()}

    def waiting(reason):
        """A refusal that needs the owner's yes leaves a card to say it to, so the yes has
        exactly one thing to attach to: `python tickets.py approve <card> --quote "..."`."""
        open_ = next((c for c in cards() if c["kind"] == kind and c["key"] == key
                      and c["fields"] == want and c["state"] == "proposed"), None)
        try:
            open_ = open_ or propose(kind, key, fields, f"Waiting for the owner's yes ({kind}).")
            reason += f" Card {open_['id']} waits for the owner's yes."
        except TicketError as e:
            reason += f" (no card could be proposed: {e})"
        return False, reason, None

    if value != "auto":
        return waiting(f"the charter dial for {kind} reads '{value}', so it needs the owner's yes.")
    auto_quote = f"charter dial {kind}=auto"
    if (entry or {}).get("after_first_yes") and not any(
            c["kind"] == kind and c["state"] == "redeemed" and c.get("quote") != auto_quote
            for c in cards()):
        return waiting(f"the {kind} dial is auto only after the first one goes through on the "
                       f"owner's yes, and none has yet.")
    try:
        c = next((c for c in cards() if c["kind"] == kind and c["key"] == key
                  and c["fields"] == want and c["state"] == "proposed"), None) \
            or propose(kind, key, fields, f"Under the charter dial {kind}=auto.")
        approve(c["id"], auto_quote)
        return True, auto_quote, check(kind, key, **fields)
    except TicketError as e:
        return False, str(e), None


def redeem(cid):
    """Use the ticket up. Call it only after the action has landed."""
    c = next((c for c in cards() if c["id"] == cid), None)
    if not c or c["state"] != "approved":
        raise TicketError(f"card {cid} is {c['state'] if c else 'unknown'}; nothing to redeem")
    return _append({"type": "redeem", "card": cid, "date": _today().isoformat()})


def _fmt(c):
    f = ", ".join(f"{k} {v}" for k, v in c["fields"].items())
    tail = f", expires {c['expires']}" if c["state"] == "approved" else ""
    return f"  {c['id']}  {c['state']:<9} {c['kind']} {c['key']}: {f}{tail}\n      {c['summary']}"


def selftest():
    import tempfile
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    def raises(fn, *a, **kw):
        try:
            fn(*a, **kw)
            return False
        except TicketError:
            return True

    with tempfile.TemporaryDirectory() as td:
        os.environ["WAVEBREAK_TICKETS"] = str(Path(td) / "t.jsonl")
        os.environ["WAVEBREAK_FAKE_TODAY"] = "2026-09-25"
        good = dict(price=39.49, cost=10.08, ad=0.12, title="Car Seat Gap Filler 2 Pack")
        c = propose("NEW_LISTING", "org", good, "AE 1005009905982018")
        want("a card that clears the floor can be proposed", c["summary"].startswith(f"nets ${charter.new_product_net(39.49, 10.08, 0.12):.2f} to "))
        want("a card under the floor cannot",
             raises(propose, "NEW_LISTING", "cheap", dict(good, cost=30.00)))
        want("the same card twice is refused", raises(propose, "NEW_LISTING", "org", good))
        want("a title over eBay's 80 characters is refused",
             raises(propose, "NEW_LISTING", "long", dict(good, title="x" * 81)))
        want("PURCHASE cannot be carded", raises(propose, "PURCHASE", "cart", {"total": 9}))
        want("an unapproved card does not cover the action",
             raises(check, "NEW_LISTING", "org", **good))
        want("an approval needs the owner's words", raises(approve, c["id"], ""))
        approve(c["id"], "yes 1")
        want("the approved card covers exactly what was shown",
             check("NEW_LISTING", "org", **good)["id"] == c["id"])
        want("a changed price is refused",
             raises(check, "NEW_LISTING", "org", **dict(good, price=8.49)))
        want("a changed title is refused",
             raises(check, "NEW_LISTING", "org", **dict(good, title="Other")))
        want("a build that states its category still matches a card that showed none",
             check("NEW_LISTING", "org", **dict(good, cat="20702"))["id"] == c["id"])
        redeem(c["id"])
        want("a redeemed ticket cannot be used again", raises(check, "NEW_LISTING", "org", **good))
        cc = propose("NEW_LISTING", "catcard", dict(good, cat=20702.0))
        approve(cc["id"], "yes")
        want("a card priced with a category matches a build in that category",
             check("NEW_LISTING", "catcard", **dict(good, cat="20702"))["id"] == cc["id"])
        want("and refuses a build in another category",
             raises(check, "NEW_LISTING", "catcard", **dict(good, cat="3295")))
        want("and refuses a build that states no category",
             raises(check, "NEW_LISTING", "catcard", **good))
        c2 = propose("NEW_LISTING", "org2", good)
        approve(c2["id"], "yes")
        os.environ["WAVEBREAK_FAKE_TODAY"] = "2026-09-29"
        want("an approval older than 3 days has expired",
             raises(check, "NEW_LISTING", "org2", **good))
        for i in range(5):
            propose("NEW_LISTING", f"k{i}", good)
        want("a 6th NEW_LISTING card in one day is refused",
             raises(propose, "NEW_LISTING", "k5", good))

        # allowed(): the one gate, against a copy of the live charter with test dials.
        os.environ["WAVEBREAK_TICKETS"] = str(Path(td) / "gate.jsonl")
        ch = json.loads(charter.PATH.read_text(encoding="utf-8"))
        ch["dials"]["PRICING"].update(dial="ask")
        ch["dials"]["MEDIA"] = dict(ch["dials"]["MEDIA"], dial="auto")
        ch["dials"]["MEDIA"].pop("until", None)
        ch["dials"]["SUPPLIER_ORDER"] = dict(ch["dials"]["SUPPLIER_ORDER"], dial="auto",
                                             after_first_yes=True)
        ch["freezes"] = [{"id": "test", "plain": "test", "keys": ["frozen-kit"], "classes": ["MEDIA"],
                          "until": "2026-12-31", "source": "test"}]
        (Path(td) / "charter.json").write_text(json.dumps(ch), encoding="utf-8")
        os.environ["WAVEBREAK_CHARTER"] = str(Path(td) / "charter.json")
        f = dict(price=9.99)
        ok_, why, _ = allowed("PRICING", "k", **f)
        waiting = [c for c in cards() if c["kind"] == "PRICING" and c["state"] == "proposed"]
        want("an 'ask' dial with no card refuses, and leaves one card for the owner's yes",
             not ok_ and len(waiting) == 1 and waiting[0]["id"] in why)
        approve(waiting[0]["id"], "yes")
        want("an 'ask' dial with a matching approved card allows", allowed("PRICING", "k", **f)[0])
        ok_, _, card = allowed("MEDIA", "k", video="v1")
        want("an 'auto' dial allows, and records a card approved by the dial",
             ok_ and card["quote"] == "charter dial MEDIA=auto")
        want("a freeze refuses even an 'auto' dial", not allowed("MEDIA", "frozen-kit", video="v1")[0])
        want("'never' always refuses", not allowed("PURCHASE", "cart", total=9)[0])
        want("after_first_yes refuses before the first owner-approved order",
             not allowed("SUPPLIER_ORDER", "o1", items="a")[0])
        first = next(c for c in cards() if c["kind"] == "SUPPLIER_ORDER" and c["state"] == "proposed")
        approve(first["id"], "yes")
        redeem(first["id"])
        ok_, _, card = allowed("SUPPLIER_ORDER", "o2", items="b")
        want("after_first_yes allows once the first went through on the owner's yes",
             ok_ and card["quote"] == "charter dial SUPPLIER_ORDER=auto")
        for k in ("WAVEBREAK_TICKETS", "WAVEBREAK_FAKE_TODAY", "WAVEBREAK_CHARTER"):
            os.environ.pop(k, None)
    return ok


def main():
    a = sys.argv[1:]
    if "--selftest" in a:
        return 0 if selftest() else 1
    opt = lambda flag: a[a.index(flag) + 1] if flag in a and a.index(flag) + 1 < len(a) else ""
    try:
        if a[:1] == ["propose"] and len(a) >= 3:
            fields = dict(x.split("=", 1) for x in a[3:] if "=" in x and not x.startswith("--"))
            print(_fmt(dict(propose(a[1], a[2], fields, opt("--summary"), opt("--day") or None),
                            state="proposed")))
        elif a[:1] == ["approve"] and len(a) >= 2:
            print(f"approved {a[1]}, expires {approve(a[1], opt('--quote'))['expires']}")
        elif a[:1] == ["void"] and len(a) >= 2:
            void(a[1], opt("--reason") or "no reason given")
            print(f"voided {a[1]}")
        else:
            rows = [c for c in cards() if c["state"] in ("proposed", "approved")]
            print(f"{len(rows)} open card(s)")
            for c in rows:
                print(_fmt(c))
    except (TicketError, charter.CharterError) as e:
        print(f"REFUSED: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
