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
     pins:write in it.
     **FIXED 2026-09-18 BY AN OAUTH FLOW, and it was NOT an app-tier problem.** The OAuth
     authorization-code flow (pinterest_scope_grant.py url --serve) returned
     `GRANTED SCOPES: boards:read boards:write pins:read pins:write user_accounts:read`,
     i.e. the app WAS entitled to write all along and the token button was the only limit.
     The exchange also returns a CONTINUOUS REFRESH TOKEN (60 day, refreshable indefinitely),
     so this is a one-time authorization, not a weekly chore.
       - It superseded the trial token as a READ token too: the trial token EXPIRES after 24h
         and by 2026-09-18 it was answering `401 Authentication failed.` on a plain board GET.
         A trial token is not a durable read credential either. For reading boards, use whatever
         token is current.
       - **THE STATUS CODE WAS A TRAP IN BOTH DIRECTIONS AND THIS IS WORTH KEEPING.** With the
         trial token, a POST to /v5/pins answered **401**, not 403, with
         `Missing: ['boards:write', 'pins:write']`, and 401 normally means a bad credential.
         With the good OAuth token and the write scopes PRESENT, the same POST answers **403**
         with code 29, and the reason is not scopes at all but ACCESS TIER (see below).
         So read the BODY, never the number.
  3. Put it in .env as PINTEREST_ACCESS_TOKEN=... (NEVER paste tokens in chat). In a cloud
     session there is no .env, so set it as an ENVIRONMENT VARIABLE instead; env vars are read
     once at session start, so that needs a NEW session to take effect.
  4. Fill BOARDS below with each board's id (GET /v5/boards lists them - run with --list-boards).
     An unfilled board means that board's pins are SKIPPED with a printed reason, never guessed.

