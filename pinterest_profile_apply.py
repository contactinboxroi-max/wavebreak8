#!/usr/bin/env python3
"""pinterest_profile_apply.py - fix the Pinterest PROFILE fields and board privacy.

WHY THIS EXISTS. Two defects were found live on 2026-09-19, both on the profile rather
than on any pin:

1. THE ONE LINK ON THE PROFILE IS DEAD. `website_url` was set to
   `http://ebay.com/str/wavebreak8` and returns HTTP **410 Gone**. `/str/` is eBay's STORE
   url format, and this account has NO Store subscription (`GetStore` -> ErrorCode 13003),
   so the URL could never have resolved. A visitor who clicks it lands on a dead page. The
   working address is the seller PROFILE: `https://www.ebay.com/usr/wavebreak8`.

2. "Quick Saves" IS PUBLIC and holds 11 pins that are not ours: a Temu ad, a GTHIC ring,
   "Trust the process", and seven untitled pins with no destination. A brand profile whose
   public boards include a stranger's ad reads as careless, and it is the single most
   off-brand thing on the account. Making it SECRET hides it without deleting anything.

SAFETY: dry-run by default. Nothing changes until --commit. This follows the repo's rule
that a write shows its specifics first.

    python pinterest_profile_apply.py                 # show what would change
    python pinterest_profile_apply.py --commit        # apply
    python pinterest_profile_apply.py --board 1124774144375761972 --commit
    python pinterest_profile_apply.py --delete-pins 1124774144375761972 --commit

NO em dashes anywhere (project rule).
"""
import argparse
import sys

import requests

from pinterest_auth import access_token

API = "https://api.pinterest.com/v5"
# The seller PROFILE, not a storefront. /usr/ resolves; /str/ needs a Store subscription.
CORRECT_WEBSITE = "https://www.ebay.com/usr/wavebreak8"

# Quick Saves: the public catch-all that holds personal saves and third-party ads.
QUICK_SAVES = "1124774144375761972"


def headers():
    return {"Authorization": f"Bearer {access_token()}",
            "Content-Type": "application/json"}


def get(path, **params):
    r = requests.get(f"{API}{path}", headers=headers(), params=params, timeout=30)
    if r.status_code != 200:
        sys.exit(f"GET {path} -> HTTP {r.status_code}: {r.text[:400]}")
    return r.json()


def patch(path, payload):
    """PATCH, returning (ok, status, body). Never raises, so a refusal can be reported."""
    r = requests.patch(f"{API}{path}", headers=headers(), json=payload, timeout=30)
    return r.status_code == 200, r.status_code, r.text[:400]


def board_pins(board_id):
    data = get(f"/boards/{board_id}/pins", page_size=100)
    return data.get("items", [])


def show_profile():
    d = get("/user_account")
    print("PROFILE (live):")
    for k in ("username", "business_name", "about", "website_url",
              "profile_image", "pin_count", "board_count"):
        print(f"  {k:16} {d.get(k)}")
    return d


def fix_website(commit):
    d = show_profile()
    current = d.get("website_url") or ""
    print()
    if current == CORRECT_WEBSITE:
        print(f"website_url is ALREADY correct. Nothing to do.")
        return True
    print(f"website_url  {current!r}")
    print(f"         ->  {CORRECT_WEBSITE!r}")
    print("             (/str/ is an eBay Store url and this account has no Store,")
    print("              which is why the current one returns HTTP 410 Gone.)")
    if not commit:
        print("\nDRY RUN. Add --commit to apply.")
        return False

    # Pinterest exposes the business profile under /user_account/businesses. The field name
    # for the site is not documented consistently, so try the known spellings in order and
    # report which one landed rather than silently no-opping.
    for payload in ({"website_url": CORRECT_WEBSITE}, {"website": CORRECT_WEBSITE}):
        ok, status, body = patch("/user_account/businesses", payload)
        if ok:
            print(f"\nPATCH 200 with {list(payload)[0]!r}.")
            break
        print(f"\nPATCH {status} with {list(payload)[0]!r}: {body}")
    else:
        print("\nCOULD NOT set the website through the API. Set it by hand in the UI:")
        print("  Pinterest > Settings > Edit profile > Website")
        return False

    after = (get("/user_account").get("website_url") or "")
    print(f"read back: {after!r}")
    print("MATCH" if after == CORRECT_WEBSITE else "MISMATCH, check the UI")
    return after == CORRECT_WEBSITE


