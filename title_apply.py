#!/usr/bin/env python3
"""title_apply.py - SEO title rewrite for the low-traffic listings, ONE at a time.

WHY: baseline traffic (2026-07-21) shows the 4 non-Pro-Dive listings near-invisible
in eBay search (Beach 1 impr, Kids 6, Care 8, Family 14). Titles are the primary
surfacing lever.

PRO DIVE WAS DELIBERATELY EXCLUDED UNTIL 2026-08-03, AND THAT HOLD IS NOW OVER.
The stated reason was: it is the only listing with a live conversion window, and a
title change forces a search re-index -> brief rank dip that would confound the
Aug-4 read. The Aug-4 read was pulled forward and run on 2026-08-03. Pro Dive's
"conversion window" turned out to be 559 impressions / 31 views / 1 transaction in
30 days, and the whole store produced 189 views and that single sale. There is no
CVR window left to confound, so the re-index dip now costs nothing that was not
already zero. Target `prodive` added.

Title lives:
  - multi-variation listing -> inventory_item_group.title  (kids, family)
  - single-SKU listing       -> inventory_item.product.title (care, beach)

Inventory PUT syncs to the LIVE listing and keeps the SAME ItemID (group/item edit,
not a relist) -> Promoted Listings enrollment stays intact, no re-add needed. But a
rejected PUT can persist to the record while failing live sync -> ALWAYS GET-verify.

Rehab-velocity rule: ONE listing per invocation, deliberate. Owner runs --commit.

Usage:
    python title_apply.py kids                 # dry-run (default)
    python title_apply.py kids --commit        # PUT live, then GET-verify
    python title_apply.py {kids|family|care|beach}
"""
import argparse
import json
import sys
from pathlib import Path

import list as L

