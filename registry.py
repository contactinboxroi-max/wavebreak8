#!/usr/bin/env python3
"""registry.py - the product file is the only record; listings.json and fulfillment.json are built
from it (owner, 2026-10-01: "do all 4", item 2).

Before this, a listing lived in three files that had to agree: listings.json, fulfillment.json and
its product file, and ending a listing meant removing rows by hand from the first two. Now each
product file in product data/products/ carries its own two rows under `registry`, and the two
registry files are rebuilt from them:

    "registry": {"listing": <its listings.json row>,     "listingsOrder": <position>,
                 "fulfillment": <its fulfillment.json row>, "fulfillmentOrder": <position>,
                 "keepFulfillment": true}   # only on an ended listing whose reorder facts stay

  listings.json      every product file with status "live" and a listing row, in listingsOrder
  fulfillment.json   every product file with a fulfillment row and status "live" (or
                     keepFulfillment), in fulfillmentOrder
The files' own headers (_note, feesModel, _schema) live in product data/registry_head.json.

So ENDING a listing is one change: its product file's status becomes "ended", and build() drops
its rows. The 16 kits, which had no product file, have one of kind "kit" holding only their rows.

THE 59 READERS ARE UNCHANGED: they read listings.json and fulfillment.json as before. The WRITERS
(products.py, backups.py, lifecycle.py, pro_dive_reprice_apply.py) save through save_listings() and
save_fulfillment(), which put each row into its product file and rebuild. A row a writer leaves
out is refused, never silently dropped: ending is the product file's status, not a missing row.

    python registry.py build    # product files -> the two registry files
    python registry.py check    # exit 10 when the files on disk differ from what build makes
                                #   (someone edited listings.json by hand: run split, then build)
    python registry.py split    # the two registry files -> product files (absorbs a hand edit)
    python registry.py --selftest
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
DIR = HERE / "product data" / "products"
LISTINGS = HERE / "listings.json"
FULFILLMENT = HERE / "fulfillment.json"
HEAD = HERE / "product data" / "registry_head.json"
# A fulfillment row whose listing ended before product files existed, kept for its reorder facts.
ORPHAN_KEYS = {"158306856637": "kayak-seat-kit"}


class RegistryError(Exception):
    pass


def _read(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def _text(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def _write(p, data):
    Path(p).write_text(_text(data), encoding="utf-8")


def records():
    """{key: product record} for every product file."""
    return {p.stem: _read(p) for p in sorted(DIR.glob("*.json"))}


def _key_for(rows_by_item, item_id, recs):
    if item_id in rows_by_item:
        return rows_by_item[item_id]
    for k, r in recs.items():
        if str((r.get("ebay") or {}).get("itemId")) == str(item_id):
            return k
    return ORPHAN_KEYS.get(str(item_id))


def _record_for(recs, key, why):
    if key in recs:
        return recs[key]
    r = {"_note": (f"Kit record made {why} by registry.py: it holds only this listing's two "
                   f"registry rows. The kit's copy and gallery stay with its builder and Seller Hub "
                   f"(docs/listings/KITS.md)."),
         "key": key, "status": "live", "kind": "kit"}
    recs[key] = r
    return r


def split(listings=None, fulfillment=None, write=True):
    """The two registry files (or the dicts given) -> each product file's `registry`. Returns
    the records. Refuses when a live listing's row is missing: that is an end done by deletion."""
    listings = listings if listings is not None else _read(LISTINGS)
    fulfillment = fulfillment if fulfillment is not None else _read(FULFILLMENT)
    recs = records()
    by_item = {}
    present = set()
    for i, row in enumerate(listings["listings"]):
        r = _record_for(recs, row["key"], "2026-10-01")
        reg = r.setdefault("registry", {})
        reg["listing"], reg["listingsOrder"] = row, i
        by_item[str(row["itemId"])] = row["key"]
        present.add(row["key"])
    gone = [k for k, r in recs.items()
            if r.get("status") == "live" and (r.get("registry") or {}).get("listing") and k not in present]
    if gone:
        raise RegistryError(f"listings.json has no row for live listing(s) {gone}. To end one, "
                            f"set its product file's status to 'ended' (listing_events.py ended).")
    for i, row in enumerate(fulfillment["products"]):
        key = _key_for(by_item, str(row.get("itemId")), recs)
        if not key:
            raise RegistryError(f"fulfillment.json row {row.get('itemId')} matches no listing or "
                                f"product file")
        r = _record_for(recs, key, "2026-10-01")
        reg = r.setdefault("registry", {})
        reg["fulfillment"], reg["fulfillmentOrder"] = row, i
        if key not in present:
            reg["keepFulfillment"] = True
            if r.get("kind") == "kit" and key in ORPHAN_KEYS.values():
                r["status"] = "ended"
    head = {"listings": {k: v for k, v in listings.items() if k != "listings"},
            "fulfillment": {k: v for k, v in fulfillment.items() if k != "products"}}
    if write:
        _write(HEAD, head)
        for k, r in recs.items():
            if r.get("registry"):
                _write(DIR / f"{k}.json", r)
    return recs, head


