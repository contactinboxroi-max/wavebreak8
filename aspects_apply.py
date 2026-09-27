#!/usr/bin/env python3
"""aspects_apply.py - add a missing item aspect to ONE live listing. Dry-run by default.

WHY IT IS EMPTY. audit_specifics.py flagged four store-relative aspect gaps on 2026-08-02.
Checked one at a time against LIVE data, ALL FOUR were non-gaps. PLAN is empty because
there is nothing safe to fill, not because nobody got round to it:

  pool-swim-kit    "missing Sport/Activity" -> it has carried Sport = ['Swimming'] since
                   launch. Cat 74051 names the aspect "Sport"; the outdoor cats name it
                   "Sport/Activity". An alias mismatch, not a gap.
  fishing-tool-kit "missing Sport/Activity" -> cat 179997 does not use that aspect AT ALL.
                   GetItem-tallied all 3 known live comps: Brand, Type, Color and Material
                   are the common names there and this listing already carries all four.
                   Adding an unrecognised name creates a free-text aspect no filter reads.
  family-bundle    "missing Color" -> carries Adult Color + Kids Color on purpose.
  beach-dry-set-v4 / dive-light-kit  "missing Material" -> the only ones that are arguably
                   real (cat 87089 comps do use Material), but the VALUE is unverified.
                   Neither listing states a material anywhere in its copy and the component
                   registry does not record one. Only the beach waist pack is documented as
                   PVC; the main dry bag and the torch body would be guesses. On an account
                   whose moat is not overclaiming, "probably aluminium" is how a
                   not-as-described case starts. Verify against the supplier PDPs (Chrome
                   MCP, rendered page, the variant actually bought) and only then add them.

THE GENERAL LESSON, which is worth more than any of the above: aspect NAMES are
category-specific, so a store-wide diff manufactures false positives. Never fill an aspect
because an audit flagged it. GetItem-tally live comps in that exact leaf first and confirm
the category uses the name, then confirm the value is documented rather than assumed.

THE HAZARD IS THE VIDEO, not the aspect. createOrReplaceInventoryItem is a FULL REPLACE:
anything absent from the body is erased. And `videoIds` does NOT round-trip on GET when the
video was attached through Seller Hub, so echoing the GET forward silently DROPS the video.
Both targets here are Seller-Hub attaches. So this script does not merely echo: it INJECTS
the videoId from product data/video_ids.json, having first confirmed with Trading GetItem
that the listing really carries it, and it re-checks with GetItem after the PUT. GetItem is
the only thing that speaks to the LISTING; the inventory record and the media library both
describe the ASSET and will happily agree with each other while the listing has no video.

One target per run, on purpose. Rehab account, no mass-revise.

    python aspects_apply.py pool-swim-kit             # dry run, prints the diff
    python aspects_apply.py pool-swim-kit --commit    # owner only
"""
import argparse
import json
import re
import sys
from pathlib import Path

import requests

import list as L
from active_listings import trading, tag

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

HERE = Path(__file__).parent
INV = "https://api.ebay.com/sell/inventory/v1"

# listings.json key -> {aspect name: [values]}. Keep value lists SHORT: cat 21229 caps
# Sport/Activity at ONE value and 25002s on a two-value list (ski kit, 2026-07-31).
#
# 2026-09-27: the singles, against eBay's OWN list this time (Taxonomy
# get_item_aspects_for_category, RECOMMENDED and absent), not the store-relative audit, which
# flagged Features on curtain-lights (already there) and MPN on fuse-kit (already there). Only
# values the research record documents: product data/kits/<key>.json honesty notes. Each entry
# needs the owner's own yes (COPY dial: ask).
PLAN = {
    "door_draft_stopper_36in_black": {"Item Length": ["36.6 in"], "Item Width": ["3.7 in"]},
    "knife_sharpener_4stage_red": {"Features": ["Non-slip Base", "Manual"]},
    "mop-holder-6": {"Number of Hooks": ["6"], "MPN": ["Does Not Apply"]},
    "remote-organizer-4": {"MPN": ["Does Not Apply"]},
    "curtain-lights-100": {"MPN": ["Does Not Apply"]},
}

