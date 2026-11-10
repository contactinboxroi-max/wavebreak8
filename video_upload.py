#!/usr/bin/env python3
"""video_upload.py - upload a composed .mp4 to eBay and attach it to a LIVE listing.

Two-API flow (Inventory API has NO video field; video attaches only via Trading):
  1) POST {media}/commerce/media/v1_beta/video            create video resource -> videoId
  2) POST {media}/commerce/media/v1_beta/video/{id}/upload PUT the mp4 bytes
  3) GET  {media}/commerce/media/v1_beta/video/{id}        poll status until LIVE / BLOCKED
  4) Trading ReviseItem <VideoDetails><VideoID>            attach to the live ItemID

Media API create/upload uses the sell.inventory scope (already granted, see list.py
OAUTH_SCOPE). Attach uses the same user token via Trading (X-EBAY-API-IAF-TOKEN).

SAFE BY DEFAULT:
    python video_upload.py <job>            dry-run: print plan (mp4, size, ItemID), no network
    python video_upload.py <job> --stage    create video + upload bytes + poll (NOT attached, not buyer-visible)
    python video_upload.py <job> --commit    attach the staged videoId to the LIVE listing (OWNER runs this)
    python video_upload.py all --stage       stage every job in turn

Steps 1-3 (--stage) create a video resource but do NOT touch the live listing, so nothing
is buyer-visible yet. Step 4 (--commit) is the single live-revise step -> OWNER only.
Staged videoIds are cached in product data/video_ids.json so --commit reuses them (no
re-upload). eBay moderates video async AFTER attach; a stripped video leaves the listing
otherwise unchanged (gallery asset only -> price/offer untouched, verify.py stays IN SYNC).
"""
import json
import re
import sys
import time
from pathlib import Path

import requests

import list as L
from active_listings import trading, tag

MEDIA_HOST = {
    # eBay Media API lives on the apim.* host (not api.* / apiz.*).
    "sandbox":    "https://apim.sandbox.ebay.com",
    "production": "https://apim.ebay.com",
}

IMGDIR = Path(__file__).with_name("kit images")
STATE_PATH = Path(__file__).with_name("product data") / "video_ids.json"
LISTINGS_PATH = Path(__file__).with_name("listings.json")

# job -> composed mp4 + which listings.json listing it belongs to.
# (Cruise + Swim survived moderation; not re-uploaded here. These 6 are the rebuilt stills.)
VIDEO_MAP = {
    "pro_dive":     {"mp4": "pro_dive_branded.mp4", "key": "pro-dive-kit",     "title": "Pro Dive Kit"},
    "snorkel_care": {"mp4": "care_branded.mp4",     "key": "snorkel-care-kit", "title": "Snorkel Care Kit"},
    "kids":         {"mp4": "kids_branded.mp4",     "key": "kids-snorkel-set", "title": "Kids Snorkel Set"},
    "family":       {"mp4": "family_branded.mp4",   "key": "family-bundle",    "title": "Family Snorkel Bundle"},
    # NOTE: the old "beach" job pointed at beach-dry-set-v3, which was ENDED 2026-08-02.
    # It is removed rather than left to rot, because item_id_for() returns None for a key
    # that is no longer in listings.json and the failure would surface as a confusing
    # "no ItemID" rather than "you are aiming at a dead listing". The v3 MOTION video
    # beach_branded.mp4 must NOT be re-attached to v4 anyway: v3's third layer was a pink
    # card pouch and v4 ships a black PVC waist pack, so that footage shows a part that
    # does not ship. video_ids.json carries that entry as status ORPHANED.
    "beach_v4":     {"mp4": "beach4_branded.mp4",   "key": "beach-dry-set-v4", "title": "Beach Dry Set"},
    "dive_nav":     {"mp4": "dive_nav_branded.mp4", "key": "dive-nav-kit",     "title": "Dive Navigation Kit"},
    "dive_light":   {"mp4": "dive_light_branded.mp4", "key": "dive-light-kit", "title": "Dive Light Kit"},
    "kayak_deck_bag": {"mp4": "kayak_deck_bag_branded.mp4", "key": "kayak-deck-bag-kit", "title": "Kayak Deck Bag Kit"},
    # ADDED 2026-09-23 to REPLACE the July video a7d9860219f0ab8e2f606bd3ffff787e, which still
    # showed the old "2-20L" nesting sizes after the listing's copy and gallery were corrected.
    # Staging overwrites this key's videoId in video_ids.json; the attach is a deliberate
    # replace (video_attach.py --replace <old id>), never an automatic one.
    "adventure_drybag": {"mp4": "adventure_drybag_branded.mp4", "key": "adventure-drybag-kit",
                         "title": "Adventure Dry Bag Kit"},
    # ADDED 2026-10-01: the first mascot Reel on an eBay listing (owner "test on mop holder color
    # listing"). The owner-approved tall 1080x1920 Reel, kept in reels/ rather than kit images/.
    # REPLACED 2026-10-01 by its eBay copy (mop_grey_ebay: "Pick a colour" instead of "Link in bio").
    "mop_colors": {"mp4": "../reels/mop_grey_ebay_reel.mp4", "key": "mop-holder-6-colors",
                   "title": "Mop Holder White or Grey"},
    # ADDED 2026-10-01: the blue pliers Reel, approved by the owner after watching ("yes fishing pliers video").
    "pliers_colors": {"mp4": "../reels/pliers_blue_reel.mp4", "key": "fishing-pliers-colors",
                      "title": "Fishing Pliers Black or Blue"},
    # ADDED 2026-10-05: the travel underwear bag's eBay Reel, approved by the owner after watching ("Yes").
    "bag_yellow": {"mp4": "../reels/bag_yellow_reel.mp4", "key": "travel-underwear-bag-yellow",
                   "title": "Travel Underwear Bag Yellow"},
    # ADDED 2026-10-07: the cap carrier's photo-showcase Reel, uploaded as a test of that format
    # (owner: "upload it as a test for wether a photo showcase video performs well").
    "cap_black": {"mp4": "../reels/cap_black_reel.mp4", "key": "cap-carrier-case-black",
                  "title": "Baseball Cap Carrier Case Black"},
    # ADDED 2026-10-28: the closet hanger's supplier-clip Reel, approved by the owner 2026-09-30 (diary video-closet-hanger-5tier-black).
    "closet_black": {"mp4": "../reels/closet_black_reel.mp4", "key": "closet-hanger-5tier-black",
                     "title": "Closet Hanger 5 Tier Black"},
    # ADDED 2026-11-07: a real 15 s silent clip of the love knot pendant in a hand, unedited, from another
    # AliExpress seller (1005005628383920), our supplier has none. Owner watched it: "Yes, attach it".
    "daughter_black_card": {"mp4": "../footage/daughter-love-knot-necklace-black-card/other-seller_1005005628383920_1100152740089_mp4.mp4",
                            "key": "daughter-love-knot-necklace-black-card",
                            "title": "To My Daughter Love Knot Necklace"},
    # ADDED 2026-11-10: the tree projector's mascot Reel from the supplier clip; owner watched it:
    # "I approve the cuts and the Christmas tree reel" (diary video-usb-christmas-tree-projector).
    "tree_projector": {"mp4": "../reels/tree_projector_reel.mp4", "key": "usb-christmas-tree-projector",
                       "title": "USB Christmas Tree Projector"},
}


