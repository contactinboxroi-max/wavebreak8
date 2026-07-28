#!/usr/bin/env python3
"""end_untracked.py - end pre-rehab Path-1 single-item listings that the project
does not track, cannot source, and that do not sell.

OWNER RUNS --commit. Ending a listing is irreversible: the ItemID is gone, its
watchers are gone, and its sales history no longer accrues to a live listing.

WHY (audit 2026-07-29, python coverage_audit.py):
  22 active on eBay, 14 tracked in listings.json, 8 untracked.
  * 7 of the 8 sold NOTHING in 270 days.
  * 8 of the 8 have NO supplier map in fulfillment.json. A sale cannot be
    sourced from the documented order flow.
  * The ONE unit that did sell (neck fan 156815585795) became a seller-cancel
    NEGATIVE that still drags feedback to 85.7% and does not age out until
    ~2027-01. That is exactly the failure mode of selling what you cannot
    source, on a 2-day handling time.
  * All 8 are Path-1 (US-warehouse single-item arbitrage), declared DEAD in
    docs/strategy.md 2026-07-20. Ending them matches the declared strategy.
  * The bottom 4 are Snorkel Care Kit components listed separately, competing
    with the bundle they are supposed to feed.

The 226 units of "stated stock" across these listings are a number typed into
eBay, not inventory. Nothing backs them.

CADENCE: rehab account. CLAUDE.md caps deliberate listing actions at 2-3 per
day, so this refuses to end more than MAX_PER_RUN in one go. Run it across
several days.

    python end_untracked.py                      # dry-run, default group
    python end_untracked.py --group components   # the 4 kit-cannibalising ones
    python end_untracked.py --group path1        # the 4 watched Path-1 singles
    python end_untracked.py --items 158083640902,158084945421
    python end_untracked.py --group components --commit    # OWNER
"""
import re
import sys

import list as L
import active_listings as A

# Two legacy titles carry an en dash (U+2013), which the default Windows cp1252
# console cannot encode -> UnicodeEncodeError mid-listing. Never let a print
# encoding fault abort a script that is about to end live listings.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

MAX_PER_RUN = 3
ENDING_REASON = "NotAvailable"

# Grouped so the owner can act on the clear-cut ones without touching the
# judgement calls in the same breath.
GROUPS = {
    # Zero watchers, zero sales, and they cannibalise Snorkel Care Kit
    # (158086617150), which bundles these exact components. Clear-cut.
    "components": {
        "158083640902": "Anti-Fog Spray for Swim Goggles",
        "158083681968": "Floating Hand Grip for GoPro",
        "158084902763": "Silicone Snorkel Mouthpiece Replacement",
        "158084945421": "Snorkel Keeper Clip Silicone",
    },
    # Path-1 singles. These carry watchers (24 between them), so ending them
    # is a real trade: you lose warm buyers. But none can be sourced, and
    # Path-1 is dead. Alternative to ending: map them into fulfillment.json
    # with a real landed cost and bring them into listings.json.
    "path1": {
        "157162832377": "Polarized Sports Sunglasses UV400 (9 watchers)",
        "156815585795": "Portable USB Rechargeable Neck Fan (7 watchers)",
        "156814109229": "Peshtemal Turkish Cotton Beach Towel (7 watchers)",
        "157166964484": "Quick Dry Microfiber Towel (1 watcher)",
    },
}
DEFAULT_GROUP = "components"


def tagval(name, s):
    m = re.search(f"<{name}(?:\\s[^>]*)?>(.*?)</{name}>", s, re.S)
    return m.group(1) if m else ""


def opt(argv, name):
    if name in argv:
        try:
            return argv[argv.index(name) + 1]
        except IndexError:
            sys.exit(f"{name} needs a value")
    return None


def confirm_state(token, item_id):
    """Re-read the listing live. Never end on stale local belief."""
    xml = A.trading("GetItem", token, f"<ItemID>{item_id}</ItemID>"
                                      "<IncludeWatchCount>true</IncludeWatchCount>")
    if tagval("Ack", xml) not in ("Success", "Warning"):
        return None
    wc = tagval("WatchCount", xml)
    return {
        "title": tagval("Title", xml),
        "status": tagval("ListingStatus", xml),
        "watchers": int(wc) if wc.isdigit() else 0,
    }


def end_item(token, item_id):
    xml = A.trading("EndFixedPriceItem", token,
                    f"<ItemID>{item_id}</ItemID>"
                    f"<EndingReason>{ENDING_REASON}</EndingReason>")
    ack = tagval("Ack", xml)
    if ack in ("Success", "Warning"):
        return True, tagval("EndTime", xml) or "ended"
    return False, (tagval("LongMessage", xml) or tagval("ShortMessage", xml)
                   or xml[:300])


def main():
    argv = sys.argv[1:]
    commit = "--commit" in argv
    group = opt(argv, "--group") or DEFAULT_GROUP
    items_arg = opt(argv, "--items")

    if items_arg:
        targets = {i.strip(): "(explicit)" for i in items_arg.split(",") if i.strip()}
    else:
        if group not in GROUPS:
            sys.exit(f"unknown group {group!r}. choose: {', '.join(GROUPS)}")
        targets = dict(GROUPS[group])

    if len(targets) > MAX_PER_RUN and commit:
        sys.exit(f"REFUSING: {len(targets)} listings in one run, cadence cap is "
                 f"{MAX_PER_RUN}/day on a rehab account.\n"
                 f"Split it: python end_untracked.py --items "
                 f"{','.join(list(targets)[:MAX_PER_RUN])} --commit")

    token = L.mint_access_token()
    print(f"ENV {L.env_name()}   mode={'COMMIT (IRREVERSIBLE)' if commit else 'DRY-RUN'}"
          f"   group={group if not items_arg else 'explicit'}\n")

    live = []
    for iid, label in targets.items():
        st = confirm_state(token, iid)
        if st is None:
            print(f"  {iid}  GetItem FAILED, skipping")
            continue
        if st["status"] != "Active":
            print(f"  {iid}  already {st['status']}, skipping")
            continue
        print(f"  {iid}  {st['watchers']:>2} watchers  {st['title'][:52]}")
        live.append(iid)

    if not live:
        print("\nNothing active to end.")
        return

    lost = 0
    for iid in live:
        st = confirm_state(token, iid)
        lost += st["watchers"] if st else 0

    if not commit:
        print(f"\nDRY-RUN. Nothing ended. {len(live)} listing(s) would end, "
              f"losing {lost} watcher(s).")
        print(f"Ending reason sent to eBay: {ENDING_REASON}.")
        print("\nIRREVERSIBLE. ItemID, watchers and the listing's search history are")
        print("gone for good. Relisting starts from zero. OWNER runs --commit.")
        return

    print(f"\nENDING {len(live)} listing(s). Irreversible.")
    for iid in live:
        ok, detail = end_item(token, iid)
        print(f"  {iid}  {'ENDED' if ok else 'FAILED'}  {detail}")

    print("\nAfter ending: nothing else in this project references these ItemIDs,")
    print("so no listings.json / fulfillment.json edit is needed. Re-run")
    print("python coverage_audit.py to confirm the new active count.")


if __name__ == "__main__":
    main()
