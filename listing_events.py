#!/usr/bin/env python3
"""listing_events.py - one step for "a listing changed" (owner, 2026-10-01: "do all 4", item 1).

Ending a listing used to mean six follow-ups by hand (two registry files, the product file, the
volume discount, social posts, diary items), and on 2026-10-01 three listings ended and two of
those follow-ups slipped. Now:

    python listing_events.py ended <key> --reason "..."   # end_listing.py calls this itself
    python listing_events.py sync                          # the daily routine, and after any change

ended(): the product file's status becomes "ended" (registry.py then drops its rows from
listings.json and fulfillment.json), then sync().
sync(), everything that follows the product files, each only as far as the owner's charter allows:
  1. the registry files are rebuilt, or a hand edit to them is reported (registry.py check)
  2. the volume discount drops listings eBay reports as ended (no buyer's price changes), and adds
     a listing the volume guard passes under the VOLUME_JOIN dial (tickets.allowed, auto since
     2026-10-02); one under a PRICING freeze is only reported
  3. social posts about products no longer live are removed (social_sync.py, SOCIAL_POST dial)
  4. a listing whose product file sets a restock rule gets its eBay stock set back after a sale
     lowered it (RESTOCK dial)
  5. a listing's video diary item closes when the listing is no longer live, and any other open
     diary item still naming an ended listing is reported, never rewritten (it needs judgement)
  6. an ad rate or price change the owner approved for a planned day is made on that day, at most
     each class's daily cap (ad_rate.due, price_set.due; owner "Yes 1 to 7 plus drafts", 2026-10-24)
Publishing already does its own part (products.py: rows, ad, video diary) and then calls sync().
Returns plain lines for the owner's message. It never ends a listing itself: end_listing.py does.
"""
import datetime as dt
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
CAL = HERE / "product data" / "autonomy" / "calendar.json"


