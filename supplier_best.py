#!/usr/bin/env python3
"""supplier_best.py - for every part a live listing buys: is the same thing cheaper, or as cheap
and faster, at another AliExpress store? (owner, 2026-11-17: "Search for the absolute best
suppliers, whether that be price or about the same price but faster.")

    python supplier_best.py [--only <listing key>] [--per 10]   # search and read, writes the report
    python supplier_best.py --report                            # print the last report

READ-ONLY toward AliExpress and eBay; changes no listing and no product file. It writes only
product data/supplier_best.json. A find is a LEAD: the cart is the authority, and a swap is
`backups.py add` then `backups.py swap` after the owner's yes.

HOW A CANDIDATE COUNTS AS THE SAME THING: its option's own photo looks the same as ours (a
difference hash of the two thumbnails, 10 bits of 64 or fewer apart, so every find needs a
look at the two photos before it is believed: the same mask at two stores read 12 apart, two
different masks 16). Photo FILE names do not work
across stores: One Cart Market Store's three masks are Nice Attire's under other file names. A
candidate with no matching option photo is not reported, so this misses twins shot differently.

WHAT IT COMPARES: our option's price plus the cheapest shipping inside the listing's promise,
against the same for the matching option. One unit, read one option at a time: on 2026-11-17 a
three mask cart was charged its $4.63 shipping three times, which no single read shows. Choice
stores pool a cart ($1.99 under $10, free over); others may charge each line.
"""
import io
import json
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "product data" / "supplier_best.json"
_hash = {}


