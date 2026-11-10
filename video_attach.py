#!/usr/bin/env python3
"""video_attach.py - attach a library video to an Inventory-API listing via videoIds.

TWO RESOURCES, picked by whether listings.json carries a groupKey:
  single-SKU     PUT inventory_item/{sku}                 product.videoIds
  multi-variation PUT inventory_item_group/{groupKey}     TOP-LEVEL videoIds
eBay propagates a group change to the live multi-variation listing automatically, so the
group is the right place for a variation listing. Putting it on one child SKU would be a
guess about which variation owns the video.

WHY THIS EXISTS. docs/video.md has said since 2026-07-26 that no programmatic attach path
exists, because Trading ReviseItem refuses Inventory-API listings. The ReviseItem half of
that is true and still true. The second half, "the Sell Inventory API has NO video field
either", is WRONG: createOrReplaceInventoryItem takes product.videoIds. That error cost
every attach since then to the Seller Hub web UI.

UNPROVEN UNTIL IT RUNS. Two things are known and one is not:
  KNOWN  the field exists in the API contract.
  KNOWN  none of the 12 listings currently carrying video show videoIds on their inventory
         item (checked 2026-08-02, all None), so a Seller Hub attach does NOT write back
         into the Inventory record. The two systems do not mirror each other.
  UNKNOWN whether a PUT of videoIds actually lands the video on an ALREADY-PUBLISHED offer.
The first --commit is the experiment. It verifies with Trading GetItem afterwards, which is
the only thing that proves a listing carries a video.

THE DANGEROUS PART, read before running.
createOrReplaceInventoryItem is a FULL REPLACE, not a patch. Anything absent from the body
is ERASED: imageUrls, aspects, brand, mpn, condition, availability. So this script never
composes a body from scratch. It GETs the live item, adds one key, and PUTs that back, and
it prints the exact diff first. If the GET fails, it refuses to write.

This may also explain the adventure-drybag detach. A full-replace PUT that omits videoIds is
exactly the shape of "a listing revise silently dropped the video" (see CLAUDE.md). If that
is the mechanism, then any script here that PUTs an inventory item is a video-killer, and the
fix is that they all have to echo videoIds forward. Worth confirming.

    python video_attach.py adventure_drybag              # dry run, prints the diff
    python video_attach.py adventure_drybag --commit     # owner only

REPLACING A VIDEO IS A DECISION, SO IT NEEDS THE OLD ID SPELLED OUT (added 2026-09-23).
Without a flag, a listing that already carries a DIFFERENT video aborts. With
`--replace <old videoId>` it proceeds only if the live listing carries EXACTLY that id, so a
replace can never hit a video nobody named. First used to swap the Adventure kit's July video
(it still showed the "2-20L" sizes the listing had just corrected):
    python video_attach.py adventure_drybag --replace a7d9860219f0ab8e2f606bd3ffff787e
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
MEDIA = "https://apim.ebay.com/commerce/media/v1_beta"


def load(rel):
    return json.loads((HERE / rel).read_text(encoding="utf-8"))


def resolve(name):
    """key or itemId or sku -> (video_key, entry, listing_row). Hard exit if ambiguous.

    No fallback to a default target. unpromote.py had one and it silently aimed a --commit
    at the neck fan when handed a name it could not resolve. Never again.
    """
    vids = {k: v for k, v in load(Path("product data") / "video_ids.json").items()
            if isinstance(v, dict)}
    rows = load("listings.json")["listings"]
    by_item = {str(r.get("itemId")): r for r in rows}

    n = str(name).strip()
    hit = None
    if n in vids:
        hit = n
    else:
        for k, v in vids.items():
            if n in (str(v.get("itemId")), str(v.get("videoId"))):
                hit = k
                break
        if hit is None:
            for k, v in vids.items():
                row = by_item.get(str(v.get("itemId")))
                if row and n == row.get("key"):
                    hit = k
                    break
    if hit is None:
        sys.exit(f"cannot resolve '{name}' to a video entry. "
                 f"known keys: {', '.join(sorted(vids))}")
    entry = vids[hit]
    row = by_item.get(str(entry.get("itemId")))
    if row is None:
        sys.exit(f"'{hit}' points at itemId {entry.get('itemId')}, which is not in "
                 f"listings.json. Refusing to guess.")
    return hit, entry, row


def media_status(video_id, token):
    r = requests.get(f"{MEDIA}/video/{video_id}",
                     headers={"Authorization": f"Bearer {token}"}, timeout=30)
    if r.status_code >= 300:
        return None, r.text[:200]
    j = r.json()
    return j.get("status"), j.get("title")


def item_facts(item_id, token):
    """(live videoId or None, [SKUs on the listing]) straight from eBay.

    The SKU comes from GetItem, NOT from listings.json: that registry carries sku=None on
    plenty of rows (adventure-drybag-kit among them) while the listing really does have one.
    Reading it off the live listing removes a whole class of "works for some kits" bug.
    """
    xml = trading("GetItem", token,
                  f"<ItemID>{item_id}</ItemID><DetailLevel>ReturnAll</DetailLevel>")
    skus = []
    for s in re.findall(r"<SKU>(.*?)</SKU>", xml):
        if s not in skus:
            skus.append(s)
    return tag(xml, "VideoID"), skus


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target", help="video key, itemId, videoId or listings.json key")
    ap.add_argument("--commit", action="store_true",
                    help="actually PUT, when the owner's charter allows it (dial MEDIA).")
    ap.add_argument("--replace", metavar="OLD_VIDEO_ID",
                    help="allow replacing the listing's current video, but ONLY if it is "
                         "exactly this id")
    a = ap.parse_args()

    key, entry, row = resolve(a.target)
    item_id = str(entry["itemId"])
    video_id = entry["videoId"]

    token = L.mint_access_token()
    print(f"target   {key}")
    print(f"itemId   {item_id}  {row.get('key')}")
    print(f"videoId  {video_id}")

    st, title = media_status(video_id, token)
    print(f"library  status={st}  {title}")
    if st != "LIVE":
        sys.exit("video is not LIVE in the library. Refusing to attach a video eBay has "
                 "not finished processing (or has blocked).")

    already, skus = item_facts(item_id, token)

    # WHICH RESOURCE CARRIES THE VIDEO depends on whether the listing is multi-variation.
    # A single-SKU listing keeps it at product.videoIds on the inventory ITEM. A variation
    # listing keeps it at the TOP-LEVEL videoIds of the inventory item GROUP, and eBay
    # propagates a group change to the live multi-variation listing automatically. Putting
    # it on one child SKU would be a guess about which variation "owns" the video, which is
    # why this script used to refuse variation listings outright.
    #
    # groupKey comes from listings.json, the registry that is the single source of truth for
    # live state, NOT from the SKU list GetItem returns. GetItem hands back the group key
    # mixed in with the child SKUs (beach v4: ['beach-dry-set-v4-grp', 'KIT-beach4-24l',
    # 'KIT-beach4-12l', 'KIT-beach4-6l']) with nothing marking which is which, so picking
    # the group out of that list would mean pattern-matching on a naming convention.
    group_key = (row.get("groupKey") or "").strip() or None
    if group_key:
        res_url = f"{INV}/inventory_item_group/{group_key}"
        res_desc = f"inventory_item_group/{group_key}"
        drop_keys = {"inventoryItemGroupKey"}
        print(f"group    {group_key}  (multi-variation, {len(skus)} SKU(s) on the listing)")
    else:
        if len(skus) != 1:
            sys.exit(f"listing reports {len(skus)} SKU(s): {skus} but listings.json carries "
                     f"no groupKey for it. Refusing to guess which resource owns the video.")
        res_url = f"{INV}/inventory_item/{skus[0]}"
        res_desc = f"inventory_item/{skus[0]}"
        drop_keys = {"sku"}
        print(f"sku      {skus[0]}  (read from the live listing, not listings.json)")

    if already == video_id:
        # "On the listing" is NOT the same as "on the record", and that gap is exactly what
        # cost 7 videos on 2026-09-16. A Seller-Hub attach puts the video on the LISTING only;
        # the next re-publish rebuilds from the INVENTORY record and drops it. So a listing-level
        # hit is not a reason to skip a record-level write. Read the record and decide on THAT.
        rec = requests.get(res_url, headers={"Authorization": f"Bearer {token}",
                                             "Content-Language": "en-US",
                                             "Accept": "application/json"}, timeout=30)
        on_record = []
        if rec.status_code < 300:
            body_now = rec.json()
            on_record = (body_now.get("videoIds") if group_key
                         else (body_now.get("product") or {}).get("videoIds")) or []
        if video_id in on_record:
            print("\nAlready on the listing AND on the inventory record. Durable. Nothing to do.")
            return
        print("\nOn the LISTING but NOT on the inventory record, so it is NOT durable: the next "
              "re-publish would drop it. Writing it to the record.")
    elif already and already == a.replace:
        print(f"\nREPLACE: listing carries {already}, which is exactly the id named by "
              f"--replace. It will be swapped for {video_id}.")
    elif already:
        hint = (f" --replace names {a.replace}, which is NOT the live video."
                if a.replace else "")
        print(f"\n!! listing currently carries a DIFFERENT video {already}. "
              f"Attaching would replace it. Aborting; decide deliberately.{hint}")
        return
    else:
        print("GetItem confirms the listing carries NO video right now.")

    r = requests.get(res_url,
                     headers={"Authorization": f"Bearer {token}",
                              "Content-Language": "en-US",
                              "Accept": "application/json"}, timeout=30)
    if r.status_code >= 300:
        sys.exit(f"GET {res_desc} failed {r.status_code}: {r.text[:300]}\n"
                 f"Refusing to PUT a body I did not read first. A full replace built from "
                 f"guesses erases images and aspects.")
    live = r.json()

    # drop_keys are the path parameters. eBay rejects (or ignores) them in the body, and
    # echoing sku / inventoryItemGroupKey back is how you accidentally rename a resource.
    body = {k: v for k, v in live.items() if k not in drop_keys}

    if group_key:
        # GROUP: videoIds is TOP-LEVEL, a sibling of title/description/imageUrls/variantSKUs.
        # There is no product wrapper on a group.
        prior = body.get("videoIds")
        body["videoIds"] = [video_id]
        field = "videoIds"
        carried = ", ".join(k for k in body if k != "videoIds")
        imgs = body.get("imageUrls") or []
        asp = body.get("aspects") or {}
        extra = (f"  variantSKUs preserved: {len(body.get('variantSKUs') or [])}\n"
                 f"  variesBy preserved:    {bool(body.get('variesBy'))}")
    else:
        # ITEM: videoIds hangs off product, next to imageUrls and aspects.
        prod = dict(body.get("product") or {})
        prior = prod.get("videoIds")
        prod["videoIds"] = [video_id]
        body["product"] = prod
        # 25709. The item GET hands back packageWeightAndSize weight 0.0 POUND (bulk-migration
        # residue on 65 of 79 inventory items) and the PUT then refuses the value it just
        # served, though only videoIds changed here. Groups carry no weight, which is why the
        # group path never hit this and the item path failed on all 5 of its first real sends
        # (2026-09-16). Safe to drop: every kit is FLAT_RATE free ship, so the block is unused.
        # Reuses title_set's guard rather than adding yet another copy.
        from title_set import drop_bad_weight
        drop_bad_weight({"kind": "item"}, body)
        field = "product.videoIds"
        carried = (f"{', '.join(k for k in body if k != 'product')}, "
                   f"product.{{{', '.join(k for k in prod if k != 'videoIds')}}}")
        imgs = prod.get("imageUrls") or []
        asp = prod.get("aspects") or {}
        extra = None

    print(f"\nPUT {res_url}")
    print("  FULL REPLACE. Body echoes the live resource and changes exactly one key:")
    print(f"    {field}  {prior!r}  ->  {[video_id]!r}")
    # prior reads None even on a listing that demonstrably CARRIES a video (checked on
    # pro-dive's group, 2026-08-02). videoIds does not round-trip on GET. So a None here
    # is NOT evidence the resource has no video; the GetItem check above is the evidence.
    print(f"  carried through untouched: {carried}")
    print(f"  imageUrls preserved: {len(imgs)} url(s)")
    print(f"  aspects preserved:   {len(asp)} aspect(s)")
    if extra:
        print(extra)

    if not a.commit:
        print("\nDRY RUN. Nothing sent. --commit sends it when the owner's charter allows (dial MEDIA).")
        print("NOTE: this is the FIRST test of the Inventory-API attach path on this "
              "account. If it works it replaces the Seller Hub manual step for every "
              "future listing. If eBay accepts the PUT but GetItem still shows no video, "
              "say so and go back to Seller Hub, do NOT retry blindly.")
        return

    # The owner's charter decides (tickets.allowed, dial MEDIA). Since 2026-10-01 the owner's
    # yes after watching a video is that yes, and MEDIA reads auto until its date.
    import tickets
    allowed, why, card = tickets.allowed("MEDIA", row.get("key") or key, video=video_id, itemId=item_id)
    if not allowed:
        sys.exit(f"Not attached: {why}")
    print(f"allowed: {why}")

    p = requests.put(res_url,
                     headers={"Authorization": f"Bearer {token}",
                              "Content-Type": "application/json",
                              "Content-Language": "en-US",
                              "Accept": "application/json"},
                     data=json.dumps(body), timeout=60)
    print(f"\nPUT -> {p.status_code}")
    if p.text:
        print(f"  {p.text[:500]}")
    if p.status_code >= 300:
        print("PUT rejected. Listing unchanged. Attach via Seller Hub instead.")
        return

    # A 2xx is NOT proof. Same lesson as updateItemPromotion returning 200 while eBay
    # silently stored 16 of 17 ids. Only GetItem settles it.
    now, _ = item_facts(item_id, token)
    tickets.redeem(card["id"])
    if now == video_id:
        print(f"\nverify: GetItem reports {now}. ATTACHED. The Inventory-API path WORKS, "
              f"update docs/video.md and CLAUDE.md.")
    else:
        print(f"\nverify: GetItem reports {now!r}, NOT {video_id}. eBay accepted the PUT "
              f"and did not attach the video. The field is accepted but inert on an "
              f"already-published offer. Fall back to Seller Hub and record this.")
        print("Indexing lag is possible. Re-run `python video_audit.py` in a few minutes "
              "before concluding, but do not re-PUT.")


def selftest():
    """What an attach may never do, pinned with fixtures. Nothing reaches eBay: the listing read, the
    library read, the record read and the write are all stand-ins."""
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

    class Ans:
        def __init__(self, code, body=None):
            self.status_code, self._b, self.text = code, body, json.dumps(body or {})

        def json(self):
            return self._b
    item = {"sku": "S1", "condition": "NEW", "availability": {"q": 2},
            "packageWeightAndSize": {"weight": {"value": 0.0, "unit": "POUND"}},
            "product": {"title": "T", "imageUrls": ["a", "b", "c"], "aspects": {"Brand": ["Unbranded"]}}}
    group = {"inventoryItemGroupKey": "G1", "title": "T", "imageUrls": ["a", "b"], "aspects": {"Color": ["Blue"]},
             "variantSKUs": ["S1", "S2"], "variesBy": {"specs": 1}}

    def run(args, live=None, skus=("S1",), lib="LIVE", record=None, get_code=200, group_key=None,
            allowed=(True, "charter dial MEDIA=auto", {"id": "c1"}), after="NEWVID"):
        puts, redeemed, asked = [], [], []
        row = {"key": "fixture-listing", "itemId": "111", "groupKey": group_key}
        reads = iter([(live, list(skus)), (after, list(skus))])
        body = record if record is not None else (group if group_key else item)

        def put(url, **k):
            puts.append((url, json.loads(k["data"])))
            return Ans(204)
        buf = io.StringIO()
        with um.patch.object(sys, "argv", ["video_attach.py", *args]), \
                um.patch.object(me, "resolve", lambda name: ("fixture", {"itemId": "111", "videoId": "NEWVID"}, row)), \
                um.patch.object(L, "mint_access_token", lambda: "t"), \
                um.patch.object(me, "media_status", lambda vid, tok: (lib, "title")), \
                um.patch.object(me, "item_facts", lambda iid, tok: next(reads)), \
                um.patch.object(requests, "get", lambda url, **k: Ans(get_code, json.loads(json.dumps(body)))), \
                um.patch.object(requests, "put", put), \
                um.patch.object(tickets, "allowed", lambda kind, key, **f: asked.append((kind, key, f)) or allowed), \
                um.patch.object(tickets, "redeem", lambda cid: redeemed.append(cid)), \
                contextlib.redirect_stdout(buf):
            try:
                main()
                stopped = None
            except SystemExit as e:
                stopped = str(e.code)
        return puts, redeemed, asked, stopped, buf.getvalue()

    puts, _, asked, _, out = run(["fixture"])
    want("without --commit nothing is written and the charter is not even asked",
         puts == [] and asked == [] and "DRY RUN" in out)
    puts, redeemed, asked, _, _ = run(["fixture", "--commit"])
    sent = puts[0][1] if puts else {}
    want("an attach asks the charter for exactly this listing and this video",
         asked == [("MEDIA", "fixture-listing", {"video": "NEWVID", "itemId": "111"})] and redeemed == ["c1"])
    want("the write goes to the listing's own inventory item and changes one thing: the video",
         len(puts) == 1 and puts[0][0].endswith("/inventory_item/S1")
         and sent["product"]["videoIds"] == ["NEWVID"] and "sku" not in sent)
    want("a full replace carries every photo, item detail, condition and stock number through",
         sent["product"]["imageUrls"] == ["a", "b", "c"] and sent["product"]["aspects"] == item["product"]["aspects"]
         and sent["product"]["title"] == "T" and sent["condition"] == "NEW" and sent["availability"] == {"q": 2})
    puts, _, _, stopped, _ = run(["fixture", "--commit"], allowed=(False, "FROZEN until 2026-11-30", None))
    want("a refusal from the charter (a freeze, a dial that asks) writes nothing",
         puts == [] and "Not attached" in (stopped or ""))
    puts, _, _, stopped, _ = run(["fixture", "--commit"], lib="PROCESSING")
    want("a video eBay has not finished processing is never attached", puts == [] and "not LIVE" in (stopped or ""))
    puts, _, _, stopped, _ = run(["fixture", "--commit"], get_code=500)
    want("if the live record cannot be read, nothing is written (a guessed body erases photos)",
         puts == [] and "Refusing to PUT" in (stopped or ""))
    puts, _, _, _, out = run(["fixture", "--commit"], live="OLDVID")
    want("a listing that carries another video is left alone unless that video is named",
         puts == [] and "DIFFERENT video" in out)
    want("naming the wrong old video still writes nothing",
         run(["fixture", "--commit", "--replace", "WRONG"], live="OLDVID")[0] == [])
    want("naming exactly the live video allows the replace",
         len(run(["fixture", "--commit", "--replace", "OLDVID"], live="OLDVID")[0]) == 1)
    with_vid = json.loads(json.dumps(item))
    with_vid["product"]["videoIds"] = ["NEWVID"]
    puts, _, _, _, out = run(["fixture", "--commit"], live="NEWVID", record=with_vid)
    want("a video already on the listing and on its record is not written again", puts == [] and "Durable" in out)
    want("a video on the listing but missing from its record is written to the record",
         len(run(["fixture", "--commit"], live="NEWVID")[0]) == 1)
    puts, _, _, _, _ = run(["fixture", "--commit"], skus=("G1", "S1", "S2"), group_key="G1")
    gsent = puts[0][1] if puts else {}
    want("a listing with options is written at its group, keeping its options, photos and details",
         len(puts) == 1 and puts[0][0].endswith("/inventory_item_group/G1") and gsent["videoIds"] == ["NEWVID"]
         and gsent["variantSKUs"] == ["S1", "S2"] and gsent["imageUrls"] == ["a", "b"]
         and gsent["aspects"] == group["aspects"] and "inventoryItemGroupKey" not in gsent)
    puts, _, _, stopped, _ = run(["fixture", "--commit"], skus=("S1", "S2"))
    want("several SKUs and no group on file: it refuses to guess where the video goes",
         puts == [] and "Refusing to guess" in (stopped or ""))
    return ok


if __name__ == "__main__":
    if "--selftest" in sys.argv[1:]:
        sys.exit(0 if selftest() else 1)
    main()
