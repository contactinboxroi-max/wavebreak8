#!/usr/bin/env python3
"""ad_rate.py - change one live listing's promoted ad rate, under the owner's approved PROMO card.

WHY IT EXISTS (owner "Yes 1 to 7 plus drafts", 2026-10-24, idea 1). eBay's own suggested rate, read
that day through its Recommendation API, was 12% to 17% for every live listing, while 44 sat at 2%
and drew 1 click from 5,152 ad showings (2026-10-13 to 10-21). The owner approved moving the 2%
listings that still net $1.00 at 12% for a buyer at the highest US tax, at most 2 a day (the PROMO
daily_cap in autonomy.CLASSES). promoted_apply.py only adds ads and promoted_bid_ab.py is the closed
A/B, so a single rate change had no tool: the pro-dive change of the same morning was done by hand.

One change, in order: an approved, unexpired PROMO card for exactly {listing, bid}
(tickets.allowed), the kill switch, the day's PROMO budget, the live rate read first, eBay's bulk
bid endpoint, a GET that must read the new rate back, listings.json and the product file synced,
the journal (with the undo command and a 28-day impressions baseline), then the card used up.

`due` applies the approved cards whose planned day has come, oldest day first, up to the day's
budget. listing_events.py sync calls it, so the daily operator carries a planned move on its day.

    python ad_rate.py <key> <pct>             # dry run: live rate, new rate, worst-case net both ways
    python ad_rate.py <key> <pct> --commit
    python ad_rate.py due [--commit]
    python ad_rate.py due --commit --now "<the owner's words>"   # every approved card today, no cap
    python ad_rate.py --selftest              # offline
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent


def _row(key):
    rows = json.loads((HERE / "listings.json").read_text(encoding="utf-8"))["listings"]
    return next((r for r in rows if r["key"] == key), None)


def _ads(token):
    """{listingId: ad} for the campaign. Raises rather than exiting, so one failed read inside
    listing_events.sync is reported as a failed follow-up instead of stopping the others."""
    import list as L
    import promoted_bid_ab as P
    ok, r = L.api("GET", f"/sell/marketing/v1/ad_campaign/{P.CAMPAIGN}/ad?limit=500", token)
    if not ok:
        raise RuntimeError(f"could not read the ads in campaign {P.CAMPAIGN}")
    return {str(a["listingId"]): a for a in (r.get("ads") or []) if a.get("listingId")}


def _net(row, pct):
    """'$net at $price' for the thinnest option, for a buyer at the highest US tax."""
    import promoted_bid_ab as P
    price, net, _, _ = P.net_at(row, pct / 100)
    return f"${net:.2f} at ${price:.2f}"


def budget():
    """PROMO changes still allowed today (autonomy.CLASSES daily_cap, counted off the journal)."""
    import autonomy
    import journal
    return autonomy.CLASSES["PROMO"]["daily_cap"] - journal.spent_today("PROMO")


def apply(key, pct, commit=False, pace=None):
    """[plain lines]. Dry run unless commit. `pace` is the owner's own words asking for the approved
    changes faster than the daily cap (owner 2026-10-25: "Can it be done faster than 2 a day? If so
    do it"): the cap is skipped and the words are journalled with the change."""
    import autonomy
    import list as L
    import promoted_bid_ab as P
    import tickets
    row = _row(key)
    if not row:
        return [f"{key}: not a live listing in listings.json; nothing changed."]
    iid = str(row["itemId"])
    pct = round(float(pct), 1)
    token = L.mint_access_token()
    live = (_ads(token).get(iid) or {}).get("bidPercentage")
    if live is None:
        return [f"{key}: no ad in campaign {P.CAMPAIGN}; nothing changed (promoted_apply.py adds one)."]
    old = round(float(live), 1)
    head = f"{key} {iid}: ad {old:g}% -> {pct:g}%, worst case {_net(row, old)} -> {_net(row, pct)}"
    if old == pct:
        return [f"{key}: already at {pct:g}% on eBay; nothing changed."]
    if not commit:
        try:
            c = tickets.check("PROMO", key, listing=iid, bid=pct)
            return [f"DRY RUN {head}. Card {c['id']} covers it."]
        except tickets.TicketError as e:
            return [f"DRY RUN {head}. {e}"]
    ok, why, card = tickets.allowed("PROMO", key, listing=iid, bid=pct)
    if not ok:
        return [f"{key}: not changed. {why}"]
    halted, reason = autonomy.stopped()
    if halted:
        return [f"{key}: not changed, the kill switch is on: {reason}"]
    if budget() <= 0 and not pace:
        return [f"{key}: not changed, today's PROMO budget is used up; card {card['id']} waits."]
    import metrics
    base, _ = metrics.snapshot(iid, days=28, token=token)
    ok, resp = L.api("POST", f"/sell/marketing/v1/ad_campaign/{P.CAMPAIGN}"
                     "/bulk_update_ads_bid_by_listing_id", token,
                     {"requests": [{"listingId": iid, "bidPercentage": f"{pct:.1f}"}]})
    codes = [r.get("statusCode") for r in (resp or {}).get("responses", [])] if ok else []
    if not (codes and all(c == 200 for c in codes)):
        return [f"{key}: eBay refused the change ({json.dumps(resp)[:200]}); card {card['id']} unused."]
    after = (_ads(token).get(iid) or {}).get("bidPercentage")
    if after is None or round(float(after), 1) != pct:
        return [f"{key}: eBay answered 200 but reads {after}% back, not {pct:g}%. Look in Seller Hub "
                f"before anything else; card {card['id']} left unused."]
    P.sync_registry(f"{pct:.1f}", keys=[key])
    import journal
    journal.record("PROMO", key, f"ad rate {old:g} -> {pct:g}",
                   f"owner '{card.get('quote')}', card {card['id']}" + (f"; pace, owner '{pace}'" if pace else ""),
                   f"python ad_rate.py {key} {old:g} --commit (needs a new yes)",
                   before={"bid": f"{old:.1f}"}, after={"bid": f"{pct:.1f}"},
                   metric="impressions", window_days=28, play="PROMO/bid-up", baseline=base)
    tickets.redeem(card["id"])
    return [f"Set {head}. Read back {after}% on eBay; card {card['id']} used."]


def pick(cards, today, room, kind="PROMO"):
    """The approved cards of `kind` whose planned day has come, oldest day first, at most `room`.
    price_set.py uses it for PRICING."""
    ready = [c for c in cards if c["kind"] == kind and c["state"] == "approved"
             and c.get("day", c["date"]) <= today]
    return sorted(ready, key=lambda c: (c.get("day", c["date"]), c["date"]))[:max(room, 0)]


def due(commit=False, pace=None):
    """Apply (or, without commit, list) the approved PROMO cards whose day has come. [lines]
    With `pace` (the owner's words), every approved card goes now, whatever its day, uncapped."""
    import clock
    import tickets
    today = "9999-12-31" if pace else clock.today()[0].isoformat()
    room = 999 if pace else budget()
    out = []
    for c in pick(tickets.cards(), today, room if commit else 999):
        f = c["fields"]
        out += apply(c["key"], f["bid"], commit, pace) if commit else \
            [f"Ad change due: {c['key']} to {f['bid']:g}% (card {c['id']}, day {c.get('day', c['date'])})."]
    return out


def selftest():
    ok = True
    cards = [
        {"id": "a", "kind": "PROMO", "state": "approved", "date": "2026-10-24", "day": "2026-10-26"},
        {"id": "b", "kind": "PROMO", "state": "approved", "date": "2026-10-24", "day": "2026-10-25"},
        {"id": "c", "kind": "PROMO", "state": "approved", "date": "2026-10-24"},
        {"id": "d", "kind": "PROMO", "state": "proposed", "date": "2026-10-24"},
        {"id": "e", "kind": "PRICING", "state": "approved", "date": "2026-10-24"},
        {"id": "f", "kind": "PROMO", "state": "redeemed", "date": "2026-10-24"},
    ]
    for label, got, want in (
        ("only approved PROMO cards whose day has come, oldest day first",
         [c["id"] for c in pick(cards, "2026-10-25", 5)], ["c", "b"]),
        ("the day's budget caps the count", [c["id"] for c in pick(cards, "2026-10-26", 2)], ["c", "b"]),
        ("a later day waits", [c["id"] for c in pick(cards, "2026-10-24", 5)], ["c"]),
        ("no budget, nothing", pick(cards, "2026-10-30", 0), []),
    ):
        good = got == want
        ok = ok and good
        print(f"  {label}: {'OK' if good else f'FAIL {got}'}")
    return ok


def main():
    a = sys.argv[1:]
    if "--selftest" in a:
        return 0 if selftest() else 1
    commit = "--commit" in a
    a = [x for x in a if x != "--commit"]
    pace = a[a.index("--now") + 1] if "--now" in a and a.index("--now") + 1 < len(a) else None
    if "--now" in a and not pace:
        print("--now needs the owner's own words asking for the faster pace")
        return 2
    a = [x for x in a if x not in ("--now", pace)]
    if a[:1] == ["due"]:
        lines = due(commit, pace)
    elif len(a) == 2:
        lines = apply(a[0], a[1], commit)
    else:
        print(__doc__)
        return 2
    print("\n".join(lines) or "Nothing due.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
