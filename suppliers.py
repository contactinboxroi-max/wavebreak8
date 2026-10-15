#!/usr/bin/env python3
"""suppliers.py - which suppliers are DEAD right now, printed from records, never from prose.

WHY THIS EXISTS. On 2026-09-23 CLAUDE.md said "Two suppliers are DEAD right now with no
replacement sourced". Both had been replaced the day before (commit 6806552), nothing updated
the sentence, and a session repeated it to the owner as fact. Same shape as the 2026-09-22
due.py lesson: a dated claim written in prose rots, a command does not. So CLAUDE.md no longer
names a dead supplier. It names this command.

    python suppliers.py           # OFFLINE, no credentials: the last recorded read of every part
    python suppliers.py --live    # re-read every part through the AliExpress API, record, print
    python suppliers.py --all     # also list the parts that are fine

BACKUPS (2026-09-28). --live also re-reads every backup `backups.py add` recorded, and a DEAD or
UNREADABLE part is printed with its ALIVE backups and the swap command. A backup never counts
toward the exit code: only the parts a listing uses today do.

A DAILY ROUTINE RUNS --live (06:24 UTC since 2026-09-30, trig_01YHrKMyF6zDsQx4acpGbNxe, see
docs/environments.md) and commits the state file to master, so a fresh session reads a fresh
result offline. If `store_status.py` says the read is stale, that routine is what stopped.

EXIT CODES, same meaning as store_status.py:
    0   every part a live listing uses read ALIVE within STALE_DAYS
   10   needs attention: a DEAD part, an UNREADABLE part, or a read that is missing or stale
    1   could not be determined (the records themselves could not be read)

THE VERDICT WAS CALIBRATED BEFORE IT WAS TRUSTED (2026-09-23), against parts whose fate the
rendered desktop audit had already established:
    605 ITEM_ID_NOT_FOUND    -> DEAD   IPX8 pouch 3256809762426441, page "can not be found"
    482 SHIP_TO_COUNTRY_PROHIBITED -> DEAD  swim buoy 3256807159301515 (2026-09-28)
    604 All SKU Unsaleable   -> DEAD   Beach v3 pouch 3256811467458989, "unavailable in your location"
    every option at stock 0  -> DEAD   RFID wallet 3256806851912377, page "no longer available"
                                       (the API still says onSelling; only the stock gives it away)
    stock on some option     -> ALIVE  neck fan 3256811604169448, replacement wallet 3256806728408611
Any other failure is UNREADABLE, which is NOT a pass. A read that failed must never look like
a clean result (store_status.py's docstring has the list of times this repo paid for that).

WHAT IT CANNOT SEE, stated so nobody upgrades an ALIVE into more than it is:
  - THE OPTION WE BUY. fulfillment.json holds the variant only as prose in `note` ("Pick
    BLACK"), so this checks the PRODUCT. A product can be alive while our colour or size is
    sold out (the Adventure kit's sky-blue 20L, 2026-09-23). That is a separate, option-level
    check that needs the variant as data first.
  - A PAGE THAT REDIRECTS TO A DIFFERENT PRODUCT. The API reads by id. The rendered check
    (`supplier_check.py --all --backend local`, desktop) still covers that shape.
  - PRICE. An API price is a candidate cost; the cart is the authority. Not reported here.

READ-ONLY toward AliExpress and eBay. --live writes only `product data/supplier_status.json`
and the raw replies aliexpress_api.product() already saves under `product data/ae_api/`.
"""
import argparse
import json
import re
import sys
import time
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
FULFILLMENT = HERE / "fulfillment.json"
LISTINGS = HERE / "listings.json"
STATE = HERE / "product data" / "supplier_status.json"

STALE_DAYS = 14   # a read older than this is not evidence about today
ALIVE, DEAD, UNREADABLE = "ALIVE", "DEAD", "UNREADABLE"

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass


