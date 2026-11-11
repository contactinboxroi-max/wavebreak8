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
  - PRICE AND SHIPPING, only as candidates. The COST WATCH (cost_watch) prices each live product
    file's option at today's item price plus today's US shipping (read by --live for that option),
    and names a listing under WARN_NET ($1) a sale, or whose supplier now quotes more days than
    eBay's promise covers. An API price is a candidate cost; the cart is the authority. The kits'
    parts (no product file) and a part with no sku number are not compared.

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


WARN_NET = 1.00   # owner "yes", 2026-11-02: say so when a listing's worst-case net falls under $1 a sale


def units():
    """(label, money, supplierMaxDays, [(canonical id, sku or None, part)]) for every live product
    file and each of its colour options. Kits have no product file and are not here."""
    from supplier_audit import canon
    for f in sorted((HERE / "product data" / "products").glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        if d.get("status") != "live":
            continue
        days = (d.get("ebay") or {}).get("supplierMaxDays")
        rows = [(d["key"], dict(d.get("money") or {}), d.get("parts") or [])]
        rows += [(f"{d['key']} / {o.get('value')}", dict(d.get("money") or {}, **o), o.get("parts") or [])
                 for o in (d.get("variants") or {}).get("options", [])]
        for label, money, prts in rows:
            out = []
            for p in prts:
                m = re.search(r"/item/(\d+)", p.get("supplierUrl") or "")
                s = re.search(r"sku (\d{10,})", f"{p.get('option', '')} {p.get('note', '')}")
                out.append((canon(m.group(1)) if m else None, s.group(1) if s else None, p))
            yield label, money, days, out


def ship_total(fees):
    """Shipping for one sale from [(supplier product id, fee)]: parts bought from ONE supplier
    product go in one cart and pay its shipping once, the dearest fee read. Until 2026-11-11 every
    part paid its own: the mask 3 pack (three faces of one product, $4.62 each) read as $13.86 of
    shipping and $22.98 a sale against $13.71 on file. Still a candidate: the cart is the authority."""
    once = {}
    for pid, fee in fees:
        once[pid] = max(once.get(pid, 0.0), fee)
    return sum(once.values())


def cost_watch():
    """(rows, matched, unmatched) from the last saved reads: what each live product costs today.

    COST WATCH (owner "yes 4", 2026-10-18, price; owner "yes", 2026-11-02, shipping, days, $1).
    For every live product file (and colour option), each part's option, named by the `sku` number
    its record carries, is priced at today's item price PLUS today's shipping to the US for that
    option (the cheapest the freight read offers, which `--live` records). Today's cost replaces
    costBeforeTax (the item plus shipping on file) and the worst-case net a sale is worked out the
    same way as verify.py's WORST (the highest US tax, list.net_at_tax). When a part's shipping
    was not read, only its item price moves and the row says so. A row is
    (label, cost on file, cost today, net today, days on file, days today, shipping read for all).
    The 2026-11-02 heart bracelet is why: the item rose $2.12 to $2.55, which this caught without
    a word (net $0.89, above $0), and the shipping rose $4.82 to $5.46, which it could not see,
    so the real worst-case net was $0.16; its supplier's quote also went from 14 to 17 days.
    A part with no sku number, or no read, is unmatched, not a pass. An API price is a candidate
    cost; the cart is still the authority (docstring, PRICE).
    """
    import aliexpress_api as A
    import charter
    import list as L
    tax = charter.limit("buyer_tax_ceiling")
    state = load_state()
    rows, matched, unmatched = [], 0, 0
    for label, money, days, prts in units():
        if not money.get("price") or money.get("costBeforeTax") is None:
            continue
        item_up, fees, ship_ok, slowest, whole = 0.0, [], True, None, True
        for pid, sku, p in prts:
            raw = HERE / "product data" / "ae_api" / f"{pid}.product.json"
            if not (pid and sku and raw.exists()):
                unmatched += 1
                whole = False
                continue
            prod, err = A.parse_product(pid, json.loads(raw.read_text(encoding="utf-8")))
            now = next((float(k["price"]) for k in (prod or {}).get("skus", [])
                        if str(k["sku_id"]) == sku and k["price"]), None)
            if now is None:   # dead or the option is gone: the liveness check reports that
                unmatched += 1
                whole = False
                continue
            matched += 1
            item_up += now - float(p["cost"])
            fr = ((state.get(pid) or {}).get("freight") or {}).get(sku) or {}
            if fr.get("fee") is not None:
                fees.append((pid, fr["fee"]))
                slowest = max(slowest or 0, fr["maxDays"])
            else:
                ship_ok = False
        if not prts or not whole:
            continue
        on_file = float(money["costBeforeTax"])
        part_cost = sum(float(p["cost"]) for _, _, p in prts)
        # With every part's shipping read, today's cost is items plus shipping; otherwise only the
        # item prices move and the shipping on file (costBeforeTax minus the parts) stays.
        today = part_cost + item_up + (ship_total(fees) if ship_ok else on_file - part_cost)
        net = round(L.net_at_tax(money["price"], today, tax, money.get("promotedPct") or 0,
                                cat=L.category_of(label.split(" / ")[0])), 2)
        rows.append((label, on_file, round(today, 2), net, days, slowest if ship_ok else None, ship_ok))
    return rows, matched, unmatched


def spare(days_on_file, days_today):
    """Spare days left between eBay's shown latest date (for the policy the days on file pick,
    shipping_policy_apply.SHOWN_LATEST, a reading that drifts: check_shown() reads it live) and
    today's supplier quote plus the days to buy. None when either is unknown. Under MARGIN means
    the store's rule is broken; under 0 means eBay promises a date the supplier cannot meet."""
    import shipping_policy_apply as P
    if not days_on_file or not days_today:
        return None
    return P.SHOWN_LATEST[P.policy_for(days_on_file)] - days_today - P.BUY_DAYS


ACCEPTED_SPARE = 1   # owner "yes", 2026-11-02: a live listing whose supplier slowed by a day may keep 1
                     # spare day instead of moving to a slower policy; new listings keep MARGIN (1 since 2026-11-03)


def promise_short(days_on_file, days_today):
    left = spare(days_on_file, days_today)
    return left is not None and left < ACCEPTED_SPARE


def read_freight(tok, pid, sku):
    """The cheapest US shipping option for one part's option, or an error. One retry: the API
    answers DELIVERY_RATE_LIMIT_FOR_SINGLE_PRODUCT on a quick second read of the same product."""
    import aliexpress_api as A
    for attempt in (1, 2):
        try:
            opts, err = A.freight(pid, sku, tok)
        except Exception as e:   # network, auth: a failed read, never a pass
            opts, err = None, f"{type(e).__name__}: {e}"
        if not err:
            break
        time.sleep(5)
    if err or not opts:
        return {"error": str(err or "no US shipping option")[:80]}
    o = min(opts, key=lambda o: 0 if o.get("free_shipping") else float(o.get("shipping_fee_cent") or 0))
    return {"fee": 0.0 if o.get("free_shipping") else float(o.get("shipping_fee_cent") or 0),
            "maxDays": int(o["max_delivery_days"]), "code": o.get("code")}


def read_live(ids):
    import aliexpress_api as A
    import clock
    day, src = clock.today_str()
    tok = A.token()
    state = load_state()
    skus = {}
    for _, _, _, prts in units():
        for pid, sku, _ in prts:
            if pid and sku:
                skus.setdefault(pid, set()).add(sku)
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
        fr = ""
        if status == ALIVE and pid in skus:   # shipping and days for each option we buy
            state[pid]["freight"] = {}
            for sku in sorted(skus[pid]):
                time.sleep(1.0)
                state[pid]["freight"][sku] = f = read_freight(tok, pid, sku)
                fr += (f"  shipping {f['error']}" if "error" in f
                       else f"  shipping ${f['fee']:.2f}, up to {f['maxDays']} days")
        print(f"  [{i}/{len(ids)}] {pid}  {status}  {reason}{fr}")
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
    print("\nChecks the PRODUCT, not the option we buy. See the docstring.")
    if ended:
        print(f"Skipped {len(ended)} fulfillment.json entr(y/ies) whose listing is not live.")

    try:
        rows, matched, unmatched = cost_watch()
    except (OSError, ValueError, KeyError) as e:
        print(f"\nCOST WATCH could not read the records: {type(e).__name__}: {e}")
        return 1, f"cost watch could not read the records: {type(e).__name__}: {e}"
    low = [r for r in rows if r[3] < WARN_NET]
    short = [r for r in rows if promise_short(r[4], r[5])]
    slower = [r for r in rows if r[4] and r[5] and r[5] > r[4]]
    noship = sum(1 for r in rows if not r[6])
    print(f"\nCOST WATCH  {matched} option(s) matched to the last read, {unmatched} not matched (no sku "
          f"number on file, or no read; kit parts are not compared). {len(rows)} listing(s) priced; "
          f"shipping not read for {noship} (item price only). Under ${WARN_NET:.2f} net a sale at the "
          f"highest US tax: {len(low)}. Supplier slower than on file: {len(slower)}, of which the spare "
          f"days before eBay's latest date fall under {ACCEPTED_SPARE}: {len(short)}.")
    for label, on_file, today, net, d0, d1, ok in sorted(rows, key=lambda r: r[3]):
        flag = [f"NET UNDER ${WARN_NET:.2f}"] if net < WARN_NET else []
        left = spare(d0, d1)
        flag += [("eBay PROMISES SOONER THAN THE SUPPLIER" if left < 0 else f"spare days {left} (rule: 2)")]\
            if promise_short(d0, d1) else []
        flag += [f"slower: {d0} -> {d1} days"] if d0 and d1 and d1 > d0 else []
        if show_all or flag:
            print(f"  {label:<44}  cost ${on_file:.2f} on file, ${today:.2f} today"
                  f"{'' if ok else ' (item only)'}, net ${net:.2f}  {'; '.join(flag)}")

    if dead:
        line = f"ACTION: {len(dead)} DEAD part(s): " + ", ".join(
            f"{i['name'].split(' / ')[0][:40]} (in {', '.join(sorted(i['kits']))})" for _, i, _ in dead)
        return 10, line
    if unread or stale or never:
        n = len(unread) + len(stale) + len(never)
        return 10, f"ACTION: {n} part(s) not read ALIVE in {STALE_DAYS} days, run python suppliers.py --live"
    if short:
        return 10, (f"ACTION: {len(short)} listing(s) have fewer spare delivery days than the rule, at today's "
                    "supplier quote: "
                    + ", ".join(sorted({r[0] for r in short})) + " (python suppliers.py)")
    if low:
        return 10, (f"ACTION: {len(low)} listing(s) now under ${WARN_NET:.2f} net a sale at today's supplier "
                    "cost: " + ", ".join(r[0] for r in sorted(low, key=lambda r: r[3])) + " (python suppliers.py)")
    return 0, (f"all {len(want)} parts ALIVE, last read {last}; every listing at or above ${WARN_NET:.2f} "
               "net and inside its delivery promise")


PROOF_DAYS = 1   # a DEAD read older than yesterday is not proof about today


def dead_proof(key, today=None, want=None, state=None):
    """(ok, words): do the RECORDS show what `end_listing.py --dead-supplier` claims for this listing?

    WHY (2026-11-10): the LISTING_END_DEAD_SUPPLIER dial reads auto, and ending is irreversible, yet the
    tool took the routine's word for "dead, no backup": the flag alone chose the dial. Now code decides.
    True only when a part this live listing uses reads DEAD in a read made today or yesterday, and no
    backup recorded for that part reads ALIVE. Anything else (ALIVE, UNREADABLE, a stale read, a backup
    ready, a supplier that is only slower or stopped quoting freight) is False: that end goes to the
    owner under the LISTING dial, with the reason said."""
    if want is None:
        want, _ = parts()
    state = load_state() if state is None else state
    if today is None:
        import clock
        today = clock.today()[0] or date.today()
    mine = {pid: info for pid, info in want.items() if key in info["kits"]}
    if not mine:
        return False, f"no supplier part of a live listing named {key} is on record"
    why = []
    for pid, info in sorted(mine.items()):
        row = state.get(pid) or {}
        if row.get("status") != DEAD:
            why.append(f"part {pid} reads {row.get('status') or 'never read'}")
            continue
        try:
            age = (today - date.fromisoformat(row["read"])).days
        except (KeyError, ValueError, TypeError):
            age = None
        if age is None or age > PROOF_DAYS or age < 0:
            why.append(f"part {pid} read DEAD on {row.get('read')}, too old to act on: run python suppliers.py --live")
            continue
        ready = [b for b in info["backups"] if (state.get(b) or {}).get("status") == ALIVE]
        if ready:
            why.append(f"part {pid} is DEAD but backup {ready[0]} reads ALIVE: python backups.py swap {pid} {ready[0]}")
            continue
        return True, f"part {pid} read DEAD on {row['read']} ({row.get('reason')}), and no backup on record reads ALIVE"
    return False, "; ".join(why)


def selftest():
    d = date(2026, 11, 10)
    want = {"1": {"name": "a", "kits": {"k"}, "backups": {}},
            "2": {"name": "b", "kits": {"k2"}, "backups": {"9": {}}},
            "3": {"name": "c", "kits": {"k3"}, "backups": {}}}
    dead = lambda day: {"status": DEAD, "reason": "item not found (605)", "read": day}
    cases = [
        ("a part read DEAD today with no backup is proof", dead_proof("k", d, want, {"1": dead("2026-11-10")})[0], True),
        ("yesterday's read still counts", dead_proof("k", d, want, {"1": dead("2026-11-09")})[0], True),
        ("a DEAD read two days old is not proof", dead_proof("k", d, want, {"1": dead("2026-11-08")})[0], False),
        ("a read dated in the future is not proof", dead_proof("k", d, want, {"1": dead("2026-11-12")})[0], False),
        ("an ALIVE part is not proof", dead_proof("k", d, want, {"1": {"status": ALIVE, "read": "2026-11-10"}})[0], False),
        ("an UNREADABLE part is not proof", dead_proof("k", d, want, {"1": {"status": UNREADABLE, "read": "2026-11-10"}})[0], False),
        ("a part never read is not proof", dead_proof("k", d, want, {})[0], False),
        ("a DEAD part with an ALIVE backup is not proof, and names the swap",
         "backups.py swap 2 9" in dead_proof("k2", d, want, {"2": dead("2026-11-10"), "9": {"status": ALIVE}})[1], True),
        ("a DEAD part whose backup is also dead is proof",
         dead_proof("k2", d, want, {"2": dead("2026-11-10"), "9": {"status": DEAD}})[0], True),
        ("a listing with no part on record is not proof", dead_proof("nope", d, want, {})[0], False),
        ("another listing's dead part proves nothing here", dead_proof("k3", d, want, {"1": dead("2026-11-10")})[0], False),
        ("605, 604 and 482 read DEAD; any other error is UNREADABLE, never a pass",
         [verdict(None, e)[0] for e in ("605: x", "604: x", "482: x", "500: x")], [DEAD, DEAD, DEAD, UNREADABLE]),
        ("every option at stock 0 is DEAD, stock on one option is ALIVE",
         [verdict({"skus": [{"stock": "0"}, {"stock": "0"}]}, None)[0], verdict({"skus": [{"stock": "0"}, {"stock": "3"}]}, None)[0]],
         [DEAD, ALIVE]),
        ("three parts of one supplier product pay its shipping once; another product pays its own",
         round(ship_total([("1", 4.62), ("1", 4.62), ("1", 4.62), ("2", 1.99)]), 2), 6.61),
    ]
    for n, got, wanted in cases:
        print(f"  {n} {'OK' if got == wanted else f'FAIL got {got!r} want {wanted!r}'}")
    return all(got == wanted for _, got, wanted in cases)


def main():
    ap = argparse.ArgumentParser(description="Which suppliers are dead right now")
    ap.add_argument("--live", action="store_true", help="re-read every part through the API")
    ap.add_argument("--all", action="store_true", help="also list the parts that are fine")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest() else 1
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
