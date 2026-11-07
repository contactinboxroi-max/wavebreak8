#!/usr/bin/env python3
"""store_status.py - ONE command that answers "how is my store", from any device.

Built for operating the store from a phone or tablet, where running five
scripts and reading five tables is not practical. Each section is one line
unless something is actually wrong.

READ-ONLY. Writes nothing, orders nothing, changes nothing.

    python store_status.py            # the whole picture
    python store_status.py --brief    # only what needs action

EXIT CODES so a scheduled run can branch without parsing text:
    0  nothing needs attention
   10  something needs attention (unshipped order, drift, buyer message, a supplier
       that is dead or not read recently)
    1  status could NOT be determined

SUPPLIERS (added 2026-09-23) is read OFFLINE from the last `suppliers.py --live` run, so this
line costs no AliExpress call. It exists because CLAUDE.md used to carry "which suppliers are
dead" as a sentence, and the sentence was wrong for a day before anyone noticed.

DELIVERY (added 2026-09-24) is `order_guard.py`: orders already bought, their tracking and
their delivery against the latest date eBay promised the buyer. It calls AliExpress only for a
LINKED order still in flight, and saves that raw reply locally (gitignored), nothing else.

Exit 1 is not a formality. A section that fails to read prints FAILED, never
a reassuring zero. The whole repo has been bitten by reads that failed while
wearing the costume of a clean result (GetItem's phantom missing video, the
"0 aspects" store-wide false alarm, GetMyMessages returning nothing when
queried without MessageIDs). A status tool that cannot tell "fine" from
"could not check" is worse than no status tool.
"""
import io
import re
import sys
import contextlib

FAIL = "COULD NOT CHECK"


def _quiet(fn, *a, **kw):
    """Run fn capturing stdout, so section output is ours, not the module's.

    Catches SystemExit deliberately. Several scripts here end with
    sys.exit(main()), and verify.main() exits directly. SystemExit derives from
    BaseException, NOT Exception, so an `except Exception` guard does not see
    it: the first version of this file was killed mid-run by verify's exit and
    terminated with status 0 and no output at all, which reads exactly like
    "everything is fine". Treat the exit code as the return value instead.
    """
    buf = io.StringIO()
    rv = 0
    try:
        with contextlib.redirect_stdout(buf):
            rv = fn(*a, **kw)
    except SystemExit as e:
        rv = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    return rv, buf.getvalue()


def check_orders():
    """Unshipped orders. Returns (line, needs_action, ok)."""
    try:
        import new_orders as N
        rc, out = _quiet(N.main)
        if rc == 1:
            first = (out.strip().splitlines() or ["credentials or API unavailable"])[0]
            return f"ORDERS     {FAIL}: {first[:60]}", False, False
        if rc == 10:
            n = (out.strip().splitlines() or ["order waiting"])[0]
            return f"ORDERS     ACTION: {n}", True, True
        return "ORDERS     nothing unshipped", False, True
    except (Exception, SystemExit) as e:
        return f"ORDERS     {FAIL}: {type(e).__name__}: {e}", False, False


def check_deliveries():
    """Bought orders: tracking onto eBay, then delivery against eBay's promised date."""
    try:
        import order_guard as G
        rc, out = _quiet(G.check)
        first = (out.strip().splitlines() or ["no output"])[0]
        if rc == 1:
            return f"DELIVERY   {FAIL}: {first[:60]}", False, False
        if rc == 10:
            return f"DELIVERY   ACTION: {first}", True, True
        return f"DELIVERY   {first}", False, True
    except (Exception, SystemExit) as e:
        return f"DELIVERY   {FAIL}: {type(e).__name__}: {e}", False, False