def parts():
    """{canonical id: {"name", "kits"}} for every component of a LIVE tracked listing.

    Live = the itemId is in listings.json. fulfillment.json keeps ended listings on purpose
    (the kayak seat is the record of how it was built), and their parts are nobody's problem.
    """
    from supplier_audit import canon
    live = {str(r.get("itemId")): r.get("key")
            for r in json.loads(LISTINGS.read_text(encoding="utf-8"))["listings"]}
    out, ended = {}, set()
    for prod in json.loads(FULFILLMENT.read_text(encoding="utf-8"))["products"]:
        key = live.get(str(prod.get("itemId")))
        if key is None:
            ended.add(prod.get("title", "?")[:40])
            continue
        for tier in prod.get("tiers", []):
            for c in tier.get("components", []):
                m = re.search(r"/item/(\d+)", c.get("supplierUrl") or "")
                if not m:
                    continue
                e = out.setdefault(canon(m.group(1)), {"name": c.get("name", "?"), "kits": set(),
                                                       "backups": {}})
                e["kits"].add(key)
                for b in c.get("backups", []):   # written by backups.py add
                    e["backups"][b["supplierItem"]] = b
    return out, ended


def verdict(p, err):
    """(status, reason, total stock) from one aliexpress_api.product() result."""
    if err:
        code = str(err).split(":")[0].strip()
        if code == "605":
            return DEAD, "item not found (605)", None
        if code == "604":
            return DEAD, "every option unsaleable to the US (604)", None
        if code == "482":   # SHIP_TO_COUNTRY_PROHIBITED. Calibrated 2026-09-28: the swim buoy
            # 3256807159301515 read ALIVE (stock 2) on 09-26 and 482 on 09-28, and the same
            # product was still sold to the US by another store. A refusal to ship, like 604.
            return DEAD, "will not ship to the US (482)", None
        return UNREADABLE, str(err)[:80], None
    stocks = [s.get("stock") for s in p["skus"]]
    known = [int(s) for s in stocks if str(s).isdigit()]
    if stocks and len(known) == len(stocks) and sum(known) == 0:
        return DEAD, f"every option at stock 0 ({len(stocks)} option(s))", 0
    return ALIVE, f"{len(stocks)} option(s)", (sum(known) if known else None)


def load_state():
    if not STATE.exists():
        return {}
    return json.loads(STATE.read_text(encoding="utf-8")).get("parts", {})


def read_live(ids):
    import aliexpress_api as A
    import clock
    day, src = clock.today_str()
    tok = A.token()
    state = load_state()
    for i, pid in enumerate(sorted(ids), 1):
        # ONE retry on an UNREADABLE result, never on DEAD. The first routine run (2026-09-23)
        # read the whistle 3256802388918891 as UNREADABLE on a ConnectionResetError, and two
        # immediate re-reads returned ALIVE with 126,553 in stock: a network blip, not a part.
        # A second failure still records UNREADABLE, which is still not a pass.
        for attempt in (1, 2):
            try:
                p, err = A.product(pid, tok, max_age_hours=0)   # the daily live read
            except Exception as e:  # network, auth: a failed read, never a pass
                p, err = None, f"{type(e).__name__}: {e}"
            status, reason, stock = verdict(p, err)
            if status != UNREADABLE or attempt == 2:
                break
            time.sleep(3)
        state[pid] = {"status": status, "reason": reason, "stock": stock,
                      "title": ((p or {}).get("title") or "")[:90], "read": day,
                      "date_source": src, "via": "aliexpress_api product.get"}
        print(f"  [{i}/{len(ids)}] {pid}  {status}  {reason}")
        time.sleep(0.6)  # the app is rate-limited ("ApiCallLimit ... 1 seconds")
    STATE.write_text(json.dumps({
        "_note": "WRITTEN BY suppliers.py --live, never by hand. One row per canonical "
                 "AliExpress id. Read it with `python suppliers.py`. The verdict rules and what "
                 "they cannot see are in that script's docstring.",
        "parts": dict(sorted(state.items())),
    }, indent=1) + "\n", encoding="utf-8")


