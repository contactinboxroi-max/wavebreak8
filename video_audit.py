#!/usr/bin/env python3
"""video_audit.py - which tracked listings actually carry a LIVE video right now.

WHY THIS EXISTS. Video attach is a Seller Hub web-UI action (Trading ReviseItem
refuses Inventory-API listings, see video_upload.py attach()), so nothing in this
repo can confirm an attach happened. Worse, eBay moderation has STRIPPED videos
after the fact: three hybrid videos that reused a scraped supplier motion clip were
live at attach on 2026-07-27 and gone ~24h later. So "attached" and "carrying a
video today" are different facts, and only GetItem answers the second one.

Read-only. Safe to run any time.

    python video_audit.py
"""
import json
import sys
import time
from pathlib import Path

import list as L
from active_listings import trading, tag

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

HERE = Path(__file__).parent


RECHECK_WAIT = 4   # seconds before re-querying a listing that reported no video


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def get_video(item_id, token):
    """(Ack, videoId or None) for one listing."""
    xml = trading("GetItem", token,
                  f"<ItemID>{item_id}</ItemID><DetailLevel>ReturnAll</DetailLevel>")
    return tag(xml, "Ack"), tag(xml, "VideoID")


def main():
    listings = load("listings.json")
    rows = listings["listings"] if isinstance(listings, dict) else listings

    # JOIN ON itemId, NEVER ON KEY. video_ids.json keys are short (adventure_drybag),
    # listings.json keys are long (adventure-drybag-kit). Matching on key makes every
    # listing look like it has nothing staged, which turns a real detach into noise.
    try:
        raw = load(Path("product data") / "video_ids.json")
    except (OSError, ValueError):
        raw = {}
    staged = {str(v["itemId"]): v for v in raw.values()
              if isinstance(v, dict) and v.get("itemId")}

    token = L.mint_access_token()
    print(f"ENV {L.env_name()}\n")

    have, missing, flaky = [], [], []
    for r in rows:
        item = str(r.get("itemId") or "")
        key = r.get("key") or item
        if not item:
            continue
        ack, vid = get_video(item, token)
        s = staged.get(item) or {}
        want = s.get("videoId")

        # CONFIRM A MISS BEFORE BELIEVING IT. On 2026-08-02 two GetItem calls returned no
        # VideoDetails for adventure-drybag-kit while the video was in fact on the listing
        # (later calls returned it, and the owner had not re-attached anything that day).
        # A single miss produced a false "the listing lost its video" report and a wrong
        # write-up. So a miss is now re-queried, and only a miss that survives the re-query
        # is reported as missing.
        recheck = None
        if not vid and want:
            time.sleep(RECHECK_WAIT)
            _, recheck = get_video(item, token)
            if recheck:
                vid = recheck
                flaky.append(item)

        if vid:
            flag = ""
            if want and want != vid:
                flag = f"  !! registry says {want}, LIVE video is a DIFFERENT id"
            elif not want:
                flag = "  !! attached on eBay but NOT in video_ids.json"
            if item in flaky:
                flag += "  (first GetItem returned NO video, re-query found it)"
            have.append(item)
            print(f"  VIDEO  {item}  {key:<26} {vid}{flag}")
        else:
            missing.append((item, key, want, s.get("status")))
            # A registry entry claiming attached=true while GetItem returns nothing is the
            # dangerous case: the video is off the listing and nothing told you.
            if want and s.get("attached"):
                extra = (f"  !! registry claims ATTACHED ({want}) but the listing has NO video")
            elif want:
                extra = f"  staged {want}, status {s.get('status')}, not attached"
            else:
                extra = "  nothing built"
            print(f"  none   {item}  {key:<26} (Ack={ack}){extra}")

    print(f"\n{len(have)} of {len(have)+len(missing)} tracked listings carry a LIVE video.")
    if flaky:
        print(f"FLAKY READS ({len(flaky)}): {flaky}")
        print("  GetItem said no video, then said video seconds later, nothing changed in "
              "between.\n  This is why a single miss is not reported as a detach. If it "
              "keeps happening,\n  raise RECHECK_WAIT rather than trusting the first read.")
    if missing:
        print("NO VIDEO:")
        for item, key, want, st in missing:
            if want:
                print(f"  - {item}  {key}  videoId {want} exists in the library "
                      f"(status {st}), re-attach in Seller Hub, nothing to rebuild")
            else:
                print(f"  - {item}  {key}  nothing built")


if __name__ == "__main__":
    main()
