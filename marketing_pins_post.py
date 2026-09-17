#!/usr/bin/env python3
"""marketing_pins_post.py - push wavebreak8 Pinterest pins via the Pinterest API v5.

Companion to marketing_pins.py (which PREPARES copy). This POSTS. Public publishing = OWNER action,
so it is SAFE BY DEFAULT (dry-run). Owner runs --commit after connecting an account and approving
the cadence.

Data flow (single source of truth, no markdown parsing):
  listings.json  -> live itemId + sku per listing (destination URL, image lookup)
  marketing_pins.COPY -> hook / desc / tags / board per listing
  eBay Inventory API  -> each listing's primary EPS image URL (Pinterest API pins REQUIRE an
                         image URL in media_source; the auto-pull-from-link trick only works for
                         MANUAL website saves, not API-created pins).
  BOARDS (below)  -> Pinterest board_id per board name (owner fills after creating boards)

Cadence + de-dupe: posts at most --max pins per run (default 3, matches the organic drip in
marketing_pins.md), skipping any listing already in the posted-state file so re-runs advance through
the catalog instead of re-posting. State: docs/marketing/pinterest_posted.json.

Setup (owner, one time):
  1. Create a Pinterest BUSINESS account + the boards named in marketing_pins.COPY[*]["board"].
     SEVEN boards are needed as of 2026-09-17, and two of them are new: "Snow Travel and Gear"
     (ski kit) and "Fishing and Angling" (fishing kit).
  2. Create a Pinterest app and get a token that ACTUALLY CARRIES pins:write.
     **THE "Generate Access Tokens" BUTTON ON THE APP PAGE DOES NOT GIVE YOU ONE, AND THIS IS
     THE TRAP.** Measured 2026-09-17 on app 1594926 ("Wavebreak8 Marketing1"): that button mints
     a TRIAL token, the page states "Trial access active", and the scopes it carries are
     pins:read, boards:read, user_accounts:read, ads:read and catalogs:read. There is NO
     pins:write in it, so it can read everything we need and write nothing.
       - It is still worth having: `boards:read` is exactly what `--list-boards` needs, and that
         is the step that fills BOARDS below. Run that first with whatever token you have.
       - CREATING pins needs `pins:write`, which means either "Upgrade access" on that same app
         page, or a standard OAuth flow that requests `pins:write`. Nothing in this repo can
         obtain it.
       - **MEASURED 2026-09-17 WITH THE REAL TOKEN, SO DO NOT RE-DERIVE IT.** The token in
         `.env` authenticates and READS FINE (`GET /v5/boards` returns 200 and six board names),
         and it CANNOT WRITE. A POST to `/v5/pins` with an empty body answers **401**, not 403,
         with: `Missing: ['boards:write', 'pins:write']`.
         **THE STATUS CODE IS THE TRAP: 401 NORMALLY MEANS A BAD CREDENTIAL, AND HERE IT MEANS
         AN INSUFFICIENT SCOPE.** Read the BODY, which names the missing scopes, rather than the
         number. Re-pasting the token cannot fix a 401 that is really a scope refusal, and this
         repo has already paid for that exact mistake once with `EBAY_*_B64`.
         The same 401 means the two missing boards CANNOT be created from here either, because
         that needs `boards:write`. They are 2 taps in the Pinterest UI, or nothing.
         So the whole channel is gated on ONE owner action: "Upgrade access" on app 1594926, or
         an OAuth flow requesting `pins:write` and `boards:write`.
       - WHEN `--commit` REFUSES, READ THE SCOPE OFF THE TOKEN RATHER THAN RE-PASTING THE TOKEN.
         The trial token was never going to write, and re-pasting it looks like a fix while
         changing nothing. This is the same shape as the EBAY_*_B64 quoting episode in the root
         CLAUDE.md, where re-quoting an already-truncated value preserved the truncation
         perfectly.
       - To find out whether a token can write, post ONE pin (`--commit --max 1`). It either
         creates the pin we wanted or fails cleanly; `pin_api` prints the 4xx body and the
         listing is left un-posted and un-recorded for a retry, so nothing is corrupted. There
         is deliberately NO separate scope-probe mode, because that attempt IS the probe.
  3. Put it in .env as PINTEREST_ACCESS_TOKEN=... (NEVER paste tokens in chat). In a cloud
     session there is no .env, so set it as an ENVIRONMENT VARIABLE instead; env vars are read
     once at session start, so that needs a NEW session to take effect.
  4. Fill BOARDS below with each board's id (GET /v5/boards lists them - run with --list-boards).
     An unfilled board means that board's pins are SKIPPED with a printed reason, never guessed.

SAFE BY DEFAULT:
    python marketing_pins_post.py                 # dry-run: prints the pins it WOULD post, no network write
    python marketing_pins_post.py --list-boards   # list your Pinterest boards + ids (read-only)
    python marketing_pins_post.py --commit         # POST up to --max pins LIVE (OWNER runs this)
    python marketing_pins_post.py --commit --max 2 # tighter drip
    python marketing_pins_post.py --commit --only cruise-kit   # post one specific listing

NO em dashes anywhere (project rule).
"""
import json
import sys
import time
from pathlib import Path