**THE REMAINING BLOCKER IS ACCESS TIER, NOT SCOPE. MEASURED 2026-09-18, DO NOT RE-DERIVE IT.**
With pins:write and boards:write both GRANTED, a live `--commit --max 1` returned:
    403  {"code":29,"message":"Apps with Trial access may not create Pins in production
          https://api.pinterest.com - use API Sandbox https://api-sandbox.pinterest.com instead."}
Per Pinterest's access-tiers doc: Pins and Boards created with Trial access are **visible only to
their creator** as Sandbox entities. So the API can be exercised, and it cannot publish anything
the public can see. No token, scope or header change fixes this; it is an app-level tier.
  - TO GO LIVE, the app needs STANDARD access. The upgrade is on My apps > the app > Upgrade,
    and it requires: Trial already approved; a VIDEO RECORDING of the app completing an action
    through the OAuth flow (a screen recording of a terminal run IS accepted); and a publicly
    reachable privacy policy on a domain associated with the app. Reviews are periodic.
  - UNTIL THEN, real public pins go by hand from docs/marketing/pinterest_pins.md. The web-UI
    driver scripts (pinterest_pins_ui.py, pinterest_audit.py) were PARKED 2026-09-26: Pinterest's
    developer guidelines prohibit automated browsing outside the API, and the Standard-access
    application (submitted 2026-09-26) is under review. The API path below is the future.
  - DO NOT "test" the tier by loosening scopes or re-running OAuth. It was measured once.

SAFE BY DEFAULT:
    python marketing_pins_post.py                 # dry-run: prints the pins it WOULD post, no network write
    python marketing_pins_post.py --list-boards   # list your Pinterest boards + ids (read-only)
    python marketing_pins_post.py --commit         # POST up to --max pins LIVE (OWNER runs this)
    python marketing_pins_post.py --commit --max 2 # tighter drip
    python marketing_pins_post.py --commit --only cruise-kit   # post one specific listing

DESIGN PINS (the P3/P8 layout test, added 2026-09-26):
    python marketing_pins_post.py --designs                    # dry-run, next two in queue order
    python marketing_pins_post.py --designs --sandbox          # same, against the sandbox host
    python marketing_pins_post.py --designs --sandbox --commit --max 1 --only pro-dive-kit --style P3a
    python marketing_pins_post.py --designs --commit --max 2   # posts two designs LIVE
  - Images come from `kit images/pins/<key>__<style>.png`, turned into JPEG and sent as
    image_base64, so nothing needs public hosting.
  - State keys are "<key>::<style>", so one listing can carry all eight styles.
  - --sandbox posts to api-sandbox.pinterest.com and does NOT write the state file: a sandbox
    entity must not mark a real post as done.
  - Every posted pin is read back (board AND link) before the next; any failure STOPS the batch.

SANDBOX TESTING (added 2026-09-26; sandbox needs its OWN token, production tokens 401 there):
    python marketing_pins_post.py --sandbox --list-boards        # read-only; may show NO boards
    python marketing_pins_post.py --sandbox --create-board "Wavebreak8 Sandbox Test"
    python marketing_pins_post.py --designs --sandbox --commit --max 1 --board-id <board id>
  - Sandbox is a SEPARATE universe: production boards are invisible there (measured 2026-09-26:
    GET /boards answered 200 and EMPTY) and a production board id cannot receive a sandbox pin.
    So a sandbox batch needs its own board first, and --board-id points the batch at it.
  - Sandbox pins are visible only to the app owner, but they DO leave creator-only residue in
    the account (measured 2026-09-26: the test board showed up in a production GET /boards;
    see docs/marketing/growth_sop.md).
  - --create-board without --sandbox writes a board on the LIVE profile, so it needs an owner
    yes first, like any other write to the live store.

NO em dashes anywhere (project rule).
"""
import json
import sys
import time
from pathlib import Path

import list as L
import pinterest_auth
from marketing_pins import COPY, held_keys

ROOT = Path(__file__).parent
LISTINGS = ROOT / "listings.json"
STATE = ROOT / "docs" / "marketing" / "pinterest_posted.json"
PIN_API = "https://api.pinterest.com/v5"
SANDBOX_API = "https://api-sandbox.pinterest.com/v5"
API_BASE = PIN_API

# Pinterest board name -> board_id. Owner fills after creating boards (run --list-boards to get ids).
# Board names must match marketing_pins.COPY[*]["board"]. Empty id = that board's pins are SKIPPED.
# ALL SEVEN FILLED 2026-09-18 from a live GET /boards, which returned 8 boards for 7 names here.
# "Quick Saves" came back and is deliberately NOT mapped: it is Pinterest's own default bucket and
# filing store pins into it would be untidy, not useful.
BOARDS = {
    "Snorkel and Dive Gear": "1124774144377249358",
    "Family Beach and Pool": "1124774144377249359",
    "Dry Bags and Water Carry": "1124774144377249360",
    "Cruise and Travel": "1124774144377249362",
    "Swim Training": "1124774144377249364",
    # Created by the owner 2026-09-18. They were EMPTY STRINGS until then, which made the ski and
    # fishing pins SKIP IN SILENCE rather than fail, the same costume as the missing-COPY skip
    # that hid three kits from the pin sheet until 2026-09-17. A filled id means those two pins
    # are now real candidates.
    "Snow Travel and Gear": "1124774144377465215",
    "Fishing and Angling": "1124774144377465217",
}


def pin_token():
    """A usable Pinterest token, refreshing first if it is expired or nearly so.

    An OAuth access token lasts 30 days, so a channel that reads .env directly goes silently
    dead once a month. pinterest_auth refreshes from the continuous refresh token and writes the
    rolled pair back, so this is correct every run without anyone remembering a rotation.
    """
    return pinterest_auth.access_token()


def sandbox_token():
    """Sandbox needs its OWN token: production tokens answer 401 there, and Sandbox tokens are
    refused in production. Get one with:
        python pinterest_scope_grant.py url --serve --sandbox
    """
    tok = L.cfg("PINTEREST_SANDBOX_ACCESS_TOKEN")
    if not tok:
        sys.exit("Missing PINTEREST_SANDBOX_ACCESS_TOKEN in .env. Get it with:\n"
                 "    python pinterest_scope_grant.py url --serve --sandbox")
    return tok


def pin_api(method, path, token, body=None):
    import requests
    r = requests.request(
        method, f"{API_BASE}{path}",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        data=json.dumps(body) if body is not None else None, timeout=30,
    )
    ok = r.status_code < 300
    print(f"  {method} {path} -> {r.status_code}")
    if not ok:
        print(f"    {r.text[:400]}")
    return ok, (r.json() if r.text and r.headers.get("content-type", "").startswith("application/json") else {})


def list_boards():
    tok = sandbox_token() if API_BASE == SANDBOX_API else pin_token()
    ok, resp = pin_api("GET", "/boards?page_size=50", tok)
    if not ok:
        sys.exit("Could not list boards - check token scope (boards:read).")
    print("\nYour Pinterest boards (copy ids into BOARDS):")
    for b in resp.get("items", []):
        print(f"  {b.get('id')}  {b.get('name')}")


def create_board(name):
    """Create a board on whichever host API_BASE points at. For sandbox testing: sandbox boards
    are separate entities, so a sandbox pin needs a sandbox board first."""
    tok = sandbox_token() if API_BASE == SANDBOX_API else pin_token()
    ok, resp = pin_api("POST", "/boards", tok, {
        "name": name,
        "description": "Sandbox test board for design pin batches. Separate from production.",
    })
    if not ok:
        sys.exit("Could not create board - check token scope (boards:write).")
    print(f"\nCreated board {resp.get('id')}  {resp.get('name')!r}")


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


# ---------------------------------------------------------------- design pins (P3/P8 test)
# The layout test posts eight designed images per listing, so this mode differs in four ways:
# the image comes from `kit images/pins/` instead of the eBay listing, the payload is
# image_base64 (nothing needs public hosting), the state key is "<key>::<style>" so one listing
# can carry all eight styles, and every post is read back before the next one runs.
DESIGN_DIR = ROOT / "kit images" / "pins"
DESIGN_STYLES = ["P3a", "P3b", "P3c", "P3d", "P8a", "P8b", "P8c", "P8d"]
DESIGN_LISTINGS = ["pro-dive-kit", "snorkel-care-kit", "kids-snorkel-set",
                   "beach-dry-set-v4", "cruise-kit", "kayak-seat-kit"]
DESIGN_WAVE1 = [("pro-dive-kit", "P3a"), ("kids-snorkel-set", "P3c"),
                ("kayak-seat-kit", "P8b"), ("snorkel-care-kit", "P3b"),
                ("beach-dry-set-v4", "P3d"), ("cruise-kit", "P8a"),
                ("pro-dive-kit", "P8c"), ("kayak-seat-kit", "P8d")]


# The pooled photo test `pin-photo-2026-09` (product data/brand_ab.json), composed by
# compose_pin_photo_test.py: PHA is the plain photo, PHB the in-use photo. It goes FIRST, since the
# layout test's six kits are held or ended. The order alternates the arms, so at 2 to 3 pins a day
# neither arm gets the earlier days or a better weekday.
PHOTO_TEST = [("remote-organizer-4", "PHA"), ("mop-holder-6", "PHB"),
              ("car_seat_gap_filler_2pc_black", "PHA"), ("manicure_set_18pc_green", "PHB"),
              ("knife_sharpener_4stage_red", "PHA"), ("remote-organizer-4", "PHB"),
              ("mop-holder-6", "PHA"), ("car_seat_gap_filler_2pc_black", "PHB"),
              ("manicure_set_18pc_green", "PHA"), ("knife_sharpener_4stage_red", "PHB")]


def design_queue():
    """The photo test first, then layout-test wave 1, then every remaining layout pair."""
    wave1 = list(PHOTO_TEST) + list(DESIGN_WAVE1)
    seen = set(wave1)
    rest = [(key, st) for st in DESIGN_STYLES for key in DESIGN_LISTINGS]
    return wave1 + [p for p in rest if p not in seen]


def design_jpeg_b64(path):
    """PNG to white-backed JPEG to base64. Small payload, and image/jpeg is the content type
    Pinterest's own SDK integration test exercises for image_base64."""
    import base64
    import io
    from PIL import Image
    im = Image.open(path)
    if im.mode != "RGB":
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1])
        im = bg
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def build_design_pin(board_id, b64, hook, desc, tags, link):
    return {
        "board_id": board_id,
        "title": hook[:100],
        "description": (desc + "\n\n" + " ".join(tags))[:800],
        "link": link,
        "alt_text": hook[:500],
        "media_source": {"source_type": "image_base64", "content_type": "image/jpeg",
                         "data": b64},
    }