# Deliberately absent from PLAN. Kept here so the next reader sees a decision, not a hole,
# and so a --commit aimed at one of these exits loudly instead of doing something clever.
BLOCKED = {
    "beach-dry-set-v4": "Material unverified (only the waist pack is documented as PVC)",
    "dive-light-kit": "Material unverified (torch body never recorded)",
    "pool-swim-kit": "not a gap: already carries Sport = ['Swimming'] (cat 74051 alias)",
    "fishing-tool-kit": "not a gap: cat 179997 does not use Sport/Activity (3 comps tallied)",
    "family-bundle": "not a gap: carries Adult Color + Kids Color on purpose",
}


def load(rel):
    return json.loads((HERE / rel).read_text(encoding="utf-8"))


def resolve(name):
    """listings.json key or itemId -> row. Hard exit on anything else.

    No fallback to a default target, ever. unpromote.py had one and it silently aimed a
    --commit at the neck fan when handed a name it could not resolve.
    """
    rows = load("listings.json")["listings"]
    n = str(name).strip()
    for r in rows:
        if n in (str(r.get("key")), str(r.get("itemId"))):
            return r
    if n in BLOCKED:
        sys.exit(f"'{n}' is deliberately BLOCKED: {BLOCKED[n]}\n"
                 f"Verify the material against the supplier PDP first, then add it to PLAN.")
    sys.exit(f"cannot resolve '{name}'. known keys: "
             f"{', '.join(sorted(str(r.get('key')) for r in rows))}")


def staged_video(item_id):
    """videoId this listing is supposed to carry, per the local registry."""
    for v in load(Path("product data") / "video_ids.json").values():
        if isinstance(v, dict) and str(v.get("itemId")) == str(item_id):
            return v.get("videoId")
    return None