def set_board_private(board_id, commit):
    b = get(f"/boards/{board_id}")
    pins = board_pins(board_id)
    print(f"\nBOARD {b.get('name')!r}  privacy={b.get('privacy')}  pins={len(pins)}")
    if b.get("privacy") == "SECRET":
        print("  already SECRET. Nothing to do.")
        return True
    if not commit:
        print("  -> would set privacy to SECRET (hides it; deletes nothing).")
        return False

    ok, status, body = patch(f"/boards/{board_id}", {"privacy": "SECRET"})
    print(f"  PATCH -> HTTP {status} {body if not ok else ''}")
    if ok:
        after = get(f"/boards/{board_id}").get("privacy")
        print(f"  read back: privacy={after}")
        return after == "SECRET"
    print("  Pinterest refused the privacy change.")
    return False


def delete_board_pins(board_id, commit):
    """LAST RESORT. Irreversible. Only for pins that are NOT ours and NOT wanted."""
    pins = board_pins(board_id)
    ours = [p for p in pins if (p.get("link") or "").startswith("https://www.ebay.com/itm/")]
    theirs = [p for p in pins if p not in ours]
    print(f"\n  {len(pins)} pin(s) in the board: {len(ours)} link to OUR listings, "
          f"{len(theirs)} do not.")
    print("  Only the non-ours ones are candidates, and this DELETES them permanently:")
    for p in theirs:
        title = (p.get("title") or "(untitled)")[:60]
        print(f"    {p['id']}  {title}")
    if not theirs:
        print("  nothing to delete.")
        return True
    if not commit:
        print("\n  DRY RUN. Add --commit to delete. This CANNOT be undone.")
        return False

    deleted = failed = 0
    for p in theirs:
        r = requests.delete(f"{API}/pins/{p['id']}", headers=headers(), timeout=30)
        if r.status_code in (200, 204):
            deleted += 1
        else:
            failed += 1
            print(f"    DELETE {p['id']} -> HTTP {r.status_code}: {r.text[:160]}")
    print(f"\n  deleted {deleted}, failed {failed}")
    return failed == 0


def main():
    ap = argparse.ArgumentParser(description="Fix Pinterest profile fields and board privacy")
    ap.add_argument("--commit", action="store_true", help="apply (default is a dry run)")
    ap.add_argument("--board", default=QUICK_SAVES, help="board id to make private")
    ap.add_argument("--delete-pins", metavar="BOARD_ID",
                    help="LAST RESORT: delete non-ours pins from a board (irreversible)")
    args = ap.parse_args()

    print(f"Pinterest profile apply. {'COMMIT' if args.commit else 'DRY RUN'}\n")
    fixed = fix_website(args.commit)

    if args.delete_pins:
        delete_board_pins(args.delete_pins, args.commit)
    else:
        # Only fall through to the last resort when the private change FAILS, which is what
        # the owner asked for. Deleting personal saves is irreversible and must not be the
        # first thing tried.
        if not set_board_private(args.board, args.commit) and args.commit:
            print("\nPrivate did not take. Falling back to clearing the board:")
            delete_board_pins(args.board, args.commit)
        elif not args.commit:
            print("\nIf SECRET is refused, the fallback is --delete-pins on that board.")

    print("\n" + ("Done." if args.commit else "Nothing changed. Re-run with --commit."))
    if not fixed and not args.commit:
        print("Note: the website fix needs --commit too.")


if __name__ == "__main__":
    main()
