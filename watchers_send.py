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
        print("Cadence guard (rehab): at most 2 to 3 growth actions store-wide per day.")
        return 0

    return send_and_log(tok, ls, pct, rows)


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
    today, _ = clock.today_str()
    sent = sum(1 for e in journal.actions() if e.get("class") == "GROWTH" and e.get("date") == today)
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


if __name__ == "__main__":
    sys.exit(main())