def build(recs=None, head=None, write=True):
    """Product files -> (listings dict, fulfillment dict); written unless write=False."""
    recs = recs if recs is not None else records()
    head = head if head is not None else _read(HEAD)
    lst = [(r["registry"]["listingsOrder"], r["registry"]["listing"]) for r in recs.values()
           if r.get("status") == "live" and (r.get("registry") or {}).get("listing")]
    ful = [(r["registry"]["fulfillmentOrder"], r["registry"]["fulfillment"]) for r in recs.values()
           if (r.get("registry") or {}).get("fulfillment")
           and (r.get("status") == "live" or r["registry"].get("keepFulfillment"))]
    listings = dict(head["listings"], listings=[row for _, row in sorted(lst, key=lambda x: x[0])])
    fulfillment = dict(head["fulfillment"], products=[row for _, row in sorted(ful, key=lambda x: x[0])])
    if write:
        _write(LISTINGS, listings)
        _write(FULFILLMENT, fulfillment)
    return listings, fulfillment


def check():
    """[] when the two files on disk are exactly what build makes, else what differs."""
    listings, fulfillment = build(write=False)
    out = []
    if LISTINGS.read_text(encoding="utf-8") != _text(listings):
        out.append("listings.json differs from the product files (a hand edit?): python registry.py split")
    if FULFILLMENT.read_text(encoding="utf-8") != _text(fulfillment):
        out.append("fulfillment.json differs from the product files (a hand edit?): python registry.py split")
    return out


def next_order(field):
    """The position after the last one used, for a new row."""
    used = [r["registry"][field] for r in records().values()
            if field in (r.get("registry") or {})]
    return max(used, default=-1) + 1


def save_listings(data):
    """A writer's whole listings.json dict: rows into product files, then rebuild."""
    split(listings=data, fulfillment=_read(FULFILLMENT))
    build()


def save_fulfillment(data):
    """A writer's whole fulfillment.json dict: rows into product files, then rebuild."""
    split(listings=_read(LISTINGS), fulfillment=data)
    build()


def selftest():
    import shutil
    import tempfile
    global DIR, LISTINGS, FULFILLMENT, HEAD
    saved = (DIR, LISTINGS, FULFILLMENT, HEAD)
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    with tempfile.TemporaryDirectory() as td:
        t = Path(td)
        shutil.copytree(saved[0], t / "products")
        shutil.copy(saved[1], t / "listings.json")
        shutil.copy(saved[2], t / "fulfillment.json")
        DIR, LISTINGS, FULFILLMENT, HEAD = (t / "products", t / "listings.json",
                                            t / "fulfillment.json", t / "head.json")
        try:
            before = (LISTINGS.read_text(encoding="utf-8"), FULFILLMENT.read_text(encoding="utf-8"))
            split()
            build()
            after = (LISTINGS.read_text(encoding="utf-8"), FULFILLMENT.read_text(encoding="utf-8"))
            want("split then build gives back both files byte for byte", before == after)
            want("every listing now has a product file",
                 all((DIR / f"{l['key']}.json").exists() for l in json.loads(after[0])["listings"]))
            key = json.loads(after[0])["listings"][-1]["key"]
            r = _read(DIR / f"{key}.json")
            r["status"] = "ended"
            _write(DIR / f"{key}.json", r)
            lst, ful = build()
            want("an ended product file drops its listing row",
                 key not in [l["key"] for l in lst["listings"]])
            want("and its fulfillment row",
                 str(r["registry"]["listing"]["itemId"]) not in [str(p.get("itemId")) for p in ful["products"]])
            want("the files on disk then match the product files", check() == [])
            data = _read(LISTINGS)
            data["listings"] = data["listings"][1:]
            try:
                save_listings(data)
                want("a writer dropping a live row is refused", False)
            except RegistryError:
                want("a writer dropping a live row is refused", True)
            data = _read(LISTINGS)
            data["listings"][0]["promotedPct"] = 0.07
            save_listings(data)
            first = data["listings"][0]["key"]
            want("a writer's change lands in the product file",
                 _read(DIR / f"{first}.json")["registry"]["listing"]["promotedPct"] == 0.07)
        finally:
            DIR, LISTINGS, FULFILLMENT, HEAD = saved
    return ok


def main():
    a = sys.argv[1:]
    if "--selftest" in a:
        return 0 if selftest() else 1
    if a[:1] == ["split"]:
        split()
        print("Rows moved into the product files. Then: python registry.py build")
        return 0
    if a[:1] == ["build"]:
        lst, ful = build()
        print(f"Built listings.json ({len(lst['listings'])} listings) and fulfillment.json "
              f"({len(ful['products'])} products) from the product files.")
        return 0
    if a[:1] == ["check"]:
        diff = check()
        print("\n".join(diff) if diff else "The registry files match the product files.")
        return 10 if diff else 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main())