def design_batch(commit, sandbox, only, style, max_n, force, board_override=None):
    """Post up to max_n designed pins from the queue. STOPS on the first failure or bad
    read-back, because a half-verified batch is worse than a small one."""
    state = load_state()
    posted = state["posted"]
    pairs = []
    for key, st in design_queue():
        if only and key != only:
            continue
        if style and st != style:
            continue
        if not sandbox and not force and f"{key}::{st}" in posted:
            continue
        pairs.append((key, st))
    if not pairs:
        print("Nothing to post (queue done for this filter).")
        return
    pairs = pairs[:max_n]
    mode = "COMMIT" if commit else "DRY-RUN"
    place = "SANDBOX" if sandbox else "PRODUCTION"
    print(f"mode={mode}  env={place}  {len(pairs)} design pin(s), max {max_n}\n")
    tok = (sandbox_token() if sandbox else pin_token()) if commit else None
    done = 0
    for key, st in pairs:
        c = COPY.get(key)
        lst = next((x for x in json.loads(LISTINGS.read_text(encoding="utf-8"))["listings"]
                    if x["key"] == key), None)
        img = DESIGN_DIR / f"{key}__{st}.png"
        print(f"[{key} {st}]")
        if not c or not lst:
            print("  SKIP: no COPY entry or listing for this key.")
            continue
        if key in held_keys():
            print("  SKIP: a frozen kit, no new pins until the kit freeze ends (owner, 2026-09-26).")
            continue
        board_id = board_override or BOARDS.get(c["board"], "")
        if not board_id:
            print("  SKIP: board id not filled in BOARDS. Run --list-boards.")
            continue
        if not img.exists():
            print(f"  SKIP: image not found: {img}")
            continue
        link = f"https://www.ebay.com/itm/{lst['itemId']}"
        board_label = f"OVERRIDE id={board_id}" if board_override else f"{c['board']!r} id={board_id}"
        print(f"  board: {board_label}")
        print(f"  image: {img.name} ({round(img.stat().st_size / 1024)} KB)")
        print(f"  title: {c['hook']}")
        print(f"  link : {link}")
        if not commit:
            print("  DRY-RUN: not posted.\n")
            continue
        b64 = design_jpeg_b64(img)
        pin = build_design_pin(board_id, b64, c["hook"], c["desc"], c["tags"], link)
        ok, resp = pin_api("POST", "/pins", tok, pin)
        if not ok:
            print(f"  FAILED: {resp}")
            print("  BATCH STOPPED. Nothing after this pin runs.")
            return
        pin_id = resp.get("id")
        rok, rp = pin_api("GET", f"/pins/{pin_id}", tok)
        same_link = str(rp.get("link", "")).rstrip("/") == link.rstrip("/")
        if not rok or rp.get("board_id") != board_id or not same_link:
            print(f"  READ-BACK FAILED for {pin_id}: {rp}")
            print("  BATCH STOPPED. The pin may exist; check the board before posting again.")
            return
        print(f"  POSTED {pin_id} (read back: board and link match)")
        if sandbox:
            print("  SANDBOX: state not written.\n")
        else:
            posted[f"{key}::{st}"] = {"pinId": pin_id, "board": c["board"], "style": st,
                                      "ts": int(time.time()), "via": "api-designs"}
            save_state(state)
            print()
        done += 1
        time.sleep(2)
    print(f"Posted {done} pin(s)." if commit else "DRY-RUN done, nothing posted.")


