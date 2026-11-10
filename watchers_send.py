#!/usr/bin/env python3
"""watchers_send.py - send an Offer to Buyers through the NEGOTIATION API.

watchers_prep.py finds the candidates and the margin-safe depth. This sends it,
so the whole flow stops needing the Seller Hub modal and works from any device.

DRY-RUN BY DEFAULT. --commit is the only thing that sends.

    python watchers_send.py                   # show eligible items + safe depth
    python watchers_send.py <key>             # dry-run ONE listing
    python watchers_send.py <key> --commit    # SEND that one offer
    python watchers_send.py <key> --pct 8     # propose a specific depth

PROVEN 2026-08-04 against production:
  GET  /sell/negotiation/v1/find_eligible_items          -> 204 (none eligible now)
  POST /sell/negotiation/v1/send_offer_to_interested_buyers
       -> 400 API_NEGOTIATION "Invalid value for listingId" on a fake id,
          which proves the CURRENT token is authorized for the send (a missing
          scope would be 403, not a field-level validation error) and that the
          body schema below is the one eBay accepts.

WHY THE API PATH IS SAFER THAN THE MODAL, not just more convenient:
the Seller Hub modal ships with "Send automated offer" CHECKED, which silently
converts one approved send into a 7-day standing auto-offer rule. CLAUDE.md
calls that out because a per-send confirm does not cover a standing rule. This
endpoint has no such field: one call is one offer. There is nothing to uncheck
and nothing to forget.

ELIGIBILITY IS EBAY'S TO DECIDE, NOT OURS. The old flow guessed (multi-variation
listings are ineligible) and that guess was right but incomplete. find_eligible_items
is authoritative, so this refuses to send anything eBay did not list as eligible,
even when our own margin maths is happy.
"""
import argparse
import json
import sys

import requests

import charter
import clock
import journal
import list as L
import watchers_prep as W

BASE = "https://api.ebay.com/sell/negotiation/v1"
OFFER_DURATION_DAYS = 2


def headers(tok):
    return {"Authorization": f"Bearer {tok}",
            "X-EBAY-C-MARKETPLACE-ID": "EBAY_US",
            "Content-Type": "application/json"}


def find_eligible(tok):
    """Listings eBay itself says can take an offer. 204 means none."""
    out, offset = [], 0
    while True:
        r = requests.get(f"{BASE}/find_eligible_items?limit=50&offset={offset}",
                         headers=headers(tok), timeout=30)
        if r.status_code == 204:
            break
        if r.status_code != 200:
            sys.exit(f"find_eligible_items failed {r.status_code}: {r.text[:300]}")
        body = r.json()
        items = body.get("eligibleItems", [])
        out.extend(items)
        if len(items) < 50:
            break
        offset += 50
    return out


def resolve(key_arg, listings):
    """Resolve a positional to exactly one listing, or exit.

    NEVER falls back to a default. unpromote.py once ignored an unmatched
    positional and silently acted on a completely different listing; that
    near-miss is why an unresolvable argument is a hard exit everywhere now.
    """
    hits = [ls for ls in listings if ls["key"] == key_arg]
    if not hits:
        hits = [ls for ls in listings
                if key_arg.lower() in ls["key"].lower() or key_arg == ls["itemId"]]
    if len(hits) != 1:
        names = ", ".join(x["key"] for x in listings)
        sys.exit(f"'{key_arg}' matched {len(hits)} listings. Be exact. Known: {names}")
    return hits[0]


