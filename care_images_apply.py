#!/usr/bin/env python3
"""care_images_apply.py - swap the rebuilt care hero into the LIVE Snorkel Care Kit
(single-SKU, ItemID 158086617150, SKU KIT-snorkel-care-kit, offer 208951241011).

WHY: the live hero (gallery[0]) was lazy - 3 product photos floating on white, no
header, raw supplier backgrounds. compose_care_images.py rebuilt it in the wavebreak8
style (teal header + framed cards + red benefit band). This replaces ONLY gallery[0];
the value card (gallery[1]) is already clean and stays untouched, as do the raw photos.

Flow: EPS-host care_hero.png (raw multipart UploadSiteHostedPictures) -> GET the
inventory item -> imageUrls[0] = new hero eps -> PUT -> publish the offer -> GET-verify.
Gallery asset only: NO price/offer change, verify.py stays IN SYNC.

SAFE BY DEFAULT: dry-run prints the plan, touches nothing. --commit is live +
irreversible (EPS upload + inventory PUT + republish). OWNER runs --commit.

    python care_images_apply.py            # dry-run
    python care_images_apply.py --commit    # go LIVE (upload + swap hero + republish)
"""
import sys
from pathlib import Path

import list as L
from pro_complete_images_apply import upload_local

SKU = "KIT-snorkel-care-kit"
OFFER_ID = "208951241011"
HERO = Path(__file__).with_name("kit images") / "care_hero.png"


def main():
    commit = "--commit" in sys.argv[1:]
    mode = "COMMIT (LIVE)" if commit else "DRY-RUN"

    if not HERO.exists():
        sys.exit(f"Missing {HERO}. Run: python compose_care_images.py")

    print(f"ENV {L.env_name()}  mode={mode}")
    print(f"SKU {SKU}   offer {OFFER_ID}")
    print("PLAN: EPS-upload care_hero.png -> replace gallery[0] (hero) -> republish.")
    print("      value card gallery[1] + raw photos UNCHANGED.")

    if not commit:
        print("\nDRY-RUN. Nothing uploaded/written. Re-run with --commit to go live.")
        return

    token = L.mint_access_token()

    hero_eps = upload_local(HERO, "care-hero-fix", token)
    print(f"  OK hero -> {hero_eps}")

    ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    if not ok:
        sys.exit("Stopped: could not GET inventory item.")
    imgs = it.get("product", {}).get("imageUrls", [])
    if not imgs:
        sys.exit("Stopped: no imageUrls on item - refuse to blind-write.")
    old0 = imgs[0]
    imgs[0] = hero_eps
    it.setdefault("product", {})["imageUrls"] = imgs[:24]
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{SKU}", token, it)
    print(f"  {'OK' if ok else 'FAIL'} item PUT (hero [0] {old0[-24:]} -> {hero_eps[-24:]})")
    if not ok:
        sys.exit("Stopped: inventory item PUT failed. GET-verify before retry.")

    ok, resp = L.api("POST", f"/sell/inventory/v1/offer/{OFFER_ID}/publish", token)
    if not ok:
        sys.exit("Republish rejected - see error above (item already PUT).")
    print(f"\nLIVE. listingId={resp.get('listingId')}")

    # GET-verify
    ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    v = it.get("product", {}).get("imageUrls", []) if ok else []
    print("\nVERIFY:")
    print(f"  count {len(v)}")
    print(f"  [0] {'OK' if v and v[0] == hero_eps else 'MISMATCH'}")
    print("  run: python verify.py  (expect IN SYNC - gallery-only change)")


if __name__ == "__main__":
    main()
