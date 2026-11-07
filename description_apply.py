#!/usr/bin/env python3
"""description_apply.py - replace ONE live listing's description with an approved HTML file.

The card fields are the listing key and the first 12 hex of the file's sha256, so the owner's yes
covers exactly the text shown and a changed word needs a new yes (tickets.py). The live text is
saved first to product data/description_backups/, which is also the undo.

    python description_apply.py <key> <file.html>               # dry run: the gate, the card
    python description_apply.py <key> <file.html> --propose     # card for the owner's yes
    python description_apply.py <key> <file.html> --commit      # write it, read it back
    python description_apply.py <key> --restore <backup.html> --commit   # undo (a new yes)

Single SKU listings: the offer's listingDescription (and the inventory item's, when it has one).
Group listings: the inventory_item_group description. COPY dial and caps as autonomy.CLASSES.
"""
import datetime as dt
import hashlib
import html
import json
import re
import sys
from pathlib import Path

import autonomy
import journal
import list as L
import tickets

HERE = Path(__file__).parent
BACKUPS = HERE / "product data" / "description_backups"


def listing(key):
    return next(x for x in json.loads((HERE / "listings.json").read_text(encoding="utf-8"))["listings"]
                if x["key"] == key)


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def plain(desc):
    return html.unescape(re.sub(r"<[^>]+>", " ", desc))


def budget():
    """(ok, reason): COPY's own daily cap and the store-wide proactive cap, from the journal."""
    spent = journal.spent_today("COPY")
    if spent >= autonomy.CLASSES["COPY"]["daily_cap"]:
        return False, f"COPY's daily cap is used: {spent}/{autonomy.CLASSES['COPY']['daily_cap']}"
    wide = sum(journal.spent_today(c) for c in autonomy.CLASSES
               if c not in autonomy.REACTIVE and autonomy.CLASSES[c]["disposition"] == autonomy.AUTO)
    if wide >= autonomy.DAILY_STORE_WIDE_CAP:
        return False, f"the store-wide daily cap is used: {wide}/{autonomy.DAILY_STORE_WIDE_CAP}"
    return True, ""


def read_live(lst, token):
    g = lst.get("groupKey")
    if g:
        ok, grp = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{g}", token)
        return ok and grp, None, None
    ok, off = L.api("GET", f"/sell/inventory/v1/offer/{lst['tiers'][0]['offers'][0]}", token)
    ok2, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{lst['tiers'][0]['skus'][0]}", token)
    return None, ok and off, ok2 and it


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    key = args[0]
    restore = "--restore" in argv
    new = Path(argv[argv.index("--restore") + 1] if restore else args[1]).read_text(encoding="utf-8").strip()
    lst = listing(key)
    bad = [w for _p, w in autonomy.copy_violations(plain(new), key)]
    bad += ["an en or em dash" for d in ("\u2013", "\u2014") if d in new]
    if bad:
        sys.exit(f"Refused, the text fails the copy check: {'; '.join(sorted(set(bad)))}")
    fields = {"desc": digest(new)}
    if "--propose" in argv:
        c = tickets.propose("COPY", key, fields, f"description of {key} ({lst['itemId']}) replaced by "
                            f"the text shown to the owner, {len(new)} characters")
        print(f"card {c['id']}: COPY {key} desc {fields['desc']}")
        return
    if "--commit" not in argv:
        try:
            c = tickets.check("COPY", key, **fields)
            print(f"DRY RUN {key}: card {c['id']} covers it. {budget()[1] or 'Budget left today.'}")
        except tickets.TicketError as e:
            print(f"DRY RUN {key}: {e}")
        return
    ok, why, card = tickets.allowed("COPY", key, **fields)
    if not ok:
        sys.exit(f"{key}: not changed. {why}")
    halted, reason = autonomy.stopped()
    if halted:
        sys.exit(f"{key}: not changed, the kill switch is on: {reason}")
    room, why = budget()
    if not room:
        sys.exit(f"{key}: not changed, {why}; card {card['id']} waits.")
    token = L.mint_access_token()
    grp, off, it = read_live(lst, token)
    if not (grp or off):
        sys.exit(f"{key}: could not read the live listing; nothing changed.")
    old = (grp or {}).get("description") if grp else off.get("listingDescription", "")
    BACKUPS.mkdir(parents=True, exist_ok=True)
    # One backup per write: a second write the same day gets _2, _3, so each undo puts back the text
    # just before ITS write (2026-11-07: the second write reused the first's file, so its undo would
    # have also removed the first change).
    backup = BACKUPS / f"{key}_{dt.date.today().isoformat()}.html"
    n = 2
    while backup.exists():
        backup = BACKUPS / f"{key}_{dt.date.today().isoformat()}_{n}.html"
        n += 1
    backup.write_text(old or "", encoding="utf-8")
    if grp:
        grp["description"] = new
        ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item_group/{lst['groupKey']}", token, grp)
    else:
        off["listingDescription"] = new
        ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{off['offerId']}", token, off)
        if ok and it and (it.get("product") or {}).get("description"):
            it["product"]["description"] = new
            L.api("PUT", f"/sell/inventory/v1/inventory_item/{lst['tiers'][0]['skus'][0]}", token, it)
    if not ok:
        sys.exit(f"{key}: eBay refused the write; card {card['id']} unused. Backup {backup.name}.")
    grp2, off2, _ = read_live(lst, token)
    back = (grp2 or {}).get("description") if grp2 else (off2 or {}).get("listingDescription")
    if (back or "").strip() != new:
        sys.exit(f"{key}: eBay answered OK but reads back different text. Look in Seller Hub; "
                 f"card {card['id']} unused. Undo: python description_apply.py {key} --restore "
                 f"{backup.relative_to(HERE)} --commit")
    journal.record("COPY", key, f"description replaced ({len(old or '')} -> {len(new)} chars)",
                   f"owner '{card.get('quote')}', card {card['id']}",
                   f"python description_apply.py {key} --restore {backup.relative_to(HERE)} --commit "
                   f"(needs a new yes)")
    tickets.redeem(card["id"])
    print(f"{key}: description replaced and read back; card {card['id']} used. Backup {backup.name}.")


if __name__ == "__main__":
    main(sys.argv[1:])
