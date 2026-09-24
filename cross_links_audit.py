#!/usr/bin/env python3
"""cross_links_audit.py - which LIVE listings actually carry a cross-link block.

READ-ONLY. Writes nothing, revises nothing.

    python cross_links_audit.py            # full table
    python cross_links_audit.py --next     # just the next key to inject, or nothing

EXIT CODES:
    0  every live listing already carries a block, nothing to do
   10  at least one listing is missing its block
    1  could NOT be determined

WHY THIS EXISTS. The injection state used to live in a hand-maintained
"Injected?" column in docs/marketing/cross_links.md. Two things were wrong with
that. It went stale (it still lists beach-dry-set-v3, ENDED and replaced by v4
on 2026-08-02, and it is missing every kit added since: beach-dry-set-v4,
surf-changing-mat-kit, ski-snowboard-travel-kit, fishing-tool-kit). And
cross_links.py REGENERATES that file from listings.json with no Injected column
at all and no read of the previous contents, so anything that ran the generator
to refresh the table would silently destroy the tracking it was trying to read.

So this asks the LIVE listing instead. cross_links_apply.py wraps every block in
<!--wb8-xlink-start--> / <!--wb8-xlink-end-->, which makes the description itself
authoritative. Same principle as verify.py against prices and video_audit.py
against videos: trust the live resource, never the prose.

A listing whose description cannot be READ prints UNKNOWN and forces exit 1. It
must never be reported as "missing", because that would send a revise at a
listing that may already be fine.
"""
import json
import sys
from pathlib import Path

import list as L

ROOT = Path(__file__).parent
START = "<!--wb8-xlink-start-->"
BLOCK_DIR = ROOT / "docs" / "marketing" / "cross_link_blocks"

# pro-dive was held back during the live CVR window. Aug-4 has passed, so it is
# no longer automatically excluded, but it stays LAST so it is never the first
# thing a scheduled run proposes touching.
LAST = "pro-dive-kit"


def fetch_description(lst, token):
    """Live description for a listing, or None if it could not be read."""
    group_key = lst.get("groupKey") or ""
    if group_key:
        ok, grp = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{group_key}", token)
        if not ok or not isinstance(grp, dict):
            return None
        return grp.get("description") or ""
    offer_id = lst["tiers"][0]["offers"][0]
    ok, off = L.api("GET", f"/sell/inventory/v1/offer/{offer_id}", token)
    if not ok or not isinstance(off, dict):
        return None
    return off.get("listingDescription") or ""


def main():
    only_next = "--next" in sys.argv[1:]
    data = json.loads((ROOT / "listings.json").read_text(encoding="utf-8"))
    listings = data["listings"]
    token = L.mint_access_token()

    rows, unknown, missing = [], 0, []
    for lst in listings:
        desc = fetch_description(lst, token)
        if desc is None:
            rows.append((lst["key"], "UNKNOWN", "description could not be read"))
            unknown += 1
            continue
        has_block = START in desc
        has_source = (BLOCK_DIR / f"{lst['key']}.html").exists()
        if has_block:
            rows.append((lst["key"], "has block", ""))
        elif not has_source:
            rows.append((lst["key"], "no block", "no generated block, run cross_links.py"))
        else:
            rows.append((lst["key"], "no block", "ready to inject"))
            missing.append(lst["key"])

    missing.sort(key=lambda k: (k == LAST, k))
    # The owner's freezes (charter.json) hold a listing's copy, and a cross-link block IS copy. So a
    # frozen listing is named as held, never proposed. An unreadable charter proposes nothing.
    import charter
    try:
        held = {k: charter.frozen(k, "COPY") for k in missing}
    except charter.CharterError as e:
        print(f"The charter could not be read ({e}). Not proposing anything.")
        return 1
    held = {k: fz["until"] for k, fz in held.items() if fz}
    missing = [k for k in missing if k not in held]

    if only_next:
        if unknown:
            print("UNKNOWN state on at least one listing. Not proposing anything.")
            return 1
        print(missing[0] if missing else "")
        return 10 if missing else 0

    print(f"ENV {L.env_name()}   cross-link block audit (live descriptions)")
    for key, state, note in rows:
        print(f"  {state:<10} {key:<26} {note}")
    print()
    if unknown:
        print(f"{unknown} listing(s) UNKNOWN. Exit 1: state could not be determined,")
        print("which is NOT the same as 'no block'. Do not revise off this run.")
        return 1
    if held:
        print(f"{len(held)} held by the owner's freeze (copy): "
              + ", ".join(f"{k} until {u}" for k, u in held.items()))
    if not missing:
        print("Nothing to propose: every live listing carries a cross-link block"
              + (" or is frozen." if held else "."))
        return 0
    print(f"{len(missing)} missing. Next: {missing[0]}")
    print(f"   dry-run:  python cross_links_apply.py {missing[0]}")
    print(f"   commit :  python cross_links_apply.py {missing[0]} --commit")
    print("Revising a live description is a public change: ONE listing at a time")
    print("(rehab velocity), and confirm before --commit.")
    return 10


if __name__ == "__main__":
    sys.exit(main())