# target -> how to reach it. New SEO titles all <= 80 chars (eBay cap).
TARGETS = {
    # Added 2026-08-03 once the Aug-4 hold expired (see module docstring).
    #
    # READ THE LIVE TITLE, NOT listings.json. The first draft of this entry was written against
    # the listings.json `title` field and its rationale was WRONG as a result. listings.json
    # records "Snorkel Set Diving Mask Dry Snorkel GoPro Mount Anti-Fog Mesh Bag Pro Dive Kit";
    # the inventory group AND Trading GetItem both return the line below. The registry field is
    # stale. verify.py did not diff titles at the time, so it reported IN SYNC the same day.
    #
    # LIVE (76): "Complete Snorkel Set Diving Mask Dry Snorkel GoPro Mount Anti-Fog + Mesh Bag"
    # NEW  (75): "Adult Snorkel Set Diving Mask Dry Snorkel GoPro Mount Anti-Fog Mesh Bag Kit"
    #
    # Three changes:
    #   + "Adult" leads. It is the qualifier buyers type to separate an adult set from a kids
    #     set, and this store sells BOTH (kids-snorkel-set 158091394019), so the two listings
    #     currently compete for the same undifferentiated query.
    #   - "Complete" drops, and this is an HONESTY fix as much as a keyword one. Four of this
    #     listing's eight variations are the MASK-ONLY tier (v01-v04). A title that opens
    #     "Complete Snorkel Set" over a listing where half the buyable options are not a
    #     complete set is the same overclaim pattern the ski kit's "unpadded" copy and
    #     fishing_tool_kit_apply.guard_copy() exist to prevent.
    #   - "+" drops, "Kit" appends. "+" is not a search term; "kit" is.
    #
    # THE TRADEOFF, STATED: this surrenders the query "complete snorkel set". That is a real
    # cost and it is accepted, because the adult/kids axis is the primary buyer-intent split in
    # this category and "complete" cannot be claimed honestly across all eight variations.
    "prodive": {
        "kind": "group", "key": "dive-mask-and-snorkel-set-with-grp", "itemId": "157159947957",
        "title": "Adult Snorkel Set Diving Mask Dry Snorkel GoPro Mount Anti-Fog Mesh Bag Kit",
    },
    "kids": {
        "kind": "group", "key": "kids-snorkel-set-grp", "itemId": "158091394019",
        "title": "Kids Snorkel Set Diving Mask Dry Snorkel Anti-Fog Boys Girls Youth Swim Goggles",
    },
    "family": {
        "kind": "group", "key": "family-snorkel-bundle-grp", "itemId": "158092139802",
        "title": "Family Snorkel Set Bundle Adult Kids 2 Pack Diving Mask Dry Snorkel GoPro Mount",
    },
    "care": {
        "kind": "item", "sku": "KIT-snorkel-care-kit", "itemId": "158086617150",
        "title": "Snorkel Care Kit Anti-Fog Spray Silicone Mouthpiece Strap Keeper Diving Gear",
    },
    # THE SAME STALE-TARGET TRAP HAS NOW BITTEN THIS ENTRY TWICE. Repointed 2026-07-30 from
    # v1 (KIT-beach-dry-kit / 158098978138) to v3, and repointed AGAIN 2026-08-03 from v3
    # (KIT-beach3-set / 158106701694) to v4, because v3 was ENDED on 2026-08-02 and replaced.
    # Both times the dead SKU still resolved on GET, so the stale target looked perfectly
    # healthy and would have silently edited an ENDED listing. An inventory record outliving
    # its listing is the same class of failure as the dead AliExpress link that still renders.
    # v4 is a MULTI-VARIATION group (Capacity 6L/12L/24L), so kind flipped item -> group.
    # Title below is what is already live -> runs as "No change needed" until someone
    # deliberately rewrites it. RESOLVE THIS FROM listings.json instead of hardcoding if this
    # entry ever goes stale a third time.
    "beach": {
        "kind": "group", "key": "beach-dry-set-v4-grp", "itemId": "158144213253",
        "title": "Waterproof Beach Dry Set Roll-Top Bag + Floating Phone Pouch + Waist Pack Kayak",
    },
    # Winter-season keyword shift (2026-07-30). Drops "Bags" + "2-20L" (redundant with
    # "5 Nesting" and "20L"), buys room for Ski + Snowboard. Same product, same ItemID.
    "drybag": {
        "kind": "item", "sku": "KIT-adv-drybag", "itemId": "158121294734",
        "title": "Waterproof Dry Bag Set 20L + 5 Nesting Floating Phone Pouch Kayak Ski Snowboard",
    },
    # Added 2026-08-12 off the click-through scout (ctr_scout.py). This listing is the
    # store's worst impression-to-click offender: 86 impressions and ZERO views in the
    # 30d window ending 08-11, against a store-wide kit rate near 3% and the untracked
    # neck fan's 16%.
    #
    # PRICE IS NOT THE PROBLEM AND WAS CHECKED FIRST. Lane median is $38.92 across 100
    # filtered comps (324 active); we ask $34.99, which is 0.90x median with 41% of the
    # lane cheaper than us. Repricing a listing that is already under the median would
    # spend margin on the wrong lever.
    #
    # THE TITLE IS THE PROBLEM, in two specific ways the scout measured:
    #   1. SPELLING. 18 of the top 25 comps write "Duffle". We wrote "Duffel". eBay
    #      tokenises these as different strings, so we were absent from the dominant
    #      spelling of our own product category.
    #   2. SIZE. Every top-ranked comp leads with a size word (XXL, Large, Extra Large,
    #      60L, 82L). We carried none. This is the SAME lesson Beach v3 -> v4 paid for:
    #      size is the axis buyers actually type.
    # Also folds "Snorkel" -> "Snorkeling" (12/25) and "Dive" -> "Diving" (8/25).
    #
    # TWO HIGH-FREQUENCY TOKENS WERE DELIBERATELY REFUSED, and this is the honesty bar
    # this file already enforces elsewhere (the ski kit's "padded", fishing's piece count):
    #   - "XXL" (8/25). Our bag is 70x28x28cm per fulfillment.json, i.e. roughly 43L
    #     cylindrical to 55L rectangular. A 60L comp in this same lane calls ITSELF XXL,
    #     so ours is very likely smaller and the claim would be an overclaim against lane
    #     norms. "Large" is the supplier's own descriptor and is defensible.
    #   - "shoulder"/"strap" (5/25). NOTHING in our records documents a shoulder strap on
    #     this bag. Adding it would be inventing a spec, which is exactly the failure mode
    #     that costs a return plus a negative on an account at 83.3% feedback.
    # No litre figure is stated either, because the bag's shape is not documented and the
    # honest range spans 43L to 55L.
    #
    # COST, STATED: drops "Floating" from the pouch for length. The pouch's floating
    # property stays in the description and the gallery; it is not a search term buyers
    # lead with in THIS lane, which is a bag lane.
    # Added 2026-08-27 off the ctr_scout --all read (docs/strategy.md "THE 08-27 READ").
    #
    # dive-light-kit is one of FIVE kits that do not appear in the first 100 Browse results of
    # their own lane (447 active competitors), while still taking 102 impressions and ZERO views
    # in 30 days. Those impressions are promoted placement, not organic presence, which is the
    # store-wide pattern that read established.
    #
    # LIVE (77): "Scuba Diving Flashlight Kit IP68 100M Rechargeable Dive Torch + Safety Strobe"
    # NEW  (79): "Underwater Scuba Diving Flashlight IP68 100M Waterproof Dive Torch + LED Strobe"
    #
    # THREE TOKENS ADDED, AND EVERY ONE IS ALREADY TRUE OF THE PRODUCT. Nothing here is a new
    # spec claim, which is the bar the ski kit's "unpadded" copy and fishing_tool_kit_apply's
    # guard_copy() set. Frequency is out of the 25 top-ranked comps in this lane:
    #   + "Underwater"   23/25. The single most common word in the lane and we carried none of
    #                    it. A 100M-rated dive torch is underwater equipment by definition.
    #   + "Waterproof"   14/25. Restates the IP68 rating already in the title and in the aspects.
    #   + "LED"          14/25. **DELIBERATELY ATTACHED TO THE STROBE, NOT THE KIT.** The
    #                    component record documents the strobe as a "water-activated clip-on LED
    #                    marker strobe". It documents NO emitter type for the torch. Nearly every
    #                    dive torch on earth is an LED, but "nearly every" is an assumption, not
    #                    a record, so "LED Strobe" is the honest placement and a bare "LED Dive
    #                    Torch" would not be. Do not move the word left later.
    #
    # THE TRADEOFF, STATED: "Rechargeable", "Kit" and "Safety" drop to stay under eBay's 80-char
    # cap. "Rechargeable" is the one that costs something real, since it is true (18650, battery
    # included) and it is a filter buyers care about. It survives in the aspects and the
    # description. It went rather than "Flashlight" because "Flashlight" is what the ranked comps
    # in this lane actually title themselves, and rather than "IP68 100M" because that pair is
    # this listing's whole moat against the fake-300000LM junk it sits beside.
    #
    # ONE MISSING TOKEN IS LEFT ON THE TABLE: bare "light" (13/25). Fitting it means dropping
    # "Flashlight" or "Diving", which costs more than it buys.
    #
    # Re-read traffic ~2026-09-27 before judging this. A title change forces a re-index dip
    # first, exactly as the scuba rewrite's note says.
    "divelight": {
        "kind": "item", "sku": "KIT-dive-light", "itemId": "158124480574",
        "title": "Underwater Scuba Diving Flashlight IP68 100M Waterproof Dive Torch + LED Strobe",
    },
    "scuba": {
        "kind": "item", "sku": "KIT-scuba-gear-bag", "itemId": "158125441569",
        "title": "Large Mesh Scuba Diving Duffle Bag Snorkeling Gear + Phone Pouch + Anti-Fog Kit",
    },
}