def item_id_for(key):
    data = json.loads(LISTINGS_PATH.read_text(encoding="utf-8"))
    for lst in data.get("listings", []):
        if lst.get("key") == key:
            return lst.get("itemId")
    return None


def load_state():
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    return {}


def save_state(state):
    STATE_PATH.write_text(json.dumps(state, indent=2), encoding="utf-8")


def media_url(path):
    return f"{MEDIA_HOST[L.env_name()]}{path}"


def create_video(title, size, token):
    """POST create video resource. Returns videoId from Location header (or body)."""
    body = {
        "title": title[:80],
        "description": f"{title} - product overview.",
        "size": size,
        "classification": ["ITEM"],  # only supported VideoClassificationEnum value
    }
    r = requests.post(
        media_url("/commerce/media/v1_beta/video"),
        headers={"Authorization": f"Bearer {token}",
                 "Content-Type": "application/json",
                 "Content-Language": "en-US"},
        data=json.dumps(body), timeout=30)
    print(f"  POST create video -> {r.status_code}")
    if r.status_code >= 300:
        print(f"    {r.text[:500]}")
        return None
    loc = r.headers.get("Location") or r.headers.get("location") or ""
    vid = loc.rstrip("/").split("/")[-1] if loc else None
    if not vid and r.text:
        try:
            vid = r.json().get("videoId")
        except ValueError:
            vid = None
    return vid


def upload_bytes(video_id, mp4_path, token):
    data = mp4_path.read_bytes()
    r = requests.post(
        media_url(f"/commerce/media/v1_beta/video/{video_id}/upload"),
        headers={"Authorization": f"Bearer {token}",
                 "Content-Type": "application/octet-stream"},
        data=data, timeout=300)
    print(f"  POST upload bytes ({len(data)/1e6:.1f} MB) -> {r.status_code}")
    if r.status_code >= 300:
        print(f"    {r.text[:500]}")
        return False
    return True


def poll_status(video_id, token, tries=30, wait=6):
    """Poll GET video until a terminal status. Returns the status string."""
    for i in range(tries):
        r = requests.get(
            media_url(f"/commerce/media/v1_beta/video/{video_id}"),
            headers={"Authorization": f"Bearer {token}"}, timeout=30)
        if r.status_code >= 300:
            print(f"  GET status -> {r.status_code} {r.text[:200]}")
            return None
        st = r.json().get("status")
        print(f"  [{i+1}/{tries}] status={st}")
        if st in ("LIVE", "BLOCKED", "PROCESSING_FAILED"):
            return st
        time.sleep(wait)
    return "PROCESSING"  # ran out of polls; likely still processing


