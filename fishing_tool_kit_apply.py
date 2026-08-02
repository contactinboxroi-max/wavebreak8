#!/usr/bin/env python3
"""fishing_tool_kit_apply.py - build & list the 4 Piece Angler Fishing Tool Kit.

NEW 16th listing, single-SKU (KIT-fishing-tool-kit), Path-2 China-dropship. FIRST FISHING
listing this store has ever placed. DATA-DECIDED after five counter-seasonal winter lanes
died structurally and the owner chose PIVOT TO PROVEN ADJACENCY: seven lanes scouted on a
verified May 1 - Jul 31 2026 Terapeak window, this the only survivor.

    1 stainless long-nose pliers (split-ring tip + built-in line cutter)
    +  1 304 stainless folding lip gripper (variant E, trigger style)
    +  1 U-shape braid / PE line scissors with blade cap
    +  1 retractable zinger with quick-release clip (1pc)

Category 179997 = Sporting Goods > Fishing > Fishing Equipment > Pliers & Hook Removers.
GetItem-CONFIRMED on 3 live comps in this exact lane (187999274159, 800206847266,
316526468718). GetCategoryFeatures: listable LEAF, variations=true, so the v2 pliers-colour
multi-var idea is viable later. GetCategorySpecifics returned NO required aspects, which does
NOT mean there are none - required specifics surface ONE-PER-ATTEMPT as 25002 on publish.

  *** GATING IS THE ONE UNRESOLVED RISK. *** 25019 only surfaces on publish and this account
  has never listed anywhere in the Fishing tree. --stage is account-safe (the offer stays
  unpublished and buyer-invisible), so stage freely. If --commit returns 25019, do NOT fight
  it: kill the lane and leave the offer unpublished.

*** THE PIECE COUNT IS FOUR AND IT IS NOT NEGOTIABLE UPWARD. *** The earlier draft said six,
because the AliExpress title for 3256809319525846 reads "with Sheath & Lanyard". All six of
that item's gallery frames were then downloaded and looked at: pliers alone, no sheath, no
lanyard anywhere. The wire across the handles is the return spring. The accessory words are
seller SEO stuffing. HONESTY IS THE POSITIONING, same play as the ski kit: the lane pads its
counts (the top comp is a "7-Piece" whose extras are a lanyard and sheaths) and we say "4 real
tools. No padded piece count." on the hero. Do NOT reintroduce the words sheath or lanyard
anywhere. Do NOT claim rustproof or saltwater proof - these are budget stainless tools and
"corrosion resistant" is the true claim.

GALLERY IS 100% OWN-COMPOSED, DELIBERATELY. Six local PNGs (hero + value + one square per
component), all EPS-hosted. NO raw supplier photo is mirrored, which is a break from every
previous kit and is the direct output of the 2026-07-31 image-integrity audit. All 15
downloaded supplier frames were opened and inspected; four carried defects that a careless
build would have shipped:
    gripper index 1 + 2  -> variant A, a 15KG spring scale with a blue "Fish Grip" BRAND
                            LOGO. Wrong product (we ship E, no scale) AND a VeRO exposure.
    scissors index 0     -> "PROBEROS" burned into the top-left corner.
    zinger index 0       -> the 4PCS multi-pack hero. We ship 1pc.
    scissors colour      -> that PDP has no colour axis at all, so the handle colour cannot
                            be pinned. Hence Color aspect = Multicolor, not Black.
None of those are visible from a supplier title or a URL list. Composing our own squares from
measured crops of the clean frames sidesteps all four at once, and being all-EPS also avoids
the self-hosted-alicdn + EPS mix that 25014s a single-SKU listing.

NO packageWeightAndSize. The kit JSON asks for an explicit 1.0 lb, but all 15 live listings
omit it: the fulfillment policy is FLAT_RATE free ship, and sending a package weight against
that policy returns 25101 on publish. Omitting is also what avoids the 25709 trap - that error
comes from a weight that is PRESENT and 0.0 (title_apply.py strips exactly that), not from an
absent one. Precedent wins over the JSON note here.

MARGIN: $24.99 undercuts the $30.14 comp avg by 17% and sits under the top-selling comp at
$27.99. Net $6.63 / 26.5% @12% promoted; mature 4% = 34.5%. The no-pool downside (cart falls
under the $10 Choice threshold, ~$12.73 landed) is 22.0%, which is the agreed floor. DO NOT
REPRICE BELOW $24.99.

SAFE BY DEFAULT:
    python fishing_tool_kit_apply.py           # dry-run: prints plan + payloads, no network
    python fishing_tool_kit_apply.py --stage   # EPS-upload + inventory item + DRAFT offer (unpublished), GET-verify
    python fishing_tool_kit_apply.py --commit  # publish -> LIVE (OWNER runs this)

--stage creates nothing buyer-visible. --commit is the single irreversible step (publish).
OWNER runs --commit after reviewing the staged draft, then enrolls the NEW ItemID in Promoted
Listings General @ 12% (promoted_apply.py "fishing-tool-kit" --commit), appends the ItemID to
volume_pricing_apply.py LISTING_IDS, and attaches fishing_tool_branded.mp4 via Seller Hub.
"""
import json
import sys
from pathlib import Path