def get_current(t, tok):
    """Return (record, old_title, put_path). record is the full body to re-PUT."""
    if t["kind"] == "group":
        path = f"/sell/inventory/v1/inventory_item_group/{t['key']}"
        ok, rec = L.api("GET", path, tok)
        if not ok:
            sys.exit("Stopped: GET group failed.")
        return rec, (rec.get("title") or ""), path
    else:
        path = f"/sell/inventory/v1/inventory_item/{t['sku']}"
        ok, rec = L.api("GET", path, tok)
        if not ok:
            sys.exit("Stopped: GET item failed.")
        return rec, ((rec.get("product") or {}).get("title") or ""), path


def set_title(t, rec, new):
    if t["kind"] == "group":
        rec["title"] = new
    else:
        rec.setdefault("product", {})["title"] = new
    return rec


def drop_bad_weight(t, rec):
    """Drop stale/invalid packageWeightAndSize before PUT.

    Bulk migration left some inventory items at weight 0.0 POUND, which the
    Inventory API rejects on write with 25709 "Invalid value for weight.value."
    even when the title is the only field changing. These listings are FLAT_RATE
    free ship, so the block is not needed. Items only (groups carry no weight).
    """
    if t["kind"] != "item":
        return
    pw = rec.get("packageWeightAndSize")
    if not pw:
        return
    wv = (pw.get("weight") or {}).get("value")
    if not wv or float(wv) <= 0:
        rec.pop("packageWeightAndSize", None)
        print(f"  (dropped invalid packageWeightAndSize weight={wv} to avoid 25709)")