def plan_for(ls, want_pct=None):
    """Margin-checked depth for one listing. Returns (pct, rows) or exits."""
    cap = W.cap_for(ls["key"])      # the charter's offer_max_pct, or a lower per-listing cap
    safe_pct, rows = W.safe_max_discount(ls, cap)
    if want_pct is None:
        return safe_pct, rows
    if want_pct > int(cap * 100):
        sys.exit(f"--pct {want_pct} exceeds the price cap {int(cap*100)}% for {ls['key']}.")
    # Re-check the REQUESTED depth against every tier, never trust the cap alone.
    bad = []
    for t in ls["tiers"]:
        buyer, net, margin = W.net_at(t["price"], t["cost"], ls["promotedPct"],
                                      want_pct / 100.0, ls.get("cat"))
        if margin < W.MARGIN_FLOOR:
            bad.append((t["tier"], buyer, net, margin))
    if bad:
        print(f"REFUSED: {want_pct}% puts {len(bad)} tier(s) under the "
              f"{int(W.MARGIN_FLOOR*100)}% floor:")
        for tier, buyer, net, margin in bad:
            print(f"   {tier[:30]:<30} buyer ${buyer:>6.2f}  net ${net:>6.2f}  {margin*100:>5.1f}%")
        print(f"Deepest depth that clears every tier is {safe_pct}%.")
        sys.exit(1)
    rows = []
    for t in ls["tiers"]:
        buyer, net, margin = W.net_at(t["price"], t["cost"], ls["promotedPct"],
                                      want_pct / 100.0, ls.get("cat"))
        rows.append({"tier": t["tier"], "buyer": buyer, "net": net, "margin": margin})
    return want_pct, rows


def send_offer(tok, item_id, pct, message):
    body = {
        "offeredItems": [{
            "listingId": str(item_id),
            "discountPercentage": str(int(pct)),
            "quantity": 1,
        }],
        "message": message,
        "allowCounterOffer": False,
        "offerDuration": {"unit": "DAY", "value": OFFER_DURATION_DAYS},
    }
    r = requests.post(f"{BASE}/send_offer_to_interested_buyers",
                      headers=headers(tok), data=json.dumps(body), timeout=45)
    return r


def main():
    ap = argparse.ArgumentParser(description="Send an eBay Offer to Buyers via the Negotiation API.")
    ap.add_argument("key", nargs="?", help="listing key or ItemID from listings.json")
    ap.add_argument("--pct", type=int, default=None, help="offer depth in whole percent")
    ap.add_argument("--commit", action="store_true", help="actually send (default is dry-run)")
    ap.add_argument("--eligible", action="store_true",
                    help="every listing eBay lists as eligible, up to the GROWTH dial's daily cap")
    a = ap.parse_args()

    tok = L.mint_access_token()
    listings = W.load_listings()
    eligible = find_eligible(tok)
    elig_ids = {str(e.get("listingId")) for e in eligible}

    print(f"ENV {L.env_name()}   negotiation API")
    print(f"eBay reports {len(eligible)} listing(s) eligible for an offer right now.")
    if eligible:
        for e in eligible:
            print(f"   eligible: {e.get('listingId')}")
    else:
        print("   (204 no eligible items. Watched multi-variation listings are")
        print("    ineligible, and a listing with no watchers has nobody to offer.)")
    print()

    if a.eligible:
        return send_eligible(tok, listings, eligible, a.commit)

    if not a.key:
        print("No listing named. Re-run with a key to plan one, e.g.:")
        print("   python watchers_send.py snorkel-care-kit")
        print("Run watchers_prep.py first to see which listings are ripe.")
        return 0

    ls = resolve(a.key, listings)
    pct, rows = plan_for(ls, a.pct)

    print(f"TARGET   {ls['key']}  item {ls['itemId']}")
    print(f"DEPTH    {pct}% off"
          + ("" if a.pct is None else "  (requested, margin-checked)"))
    for r in rows:
        print(f"   {r['tier'][:30]:<30} buyer ${r['buyer']:>6.2f}  "
              f"net ${r['net']:>6.2f}  {r['margin']*100:>5.1f}%")
    print()

    if pct == 0:
        sys.exit("Depth resolves to 0%. No offer to send. The fix is cost.")

    if str(ls["itemId"]) not in elig_ids:
        print("NOT SENDABLE. eBay does not list this item as eligible for an offer.")
        print("Do not try to force it: the old flow burned an approval chain on a")
        print("send eBay was never going to accept. Fix eligibility first.")
        return 1

    if not a.commit:
        print("DRY RUN. Nothing sent. Re-run with --commit to send this ONE offer.")
        print(f"The charter decides the send: its GROWTH dial, a freeze, and at most "
              f"{charter.daily_cap('GROWTH')} offers a day.")
        return 0

    ok, why, card = may_send_one(ls, pct)
    if not ok:
        print(f"NOT SENT: {why}")
        return 1
    print(f"allowed: {why}")
    rc = send_and_log(tok, ls, pct, rows)
    if rc == 0 and card:
        import tickets
        tickets.redeem(card["id"])
    return rc


