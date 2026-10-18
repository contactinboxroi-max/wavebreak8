#!/usr/bin/env python3
"""order_guard.py - watch an order AFTER it is bought: tracking onto eBay, then delivery.

new_orders.py answers "what still needs buying". Nothing answered what comes next. The store's
only order in 12 months (2026-07-04) was marked shipped with NO tracking number, which is why
eBay's "tracking uploaded on time and validated" reads 0 of 1, and nobody could see where the
parcel was. Both lifetime negatives are delivery failures ("Never got it", and a cancel), so
this is the check that protects the feedback badge.

    python order_guard.py                       # daily check, read-only
    python order_guard.py --auto                # same check, and puts tracking on eBay the
                                                # moment the supplier issues it, IF the owner's
                                                # charter dial for FULFILMENT reads 'auto'.
                                                # When it does not, it says so and sends nothing.
    python order_guard.py link <eBay order> <AliExpress order> [<AliExpress order> ...]
    python order_guard.py upload <eBay order>            # DRY RUN: the tracking it would add
    python order_guard.py upload <eBay order> --commit   # adds it on eBay when the charter allows (FULFILMENT).
        add  --tracking NUMBER --carrier NAME  when the AliExpress read fails or is wrong
    python order_guard.py --selftest

THE LINK. After the owner pays on AliExpress, `link` records which AliExpress order(s) fill
which eBay order in product data/order_links.json (a kit can span several AliExpress orders,
each its own parcel). WRITTEN only by `link`; CHECKED by every daily run, which reads each
linked AliExpress order, so a mistyped number shows as "no tracking yet" and turns into SHIP-BY
RISK at eBay's ship-by time rather than rotting silently. **Commit that file to master straight
away: the daily routine runs on master and cannot see a link that lives on a branch.**

EXIT CODES (daily check): 0 nothing to do, 10 something needs doing, 1 could not be determined.

PROVEN 2026-09-24: `aliexpress.ds.order.tracking.get` is permitted for this app (a made-up
order returned code 1001 "TRACKING DATA NOT FOUND", an application answer). The general
`aliexpress.trade.ds.order.get` is NOT (isv.insufficient-permission), so nothing here uses it.
eBay's GetOrders carries HandleByTime (ship-by) and EstimatedDeliveryTimeMax (the latest date
the buyer was promised), read off the 2026-07-04 order.
NOT PROVEN: (1) the shape of a REAL tracking reply. No real AliExpress order number is on
record, so every reply is saved to product data/ae_api/<id>.tracking.json (gitignored: it can
carry the buyer's town) and an unexpected shape stops instead of guessing. (2) The eBay upload
(Trading CompleteSale): PROVEN, first on order 10-15236-15568 on 2026-10-01 (the daily operator
routine's record), again on 08-15312-74280 on 2026-10-18 (Ack Success, re-read shows the tracking). Before that, a probe with a made-up order was refused by the session's own safety
check before it reached eBay, so the first real upload is the first test. Dry-run it first.
(3) Whether eBay recognises the carrier name AliExpress gives, which "validated" depends on.
"""
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

import list as L
import active_listings as A
import order_prep as OP

HERE = Path(__file__).resolve().parent
LINKS = HERE / "product data" / "order_links.json"
RAW = HERE / "product data" / "ae_api"
WINDOW_DAYS = 60    # covers the 13-33 day promise plus about 25 days of lateness
AT_RISK_DAYS = 5    # warn this long before the latest promised delivery date
STALL_DAYS = 10     # no new tracking scan for this long = stalled
SHIP_BY_WARN = timedelta(days=1)
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
# ponytail: text match on the newest scan. Swap for a status code once a real reply shows one.
DELIVERED = re.compile(r"(?<!un)delivered", re.I)
NOT_DELIVERED = re.compile(r"not delivered|attempt|fail|return", re.I)