def item_facts(item_id, token):
    """(live videoId or None, [SKUs]) from Trading GetItem, the only listing-level truth."""
    xml = trading("GetItem", token,
                  f"<ItemID>{item_id}</ItemID><DetailLevel>ReturnAll</DetailLevel>")
    skus = []
    for s in re.findall(r"<SKU>(.*?)</SKU>", xml):
        if s not in skus:
            skus.append(s)
    return tag(xml, "VideoID"), skus


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target", help="listings.json key or itemId")
    ap.add_argument("--commit", action="store_true",
                    help="actually PUT. Owner runs this, never Claude.")
    a = ap.parse_args()

    row = resolve(a.target)
    key = row["key"]
    item_id = str(row["itemId"])
    if key in BLOCKED:
        sys.exit(f"'{key}' is deliberately BLOCKED: {BLOCKED[key]}")
    if key not in PLAN:
        sys.exit(f"no planned aspect change for '{key}'. PLAN covers: {', '.join(PLAN)}")
    add = PLAN[key]

    token = L.mint_access_token()
    print(f"ENV {L.env_name()}")
    print(f"target   {key}  itemId {item_id}")
    print(f"adding   {json.dumps(add)}")

    live_video, skus = item_facts(item_id, token)
    want_video = staged_video(item_id)
    print(f"video    GetItem reports {live_video!r}; registry stages {want_video!r}")
    if live_video and want_video and live_video != want_video:
        sys.exit("the LIVE video is not the one the registry stages. Refusing to guess "
                 "which one to carry forward.")
    carry_video = live_video or want_video

    group_key = (row.get("groupKey") or "").strip() or None
    if group_key:
        res_url = f"{INV}/inventory_item_group/{group_key}"
        drop_keys = {"inventoryItemGroupKey"}
    else:
        if len(skus) != 1:
            sys.exit(f"listing reports {len(skus)} SKU(s) {skus} and listings.json carries "
                     f"no groupKey. Refusing to guess which resource owns the aspects.")
        res_url = f"{INV}/inventory_item/{skus[0]}"
        drop_keys = {"sku"}
    print(f"resource {res_url.split('/v1/')[1]}")

    r = requests.get(res_url, headers={"Authorization": f"Bearer {token}",
                                       "Content-Language": "en-US",
                                       "Accept": "application/json"}, timeout=30)
    if r.status_code >= 300:
        sys.exit(f"GET failed {r.status_code}: {r.text[:300]}\n"
                 f"Refusing to PUT a body I did not read first. A full replace built from "
                 f"guesses erases images, aspects and the video.")
    body = {k: v for k, v in r.json().items() if k not in drop_keys}

    # Aspects sit at the top level on a GROUP and under product on an ITEM.
    if group_key:
        container = body
    else:
        container = dict(body.get("product") or {})
        body["product"] = container
    before = dict(container.get("aspects") or {})

    clash = [n for n in add if n in before]
    if clash:
        print(f"\nalready present: {', '.join(clash)} = "
              f"{ {n: before[n] for n in clash} }. Nothing to do.")
        return

    after = dict(before)
    after.update(add)
    container["aspects"] = after

    # THE ONE LINE THAT MATTERS. A Seller-Hub-attached video is invisible to this GET, so
    # echoing the body forward would drop it. Inject it explicitly.
    vfield = "videoIds" if group_key else "product.videoIds"
    if carry_video:
        got_back = container.get("videoIds")
        container["videoIds"] = [carry_video]
        print(f"video    GET returned {got_back!r} for {vfield}; forcing [{carry_video!r}] "
              f"into the body so the replace cannot drop it")
    elif live_video is None and want_video is None:
        print("video    listing carries none and none is staged. Nothing to preserve.")

    imgs = container.get("imageUrls") or []
    print(f"\nPUT {res_url}")
    print("  FULL REPLACE. Body echoes the live resource plus:")
    for n, v in add.items():
        print(f"    aspects[{n}]  (absent)  ->  {v!r}")
    print(f"  aspects {len(before)} -> {len(after)}: {', '.join(sorted(after))}")
    print(f"  imageUrls preserved: {len(imgs)} url(s)")
    print(f"  top-level keys carried: {', '.join(sorted(body))}")
    if not group_key:
        print(f"  product keys carried:   {', '.join(sorted(container))}")

    if not a.commit:
        print("\nDRY RUN. Nothing sent. Owner re-runs with --commit.")
        print("After a commit: read the verify lines below, then run "
              "`python video_audit.py` and `python verify.py`.")
        return

    p = requests.put(res_url, headers={"Authorization": f"Bearer {token}",
                                       "Content-Type": "application/json",
                                       "Content-Language": "en-US",
                                       "Accept": "application/json"},
                     data=json.dumps(body), timeout=60)
    print(f"\nPUT -> {p.status_code}")
    if p.text:
        print(f"  {p.text[:500]}")
    if p.status_code >= 300:
        print("PUT rejected. Listing unchanged.")
        print("A 25002 here means the category caps this aspect (values or count), same as "
              "cat 21229 did on the ski kit. Trim the value list, do not retry blindly.")
        return

    # A 2xx is not proof. updateItemPromotion returned 200 while eBay stored 16 of 17 ids.
    g = requests.get(res_url, headers={"Authorization": f"Bearer {token}",
                                       "Content-Language": "en-US",
                                       "Accept": "application/json"}, timeout=30)
    stored = {}
    if g.status_code < 300:
        j = g.json()
        stored = ((j if group_key else (j.get("product") or {})).get("aspects") or {})
    missed = [n for n in add if stored.get(n) != add[n]]
    print(f"verify aspects: stored {len(stored)} -> "
          f"{'OK' if not missed else 'eBay SILENTLY DROPPED ' + ', '.join(missed)}")

    now_video, _ = item_facts(item_id, token)
    if carry_video and now_video != carry_video:
        print(f"verify video:   !! GetItem reports {now_video!r}, expected {carry_video!r}. "
              f"THE REPLACE DROPPED THE VIDEO. Re-attach with "
              f"`python video_attach.py {item_id} --commit`.")
    else:
        print(f"verify video:   GetItem reports {now_video!r}. Intact.")


if __name__ == "__main__":
    main()