def sent_today():
    """Offers the journal shows sent today, against the GROWTH dial's daily cap."""
    today, _ = clock.today_str()
    return sum(1 for e in journal.actions() if e.get("class") == "GROWTH" and e.get("date") == today)


def may_send_one(ls, pct):
    """(ok, why, card): may ONE named listing's offer go out now? Until 2026-11-10 this path sent on
    --commit alone: no dial, no freeze, no daily cap, while the routine's rule says every --commit
    asks the charter. Now the day's cap is checked here and tickets.allowed decides the rest: an
    auto dial passes and leaves a card as the trail, an ask dial needs the owner's yes on a card
    for exactly this depth, and a freeze or a 'never' refuses."""
    import tickets
    cap, n = charter.daily_cap("GROWTH") or 0, sent_today()
    if n >= cap:
        return False, f"today's {cap} offers are used ({n} sent)", None
    return tickets.allowed("GROWTH", ls["key"], pct=pct, itemId=str(ls["itemId"]))


def send_and_log(tok, ls, pct, rows):
    """Send one offer and record it in the journal, so the daily message reports it."""
    r = send_offer(tok, ls["itemId"], pct, W.OFFER_MESSAGE)
    if r.status_code in (200, 201):
        print(f"SENT. HTTP {r.status_code}")
        print(r.text[:400])
        worst = min(rows, key=lambda x: x["net"])
        journal.record("GROWTH", ls["key"], f"offer {pct}% off sent to the watchers of {ls['itemId']}",
                       f"charter GROWTH dial; worst case ${worst['net']:.2f} ({worst['margin']:.1%}) "
                       f"at ${worst['buyer']:.2f}", None, metric="txn", window_days=7,
                       play="watcher-offer")
        return 0
    print(f"FAILED. HTTP {r.status_code}")
    print(r.text[:600])
    return 1


def send_eligible(tok, listings, eligible, commit):
    """Every listing eBay lists as eligible, deepest margin-safe depth, up to the GROWTH dial's
    daily cap less what the journal shows already sent today. Owner, 2026-11-08: auto, 5 a day,
    10% at most (charter GROWTH and offer_max_pct). A freeze still wins."""
    dial, _ = charter.dial("GROWTH")
    if commit and dial != "auto":
        sys.exit(f"The charter's GROWTH dial reads {dial!r}: an offer needs the owner's yes.")
    sent = sent_today()
    room = max(0, (charter.daily_cap("GROWTH") or 0) - sent)
    by_id = {str(ls["itemId"]): ls for ls in listings}
    print(f"GROWTH dial {dial}, {sent} sent today, room for {room}.")
    rc = 0
    for e in eligible:
        ls = by_id.get(str(e.get("listingId")))
        if not ls:
            print(f"   {e.get('listingId')}: not in listings.json, skipped")
            continue
        if charter.frozen(ls["key"], "GROWTH"):
            print(f"   {ls['key']}: frozen, skipped")
            continue
        pct, rows = plan_for(ls)
        if pct == 0:
            print(f"   {ls['key']}: no depth keeps every option at the margin floor, skipped")
            continue
        if room <= 0:
            print(f"   {ls['key']}: {pct}% would clear, but today's cap is used")
            continue
        print(f"   {ls['key']}: {pct}% off")
        if commit:
            rc |= send_and_log(tok, ls, pct, rows)
            room -= 1
    if not commit:
        print("DRY RUN. Nothing sent. --eligible --commit sends them.")
    return rc