def attach(item_id, video_id, token):
    inner = (f"<Item><ItemID>{item_id}</ItemID>"
             f"<VideoDetails><VideoID>{video_id}</VideoID></VideoDetails></Item>")
    xml = trading("ReviseItem", token, inner)
    ack = tag(xml, "Ack")
    if ack not in ("Success", "Warning"):
        errs = re.findall(r"<LongMessage>(.*?)</LongMessage>", xml, re.S)
        print(f"  ReviseItem Ack={ack}")
        for e in errs[:4]:
            print(f"    {e}")
        if any("Inventory-based" in e for e in errs):
            print("    NOTE: Trading ReviseItem cannot modify Inventory-API listings (all of ours)."
                  " No programmatic attach exists. Attach via Seller Hub web UI: listing -> Edit ->"
                  " Videos -> pick the uploaded video from the library (videoId in video_ids.json)."
                  " See docs/video.md ATTACH FINDING.")
        return False
    print(f"  ReviseItem Ack={ack}  attached video {video_id} -> item {item_id}")
    return True


def stage_one(job, token, state):
    spec = VIDEO_MAP[job]
    mp4 = IMGDIR / spec["mp4"]
    if not mp4.exists():
        print(f"  MISSING {mp4} - run: python compose_video.py stills {job}")
        return None
    size = mp4.stat().st_size
    vid = create_video(spec["title"], size, token)
    if not vid:
        print("  stage failed at create.")
        return None
    if not upload_bytes(vid, mp4, token):
        print("  stage failed at upload.")
        return None
    st = poll_status(vid, token)
    state.setdefault(job, {})
    # itemId IS REQUIRED, not decoration. video_audit.py joins video_ids.json to the live
    # listings ON itemId (the keys differ on purpose: jobs are short like beach_v4, listings
    # are long like beach-dry-set-v4). An entry staged without itemId is invisible to the
    # audit, so the listing reads as "nothing built" while a perfectly good video sits in
    # the library. This happened to beach_v4 on 2026-08-02 and was patched by hand.
    # attached=False is written explicitly for the same reason: absent is not the same as
    # false to a reader, and the whole point of that flag is that staging != attached.
    state[job].update({"itemId": item_id_for(spec["key"]), "videoId": vid,
                       "status": st, "mp4": spec["mp4"], "attached": False})
    save_state(state)
    print(f"  STAGED {job}: videoId={vid} status={st} (cached, NOT attached)")
    return vid


def main():
    args = sys.argv[1:]
    commit = "--commit" in args
    stage = "--stage" in args
    jobs = [a for a in args if not a.startswith("--")]
    if not jobs:
        print(f"usage: python video_upload.py <job|all> [--stage|--commit]\n"
              f"jobs: {', '.join(VIDEO_MAP)}")
        sys.exit(1)
    if jobs == ["all"]:
        jobs = list(VIDEO_MAP)
    for j in jobs:
        if j not in VIDEO_MAP:
            sys.exit(f"unknown job '{j}'. known: {', '.join(VIDEO_MAP)}")

    mode = "COMMIT (attach to LIVE)" if commit else ("STAGE (upload, not attached)" if stage else "DRY-RUN")
    print(f"ENV {L.env_name()}  mode={mode}\n")

    state = load_state()

    # ---- DRY-RUN ----
    if not (stage or commit):
        for j in jobs:
            spec = VIDEO_MAP[j]
            mp4 = IMGDIR / spec["mp4"]
            iid = item_id_for(spec["key"])
            sz = f"{mp4.stat().st_size/1e6:.1f} MB" if mp4.exists() else "MISSING"
            cached = state.get(j, {}).get("videoId", "-")
            print(f"  {j:<14} {spec['mp4']:<22} {sz:<10} item={iid}  cachedVideoId={cached}")
        print("\nDRY-RUN done. No network. --stage uploads (not attached); --commit attaches to LIVE.")
        return

    token = L.mint_access_token()

    if stage:
        for j in jobs:
            print(f"--- stage {j} ---")
            stage_one(j, token, state)
        print("\nSTAGED. Nothing buyer-visible yet. Owner attaches with --commit.")
        return

    # ---- COMMIT (attach) ----
    for j in jobs:
        print(f"--- commit {j} ---")
        spec = VIDEO_MAP[j]
        iid = item_id_for(spec["key"])
        if not iid:
            print(f"  no ItemID for key {spec['key']} in listings.json - skip.")
            continue
        vid = state.get(j, {}).get("videoId")
        if not vid:
            print("  no staged videoId - staging now.")
            vid = stage_one(j, token, state)
            if not vid:
                continue
        st = state.get(j, {}).get("status")
        if st == "BLOCKED":
            print("  staged video is BLOCKED by moderation - not attaching.")
            continue
        if attach(iid, vid, token):
            state.setdefault(j, {})["attached"] = True
            save_state(state)
    print("\nDONE. Video is a gallery asset -> verify.py stays IN SYNC. eBay may still"
          " moderate async after attach; re-check the listing page for the m3u8 playlist.")


if __name__ == "__main__":
    main()