def main():
    args = sys.argv[1:]
    global API_BASE
    if "--sandbox" in args:
        API_BASE = SANDBOX_API
    sandbox = "--sandbox" in args
    designs = "--designs" in args
    if "--list-boards" in args:
        list_boards()
        return
    if "--create-board" in args:
        create_board(args[args.index("--create-board") + 1])
        return
    commit = "--commit" in args
    force = "--force" in args
    only = None
    if "--only" in args:
        only = args[args.index("--only") + 1]
    style = None
    if "--style" in args:
        style = args[args.index("--style") + 1]
    max_n = 3
    if "--max" in args:
        max_n = int(args[args.index("--max") + 1])
    elif designs:
        max_n = 2
    board_override = None
    if "--board-id" in args:
        board_override = args[args.index("--board-id") + 1]
    if designs:
        design_batch(commit, sandbox, only, style, min(max_n, 3), force, board_override)
        return

    data = json.loads(LISTINGS.read_text(encoding="utf-8"))
    state = load_state()
    posted = state["posted"]

    # candidate listings: live + has COPY + (not already posted unless --force) + board id filled
    candidates = []
    held = held_keys()  # the 16 kits, until the kit freeze ends (owner, 2026-09-26)
    for lst in data["listings"]:
        key = lst["key"]
        if only and key != only:
            continue
        c = COPY.get(key)
        if not c or key in held:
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
        # PASS groupKey. Without it, family-bundle resolves no image and skips FOREVER with
        # "no primary image found", which reads like a missing photo rather than a wrong read.
        # Measured 2026-09-17: 15 of 16 listings carry imageUrls on the item, and family-bundle
        # carries ZERO there and NINE on its inventory item GROUP.
        img = primary_image(sku, ebay_token, lst.get("groupKey", ""))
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
            # Explain the two failures that actually happen, because both look like a generic
            # 4xx and neither is fixed by re-running or by touching the token.
            if resp.get("code") == 29:
                print("  BLOCKED ON ACCESS TIER, NOT ON SCOPES.")
                print("  The app has pins:write, and an app on TRIAL access may only create")
                print("  Sandbox pins, visible to the creator alone. Real public pins need")
                print("  STANDARD access (My apps > the app > Upgrade, needs a demo video of the")
                print("  OAuth flow and a public privacy policy).")
                print("  Standard access was SUBMITTED 2026-09-26 and is under review. Until it")
                print("  lands, public pins go out by hand from docs/marketing/pinterest_pins.md")
                print("  (the web-UI scripts are parked).")
                print("  Not retrying: a tier refusal does not change between runs.")
                return
            missing = []
            msg = str(resp.get("message", ""))
            if "Missing:" in msg:
                missing = [s.strip(" []'\"") for s in msg.split("Missing:")[1].split(",")]
            if missing:
                print(f"  SCOPE REFUSAL. The token lacks: {', '.join(missing)}")
                print("  Re-authorize with: python pinterest_scope_grant.py url --serve")
            print("  FAILED - left un-posted, will retry next run.")

    if commit:
        print(f"\nPosted {done} pin(s). State: {STATE}")
    else:
        print("\nDRY-RUN done. Nothing posted. Add --commit (OWNER) to post for real.")


if __name__ == "__main__":
    main()
