#!/usr/bin/env python3
"""door_draft_stopper_reprice_apply.py - one live reprice, 2026-09-26: the under-door draft stopper
158343288196 (offer 277311055011) from $13.79 to $8.98.

WHY. The owner picked this listing as the single product to push toward 10 sales (the Hormozi
"one offer that beats the page" goal) and chose price over a 2-pack: a read of 96 eBay 2-pack
listings found 7 had ever sold. $8.98 is the lowest price seen selling in the double-roll lane
(batch_log 2026-09-26). At a 2% ad it nets $2.35 a sale for a buyer at the highest US tax,
$3.19 with none; volume pricing still clears its guard (3 units net $5.68 against $2.35 single).

PRICING dial reads 'ask', so --commit needs an approved card: tickets.py PRICING
door_draft_stopper_36in_black price=8.98. Only the price moves; cost, ad and title stay.

    python door_draft_stopper_reprice_apply.py            # dry-run: live price -> target
    python door_draft_stopper_reprice_apply.py --commit   # ticket check, PUT, GET-verify, registry
"""
import json
import sys
from pathlib import Path

import list as L

KEY = "door_draft_stopper_36in_black"
OFFER = "277311055011"
OLD, NEW = "13.79", "8.98"
READ_ONLY = ("offerId", "sku", "listing", "status")
REGISTRY = Path(__file__).with_name("listings.json")


def live_price(off):
    return off.get("pricingSummary", {}).get("price", {}).get("value")


def main():
    commit = "--commit" in sys.argv[1:]
    token = L.mint_access_token()
    print(f"ENV {L.env_name()}  mode={'COMMIT (LIVE)' if commit else 'DRY-RUN'}")
    ok, off = L.api("GET", f"/sell/inventory/v1/offer/{OFFER}", token)
    if not ok:
        sys.exit(f"Stopped: could not read offer {OFFER}")
    now = live_price(off)
    print(f"offer {OFFER} ({KEY}): live {now} -> {NEW}")
    if now == NEW:
        print("Already at the target. Nothing to do.")
        return
    if now != OLD:
        sys.exit(f"Stopped: live price {now} is not the {OLD} the card was shown against.")
    if not commit:
        print("(dry-run) nothing written")
        return

    import tickets
    try:
        card = tickets.check("PRICING", KEY, price=NEW)
    except tickets.TicketError as e:
        sys.exit(f"Stopped: {e}")

    for k in READ_ONLY:
        off.pop(k, None)
    off.setdefault("pricingSummary", {})["price"] = {"value": NEW, "currency": "USD"}
    ok, resp = L.api("PUT", f"/sell/inventory/v1/offer/{OFFER}", token, off)
    if not ok:
        sys.exit(f"Stopped: PUT refused, live price unchanged. {resp}")
    ok2, v = L.api("GET", f"/sell/inventory/v1/offer/{OFFER}", token)
    after = live_price(v) if ok2 else None
    print(f"PUT 200, live now {after}")
    if after != NEW:
        sys.exit("Stopped: the live price did not read back as sent. Registry NOT updated.")

    d = json.loads(REGISTRY.read_text(encoding="utf-8"))
    row = next(r for r in d["listings"] if r.get("key") == KEY)
    row["tiers"][0]["price"] = NEW
    row["_note"] += (f" REPRICED 2026-09-26 {OLD} -> {NEW} by door_draft_stopper_reprice_apply.py, "
                     f"card {card['id']}: the one-product push; nets $2.35 at the highest US tax.")
    REGISTRY.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tickets.redeem(card["id"])
    print(f"listings.json updated, card {card['id']} redeemed. Run verify.py.")


if __name__ == "__main__":
    main()