def sync_registry(item_id, new):
    """Write the new title back into listings.json.

    THIS IS WHY IT EXISTS. Every title this script has ever changed left listings.json
    holding the OLD string, because the write-back was never implemented. Measured
    2026-08-03 by diffing all 16 registry titles against Trading GetItem: 5 of 16 were
    stale, and they were exactly the ones edited here (care, kids, family, drybag) plus
    pro-dive. verify.py reported "IN SYNC. No drift." on the same day because it diffed
    prices and offers and did NOT diff titles. So the registry was wrong about a field for
    two weeks with every guard in the repo reporting green. verify.py now diffs titles too
    (fixed 2026-08-03), so a future miss here gets caught, but do not lean on that: the
    write-back is the fix and the diff is only the alarm.

    CLAUDE.md says listings.json is the SINGLE SOURCE OF TRUTH for live per-listing
    state. A field nothing writes back to and nothing verifies is not a source of truth,
    it is a stale comment that happens to be valid JSON. Never trust the `title` field
    over Trading GetItem; GetItem is authoritative for the LISTING.
    """
    p = Path(__file__).parent / "listings.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    hit = False
    for row in d["listings"]:
        if str(row.get("itemId")) == str(item_id):
            if row.get("title") != new:
                print(f"  listings.json title: {row.get('title')!r} -> {new!r}")
            row["title"] = new
            hit = True
    if not hit:
        print(f"  WARN ItemID {item_id} not in listings.json, registry NOT updated.")
        return
    import registry  # the product files own the rows (2026-10-01); this rebuilds listings.json
    registry.save_listings(d)
    print("  listings.json updated.")


def read_title(t, rec):
    if t["kind"] == "group":
        return rec.get("title") or ""
    return (rec.get("product") or {}).get("title") or ""


def main():
    ap = argparse.ArgumentParser(description="SEO title rewrite (one listing at a time)")
    ap.add_argument("target", choices=sorted(TARGETS.keys()), help="which listing")
    ap.add_argument("--commit", action="store_true", help="PUT live (else dry-run)")
    args = ap.parse_args()

    t = TARGETS[args.target]
    new = t["title"]
    if len(new) > 80:
        sys.exit(f"New title {len(new)} > 80: {new!r}")

    if L.env_name() != "production":
        print(f"WARN env={L.env_name()} (expected production).")

    tok = L.mint_access_token()
    rec, old, path = get_current(t, tok)

    print(f"TARGET  {args.target}  (ItemID {t['itemId']}, {t['kind']})")
    print(f"OLD ({len(old)}): {old}")
    print(f"NEW ({len(new)}): {new}")

    if old == new:
        print("No change needed - title already live.")
        return

    if not args.commit:
        print("\n--- DRY RUN. --commit to PUT live. ---")
        return

    rec = set_title(t, rec, new)
    drop_bad_weight(t, rec)
    ok, resp = L.api("PUT", path, tok, rec)
    if not ok:
        print(json.dumps(resp, ensure_ascii=False)[:800])
        sys.exit("Stopped: PUT failed.")

    # GET-verify against the LIVE record
    ok2, rec2 = L.api("GET", path, tok)
    if not ok2:
        sys.exit("PUT ok but GET-verify failed - check listing manually.")
    live = read_title(t, rec2)
    print("\nGET-VERIFY:")
    print(f"  live title: {live}")
    print("  MATCH exact:", live == new)
    if live == new:
        sync_registry(t["itemId"], live)
        print(f"\nDONE. New title live on ItemID {t['itemId']}.")
        print("Inventory edit keeps same ItemID -> Promoted enrollment intact. Verify in "
              "Seller Hub; if a NEW ItemID was minted, re-add to Promoted Listings @ 4%.")
    else:
        sys.exit("VERIFY MISMATCH - inspect live listing.")


if __name__ == "__main__":
    main()