def check_drift():
    try:
        import verify
        _, out = _quiet(verify.main)
        if not out.strip():
            return f"PRICING    {FAIL}: verify.py produced no output", False, False
        if "IN SYNC" in out:
            return "PRICING    in sync with live eBay", False, True
        # The count verify.py itself reports. Counting LINES that contain "DRIFT" was wrong
        # twice over: it counted the summary line ("DRIFT: 16 issue(s).") as one row, and it
        # missed rows whose failure reads ERROR or BLIND, so 8 unreadable offers reached the
        # owner as "1 drift row(s)". The number below is drift PLUS unreadable, hence the
        # wording: a read that failed is not a price that moved.
        found = re.search(r"^DRIFT: (\d+) issue\(s\)\.", out, re.M)
        n = found.group(1) if found else "?"
        return (f"PRICING    ACTION: {n} row(s) failed the live check", True, True)
    except (Exception, SystemExit) as e:
        return f"PRICING    {FAIL}: {type(e).__name__}: {e}", False, False


def check_messages():
    """Buyer messages awaiting reply. eBay's own notices are not buyer mail, and neither is a seller writing
    about something this account bought (owner's purchases of 2026-11-07 drew stock replies counted as buyers)."""
    try:
        import list as L
        import active_listings as A
        token = L.mint_access_token()
        xml = A.trading("GetMyMessages", token, "<DetailLevel>ReturnHeaders</DetailLevel>")
        if "<Ack>" not in xml:
            return f"MESSAGES   {FAIL}: no Ack in response (edge-blocked?)", False, False
        blocks = re.findall(r"<Message>(.*?)</Message>", xml, re.S)
        waiting = []
        for b in blocks:
            snd = re.search(r"<Sender>(.*?)</Sender>", b)
            rep = re.search(r"<Replied>(.*?)</Replied>", b)
            item = re.search(r"<ItemID>(.*?)</ItemID>", b)
            if snd and snd.group(1).strip().lower() != "ebay":
                if not rep or rep.group(1).strip().lower() != "true":
                    waiting.append((snd.group(1).strip(), item.group(1) if item else ""))
        buyer = [s for s, _ in waiting]
        if waiting:   # an unreadable purchase list leaves every message counted, the safe way round
            bought = set(re.findall(r"<ItemID>(\d+)</ItemID>", A.trading(
                "GetOrders", token, "<NumberOfDays>30</NumberOfDays><OrderRole>Buyer</OrderRole><OrderStatus>All</OrderStatus>")))
            buyer = [s for s, i in waiting if i not in bought]
        if buyer:
            return (f"MESSAGES   ACTION: {len(buyer)} unanswered from {', '.join(buyer[:3])}",
                    True, True)
        return f"MESSAGES   no buyer mail awaiting reply ({len(blocks)} eBay notices)", False, True
    except (Exception, SystemExit) as e:
        return f"MESSAGES   {FAIL}: {type(e).__name__}: {e}", False, False


def check_suppliers():
    """Dead or unread supplier parts, from the last recorded suppliers.py --live read."""
    try:
        import suppliers
        res, _ = _quiet(suppliers.report)   # report() prints; keep only its (code, line)
        if not isinstance(res, tuple):
            return f"SUPPLIERS  {FAIL}: suppliers.report() exited early ({res})", False, False
        rc, line = res
        if rc == 1:
            return f"SUPPLIERS  {FAIL}: {line[:70]}", False, False
        if rc == 10:
            return f"SUPPLIERS  {line}", True, True
        return f"SUPPLIERS  {line}", False, True
    except (Exception, SystemExit) as e:
        return f"SUPPLIERS  {FAIL}: {type(e).__name__}: {e}", False, False


def main():
    brief = "--brief" in sys.argv[1:]
    rows = [check_orders(), check_deliveries(), check_drift(), check_messages(),
            check_suppliers()]

    action = any(r[1] for r in rows)
    unknown = any(not r[2] for r in rows)

    for line, needs, ok in rows:
        if brief and ok and not needs:
            continue
        print(line)

    print()
    if unknown:
        print("STATUS: UNKNOWN. At least one check could not run, so this is NOT")
        print("        a clean bill of health. Fix the failing check first.")
        return 1
    if action:
        print("STATUS: NEEDS ATTENTION (see ACTION lines above).")
        return 10
    print("STATUS: all clear.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