def dhash(url):
    """64 bit difference hash of an AliExpress image thumbnail, or None."""
    if not url:
        return None
    if url not in _hash:
        try:
            from PIL import Image
            req = urllib.request.Request(url + "_100x100.jpg", headers={"User-Agent": "Mozilla/5.0"})
            im = Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=20).read())).convert("L").resize((9, 8))
            px = list(im.tobytes())
            _hash[url] = sum(1 << i for i in range(64) if px[i + i // 8] > px[i + i // 8 + 1])
        except Exception:
            _hash[url] = None
    return _hash[url]


def near(a, b, bits=10):
    return a is not None and b is not None and bin(a ^ b).count("1") <= bits


def ship(A, pid, sku_id, tok, limit):
    """(fee, min days, max days, code) of the cheapest option inside the promise, or None."""
    import order_prep as OP
    for wait in (0, 20, 45):
        time.sleep(wait)
        opts, err = A.freight(pid, sku_id, tok)
        if not (err and "RATE_LIMIT" in str(err)):
            break
    o, fits = OP.pick_shipping(opts or [], limit)
    if not o:
        return None
    fee = 0.0 if o.get("free_shipping") else float(o.get("shipping_fee_cent") or 0)
    return {"fee": fee, "min": o.get("min_delivery_days"), "max": o.get("max_delivery_days"),
            "code": o.get("code"), "fits": fits}


def our_parts(only=None):
    """{(pid, skuId or option): {...}} for every live component, with the listings using it."""
    import backups as B
    from supplier_audit import canon
    ful, lst = B.load(B.FULFILLMENT), B.load(B.LISTINGS)
    live = {str(r["itemId"]): r for r in lst["listings"]}
    out = {}
    for prod in ful["products"]:
        listing = live.get(str(prod["itemId"]))
        if not listing or (only and listing["key"] != only):
            continue
        for tier in prod["tiers"]:
            for c in tier["components"]:
                pid = canon(B.item_id(c["supplierUrl"]))
                k = (pid, str(c.get("skuId") or c.get("variantPick") or ""))
                row = out.setdefault(k, {"pid": pid, "skuId": c.get("skuId"), "pick": c.get("variantPick"),
                                         "name": c["name"], "itemId": str(prod["itemId"]), "listings": [],
                                         "parts_in_tier": len(tier["components"])})
                if listing["key"] not in row["listings"]:
                    row["listings"].append(listing["key"])
    return list(out.values())


def run(only=None, per=10):
    import aliexpress_api as A
    import clock
    import order_prep as OP
    import winner_match as WM
    from supplier_audit import canon
    tok = A.token()
    day, _ = clock.today_str()
    report = {"read": day, "parts": []}
    parts = our_parts(only)
    print(f"{len(parts)} option(s) to check.", flush=True)
    for i, part in enumerate(parts, 1):
        row = dict(part)
        report["parts"].append(row)
        try:
            p, err = A.product(part["pid"], tok)
            if err:
                row["skip"] = f"our part could not be read: {err}"
                continue
            s, why = OP.pick_sku(p["skus"], part["pick"] or "", part["skuId"])
            if why:
                row["skip"] = f"our option is not pinned: {why[:90]}"
                continue
            limit = OP.max_days_for(part["itemId"])
            mine = ship(A, part["pid"], s["sku_id"], tok, limit)
            if not mine:
                row["skip"] = "no shipping read for our option"
                continue
            row["ours"] = {"price": float(s["price"]), "ship": mine, "total": round(float(s["price"]) + mine["fee"], 2),
                           "limit": limit}
            raw = json.loads((A.RAW_DIR / f"{part['pid']}.product.json").read_text())
            mine_img = s.get("image") or (str(A.find(raw, "image_urls") or "").split(";") or [None])[0]
            h = dhash(mine_img)
            if h is None:
                row["skip"] = "our option's photo could not be read"
                continue
            words = [w for w in (re.sub(r"[^A-Za-z]", "", w) for w in (p["title"] or part["name"]).split()
                                 if not re.search(r"\d", w)) if len(w) > 1]
            rows, seen = [], {part["pid"]}
            for n in (5, 3):
                found = WM.ae_search(tok, " ".join(words[:n]), [])
                if not found:   # the search answers empty when hurried; once more before believing it
                    time.sleep(8)
                    found = WM.ae_search(tok, " ".join(words[:n]), [])
                for r in found:
                    cid = canon(str(r.get("itemId")))
                    if cid not in seen:
                        seen.add(cid)
                        rows.append(r)
            row["searched"], row["finds"] = len(rows), []
            # Cheapest first: a twin dearer than our whole landed cost cannot win on price.
            price = lambda r: float(re.sub(r"[^\d.]", "", str(r.get("targetSalePrice") or "")) or 1e9)
            for r in sorted(rows, key=price)[:per]:
                cid = canon(str(r.get("itemId")))
                cp, cerr = A.product(cid, tok)
                if cerr or not cp["skus"]:
                    continue
                craw = json.loads((A.RAW_DIR / f"{cid}.product.json").read_text())
                chero = (str(A.find(craw, "image_urls") or "").split(";") or [None])[0]
                skus = [x for x in cp["skus"] if x["price"] and int(x["stock"] or 0) > 0][:60]
                with ThreadPoolExecutor(8) as ex:
                    hs = list(ex.map(lambda x: dhash(x.get("image") or chero), skus))
                twins = [x for x, hh in zip(skus, hs) if near(h, hh)]
                if not twins:
                    continue
                t = min(twins, key=lambda x: float(x["price"]))
                theirs = ship(A, cid, t["sku_id"], tok, limit)
                if not theirs:
                    continue
                total = round(float(t["price"]) + theirs["fee"], 2)
                row["finds"].append({"pid": cid, "sku": t["sku_id"], "props": t["props"], "price": float(t["price"]),
                                     "ship": theirs, "total": total, "stock": t["stock"],
                                     "orders": r.get("orders"), "rating": r.get("evaluateRate"),
                                     "title": (cp["title"] or "")[:70]})
        except Exception as e:   # one bad part must not lose the run
            row["skip"] = f"failed: {str(e)[:120]}"
        finally:
            OUT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
            print(f"{i}/{len(parts)} {part['name'][:40]}: "
                  f"{row.get('skip') or str(len(row.get('finds', []))) + ' twin(s)'}", flush=True)
    return 0


def verdict(o, f):
    """'cheaper', 'faster' or None for one find against ours."""
    if not f["ship"]["fits"]:
        return None
    if f["total"] <= o["total"] - max(0.30, 0.05 * o["total"]):
        return "cheaper"
    if f["total"] <= o["total"] + 0.25 and int(f["ship"]["max"] or 99) <= int(o["ship"]["max"] or 0) - 2:
        return "faster"
    return None


def show():
    rep = json.loads(OUT.read_text(encoding="utf-8"))
    parts = rep["parts"]
    skipped = [p for p in parts if p.get("skip")]
    print(f"SUPPLIER BEST  read {rep['read']}: {len(parts)} option(s), {len(skipped)} not compared.\n")
    for p in parts:
        if p.get("skip"):
            continue
        o = p["ours"]
        good = sorted(((verdict(o, f), f) for f in p["finds"] if verdict(o, f)), key=lambda x: x[1]["total"])
        if not good:
            continue
        print(f"{', '.join(p['listings'])}: {p['name']}"
              + (f"  [one of {p['parts_in_tier']} parts in its cart]" if p["parts_in_tier"] > 1 else ""))
        print(f"   now   {p['pid']}  ${o['price']:.2f} + ${o['ship']['fee']:.2f} ship = ${o['total']:.2f}, "
              f"{o['ship']['min']} to {o['ship']['max']} days")
        for v, f in good[:3]:
            print(f"   {v:7} {f['pid']}  ${f['price']:.2f} + ${f['ship']['fee']:.2f} ship = ${f['total']:.2f}, "
                  f"{f['ship']['min']} to {f['ship']['max']} days, stock {f['stock']}, {f['orders']} sold, "
                  f"rating {f['rating']}  (saves ${o['total'] - f['total']:.2f})")
    if skipped:
        print("\nNOT COMPARED:")
        for p in skipped:
            print(f"   {', '.join(p['listings'])}: {p['name'][:50]}: {p['skip']}")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    val = lambda n, d=None: a[a.index(n) + 1] if n in a[:-1] else d
    sys.exit(show() if "--report" in a else run(val("--only"), int(val("--per", 10))))