def _read(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def ended(key, reason, keep_fulfillment=False):
    """The product file says ended; sync() does the rest. [plain lines]."""
    import registry
    path = registry.DIR / f"{key}.json"
    if not path.exists():
        raise SystemExit(f"No product file for {key}")
    r = _read(path)
    r["status"] = "ended"
    r["_endedNote"] = f"Ended {dt.date.today()}: {reason}"
    if keep_fulfillment:
        r.setdefault("registry", {})["keepFulfillment"] = True
    registry._write(path, r)
    registry.build()
    return [f"{key} recorded as ended; its rows left listings.json and fulfillment.json."] + sync()


def diary(live_keys, live_items, today=None, write=True):
    """Close video-<key> items of listings no longer live; report other open items naming an
    ended listing. [plain lines]"""
    import registry
    today = today or dt.date.today().isoformat()
    gone = {k: r for k, r in registry.records().items() if r.get("status") != "live"}
    gone_items = {str((r.get("registry") or {}).get("listing", {}).get("itemId") or
                      (r.get("ebay") or {}).get("itemId") or "") for r in gone.values()} - {""} - live_items
    cal = _read(CAL)
    out, changed = [], False
    for o in cal["obligations"]:
        if o.get("done"):
            continue
        if o["id"].startswith("video-") and o["id"][6:] not in live_keys:
            o["done"], o["last_result"] = today, "Closed: the listing is no longer live."
            changed = True
            out.append(f"Closed diary item {o['id']}: the listing is no longer live.")
            continue
        text = " ".join(str(o.get(f, "")) for f in ("what", "why", "then"))
        # "endedChecked" lists names someone already looked at (kept on purpose, as history).
        named = sorted(({k for k in gone if k in text} | {i for i in gone_items if i in text})
                       - set(o.get("endedChecked") or []))
        if named:
            out.append(f"Diary item {o['id']} (due {o['due']}) still names ended listing(s) "
                       f"{', '.join(named)}: it needs a look.")
    if changed and write:
        CAL.write_text(json.dumps(cal, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return out


def volume(commit=True):
    """Prune ended listings from the volume discount; report the ones that could join. [lines]"""
    import io
    import contextlib
    import list as L
    import volume_pricing_apply as V
    token = L.mint_access_token()
    promos, err = V.existing(token)
    if err is not None:
        return ["Could not read the volume discount; nothing pruned."]
    p = next((p for p in promos if p.get("name") == V.PROMO_NAME), None)
    if not p:
        return []
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        V.sync_listings(p["promotionId"], token, commit, add=False)
    text = buf.getvalue()
    import re
    out = [f"Volume discount: {'pruned' if commit else 'would prune'} {i} (no longer active on eBay)."
           for i in re.findall(r"^\s+- (\d{9,})\s+\(no longer ACTIVE", text, re.M)]
    adds = re.findall(r"^\s+\+ (\d{9,})\s*$", text, re.M)
    if adds and commit:
        # Joining needs no yes since 2026-10-02 (charter dial VOLUME_JOIN, owner "make it
        # automatic"). sync_listings adds only what the volume guard passes; a PRICING freeze
        # on a listing still wins.
        import charter
        import tickets
        keys = {str(r["itemId"]): r.get("key") for r in
                json.loads((Path(__file__).parent / "listings.json").read_text())["listings"]}
        ok = [i for i in adds if not charter.frozen(keys.get(i) or i, "PRICING")]
        gates = [tickets.allowed("VOLUME_JOIN", keys.get(i) or i, itemId=i) for i in ok]
        if ok and all(g[0] for g in gates):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                V.sync_listings(p["promotionId"], token, True, add=True)
            # eBay answers 200 and then drops a listing published minutes earlier (all five on
            # 2026-10-05; each joined on a later try). Only the ids the re-read shows are used
            # up; a dropped one keeps its approved card and the next sync retries it.
            got = buf.getvalue()
            m = re.search(r"STILL MISSING \[([^\]]*)\]", got)
            if not m and "all wanted listings enrolled" not in got:
                out.append(f"Volume discount: the update for {', '.join(ok)} failed before eBay took it; "
                           f"read python volume_pricing_apply.py. The next sync retries it.")
            else:
                missing = re.findall(r"\d{9,}", m.group(1)) if m else []
                joined = [i for i in ok if i not in missing]
                for i, (_, _, card) in zip(ok, gates):
                    if card and i in joined:
                        tickets.redeem(card["id"])
                if joined:
                    out.append(f"Volume discount: added {', '.join(joined)} (charter dial VOLUME_JOIN=auto).")
                if missing:
                    out.append(f"Volume discount: eBay took the request but has not added {', '.join(missing)} "
                               f"yet. A listing published minutes ago is often dropped at first; the next "
                               f"sync retries it under the same approval. No yes is needed.")
            adds = [i for i in adds if i not in ok]
    if commit:
        # A listing eBay dropped at first and took on a later sync (2026-10-05, again 2026-10-28)
        # never passed through the add path above, so its approved card stayed open and the daily
        # message showed finished work as not done. Use up any card whose listing is now enrolled.
        import tickets
        ok_, cur = L.api("GET", f"/sell/marketing/v1/item_promotion/{p['promotionId']}", token)
        enrolled = set((cur.get("inventoryCriterion") or {}).get("listingIds") or []) if ok_ else set()
        for c in tickets.cards():
            iid = str(int(float(c["fields"].get("itemId", 0) or 0)))
            if c["kind"] == "VOLUME_JOIN" and c["state"] == "approved" and iid in enrolled:
                tickets.redeem(c["id"])
                out.append(f"Volume discount: {c['key']} ({iid}) is enrolled; card {c['id']} used.")
    if adds:
        out.append(f"Volume discount: {len(adds)} live listing(s) could join it ({', '.join(adds)}); "
                   f"not added here (a PRICING freeze, or the VOLUME_JOIN dial refused): "
                   f"python volume_pricing_apply.py --commit after the owner's yes.")
    return out


def _stock_units(r):
    """[(sku, offerId)] for every option a listing sells: one for a single product, one per
    colour for a colour listing, one per variation for a kit."""
    if (r.get("variants") or {}).get("options"):
        return [(o["sku"], o["offerId"]) for o in r["variants"]["options"]]
    if r.get("kind") == "kit":
        row = (r.get("registry") or {}).get("listing") or {}
        return [(s, o) for t in row.get("tiers", []) for s, o in zip(t["skus"], t["offers"])]
    e = r.get("ebay") or {}
    return [(e["sku"], e["offerId"])] if e.get("sku") and e.get("offerId") else []


def restock(commit=True):
    """A live listing whose product file sets `restock` {at, to}: each option a sale has lowered to
    `at` or below on eBay is set back to `to` (owner, 2026-10-01: "keep stock at 2. Restock when
    it reaches 1", then "same rule for all"). Quantity only, under the RESTOCK dial. A listing
    whose offers carry no stock of their own (pro-dive) keeps it on the inventory item."""
    import list as L
    import registry
    import tickets
    out, token = [], None
    # 62 live files had no rule until 2026-11-09 (the template lacked it) and the balaclava sold out unseen.
    bare = sorted(k for k, r in registry.records().items() if r.get("status") == "live" and not r.get("restock"))
    if bare:
        out.append(f"Restock: {len(bare)} live listing(s) have no restock rule and will sell out unseen: {', '.join(bare)}")
    for key, r in sorted(registry.records().items()):
        rule = r.get("restock")
        if r.get("status") != "live" or not rule:
            continue
        token = token or L.mint_access_token()
        for sku, offer in _stock_units(r):
            ok, off = L.api("GET", f"/sell/inventory/v1/offer/{offer}", token)
            on_offer = ok and off.get("availableQuantity") is not None
            have = off.get("availableQuantity") if on_offer else None
            if ok and not on_offer:
                ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{sku}", token)
                have = ((it.get("availability") or {}).get("shipToLocationAvailability") or {}).get("quantity") if ok else None
            if have is None:
                out.append(f"Restock: could not read {key} {sku}'s stock on eBay; nothing changed.")
                continue
            if have > rule["at"]:
                continue
            if not commit:
                out.append(f"Restock: {key} {sku} is at {have} on eBay; would set it back to {rule['to']}.")
                continue
            allowed, why, card = tickets.allowed("RESTOCK", key, sku=sku, quantity=rule["to"])
            if not allowed:
                out.append(f"Restock: {key} {sku} is at {have} on eBay and waits: {why}")
                continue
            req = {"sku": sku, "shipToLocationAvailability": {"quantity": rule["to"]}}
            if on_offer:
                req["offers"] = [{"offerId": offer, "availableQuantity": rule["to"]}]
            ok, res = L.api("POST", "/sell/inventory/v1/bulk_update_price_quantity", token,
                            {"requests": [req]})
            codes = [x.get("statusCode") for x in (res or {}).get("responses", [])] if ok else []
            if ok and codes and all(c == 200 for c in codes):
                if card:
                    tickets.redeem(card["id"])
                out.append(f"Restock: {key} {sku} was at {have} on eBay; set back to {rule['to']}.")
            else:
                out.append(f"Restock: {key} {sku} could not be set back to {rule['to']} ({str(res)[:120]}).")
    return out


def sync(commit=True):
    """Everything that follows the product files, brought in line. [plain lines]"""
    import registry
    import social_sync
    out = registry.check()
    if not out:
        registry.build()
    lst = _read(registry.LISTINGS)["listings"]
    live_keys = {l["key"] for l in lst}
    live_items = {str(l["itemId"]) for l in lst}
    import ad_rate
    import price_set
    for step in (lambda: restock(commit), lambda: volume(commit), lambda: social_sync.commit() if commit else [],
                 lambda: diary(live_keys, live_items, write=commit), lambda: ad_rate.due(commit),
                 lambda: price_set.due(commit)):
        try:
            out += step()
        except Exception as e:  # noqa: BLE001, one failed follow-up never hides the others
            out.append(f"A follow-up could not run: {e}")
    return out


def selftest():
    import tempfile
    global CAL
    ok = True
    saved = CAL
    with tempfile.TemporaryDirectory() as td:
        CAL = Path(td) / "cal.json"
        CAL.write_text(json.dumps({"obligations": [
            {"id": "video-gone-kit", "due": "2026-10-04", "what": "x"},
            {"id": "video-live-one", "due": "2026-10-04", "what": "x"},
            {"id": "readout", "due": "2026-10-16", "what": "read mop-holder-6 and 158336386141"},
            {"id": "old", "due": "2026-09-01", "what": "mop-holder-6", "done": "2026-09-02"}]}))
        try:
            lines = diary({"live-one"}, set(), today="2026-10-01")
            cal = json.loads(CAL.read_text())["obligations"]
            checks = [
                ("a dead listing's video item closes", cal[0].get("done") == "2026-10-01"),
                ("a live listing's video item stays open", not cal[1].get("done")),
                ("an open item naming an ended listing is reported",
                 any("readout" in l and "mop-holder-6" in l for l in lines)),
                ("a done item is left alone", not any("'old'" in l or " old " in l for l in lines)),
            ]
        finally:
            CAL = saved
    for label, c in checks:
        print(f"  {label} {'OK' if c else 'FAIL'}")
        ok = ok and c
    return ok


def main():
    a = sys.argv[1:]
    if "--selftest" in a:
        return 0 if selftest() else 1
    if a[:1] == ["ended"] and len(a) > 1:
        reason = a[a.index("--reason") + 1] if "--reason" in a else "ended"
        lines = ended(a[1], reason, keep_fulfillment="--keep-fulfillment" in a)
    elif a[:1] == ["sync"]:
        lines = sync(commit="--dry-run" not in a)
    else:
        print(__doc__)
        return 1
    print("\n".join(lines) if lines else "Everything follows the product files.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