def when(s):
    """eBay ISO time or AliExpress epoch (seconds or ms) -> aware datetime, or None."""
    s = "" if s is None else str(s).strip()
    if s.isdigit():
        n = int(s)
        return datetime.fromtimestamp(n / 1000 if n > 1e11 else n, timezone.utc)
    for fmt in ("%Y-%m-%dT%H:%M:%S.%fZ", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(s, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    return None


def day(t):
    return t.strftime("%Y-%m-%d") if t else "?"


def ebay_orders(days=WINDOW_DAYS):
    now = datetime.now(timezone.utc)
    iso = lambda t: t.strftime("%Y-%m-%dT%H:%M:%S.000Z")
    xml = A.trading("GetOrders", L.mint_access_token(),
                    f"<CreateTimeFrom>{iso(now - timedelta(days=days))}</CreateTimeFrom>"
                    f"<CreateTimeTo>{iso(now)}</CreateTimeTo><OrderRole>Seller</OrderRole>"
                    "<OrderStatus>All</OrderStatus><DetailLevel>ReturnAll</DetailLevel>")
    if not re.search(r"<Ack>(Success|Warning)</Ack>", xml):
        raise RuntimeError(f"GetOrders failed: {OP.tagval('LongMessage', xml) or xml[:150]}")
    # ponytail: first page only (100 orders). Paginate when the store sells 100 in 60 days.
    return [{
        "id": OP.tagval("OrderID", o),
        "buyer": OP.tagval("BuyerUserID", o),
        "status": OP.tagval("OrderStatus", o),
        "created": when(OP.tagval("CreatedTime", o)),
        "shipped": when(OP.tagval("ShippedTime", o)),
        "handleBy": when(OP.tagval("HandleByTime", o)),
        "latest": when(OP.tagval("EstimatedDeliveryTimeMax", o)),
        "delivered": when(OP.tagval("ActualDeliveryTime", o)),
        "tracking": sorted(set(re.findall(
            r"<ShipmentTrackingNumber>(.*?)</ShipmentTrackingNumber>", o))),
    } for o in re.findall(r"<Order>(.*?)</Order>", xml, re.S)]


def ae_track(ae_id, tok):
    """Parcels for one AliExpress order: [{number, carrier, last, at, delivered}], or a single
    {"none": ...} (no tracking yet) or {"error": ...} (could not be read)."""
    import aliexpress_api as AE
    reply = AE.call("aliexpress.ds.order.tracking.get",
                    {"ae_order_id": ae_id, "language": "en_US"}, session=tok)
    RAW.mkdir(parents=True, exist_ok=True)
    raw = RAW / f"{ae_id}.tracking.json"
    raw.write_text(json.dumps(reply, indent=1) + "\n")
    err = AE.error_of(reply)
    if err:
        return [{"error": f"AliExpress {ae_id}: {err}"}]
    res = AE.find(reply, "result") or {}
    if str(res.get("ret")).lower() == "false":
        if str(res.get("code")) == "1001":   # observed on a made-up order, 2026-09-24
            return [{"none": f"AliExpress {ae_id}: no tracking yet"}]
        return [{"error": f"AliExpress {ae_id}: {res.get('code')} {res.get('msg')}"}]
    parcels = parse_parcels(res, f"AliExpress {ae_id}")
    return parcels or [
        {"error": f"AliExpress {ae_id}: unexpected reply, read {raw.relative_to(HERE)}"}]


def parse_parcels(res, label):
    """A tracking reply's `result` -> parcel dicts, or [] when the shape is not one we know.

    The pure half of ae_track, split out so a reply shape can be asserted without a live call.

    THE FIELD IS `mail_no`, NOT `logistics_no`. The original name was a guess written before any
    real reply existed, and it made every real order read as an unexpected shape. `logistics_no`
    is still accepted in case some replies use it.

    AN EMPTY `mail_no` IS "NOT SHIPPED YET", NOT A FAILED READ. A parcel record appears as soon
    as the order is paid and carries no number until the seller hands it to a carrier, so
    treating that as unreadable would print COULD NOT CHECK every day until dispatch. A warning
    that fires on the normal case teaches the reader to ignore it, and then the real unreadable
    reply goes past unnoticed. Docstring rule at the top of this file: an unexpected shape stops
    instead of guessing, and this shape is no longer unexpected.
    """
    import aliexpress_api as AE
    lines = AE.as_list(AE.find(res, "tracking_detail_line_list"))
    parcels = []
    for ln in lines:
        if not isinstance(ln, dict):
            return []
        nodes = [n for n in AE.as_list(ln.get("detail_node_list")) if isinstance(n, dict)]
        new = max(nodes, key=lambda n: when(n.get("time_stamp")) or EPOCH) if nodes else {}
        text = " ".join(str(new.get(k) or "") for k in ("tracking_name", "tracking_detail_desc"))
        text = text.strip()
        number = str(ln.get("mail_no") or ln.get("logistics_no") or "").strip()
        if not number:
            parcels.append({"none": f"{label}: not shipped yet"
                                    + (f" ({text})" if text else "")})
            continue
        parcels.append({
            "number": number, "carrier": str(ln.get("carrier_name") or ""),
            "last": text, "at": when(new.get("time_stamp")),
            "delivered": bool(DELIVERED.search(text)) and not NOT_DELIVERED.search(text),
        })
    return parcels


def classify(o, parcels, now):
    """One eBay order -> (STATE, needs_action, plain words), or None when new_orders.py owns it.
    needs_action None means it could not be determined."""
    if o["delivered"]:
        return "DELIVERED", False, f"delivered {day(o['delivered'])} (eBay)"
    if parcels and all(p.get("delivered") for p in parcels):
        return "DELIVERED", False, f"delivered, per the supplier's tracking: {parcels[0]['last']}"
    if not o["shipped"] and not parcels:
        return None   # not bought yet, or bought and not linked: new_orders.py flags it
    bad = [p["error"] for p in parcels if "error" in p]
    if bad:
        return "UNREAD", None, "; ".join(bad)
    numbers = [p for p in parcels if p.get("number")]
    if not o["shipped"]:
        if numbers and len(numbers) == len(parcels):
            return ("TRACKING READY", True, "tracking " + ", ".join(p["number"] for p in numbers)
                    + f". Add it to eBay: python order_guard.py upload {o['id']}")
        due = o["handleBy"]
        if due and now > due - SHIP_BY_WARN:
            return ("SHIP-BY RISK", True, f"eBay's ship-by time is {day(due)} and the supplier has "
                    "not given tracking yet. Check the AliExpress order and the linked number.")
        return "WAITING", False, f"bought, waiting for the supplier to ship (ship-by {day(due)})"
    if not o["tracking"]:
        if numbers:
            return ("TRACKING NOT ON EBAY", True, "marked shipped with no tracking. Add it: "
                    f"python order_guard.py upload {o['id']}")
        return ("NO TRACKING", True, "marked shipped with no tracking number, so nothing can "
                "watch it. Link its AliExpress order.")
    latest = o["latest"]
    if latest and now > latest:
        return ("LATE", True, f"past the latest delivery date eBay promised ({day(latest)}). "
                "Message the buyer before they open a case.")
    if latest and now > latest - timedelta(days=AT_RISK_DAYS):
        return "AT RISK", True, f"eBay's latest delivery date is {day(latest)} and it is not in yet"
    scans = [p["at"] for p in numbers if p.get("at")]
    if scans and now - max(scans) > timedelta(days=STALL_DAYS):
        return ("STALLED", True, f"no tracking movement since {day(max(scans))}. "
                "Ask the AliExpress seller before it becomes late.")
    last = numbers[0]["last"] if numbers else "no scan data (not linked)"
    return "IN TRANSIT", False, f"due by {day(latest)}. Last scan: {last}"


def auto_upload(o, parcels):
    """Put tracking on eBay with no per-order yes. Returns (sent, plain words).

    THE GATE IS THE OWNER'S CHARTER, NOT THIS FLAG. `--auto` only asks the question;
    autonomy.authorize answers it, so a freeze, the daily cap, the loss-streak circuit breaker
    and the FULFILMENT dial all still apply, and a refusal is journalled. There is deliberately
    no way to force a send from here: the flag cannot outvote the charter.
    """
    import autonomy
    numbers = ", ".join(p["number"] for p in parcels if p.get("number"))
    d = autonomy.authorize(
        "FULFILMENT", o["id"],
        f"upload tracking {numbers} to eBay order {o['id']}",
        reversal=(f"python order_guard.py upload {o['id']} --commit "
                  f"--tracking <CORRECTED NUMBER> --carrier <CARRIER>"))
    if not d.ok:
        return False, f"NOT uploaded: {d.reason}"
    # upload() stops with sys.exit on every "not ready" path. Caught here, so one order that
    # cannot upload does not end the run before the orders after it are read.
    try:
        rc = upload(o["id"], True)
    except SystemExit as e:
        return False, f"AUTOMATIC UPLOAD STOPPED, nothing sent: {e.code}"
    if rc == 0:
        return True, "uploaded to eBay automatically (charter FULFILMENT dial reads auto)"
    return False, (f"AUTOMATIC UPLOAD FAILED (exit {rc}). A human has to finish it before "
                   f"eBay's ship-by, and the order is still counted as needing action.")


def load_links():
    return json.loads(LINKS.read_text()) if LINKS.exists() else {}


def check(auto=False):
    now = datetime.now(timezone.utc)
    try:
        orders = ebay_orders()
    except (Exception, SystemExit) as e:
        print(f"COULD NOT READ eBay ORDERS: {type(e).__name__}: {e}")
        print("Nothing is proven about deliveries. Do NOT read this as 'all fine'.")
        return 1
    links, tok, rows = load_links(), None, []
    for o in orders:
        if o["status"] in ("Cancelled", "Inactive"):
            continue
        parcels = []
        if not o["delivered"] and links.get(o["id"]):
            try:
                if tok is None:
                    import aliexpress_api as AE
                    tok = AE.token()
                for ae_id in links[o["id"]]:
                    parcels += ae_track(ae_id, tok)
            except (Exception, SystemExit) as e:
                parcels = [{"error": f"AliExpress read failed: {e}"}]
        verdict = classify(o, parcels, now)
        if verdict:
            rows.append((o, parcels, *verdict))

    if not rows:
        print(f"No bought orders to watch in the last {WINDOW_DAYS} days.")
        return 0
    counts = {}
    for _, _, state, _, _ in rows:
        counts[state] = counts.get(state, 0) + 1
    print(f"{len(rows)} bought order(s): " + ", ".join(f"{n} {s}" for s, n in counts.items()))
    sent = set()
    for o, parcels, state, needs, text in rows:
        mark = "  <-- ACTION" if needs else ("  <-- COULD NOT CHECK" if needs is None else "")
        print(f"  {o['id']}  {o['buyer']}  {state}{mark}\n      {text}")
        if auto and state in ("TRACKING READY", "TRACKING NOT ON EBAY"):
            ok, note = auto_upload(o, parcels)
            print(f"      {note}")
            if ok:
                sent.add(o["id"])
    # A row this run just finished is no longer an action. A row it FAILED to finish still is,
    # which is why `sent` holds only the successes.
    left = [r for r in rows if r[0]["id"] not in sent]
    if any(r[3] is None for r in left):
        return 1
    return 10 if any(r[3] for r in left) else 0


def link(order_id, ae_ids):
    if not ae_ids or not all(re.fullmatch(r"\d{12,20}", a) for a in ae_ids):
        sys.exit("An AliExpress order number is 12 to 20 digits. Nothing saved.")
    if order_id not in {o["id"] for o in ebay_orders()}:
        sys.exit(f"No eBay order {order_id} in the last {WINDOW_DAYS} days. Nothing saved.")
    links = load_links()
    links[order_id] = sorted(set(links.get(order_id, []) + ae_ids))
    LINKS.write_text(json.dumps(links, indent=1, sort_keys=True) + "\n")
    print(f"Linked eBay {order_id} -> AliExpress {', '.join(links[order_id])}.")
    print("Commit product data/order_links.json to master now, or the daily check cannot see it.")
    return 0


def upload(order_id, commit, tracking=None, carrier=None):
    o = next((x for x in ebay_orders() if x["id"] == order_id), None)
    if not o:
        sys.exit(f"No eBay order {order_id} in the last {WINDOW_DAYS} days.")
    if tracking:
        if not re.fullmatch(r"[A-Za-z0-9]{8,40}", tracking):
            sys.exit(f"{tracking!r} does not look like a tracking number. Nothing sent.")
        parcels = [{"number": tracking, "carrier": carrier or ""}]
    else:
        ae_ids = load_links().get(order_id)
        if not ae_ids:
            sys.exit(f"eBay {order_id} is not linked. Run `link` first, or pass --tracking.")
        import aliexpress_api as AE
        tok = AE.token()
        parcels = [p for a in ae_ids for p in ae_track(a, tok)]
    stop = [p.get("error") or p.get("none") for p in parcels if not p.get("number")]
    if stop:
        sys.exit("Not ready, nothing sent: " + "; ".join(stop))
    if carrier:
        for p in parcels:
            p["carrier"] = carrier
    if not all(p["carrier"] for p in parcels):
        sys.exit("No carrier name for every parcel. Pass --carrier NAME. Nothing sent.")
    ours = {p["number"] for p in parcels}
    other = set(o["tracking"]) - ours
    if other:
        sys.exit(f"eBay already holds different tracking ({', '.join(other)}). Not overwriting.")
    if ours <= set(o["tracking"]):
        print(f"eBay {order_id} already carries this tracking. Nothing to do.")
        return 0

    print(f"eBay order {order_id}, buyer {o['buyer']}, ship-by {day(o['handleBy'])}")
    for p in parcels:
        print(f"  tracking {p['number']}  carrier {p['carrier']}")
    body = (f"<OrderID>{escape(order_id)}</OrderID><Shipped>true</Shipped><Shipment>"
            + "".join(f"<ShipmentTrackingDetails><ShipmentTrackingNumber>{escape(p['number'])}"
                      f"</ShipmentTrackingNumber><ShippingCarrierUsed>{escape(p['carrier'])}"
                      "</ShippingCarrierUsed></ShipmentTrackingDetails>" for p in parcels)
            + "</Shipment>")
    if not commit:
        print("DRY RUN. Nothing sent. eBay emails the buyer the tracking itself once it lands.")
        print(f"To send (the owner's charter decides, dial FULFILMENT): python order_guard.py upload {order_id} --commit"
              + (f" --tracking {tracking}" if tracking else "")
              + (f" --carrier {carrier}" if carrier else ""))
        return 0
    # The owner's charter decides (tickets.allowed, dial FULFILMENT). Its "after_first_yes" is
    # the owner's "watch the first one" (FIFTEENTH amendment): the first upload waits for a yes.
    import tickets
    allowed, why, card = tickets.allowed("FULFILMENT", order_id,
                                         tracking=",".join(sorted(ours)))
    if not allowed:
        sys.exit(f"Not sent: {why}")
    print(f"allowed: {why}")
    xml = A.trading("CompleteSale", L.mint_access_token(), body)
    tickets.redeem(card["id"])
    ack = OP.tagval("Ack", xml)
    print(f"CompleteSale Ack: {ack or 'none'}")
    for m in re.findall(r"<LongMessage>(.*?)</LongMessage>", xml, re.S):
        print(f"  eBay says: {m}")
    if ack not in ("Success", "Warning"):
        return 1
    after = next((x for x in ebay_orders() if x["id"] == order_id), {"tracking": []})
    if ours <= set(after["tracking"]):
        print("VERIFIED: eBay's order now shows the tracking.")
        return 0
    print(f"NOT VERIFIED: eBay's order shows {after['tracking'] or 'no tracking'}. Re-check.")
    return 1


def selftest():
    now = datetime(2026, 10, 10, tzinfo=timezone.utc)
    base = {"id": "1", "buyer": "b", "status": "Active", "shipped": None, "delivered": None,
            "handleBy": datetime(2026, 10, 12, tzinfo=timezone.utc), "tracking": [],
            "latest": datetime(2026, 11, 1, tzinfo=timezone.utc)}
    o = lambda **k: {**base, **k}
    parcel = {"number": "LP123", "carrier": "Cainiao", "last": "In transit",
              "at": datetime(2026, 10, 8, tzinfo=timezone.utc), "delivered": False}
    shipped = datetime(2026, 10, 9, tzinfo=timezone.utc)
    state = lambda order, parcels: classify(order, parcels, now)[0]
    assert classify(o(), [], now) is None
    assert state(o(), [{"none": "x"}]) == "WAITING"
    assert state(o(handleBy=datetime(2026, 10, 10, 12, tzinfo=timezone.utc)), [{"none": "x"}]) == "SHIP-BY RISK"
    assert state(o(), [parcel]) == "TRACKING READY"
    assert state(o(), [parcel, {"none": "x"}]) == "WAITING"
    assert state(o(), [{"error": "x"}]) == "UNREAD"
    assert state(o(shipped=shipped), []) == "NO TRACKING"
    assert state(o(shipped=shipped), [parcel]) == "TRACKING NOT ON EBAY"
    s = o(shipped=shipped, tracking=["LP123"])
    assert state(s, [parcel]) == "IN TRANSIT"
    assert state(s, []) == "IN TRANSIT"
    assert state({**s, "latest": datetime(2026, 10, 9, tzinfo=timezone.utc)}, [parcel]) == "LATE"
    assert state({**s, "latest": datetime(2026, 10, 13, tzinfo=timezone.utc)}, [parcel]) == "AT RISK"
    assert state(s, [{**parcel, "at": datetime(2026, 9, 25, tzinfo=timezone.utc)}]) == "STALLED"
    assert state(s, [{**parcel, "delivered": True}]) == "DELIVERED"
    assert state(o(delivered=shipped), []) == "DELIVERED"
    assert DELIVERED.search("Delivered") and not DELIVERED.search("Undelivered")
    assert NOT_DELIVERED.search("Delivery attempted")
    assert when("1790271122557") and when("2026-07-04T09:15:20.000Z") and when("") is None
    # THE SHAPE OF A REAL REPLY, recorded 2026-10-01 off AliExpress order 1122992483096963
    # (the manicure set for eBay 10-15236-15568). A parcel record exists from the moment the
    # order is paid and `mail_no` stays empty until the seller hands it to a carrier.
    node = {"detail_node_list": {"detail_node": [
        {"time_stamp": 1790805214820, "tracking_name": "Package in preparation",
         "tracking_detail_desc": "Your package is being prepared"}]}}
    reply = lambda no: {"ret": True, "code": "", "msg": "", "data": {
        "tracking_detail_line_list": {"tracking_detail": [
            {"carrier_name": "AliExpress Selection Standard", "mail_no": no, **node}]}}}
    waiting = parse_parcels(reply(""), "AE x")
    assert len(waiting) == 1 and "none" in waiting[0] and "error" not in waiting[0], waiting
    assert state(o(), waiting) == "WAITING"
    ready = parse_parcels(reply("LP00123456789"), "AE x")
    assert ready[0]["number"] == "LP00123456789", ready
    assert ready[0]["carrier"] == "AliExpress Selection Standard", ready
    assert state(o(), ready) == "TRACKING READY"
    # A shape nobody has seen must still stop rather than guess.
    assert parse_parcels({"ret": True, "data": {"tracking_detail_line_list": {
        "tracking_detail": ["surprise"]}}}, "AE x") == []

    # --auto must never send when the gate refuses, and the refusal must reach the reader.
    # Both sides are stubbed so this asserts auto_upload's own wiring rather than the charter's
    # current value, which is the owner's to change without breaking a test.
    import autonomy as _auto
    _real_authorize, _real_upload = _auto.authorize, globals()["upload"]
    def _never(*a, **k):
        raise AssertionError("upload ran despite a refusal")
    try:
        _auto.authorize = lambda *a, **k: _auto.Decision(
            False, "test refusal", "SUPERVISED", "FULFILMENT", "1")
        globals()["upload"] = _never
        ok, note = auto_upload(o(), [parcel])
        assert ok is False and "test refusal" in note, note
        # A granted upload that stops (upload's sys.exit) must come back as a failure, not end the run.
        _auto.authorize = lambda *a, **k: _auto.Decision(True, "test grant", "SUPERVISED", "FULFILMENT", "1")
        def _stops(*a, **k):
            sys.exit("Not ready, nothing sent: test")
        globals()["upload"] = _stops
        ok, note = auto_upload(o(), [parcel])
        assert ok is False and "Not ready" in note, note
    finally:
        _auto.authorize, globals()["upload"] = _real_authorize, _real_upload
    print("order_guard selftest: OK")
    return 0


def main():
    argv = sys.argv[1:]
    flag = lambda name: argv[argv.index(name) + 1] if name in argv[:-1] else None
    words = [a for a in argv if not a.startswith("--") and a not in (flag("--tracking"), flag("--carrier"))]
    if "--selftest" in argv:
        return selftest()
    if words[:1] == ["link"] and len(words) >= 3:
        return link(words[1], words[2:])
    if words[:1] == ["upload"] and len(words) == 2:
        return upload(words[1], "--commit" in argv, flag("--tracking"), flag("--carrier"))
    if words:
        sys.exit(__doc__.split("THE LINK")[0])
    return check("--auto" in argv)


if __name__ == "__main__":
    sys.exit(main())