import list as L
from marketing_pins import COPY

ROOT = Path(__file__).parent
LISTINGS = ROOT / "listings.json"
STATE = ROOT / "docs" / "marketing" / "pinterest_posted.json"
PIN_API = "https://api.pinterest.com/v5"

# Pinterest board name -> board_id. Owner fills after creating boards (run --list-boards to get ids).
# Board names must match marketing_pins.COPY[*]["board"]. Empty id = that board's pins are SKIPPED.
# FILLED 2026-09-17 from a live GET /boards on account hugiliron (business Wavebreak8), which
# returned exactly 6 boards for 7 names here. The two EMPTY ones below were never created on
# Pinterest, so their kits (ski, fishing) are SKIPPED in silence until someone creates the boards
# and pastes the ids. "Quick Saves" also came back and is deliberately NOT mapped: it is
# Pinterest's own default bucket and filing store pins into it would be untidy, not useful.
BOARDS = {
    "Snorkel and Dive Gear": "1124774144377249358",
    "Family Beach and Pool": "1124774144377249359",
    "Dry Bags and Water Carry": "1124774144377249360",
    "Cruise and Travel": "1124774144377249362",
    "Swim Training": "1124774144377249364",
    # Added 2026-09-17 when the pin sheet was completed. These two did not exist before, because
    # the ski and fishing kits had no COPY entry at all and were being skipped in silence.
    # Still NOT created on Pinterest as of 2026-09-17, so these stay empty and their pins skip.
    "Snow Travel and Gear": "",
    "Fishing and Angling": "",
}


def pin_token():
    tok = L.cfg("PINTEREST_ACCESS_TOKEN")
    if not tok:
        sys.exit("No PINTEREST_ACCESS_TOKEN in .env. See setup notes at top of this file.")
    return tok


def pin_api(method, path, token, body=None):
    import requests
    r = requests.request(
        method, f"{PIN_API}{path}",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        data=json.dumps(body) if body is not None else None, timeout=30,
    )
    ok = r.status_code < 300
    print(f"  {method} {path} -> {r.status_code}")
    if not ok:
        print(f"    {r.text[:400]}")
    return ok, (r.json() if r.text and r.headers.get("content-type", "").startswith("application/json") else {})


def list_boards():
    tok = pin_token()
    ok, resp = pin_api("GET", "/boards?page_size=50", tok)
    if not ok:
        sys.exit("Could not list boards - check token scope (boards:read).")
    print("\nYour Pinterest boards (copy ids into BOARDS):")
    for b in resp.get("items", []):
        print(f"  {b.get('id')}  {b.get('name')}")


def load_state():
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return {"posted": {}}