import list as L
from pro_complete_images_apply import upload_local

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "fishing_tool_kit.json"
IMG_DIR = Path(__file__).with_name("kit images")

# Gallery order matters: hero is the search thumbnail, value is the second click, then one
# clean square per advertised piece so the count is verifiable image by image.
GALLERY_FILES = [
    (IMG_DIR / "fishing_tool_hero.png",       "fishing-tool-hero"),
    (IMG_DIR / "fishing_tool_value.png",      "fishing-tool-value"),
    (IMG_DIR / "fishing_tool_c1_pliers.png",  "fishing-tool-pliers"),
    (IMG_DIR / "fishing_tool_c2_gripper.png", "fishing-tool-gripper"),
    (IMG_DIR / "fishing_tool_c3_scissors.png", "fishing-tool-scissors"),
    (IMG_DIR / "fishing_tool_c4_zinger.png",  "fishing-tool-zinger"),
]

SKU = "KIT-fishing-tool-kit"
QTY = 2  # slow-velocity rehab: low on-hand
PRICE = "24.99"
CATEGORY = "179997"  # Fishing > Fishing Equipment > Pliers & Hook Removers

TITLE = "4 Piece Fishing Pliers Kit Lip Gripper Braid Line Scissors Zinger Retractor Set"

DESC_HTML = (
    "<h2>4 Piece Angler Tool Kit - grip it, unhook it, cut it</h2>"
    "<p>The hand-tool layer every fishing trip needs and everyone loses. One order, one box: "
    "long-nose pliers, a folding lip gripper, braid-rated scissors and a retractable zinger to "
    "keep them on you. For the shore, bank, pier or kayak angler who already owns the rods and "
    "the tackle and is tired of borrowing someone else's pliers.</p>"
    "<ul>"
    "<li><b>Straight talk first:</b> this is <b>4 real tools. No padded piece count.</b> No "
    "sheath and no lanyard are included, because they are not in the box. Plenty of listings in "
    "this category count accessories and a split ring as separate pieces to reach a bigger "
    "number. We would rather tell you exactly what ships.</li>"
    "<li><b>Lip gripper:</b> 304 stainless, folding, trigger action. Clamps the fish's lower "
    "jaw so it is under control before your hands go anywhere near the hook. No spines, no "
    "gill plates, no fins.</li>"
    "<li><b>Long-nose pliers:</b> stainless jaws that reach into a mouth to back a hook out, a "
    "split-ring tip for changing trebles, and a built-in line cutter in the jaw.</li>"
    "<li><b>Braid line scissors:</b> a dedicated cutter with a blade cap. Braid and PE line "
    "will not cut cleanly with regular scissors or nail clippers. These will. Handle colour "
    "varies (blue, black, red or orange) - the tool is identical either way.</li>"
    "<li><b>Zinger retractor:</b> quick-release clip and a retracting cord, so the scissors "
    "clip to your vest or belt and go straight back where they were. The small tools are the "
    "ones that end up overboard or in the mud.</li>"
    "<li><b>Stainless steel, corrosion resistant.</b> Honest wording on purpose. Rinse them "
    "after a salt trip and they will keep going. Leave them wet in a closed tackle box and no "
    "stainless tool at this price will thank you for it.</li>"
    "</ul>"
    "<p><b>Why the kit:</b> bought one at a time these four are four separate orders and four "
    "lots of shipping, and the zinger is the one nobody thinks to buy until the scissors are "
    "already at the bottom of the lake. This is the whole hand-tool layer at one bundle "
    "price.</p>"
    "<p><b>Tackle-Ready Guarantee:</b> not happy within 30 days? Full refund - we even cover "
    "return shipping. Zero risk.</p>"
    "<p>Fast, tracked shipping. wavebreak8 - outdoor gear that just works.</p>"
)

ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Fishing Pliers"],
    "Bundle Listing": ["Yes"],
    # Multicolor, NOT Black. The pliers, gripper and zinger all ship black + stainless, but the
    # scissors PDP has NO colour axis, so the handle ships blue, black, red or orange at the
    # seller's choice. Item specifics are the first place eBay looks on a not-as-described
    # claim, so an unpinnable colour has to be declared as Multicolor. Same call as Cruise /
    # Adventure / Swim Buoy.
    "Color": ["Multicolor"],
    "Material": ["Stainless Steel"],
    # No "Lanyard Included", no "Sheath Included", no scale or weight capacity. None of the
    # three ship. See the piece-count note in the module docstring.
    "Features": ["Corrosion Resistant", "Line Cutter", "Hook Remover", "Split Ring Tool"],
    "Country/Region of Manufacture": ["China"],
}