def selftest():
    """The rules an offer must pass, pinned with fixtures. No call leaves this computer."""
    import contextlib
    import io
    import unittest.mock as um
    import tickets
    me = sys.modules[__name__]
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    def quiet(fn, *a, **k):
        """(result or 'exit', what it printed)"""
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            try:
                r = fn(*a, **k)
            except SystemExit as e:
                r = ("exit", e.code)
        return r, buf.getvalue()

    rich = {"key": "fixture-rich", "itemId": "111", "promotedPct": 0.02, "cat": None,
            "tiers": [{"tier": "Single", "price": 40.0, "cost": 8.0}]}
    thin = {"key": "fixture-thin", "itemId": "222", "promotedPct": 0.12, "cat": None,
            "tiers": [{"tier": "Single", "price": 10.0, "cost": 9.5}]}
    two = {"key": "fixture-two", "itemId": "333", "promotedPct": 0.02, "cat": None,
           "tiers": [{"tier": "A", "price": 40.0, "cost": 8.0}, {"tier": "B", "price": 12.0, "cost": 7.0}]}
    # The fixtures test the logic, so the owner's three numbers are pinned here as they stood on
    # 2026-11-10 (6% floor, 10% ceiling, 13.5% tax): a charter change must not break this test.
    for name, value in (("MARGIN_FLOOR", 0.06), ("OFFER_MAX", 0.10), ("BUYER_TAX", 0.135)):
        pin = um.patch.object(W, name, value)
        pin.start()
    try:
        return _selftest_body(want, quiet, rich, thin, two, me, tickets, um, lambda: ok)
    finally:
        um.patch.stopall()