def report(show_all=False):
    """Print the report. Returns (exit code, one-line summary)."""
    try:
        want, ended = parts()
        state = load_state()
    except (OSError, ValueError, KeyError) as e:
        line = f"could not read the records: {type(e).__name__}: {e}"
        print(f"SUPPLIERS  {line}")
        return 1, line
    import clock
    today, src = clock.today()   # the container clock has lied here before (CLAUDE.md)
    today = today or date.today()
    dead, unread, stale, never, fine = [], [], [], [], []
    for pid, info in sorted(want.items()):
        row = state.get(pid)
        if row is None:
            never.append((pid, info, None))
            continue
        age = (today - date.fromisoformat(row["read"])).days if row.get("read") else None
        bucket = {DEAD: dead, UNREADABLE: unread}.get(row["status"], fine)
        bucket.append((pid, info, row))
        if row["status"] == ALIVE and (age is None or age > STALE_DAYS):
            fine.remove((pid, info, row))
            stale.append((pid, info, row))
    reads = [r["read"] for r in state.values() if r.get("read")]
    last = max(reads) if reads else None
    print(f"SUPPLIERS  {len(want)} parts used by live listings. "
          f"Last read {last or 'NEVER'}, today {today.isoformat()} ({src}).")

    def show(title, rows):
        if not rows:
            return
        print(f"\n{title} ({len(rows)})")
        for pid, info, row in rows:
            kits = ", ".join(sorted(info["kits"]))
            why = f"{row['reason']}, read {row['read']}" if row else "never read"
            print(f"  {pid}  {info['name'][:44]:<44}  {why}")
            print(f"  {'':16}  used by: {kits}")
            if row and row["status"] in (DEAD, UNREADABLE):
                ready = [(bid, b) for bid, b in info["backups"].items()
                         if state.get(bid, {}).get("status") == ALIVE]
                for bid, b in ready:
                    print(f"  {'':16}  BACKUP READY: {bid} ${b['cost']}, photos {b['photoMatch']}, "
                          f"ALIVE {state[bid]['read']}. python backups.py swap {pid} {bid}")
                if not ready:
                    print(f"  {'':16}  no ALIVE backup on record (python backups.py)")

    show("DEAD: a buyer order for these kits cannot be filled as listed", dead)
    show("UNREADABLE at the last read: NOT a pass", unread)
    show(f"STALE: read ALIVE, but more than {STALE_DAYS} days ago", stale)
    show("NEVER READ", never)
    if show_all:
        show("ALIVE", fine)
    else:
        print(f"\nALIVE ({len(fine)}) within {STALE_DAYS} days. --all lists them.")
    print("\nChecks the PRODUCT, not the option we buy, and not price. See the docstring.")
    if ended:
        print(f"Skipped {len(ended)} fulfillment.json entr(y/ies) whose listing is not live.")

    if dead:
        line = f"ACTION: {len(dead)} DEAD part(s): " + ", ".join(
            f"{i['name'].split(' / ')[0][:40]} (in {', '.join(sorted(i['kits']))})" for _, i, _ in dead)
        return 10, line
    if unread or stale or never:
        n = len(unread) + len(stale) + len(never)
        return 10, f"ACTION: {n} part(s) not read ALIVE in {STALE_DAYS} days, run python suppliers.py --live"
    return 0, f"all {len(want)} parts ALIVE, last read {last}"


def main():
    ap = argparse.ArgumentParser(description="Which suppliers are dead right now")
    ap.add_argument("--live", action="store_true", help="re-read every part through the API")
    ap.add_argument("--all", action="store_true", help="also list the parts that are fine")
    a = ap.parse_args()
    if a.live:
        want, _ = parts()
        spare = {b for info in want.values() for b in info["backups"]} - set(want)
        print(f"Reading {len(want)} parts and {len(spare)} backups through the AliExpress API...")
        read_live(set(want) | spare)
        print()
    rc, _ = report(a.all)
    return rc


if __name__ == "__main__":
    sys.exit(main())