def save_state(state):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def primary_image(sku, ebay_token, group_key=""):
    """First EPS image URL for this listing (public, Pinterest-usable).

    THE PER-SKU ITEM IS NOT AUTHORITATIVE FOR IMAGES ON EVERY LISTING. Measured 2026-09-17:
    15 of 16 listings carry imageUrls on the item, but family-bundle carries ZERO there and
    NINE on its inventory item GROUP. Reading the item alone returned None for it, so that
    pin would have skipped forever reporting "no primary image found", which reads like a
    missing photo rather than a wrong read. This is the same item/group split the root
    CLAUDE.md already documents for ASPECTS: on a multi-variation listing, the shared
    material lives on the GROUP and the item carries only the variation axis.
    """
    ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{sku}", ebay_token)
    imgs = (it.get("product") or {}).get("imageUrls") or [] if ok else []
    if imgs:
        return imgs[0]
    if group_key:
        gok, g = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{group_key}", ebay_token)
        if gok:
            gimgs = g.get("imageUrls") or []
            if not gimgs:
                for v in (g.get("variants") or []):
                    if v.get("imageUrls"):
                        gimgs = v["imageUrls"]
                        break
            if gimgs:
                return gimgs[0]
    return None


def build_pin(board_id, image_url, hook, desc, tags, link):
    return {
        "board_id": board_id,
        "title": hook[:100],
        "description": (desc + "\n\n" + " ".join(tags))[:800],
        "link": link,
        "alt_text": hook[:500],
        "media_source": {"source_type": "image_url", "url": image_url},
    }


def main():
    args = sys.argv[1:]
    if "--list-boards" in args:
        list_boards()
        return
    commit = "--commit" in args
    force = "--force" in args
    only = None
    if "--only" in args:
        only = args[args.index("--only") + 1]
    max_n = 3
    if "--max" in args:
        max_n = int(args[args.index("--max") + 1])

    data = json.loads(LISTINGS.read_text(encoding="utf-8"))
    state = load_state()
    posted = state["posted"]

    # candidate listings: live + has COPY + (not already posted unless --force) + board id filled
    candidates = []
    for lst in data["listings"]:
        key = lst["key"]
        if only and key != only:
            continue
        c = COPY.get(key)
        if not c:
            continue
        if key in posted and not force:
            continue
        candidates.append((lst, c))

    if not candidates:
        print("Nothing to post (all done, or --only key not found, or no COPY). Use --force to repost.")
        return

    ebay_token = L.mint_access_token()  # to resolve each listing's primary image
    to_post = candidates[:max_n]
    mode = "COMMIT (LIVE post)" if commit else "DRY-RUN"
    print(f"mode={mode}  posting {len(to_post)} of {len(candidates)} candidate(s), max {max_n}\n")

    pin_tok = pin_token() if commit else None
    done = 0
    for lst, c in to_post:
        key = lst["key"]
        board_id = BOARDS.get(c["board"], "")
        link = f"https://www.ebay.com/itm/{lst['itemId']}"
        sku = lst["tiers"][0]["skus"][0]
        img = primary_image(sku, ebay_token)
        print(f"[{key}] board={c['board']!r} id={board_id or 'MISSING'}")
        if not board_id:
            print("  SKIP: board id not filled in BOARDS. Run --list-boards.")
            continue
        if not img:
            print("  SKIP: no primary image found for the listing.")
            continue
        pin = build_pin(board_id, img, c["hook"], c["desc"], c["tags"], link)
        print(f"  title: {pin['title']}")
        print(f"  image: {img}")
        print(f"  link : {link}")
        if not commit:
            print("  DRY-RUN: not posted.")
            continue
        ok, resp = pin_api("POST", "/pins", pin_tok, pin)
        if ok:
            posted[key] = {"pinId": resp.get("id"), "ts": int(time.time())}
            save_state(state)
            done += 1
            print(f"  POSTED pinId={resp.get('id')}")
            time.sleep(2)  # gentle spacing between API posts
        else:
            print("  FAILED - left un-posted, will retry next run.")

    if commit:
        print(f"\nPosted {done} pin(s). State: {STATE}")
    else:
        print("\nDRY-RUN done. Nothing posted. Add --commit (OWNER) to post for real.")


if __name__ == "__main__":
    main()