def build_inventory_item(gallery):
    return {
        "availability": {"shipToLocationAvailability": {"quantity": QTY}},
        "condition": "NEW",
        "product": {
            "title": TITLE[:80],
            "description": DESC_HTML,
            "aspects": ASPECTS,
            "imageUrls": gallery[:24],
        },
    }


def build_offer():
    return {
        "sku": SKU,
        "marketplaceId": "EBAY_US",
        "format": "FIXED_PRICE",
        "availableQuantity": QTY,
        "categoryId": CATEGORY,
        "listingDescription": DESC_HTML,
        "pricingSummary": {"price": {"value": PRICE, "currency": "USD"}},
        "listingPolicies": {
            "fulfillmentPolicyId": L.cfg("EBAY_FULFILLMENT_POLICY_ID", required=True),
            "paymentPolicyId": L.cfg("EBAY_PAYMENT_POLICY_ID", required=True),
            "returnPolicyId": L.cfg("EBAY_RETURN_POLICY_ID", required=True),
        },
        "merchantLocationKey": L.cfg("EBAY_MERCHANT_LOCATION_KEY", required=True),
    }


def existing_offer_id(sku, token):
    ok, resp = L.api("GET", f"/sell/inventory/v1/offer?sku={sku}", token)
    if ok:
        for off in resp.get("offers", []):
            if off.get("sku") == sku:
                return off.get("offerId")
    return None


def guard_copy():
    """Fail the build if the honesty positioning has been softened.

    This is a real guard, not decoration. The count went from a claimed 6 to a verified 4
    only because someone opened the supplier photos. The words below are exactly the ones
    that would creep back in from a supplier title, and shipping 4 against a claimed 6 is a
    textbook not-as-described case on an 85.7% account.
    """
    blob = (TITLE + " " + DESC_HTML).lower()
    # The description DISCLAIMS the sheath and the lanyard on purpose ("No sheath and no
    # lanyard are included"), so strip the negated forms before scanning. What we are hunting
    # is a bare positive claim, which is what would creep back in from the supplier title.
    for negated in ("no sheath", "no lanyard", "no sheath and no lanyard"):
        blob = blob.replace(negated, "")
    for word in ("sheath", "lanyard", "rustproof", "rust proof", "saltwater proof",
                 "waterproof", "6 piece", "6-piece", "7 piece", "5 piece"):
        if word in blob:
            sys.exit(f"COPY GUARD: banned phrase {word!r} in title/description. "
                     "The kit is 4 pieces and none of those claims are true. See the "
                     "piece-count note in the docstring before changing anything.")
    if "4 real tools" not in blob:
        sys.exit("COPY GUARD: the honesty line '4 real tools' is missing from the description.")


