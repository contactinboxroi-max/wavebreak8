#!/usr/bin/env python3
"""end_listing.py - end ONE Inventory-API listing by withdrawing its offer.

WHY THIS EXISTS. end_untracked.py ends PRE-REHAB listings through Trading
EndFixedPriceItem, which is the wrong path for anything built after the migration:
Trading refuses Inventory-API listings (the same reason ReviseItem does), so the only
way to end a modern kit is to WITHDRAW ITS OFFER. Every prior end in this repo was done
inline inside a v2/v3/v4 replacement script, so there was no standalone tool for
"just end this one" until the kayak seat needed it.

ENDING IS IRREVERSIBLE. The ItemID is gone, its watchers are gone, and its sales history
stops accruing to a live listing. Dry-run by default; --commit is the live step.

DO NOT RUN unpromote.py AFTER THIS. Ending a listing AUTO-REMOVES its ad, confirmed twice
in this repo (the towels 2026-08-02, campaign 20 -> 18). Running unpromote.py on an ended
listing is not merely redundant: it once silently fell through to the DEFAULT_ITEM and
would have deleted the NECK FAN's ad instead. See CLAUDE.md.

    python end_listing.py kayak-seat-kit            # dry run
    python end_listing.py kayak-seat-kit --commit   # LIVE, irreversible
    python end_listing.py <key> --dead-supplier --commit
        # the auto dial LISTING_END_DEAD_SUPPLIER, only when suppliers.dead_proof shows a part read
        # DEAD today or yesterday with no ALIVE backup; otherwise it refuses and the owner is asked.
        # Tested in `python suppliers.py --selftest`.
"""
import argparse
import sys
from pathlib import Path

import list as L
from active_listings import trading, tag

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

HERE = Path(__file__).parent
# GetItem reads 'Completed' once eBay has finished processing an end (fishing-tool-kit,
# 2026-10-20, no sale), so both mean ended.
ENDED = ("Ended", "Completed")


def resolve(key, listings):
    """A positional is a listings.json KEY. An unresolvable arg is a hard exit, never a
    fallback to some other listing: unpromote.py's near-miss on 2026-08-02 is the
    precedent, where a bad name silently targeted the neck fan instead."""
    row = listings.get(key)
    if row is None:
        sys.exit(f"Stopped: {key!r} is not a key in listings.json. Known keys:\n  "
                 + "\n  ".join(sorted(listings)))
    return row


def main():
    ap = argparse.ArgumentParser(description="End ONE Inventory-API listing")
    ap.add_argument("key", help="listings.json key, e.g. kayak-seat-kit")
    ap.add_argument("--commit", action="store_true", help="actually end it. IRREVERSIBLE.")
    ap.add_argument("--reason", help="why it ended, recorded in its product file")
    ap.add_argument("--dead-supplier", action="store_true",
                    help="the reason is a dead supplier with no backup (charter dial "
                         "LISTING_END_DEAD_SUPPLIER); otherwise the LISTING dial decides")
    a = ap.parse_args()

    data = __import__("json").loads((HERE / "listings.json").read_text(encoding="utf-8"))
    listings = {r["key"]: r for r in data["listings"]}
    row = resolve(a.key, listings)

    item_id = str(row["itemId"])
    offers = [o for t in row.get("tiers", []) for o in t.get("offers", [])]
    group = row.get("groupKey")
    if len(offers) != 1 and not group:
        sys.exit(f"Stopped: {a.key} has {len(offers)} offers ({offers}) and no groupKey, so "
                 f"there is no one call that ends the whole listing.")
    # A multi-variation listing ends as ONE call on its group, never offer by offer (a partial
    # withdraw would leave a listing with some options gone).
    withdraw = ("/sell/inventory/v1/offer/withdraw_by_inventory_item_group",
                {"inventoryItemGroupKey": group, "marketplaceId": "EBAY_US"}) if len(offers) != 1 \
        else (f"/sell/inventory/v1/offer/{offers[0]}/withdraw", None)

    token = L.mint_access_token()

    # Re-read LIVE first. Never end on stale local belief.
    xml = trading("GetItem", token,
                  f"<ItemID>{item_id}</ItemID><IncludeWatchCount>true</IncludeWatchCount>")
    if tag(xml, "Ack") not in ("Success", "Warning"):
        sys.exit(f"GetItem failed for {item_id}: {tag(xml, 'LongMessage') or xml[:200]}")
    print(f"key      {a.key}")
    print(f"itemId   {item_id}")
    print(f"offers   {', '.join(map(str, offers))}" + (f"   group {group}" if len(offers) != 1 else ""))
    print(f"title    {tag(xml, 'Title')}")
    print(f"status   {tag(xml, 'ListingStatus')}   watchers {tag(xml, 'WatchCount') or 0}")

    if tag(xml, "ListingStatus") in ENDED:
        print("\nAlready ended. Nothing to do.")
        return

    # The dead-supplier dial is auto and an end cannot be undone, so the records must show it:
    # the flag alone never chooses the dial (suppliers.dead_proof, 2026-11-10).
    if a.dead_supplier:
        import suppliers
        proven, proof = suppliers.dead_proof(a.key)
        print(f"dead-supplier proof: {'YES' if proven else 'NO'}, {proof}")
        if not proven and a.commit:
            sys.exit("Not ended: the supplier records do not show a dead part with no backup, so the "
                     "dead-supplier dial does not apply. If the listing should still end, show the owner "
                     "why and run it without --dead-supplier (the LISTING dial asks for a yes).")

    if not a.commit:
        print(f"\nDRY RUN. Nothing sent. Would POST {withdraw[0]}"
              + (f" {withdraw[1]}" if withdraw[1] else "")
              + ", then re-read GetItem to confirm ListingStatus=Ended.")
        print("Its promoted ad is removed BY eBay as part of the end. Do NOT run "
              "unpromote.py afterwards.")
        return

    # The owner's charter decides (tickets.allowed): LISTING normally asks; a dead supplier with
    # no backup has its own dial (owner, 2026-10-01).
    import tickets
    kind = "LISTING_END_DEAD_SUPPLIER" if a.dead_supplier else "LISTING"
    allowed, why, card = tickets.allowed(kind, a.key, action="end", itemId=item_id)
    if not allowed:
        sys.exit(f"Not ended: {why}")
    print(f"allowed: {why}")

    ok, resp = L.api("POST", withdraw[0], token, withdraw[1])
    print(f"\nwithdraw {'OK' if ok else 'FAIL'}")
    if not ok:
        print(f"  {resp}")
        sys.exit("Withdraw rejected. Listing unchanged.")

    # A 2xx is not proof. Re-read the LISTING, not the offer.
    xml = trading("GetItem", token, f"<ItemID>{item_id}</ItemID>")
    status = tag(xml, "ListingStatus")
    print(f"verify: GetItem ListingStatus = {status!r}   EndTime {tag(xml, 'EndTime')!r}")
    tickets.redeem(card["id"])
    if status not in ENDED:
        sys.exit(f"WARN: offer withdrawn but the LISTING reads {status!r}, not Ended. "
                 f"Check Seller Hub before assuming this worked.")
    # Every follow-up (registry rows, volume discount, social posts, diary) in one step.
    import listing_events
    reason = a.reason or ("the supplier is dead and no backup exists" if a.dead_supplier else "ended")
    print("\nENDED. Follow-ups:")
    for line in listing_events.ended(a.key, reason):
        print(f"  {line}")


if __name__ == "__main__":
    main()