def _selftest_body(want, quiet, rich, thin, two, me, tickets, um, result):
    cap = int(W.OFFER_MAX * 100)
    pct, rows = plan_for(rich)
    want("the depth offered never passes the owner's ceiling, and every option keeps the margin floor",
         0 < pct <= cap and all(r["margin"] >= W.MARGIN_FLOOR for r in rows))
    want("a listing with no room gets no offer", plan_for(thin)[0] == 0)
    want("one thin option holds the whole listing back", plan_for(two)[0] < plan_for(rich)[0]
         and all(r["margin"] >= W.MARGIN_FLOOR for r in plan_for(two)[1]))
    want("a depth over the ceiling is refused", quiet(plan_for, rich, cap + 1)[0][0] == "exit")
    want("a named depth that breaks the floor on any option is refused",
         quiet(plan_for, thin, 1)[0][0] == "exit")

    sent = []

    class Ans:
        status_code, text = 200, "ok"
    with um.patch.object(requests, "post", lambda url, **k: sent.append((url, json.loads(k["data"]))) or Ans()):
        send_offer("t", 111, 7.0, "m")
    body = sent[0][1]
    want("one call is one offer: no counteroffer, one unit, 2 days, the depth as a whole number",
         body["allowCounterOffer"] is False and body["offeredItems"] == [
             {"listingId": "111", "discountPercentage": "7", "quantity": 1}]
         and body["offerDuration"] == {"unit": "DAY", "value": 2} and "auto" not in json.dumps(body).lower())

    def eligible_run(dial="auto", sent_n=0, cap_n=5, frozen=(), commit=True, items=("111", "999", "222")):
        calls = []
        with um.patch.object(charter, "dial", lambda k: (dial, {})), \
                um.patch.object(charter, "daily_cap", lambda k: cap_n), \
                um.patch.object(charter, "frozen", lambda key, cls: key in frozen), \
                um.patch.object(me, "sent_today", lambda: sent_n), \
                um.patch.object(me, "send_and_log", lambda tok, ls, pct, rows: calls.append(ls["key"]) or 0):
            r, out = quiet(send_eligible, "t", [rich, thin], [{"listingId": i} for i in items], commit)
        return r, calls, out
    r, calls, out = eligible_run()
    want("the eligible run sends only listings on file that have room, and skips the rest",
         calls == ["fixture-rich"] and "not in listings.json" in out and "no depth keeps" in out)
    want("a dry run sends nothing", eligible_run(commit=False)[1] == [])
    want("a dial that is not auto stops the eligible run before any send",
         eligible_run(dial="ask")[0][0] == "exit" and eligible_run(dial="ask")[1] == [])
    want("a frozen listing is skipped", eligible_run(frozen=("fixture-rich",))[1] == [])
    want("the day's cap counts what was already sent", eligible_run(sent_n=5)[1] == []
         and eligible_run(sent_n=4)[1] == ["fixture-rich"])

    def one(cap_n=5, sent_n=0, allowed=(True, "an approved card covers it", {"id": "c1"})):
        asked = []
        with um.patch.object(charter, "daily_cap", lambda k: cap_n), um.patch.object(me, "sent_today", lambda: sent_n), \
                um.patch.object(tickets, "allowed", lambda kind, key, **f: asked.append((kind, key, f)) or allowed):
            return may_send_one(rich, 7), asked
    got, asked = one()
    want("one named offer asks the charter for exactly this listing and depth",
         got[0] is True and asked == [("GROWTH", "fixture-rich", {"pct": 7, "itemId": "111"})])
    want("one named offer is refused when the day's cap is used, before the charter is asked",
         one(sent_n=5)[0][0] is False and one(sent_n=5)[1] == [])
    want("a refusal from the charter (an ask dial, a freeze) stops it",
         one(allowed=(False, "needs the owner's yes", None))[0][0] is False)

    def cli(args, elig, gate=(True, "ok", {"id": "c1"})):
        calls, redeemed = [], []
        with um.patch.object(sys, "argv", ["watchers_send.py", *args]), \
                um.patch.object(L, "mint_access_token", lambda: "t"), um.patch.object(L, "env_name", lambda: "test"), \
                um.patch.object(W, "load_listings", lambda: [rich, thin]), \
                um.patch.object(me, "find_eligible", lambda tok: [{"listingId": i} for i in elig]), \
                um.patch.object(me, "may_send_one", lambda ls, pct: gate), \
                um.patch.object(tickets, "redeem", lambda cid: redeemed.append(cid)), \
                um.patch.object(me, "send_and_log", lambda tok, ls, pct, rows: calls.append((ls["key"], pct)) or 0):
            r, out = quiet(main)
        return r, calls, redeemed, out
    r, calls, _, out = cli(["fixture-rich", "--commit"], elig=[])
    want("a listing eBay does not list as eligible is never sent, even with --commit",
         r == 1 and calls == [] and "NOT SENDABLE" in out)
    r, calls, _, _ = cli(["fixture-rich"], elig=["111"])
    want("without --commit nothing is sent", r == 0 and calls == [])
    r, calls, redeemed, _ = cli(["fixture-rich", "--commit"], elig=["111"])
    want("an eligible listing the charter allows is sent once and its card is used up",
         r == 0 and len(calls) == 1 and redeemed == ["c1"])
    r, calls, _, out = cli(["fixture-rich", "--commit"], elig=["111"], gate=(False, "FROZEN", None))
    want("an eligible listing the charter refuses is not sent", r == 1 and calls == [] and "NOT SENT" in out)
    want("a name that matches no listing stops, it never falls back to another",
         cli(["no-such-listing", "--commit"], elig=["111"])[0][0] == "exit")
    return result()


if __name__ == "__main__":
    if "--selftest" in sys.argv[1:]:
        sys.exit(0 if selftest() else 1)
    sys.exit(main())