def main():
    args = sys.argv[1:]
    commit = "--commit" in args
    stage = "--stage" in args
    mode = "COMMIT (publish LIVE)" if commit else ("STAGE (draft, not live)" if stage else "DRY-RUN")

    for p, _ in GALLERY_FILES:
        if not p.exists():
            sys.exit(f"Missing {p}. Run: python compose_fishing_tool_images.py")
    if len(TITLE) > 80:
        sys.exit(f"Title {len(TITLE)} > 80: {TITLE!r}")
    guard_copy()

    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))
    verdict = (kit.get("score") or {}).get("verdict")
    if verdict != "GREEN":
        print(f"NOTE verdict={verdict} - review margin before publishing.")

    print(f"ENV {L.env_name()}  mode={mode}")
    print(f"SKU    {SKU}   CAT {CATEGORY} (Fishing - NEVER LISTED IN THIS TREE, gating unknown)")
    print(f"TITLE  ({len(TITLE)}) {TITLE}")
    print(f"PRICE  ${PRICE}   landed ${kit.get('landedTotalEst')}   qty {QTY}")
    print(f"IMAGES {len(GALLERY_FILES)} own-composed PNGs, EPS-hosted. NO raw supplier photos "
          "(image-integrity audit: branded variant / watermark / 4PCS pack shot).")
    print("PIECES 4. Do not let this number grow. No sheath, no lanyard, no scale.")

    if not (stage or commit):
        print("\n--- DRY-RUN (no network). Payloads below. ---")
        gallery = [f"<EPS {slug}>" for _, slug in GALLERY_FILES]
        print(f"\n[item] PUT /sell/inventory/v1/inventory_item/{SKU}")
        print(json.dumps(build_inventory_item(gallery), indent=2, ensure_ascii=False))
        print("\n[offer] POST /sell/inventory/v1/offer")
        print(json.dumps(build_offer(), indent=2, ensure_ascii=False))
        print(f"\n[--commit only] POST /sell/inventory/v1/offer/{{offerId}}/publish")
        print("\nDRY-RUN done. Nothing written. --stage builds the draft (unpublished).")
        return

    token = L.mint_access_token()

    if commit:
        oid = existing_offer_id(SKU, token)
        if not oid:
            sys.exit("No staged offer found. Run --stage first.")
        ok, resp = L.api("POST", f"/sell/inventory/v1/offer/{oid}/publish", token)
        if not ok:
            print("\nPublish rejected.")
            print("  25019 -> the Fishing tree is GATED for this account. Per the kit plan,")
            print("           KILL the lane rather than fight it. The offer stays unpublished")
            print("           and nothing is buyer-visible.")
            print("  25002 -> a REQUIRED item specific for cat 179997. They surface one per")
            print("           attempt, so read the message, add that one aspect to ASPECTS,")
            print("           re-run --stage, then --commit again. This is normal for a tree")
            print("           the account has never listed in.")
            sys.exit("Publish rejected - see error above.")
        print(f"\nLIVE. listingId={resp.get('listingId')}  offerId={oid}")
        print("NEXT: apply readyBlocks to listings.json + fulfillment.json, update CLAUDE.md"
              " Live listings, run verify.py + coverage_audit.py, enroll the NEW ItemID in"
              " Promoted @ 12% via promoted_apply.py \"fishing-tool-kit\" --commit, APPEND the"
              " ItemID to volume_pricing_apply.py LISTING_IDS then run it --commit, and attach"
              " fishing_tool_branded.mp4 via Seller Hub.")
        return

    # ---- STAGE ----
    # 1) EPS-host all six local composed PNGs. All-EPS by construction, so the 25014
    #    self-hosted-alicdn + EPS mix cannot happen here.
    gallery = []
    for path, slug in GALLERY_FILES:
        url = upload_local(path, slug, token)
        print(f"  OK {slug:<22} -> {url}")
        gallery.append(url)

    # 2) inventory item
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{SKU}", token,
                  build_inventory_item(gallery))
    if not ok:
        sys.exit("Stopped: inventory item PUT failed.")
    print(f"  OK inventory_item {SKU}")

    # 3) offer (create or update, stays UNPUBLISHED)
    #
    # Re-staging is normal: aspects live on the inventory_item, so any aspect fix (and cat
    # 179997 will very likely demand one via 25002) means a second --stage run against an
    # offer that already exists and already matches. eBay rejects a no-op offer PUT with a
    # misleading 25002 "Location information not found" even when merchantLocationKey is
    # valid and ENABLED. So: diff first, and only PUT when a field we own actually differs.
    oid = existing_offer_id(SKU, token)
    if oid:
        ok, cur = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
        want = build_offer()
        drift = {k: (cur.get(k), v) for k, v in want.items()
                 if k not in ("listingPolicies",) and cur.get(k) != v} if ok else {"_": ("?", "?")}
        if ok and not drift:
            print(f"  OK offer {oid} already matches - PUT skipped (no-op PUT 25002s)")
        else:
            for k, (have, wantv) in drift.items():
                print(f"  drift {k}: live={have!r} -> want={wantv!r}")
            ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{oid}", token, want)
            print(f"  {'OK' if ok else 'FAIL'} offer update ({oid})")
    else:
        ok, resp = L.api("POST", "/sell/inventory/v1/offer", token, build_offer())
        oid = resp.get("offerId") if ok else None
        print(f"  {'OK' if ok else 'FAIL'} offer create -> {oid}")
    if not ok:
        sys.exit("Stopped: offer create/update failed.")

    # 4) GET-verify staged item + offer
    ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    imgs = it.get("product", {}).get("imageUrls", []) if ok else []
    ok2, off = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
    print("\nVERIFY (staged, unpublished):")
    print(f"  images {len(imgs)} of {len(GALLERY_FILES)}: "
          f"{'ORDER OK' if imgs == gallery else 'MISMATCH - check gallery order'}")
    print(f"  price  {off.get('pricingSummary', {}).get('price', {}).get('value')}  "
          f"cat {off.get('categoryId')}  status {off.get('status')}")
    print(f"\nSTAGED. offerId={oid}. Nothing buyer-visible yet.")
    print("Review, then go LIVE with:  python fishing_tool_kit_apply.py --commit")


if __name__ == "__main__":
    main()
