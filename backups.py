#!/usr/bin/env python3
"""backups.py - a checked backup supplier for every part, so a dead part comes with its fix.

WHY THIS EXISTS. On 2026-09-28 the swim buoy 3256807159301515 stopped selling to the US. The
fix took a search, eight product reads, a photo comparison, a margin read and hand edits to four
files. Parts were also replaced on 2026-09-22 (a pouch) and 2026-09-23 (two Adventure kit parts).
A replacement found in advance, while nothing is on fire, turns that into one command.

    python backups.py                          # OFFLINE: every live part and its backups
    python backups.py add <part> <candidate> [--option TEXT]
                                               # read both through the API, record the backup
    python backups.py swap <part> [<backup>]   # print the exact change, touch nothing
    python backups.py swap <part> [<backup>] --commit
                                               # make it (owner yes first: it moves a cost)

THE FIELD. A `backups` list on each fulfillment.json component, written only by `add`:
    {"supplierItem", "supplierUrl", "option", "skuId", "cost", "stock", "photoMatch",
     "freight", "read", "via"}
`suppliers.py` is its checker: `--live` re-reads every backup with the parts, and the report
names a ready backup beside every DEAD or UNREADABLE part.

PHOTO MATCH is by image FILE, not by eye: the image_urls of the part and the candidate, as the
API returns them.
    same       the candidate carries the part's first (hero) image file: the same product from
               another store, so the listing's photos stay honest. The only kind `swap` treats
               as a straight swap.
    partial    some image files shared: look before swapping.
    different  none shared: the listing's gallery and copy must be checked against it first,
               and a kit under a freeze cannot change its gallery.
It compares against the CURRENT part. After a swap to a `same` backup that is still the
listing's photo set; after a swap to anything else it is not, which is why those need a look.

WHAT `swap --commit` CHANGES. fulfillment.json: the part's supplierUrl, cost and note, and the
old part is kept under `replaced`. listings.json: costBeforeTax moves by the cost difference and
landed moves with it at the tier's own tax ratio, but ONLY where each order tier maps to exactly
one listing tier. Otherwise it stops and names the tiers to edit by hand. No eBay call, ever.
Run `python verify.py` after it.

READ-ONLY toward AliExpress and eBay. An API price is a candidate cost; the cart is the authority.
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
FULFILLMENT = HERE / "fulfillment.json"
LISTINGS = HERE / "listings.json"
RAW = HERE / "product data" / "ae_api"

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass


def item_id(url):
    m = re.search(r"/item/(\d+)", url or "")
    return m.group(1) if m else None


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def live_ids():
    return {str(r.get("itemId")): r for r in load(LISTINGS)["listings"]}


def components(ful, part=None):
    """(product, tier, component) for every component of a LIVE listing, optionally one part."""
    from supplier_audit import canon
    live = live_ids()
    for prod in ful["products"]:
        if str(prod.get("itemId")) not in live:
            continue
        for tier in prod.get("tiers", []):
            for c in tier.get("components", []):
                pid = item_id(c.get("supplierUrl"))
                if pid and (part is None or canon(pid) == canon(part)):
                    yield prod, tier, c


def images(pid):
    """Image file stems from the raw product.get reply, hero first."""
    f = RAW / f"{pid}.product.json"
    if not f.exists():
        return []
    import aliexpress_api as A
    urls = A.find(load(f), "image_urls") or ""
    return [u.rsplit("/", 1)[-1].split(".")[0] for u in str(urls).split(";") if u]


def photo_match(part_imgs, cand_imgs):
    if not part_imgs or not cand_imgs:
        return "unknown"
    if part_imgs[0] in cand_imgs:
        return "same"
    return "partial" if set(part_imgs) & set(cand_imgs) else "different"


def add(part, cand, option):
    import aliexpress_api as A
    import clock
    ful = load(FULFILLMENT)
    hits = list(components(ful, part))
    if not hits:
        print(f"{part} is not a part of any live listing in fulfillment.json.")
        return 1
    tok = A.token()
    _, perr = A.product(part, tok)   # refreshes the part's images; a dead part may not answer
    p, err = A.product(cand, tok)
    if err:
        print(f"{cand} could not be read: {err}. Nothing recorded.")
        return 1
    skus = p["skus"]
    if option:
        skus = [s for s in skus if option.lower() in json.dumps(s["props"]).lower()]
    if len(skus) != 1:
        print(f"{cand} has {len(skus)} matching option(s); pass --option to pick exactly one:")
        for s in p["skus"]:
            print(f"   {s['props']}  ${s['price']}  stock {s['stock']}")
        return 1
    s = skus[0]
    opts, ferr = A.freight(cand, s["sku_id"], tok)
    fr = {"error": ferr} if ferr else [
        {k: o.get(k) for k in ("code", "ship_from_country", "free_shipping", "shipping_fee_cent",
                               "free_shipping_threshold", "min_delivery_days", "max_delivery_days")}
        for o in opts[:2]]
    match = photo_match(images(part), images(cand))
    day, _ = clock.today_str()
    row = {"supplierItem": cand, "supplierUrl": f"https://www.aliexpress.us/item/{cand}.html",
           "option": s["props"], "skuId": s["sku_id"], "cost": float(s["price"]),
           "stock": s["stock"], "photoMatch": match, "freight": fr, "read": day,
           "via": "backups.py add (aliexpress_api product.get + freight.query)"}
    for _, _, c in hits:
        c["backups"] = [b for b in c.get("backups", []) if b["supplierItem"] != cand] + [row]
    save(FULFILLMENT, ful)
    print(f"Recorded {cand} as a backup for {part} on {len(hits)} component(s).")
    print(f"   option {s['props']}  ${s['price']}  stock {s['stock']}  photos {match}")
    print(f"   freight {fr}")
    if perr:
        print(f"   NOTE the part itself did not read ({perr}); photos compared to its last saved read.")
    return 0


def show():
    import suppliers as S
    from supplier_audit import canon
    ful = load(FULFILLMENT)
    state = S.load_state()
    seen, without = set(), []
    print("BACKUPS  every part of a live listing, with its checked backups\n")
    for prod, _, c in components(ful):
        pid = canon(item_id(c["supplierUrl"]))
        if pid in seen:
            continue
        seen.add(pid)
        bs = c.get("backups", [])
        st = state.get(pid, {}).get("status", "NEVER READ")
        if not bs:
            without.append((pid, c["name"], st))
            continue
        print(f"  {pid}  {c['name'][:50]}  [{st}]")
        for b in bs:
            bst = state.get(b["supplierItem"], {})
            print(f"      backup {b['supplierItem']}  ${b['cost']}  photos {b['photoMatch']}  "
                  f"{bst.get('status', 'not re-read')} {bst.get('read', b['read'])}")
    print(f"\n{len(seen) - len(without)} of {len(seen)} parts have a backup on record.")
    if without:
        print("Without one (add with: python backups.py add <part> <candidate>):")
        for pid, name, st in without:
            print(f"  {pid}  {name[:50]}  [{st}]")
    return 0


def tier_map(prod, listing):
    """{fulfillment tier label: listing tier} when every order tier maps to exactly one."""
    out = {}
    for ft in prod["tiers"]:
        label = ft.get("tier", "").lower()
        m = [lt for lt in listing["tiers"]
             if label.startswith(lt["tier"].lower())
             or (ft.get("sku") and ft["sku"] in lt.get("skus", []))
             or any(f"[{s.lower()}" in label or s.lower() in label.split("sku ")[-1]
                    for s in lt.get("skus", []))]
        if len(m) != 1:
            return None
        out[ft.get("tier", "")] = m[0]
    if len({id(lt) for lt in out.values()}) != len(out):   # several order tiers, one listing tier
        return None
    return out


def swap(part, backup, commit):
    ful, lst = load(FULFILLMENT), load(LISTINGS)
    live = {str(r["itemId"]): r for r in lst["listings"]}
    hits = list(components(ful, part))
    if not hits:
        print(f"{part} is not a part of any live listing.")
        return 1
    bs = hits[0][2].get("backups", [])
    b = next((x for x in bs if x["supplierItem"] == backup), None) if backup else (bs[0] if bs else None)
    if b is None:
        print(f"No backup {'named ' + backup if backup else ''} on record for {part}. "
              f"Add one with: python backups.py add {part} <candidate>")
        return 1
    import clock
    day, _ = clock.today_str()
    print(f"SWAP {part} -> {b['supplierItem']}  (photos {b['photoMatch']}, "
          f"${b['cost']}, stock {b['stock']}, read {b['read']})")
    paid = [o for o in b["freight"] if isinstance(o, dict) and not o.get("free_shipping")] \
        if isinstance(b["freight"], list) else []
    if paid or not isinstance(b["freight"], list):
        print(f"   SHIPPING NOT FREE on its own ({b['freight']}). The cost below is the item "
              "only; the cart decides whether it pools into free shipping.")
    if b["photoMatch"] != "same":
        print("   PHOTOS ARE NOT THE SAME FILES. Check the listing's gallery and copy against the "
              "backup before swapping; a frozen kit cannot change its gallery.")
    edits, by_hand = [], []
    for prod, tier, c in hits:
        listing = live[str(prod["itemId"])]
        delta = round(b["cost"] - float(c.get("cost") or 0), 2)
        tm = tier_map(prod, listing)
        lt = tm.get(tier.get("tier", "")) if tm else None
        print(f"   {listing['key']} / {tier.get('tier', '')[:40]}: part ${c.get('cost')} -> "
              f"${b['cost']} ({delta:+.2f})")
        if lt is None or lt.get("costBeforeTax") in (None, 0):
            by_hand.append(f"{listing['key']} / {tier.get('tier', '')[:40]}")
        else:
            new_cost = round(lt["costBeforeTax"] + delta, 2)
            new_landed = round(new_cost * lt["landed"] / lt["costBeforeTax"], 2)
            print(f"      listings.json {lt['tier']}: costBeforeTax {lt['costBeforeTax']} -> "
                  f"{new_cost}, landed {lt['landed']} -> {new_landed}")
            edits.append((lt, new_cost, new_landed))
        if commit:
            old = {k: c.get(k) for k in ("supplierUrl", "cost", "note")}
            old["replaced"] = day
            c["replaced"] = c.get("replaced", []) + [old]
            c["supplierUrl"], c["cost"] = b["supplierUrl"], b["cost"]
            c["isChoice"] = None
            c["note"] = (f"SWAPPED {day} by backups.py from {part} (see `replaced`, do not "
                         f"re-order it). Pick {b['option']}. Backup read {b['read']}: "
                         f"${b['cost']}, stock {b['stock']}, photos {b['photoMatch']}. "
                         f"Choice not read; the cart is the authority.")
            c["backups"] = [x for x in c.get("backups", []) if x is not b]
    if by_hand:
        print("   listings.json NOT changed for (order and listing tiers do not map one to one): "
              + "; ".join(by_hand) + ". Edit costBeforeTax and landed there by hand.")
    if not commit:
        print("\nNothing changed. Add --commit after the owner's yes.")
        return 0
    seen = set()
    for lt, new_cost, new_landed in edits:
        if id(lt) in seen:
            continue
        seen.add(id(lt))
        lt["costBeforeTax"], lt["landed"] = new_cost, new_landed
    save(FULFILLMENT, ful)
    save(LISTINGS, lst)
    print("\nDone. Now run: python verify.py  and  python suppliers.py --live")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Checked backup suppliers for every part")
    ap.add_argument("cmd", nargs="?", choices=["add", "swap"])
    ap.add_argument("part", nargs="?")
    ap.add_argument("other", nargs="?")
    ap.add_argument("--option", help="text that picks one option, e.g. orange")
    ap.add_argument("--commit", action="store_true")
    a = ap.parse_args()
    if a.cmd == "add":
        if not (a.part and a.other):
            ap.error("add needs <part> <candidate>")
        return add(a.part, a.other, a.option)
    if a.cmd == "swap":
        if not a.part:
            ap.error("swap needs <part>")
        return swap(a.part, a.other, a.commit)
    return show()


if __name__ == "__main__":
    sys.exit(main())
