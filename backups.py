#!/usr/bin/env python3
"""backups.py - a checked backup supplier for every part, so a dead part comes with its fix.

WHY THIS EXISTS. On 2026-09-28 the swim buoy 3256807159301515 stopped selling to the US. The
fix took a search, eight product reads, a photo comparison, a margin read and hand edits to four
files. Parts were also replaced on 2026-09-22 (a pouch) and 2026-09-23 (two Adventure kit parts).
A replacement found in advance, while nothing is on fire, turns that into one command.

    python backups.py                          # OFFLINE: every live part and its backups
    python backups.py add <part> <candidate> [--option TEXT]
                                               # read both through the API, record the backup
    python backups.py find [<part>]            # search every part without one; records only
                                               # same-photo matches, reports the rest
    python backups.py find --api [<part>]      # the same from the cloud: AliExpress search API, and
                                               # Jev's look when the photo files differ (jevMatch)
    python backups.py swap <part> [<backup>]   # print the exact change, touch nothing
    python backups.py auto                     # swap each DEAD part whose same-photo backup is
                                               # ALIVE, through autonomy.authorize (charter dial
                                               # SUPPLIER_SWAP, 12% floor); the rest are proposals
    python backups.py undo <new part>          # put back what a swap replaced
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

WHAT `swap --commit` CHANGES. fulfillment.json: the part's supplierUrl, cost, note, variantPick
(the backup's option and sku) and isChoice, and the old part is kept under `replaced`, which
`undo` puts back. listings.json: costBeforeTax moves by the cost difference and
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
    """The two registry files go through registry.py: each row lives in its product file."""
    import registry
    if path == FULFILLMENT:
        return registry.save_fulfillment(data)
    if path == LISTINGS:
        return registry.save_listings(data)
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


def hero(pid):
    """The first gallery image address from the raw product.get reply, or None."""
    f = RAW / f"{pid}.product.json"
    if not f.exists():
        return None
    import aliexpress_api as A
    urls = [u for u in str(A.find(load(f), "image_urls") or "").split(";") if u]
    return urls[0] if urls else None


def jev_match(part, cand):
    """Jev's look at the two hero pictures, for a candidate whose photo FILES differ (owner "Build
    all", 2026-11-02; the heart bracelet's same bracelet re-saved under another file name read
    'different' here). {"choice", "confidence"} or {"error"}. It never makes a backup 'same': the
    SUPPLIER_SWAP dial swaps on its own only to the same photo files; a Jev 'same' is shown to the
    owner as a backup to look at, and its swap waits for a yes."""
    a, b = hero(part), hero(cand)
    if not (a and b):
        return {"error": "no saved picture"}
    try:
        import jev_photos
        import typesafe_sdk as t
        r = jev_photos.compare(t.TypeSafeClient(), a, b, "Image ours is the photo of a product we sell. Image "
                               "theirs is another seller's photo.").answers["match"]
        return {"choice": r.choice, "confidence": round(r.confidence, 2)}
    except Exception as e:   # Jev unreachable or a picture that will not load: no verdict, never 'same'
        return {"error": f"{type(e).__name__}: {str(e)[:60]}"}


JEV_SAME = 0.5   # the confidence a Jev 'same' needs before a candidate is recorded


def jev_option(part, text, skus):
    """The candidate option whose own photo Jev calls the same as the photo of the option we buy
    (named by its 'sku <number>' in the part's record), when exactly one clears JEV_SAME; else None."""
    import aliexpress_api as A
    m = re.search(r"sku (\d{10,})", text)
    f = RAW / f"{part}.product.json"
    if not (m and f.exists()):
        return None
    p, _ = A.parse_product(part, load(f))
    ours = next((s.get("image") for s in (p or {}).get("skus", []) if str(s["sku_id"]) == m.group(1)), None)
    if not ours:
        return None
    import jev_photos
    import typesafe_sdk as t
    c, hits = t.TypeSafeClient(), []
    for s in skus:
        if not s.get("image"):
            continue
        try:
            r = jev_photos.compare(c, ours, s["image"], "Image ours is the photo of the option we sell. Image theirs "
                                   "is one option another seller offers.").answers["match"]
        except Exception:   # an unreadable option photo is not a match
            continue
        if r.choice == "same" and r.confidence >= JEV_SAME:
            hits.append(s)
    return hits[0] if len(hits) == 1 else None


def find_api(only=None, per=6):
    """find, from the cloud: AliExpress's own search API instead of a browser page, and Jev for a
    candidate whose photo files differ. Records the first file-'same' candidate, else the first
    Jev-'same' one (photoMatch keeps the file verdict; jevMatch says what Jev saw). Read-only toward
    AliExpress and eBay; writes only the backups field and product data/backup_search.json."""
    import aliexpress_api as A
    import clock
    import suppliers as S
    import winner_match as WM
    from supplier_audit import canon
    day, _ = clock.today_str()
    state = S.load_state()
    todo = {}
    for _, _, c in components(load(FULFILLMENT), only):
        pid = canon(item_id(c["supplierUrl"]))
        if not c.get("backups") and pid not in todo:
            todo[pid] = c
    print(f"FIND (API + Jev)  {len(todo)} part(s) without a backup.\n")
    tok = A.token()
    out = HERE / "product data" / "backup_search.json"
    # Merge into the file, never replace it: footage.py reads its same-photo twins as a library, and a run with
    # nothing to do used to erase every earlier part (2026-11-08).
    report = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    report.update(read=day, via="backups.py find --api")
    report.setdefault("parts", {})
    recorded = 0
    for i, (pid, c) in enumerate(todo.items(), 1):
        title = state.get(pid, {}).get("title") or c["name"]
        words = [w for w in (re.sub(r"[^A-Za-z]", "", w) for w in title.split() if not re.search(r"\d", w)) if len(w) > 1]
        rows, query = [], ""
        for n in (5, 3):
            query = " ".join(words[:n])
            try:
                rows = [r for r in WM.ae_search(tok, query, []) if canon(str(r.get("itemId"))) != pid][:per]
            except Exception as e:   # a failed search is not 'nothing found'
                rows = []
                report["parts"][pid] = {"name": c["name"], "query": query, "failed": str(e)[:80]}
            if rows:
                break
        if not rows:
            report["parts"].setdefault(pid, {"name": c["name"], "query": query, "failed": "0 results"})
            print(f"  [{i}/{len(todo)}] {pid}  {c['name'][:40]}: search read 0 results")
            continue
        mine = images(pid)
        cands, chosen = [], None
        for r in rows:
            cid = str(r["itemId"])
            p, err = _read(A, cid, tok)
            if err:
                cands.append({"id": cid, "error": str(err)[:60]})
                continue
            m = photo_match(mine, images(cid))
            j = jev_match(pid, cid) if m != "same" else None
            cands.append({"id": cid, "photos": m, "jev": j, "title": (p["title"] or "")[:70]})
            if chosen is None and (m == "same" or (j or {}).get("choice") == "same"
                                   and j.get("confidence", 0) >= JEV_SAME):
                chosen = (cid, p, m, j)
            if chosen and chosen[2] == "same":
                break
        report["parts"][pid] = {"name": c["name"], "query": query, "candidates": cands}
        if chosen is None:
            print(f"  [{i}/{len(todo)}] {pid}  {c['name'][:40]}: no same item among {len(cands)}")
            continue
        cid, p, m, j = chosen
        text = " ".join(str(c.get(k, "")) for k in ("name", "note", "variantPick"))
        live = [s for s in p["skus"] if str(s["stock"]) != "0"]
        s = pick_option(live, text) if live else None
        if s is None and live:   # the words tie (a note that says "White ... do NOT pick black"): Jev on the option photos
            s = jev_option(pid, text, live)
        if s is None:
            report["parts"][pid]["unrecorded"] = f"{cid} same item, option unclear"
            print(f"  [{i}/{len(todo)}] {pid}  {c['name'][:40]}: {cid} same item, option unclear (backups.py add --option)")
            continue
        opts, ferr = _read(A, cid, tok, "freight", s["sku_id"])
        row = _row(cid, s, opts, ferr, m, day, "backups.py find --api")
        if j:
            row["jevMatch"] = j
        row["store"], row["sharesStock"] = _source(pid, cid)
        ful = load(FULFILLMENT)
        for _, _, cc in components(ful, pid):
            cc["backups"] = [b for b in cc.get("backups", []) if b["supplierItem"] != cid] + [row]
        save(FULFILLMENT, ful)
        report["parts"][pid]["recorded"] = cid
        recorded += 1
        print(f"  [{i}/{len(todo)}] {pid}  {c['name'][:40]}: RECORDED {cid} photos {m}"
              f"{f', Jev {j}' if j else ''}, {s['props']} ${s['price']}")
        out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(f"\n{recorded} backup(s) recorded. Every candidate read is in {out.relative_to(HERE)}.")
    return 0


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
    match = photo_match(images(part), images(cand))
    day, _ = clock.today_str()
    row = _row(cand, s, opts, ferr, match, day, "backups.py add")
    row["store"], row["sharesStock"] = _source(part, cand)
    fr = row["freight"]
    for _, _, c in hits:
        c["backups"] = [b for b in c.get("backups", []) if b["supplierItem"] != cand] + [row]
    save(FULFILLMENT, ful)
    print(f"Recorded {cand} as a backup for {part} on {len(hits)} component(s).")
    print(f"   option {s['props']}  ${s['price']}  stock {s['stock']}  photos {match}")
    print(f"   freight {fr}")
    if perr:
        print(f"   NOTE the part itself did not read ({perr}); photos compared to its last saved read.")
    return 0


def pick_option(skus, text):
    """The one option whose words best match the part's own record, or None when unclear."""
    if len(skus) == 1:
        return skus[0]
    text = text.lower()

    def score(s):
        words = re.findall(r"[a-z0-9]+", " ".join(map(str, s["props"].values())).lower())
        return sum(1 for w in set(words) if len(w) > 1 and re.search(rf"\b{re.escape(w)}\b", text))
    ranked = sorted(skus, key=score, reverse=True)
    top = score(ranked[0])
    return ranked[0] if top and score(ranked[1]) < top else None


def _read(A, pid, tok, fn="product", *extra):
    """One API read with one retry on a network error, never raising (see suppliers.read_live)."""
    import time
    for attempt in (1, 2):
        try:
            time.sleep(0.6)   # the app is rate-limited
            return getattr(A, fn)(pid, *extra, tok)
        except Exception as e:
            err = f"{type(e).__name__}: {e}"
            time.sleep(3)
    return None, err


def find(only=None, per=6):
    """Search AliExpress for every live part without a backup and record a SAME-PHOTO one.

    Only `same` is recorded: the same product from another store, found by image file. Anything
    else needs eyes on the listing, so it is written to the report for a person to judge.
    """
    import aliexpress_api as A
    import clock
    import scrape
    import suppliers as S
    import supplier_search as SS
    from supplier_audit import canon
    day, _ = clock.today_str()
    state = S.load_state()
    todo = {}
    for _, _, c in components(load(FULFILLMENT), only):
        pid = canon(item_id(c["supplierUrl"]))
        if not c.get("backups") and pid not in todo:
            todo[pid] = c
    print(f"FIND  {len(todo)} part(s) without a backup. Only same-photo matches are recorded.\n")
    tok = A.token()
    pw, ctx = SS.open_ctx(True)
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    out = HERE / "product data" / "backup_search.json"   # merged, never replaced (see find_api)
    report = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    report.update(read=day)
    report.setdefault("parts", {})
    try:
        for i, (pid, c) in enumerate(todo.items(), 1):
            title = state.get(pid, {}).get("title") or c["name"]
            # AliExpress returns NOTHING for a long query (the 8-word anti-fog title read 0 cards
            # while "anti fog spray" read 60), so words with digits go and it tries 5, then 3.
            words = [re.sub(r"[^A-Za-z]", "", w) for w in title.split()
                     if not re.search(r"\d", w)]
            words = [w for w in words if len(w) > 1]
            cards, captcha = [], False
            for n in (5, 3):
                query = " ".join(words[:n])
                page.goto(SS.search_url(query), timeout=60000, wait_until="domcontentloaded")
                for _ in range(20):   # same wait and scroll as supplier_search.main
                    if scrape.has_captcha(page) or page.query_selector("a[href*='/item/']"):
                        break
                    page.wait_for_timeout(1000)
                page.wait_for_timeout(3000)
                for _ in range(3):
                    page.mouse.wheel(0, 1600)
                    page.wait_for_timeout(900)
                if scrape.has_captcha(page):
                    captcha = True
                    break
                found = SS.parse_items_json(page.content()) or SS.parse_cards(page)
                cards = [x for x in found if canon(str(x["id"])) != pid][:per]
                if cards:
                    break
            if captcha:
                print(f"  CAPTCHA at part {i}. A failed read, not 'nothing found'. Stopping here.")
                break
            if not cards:
                report["parts"][pid] = {"name": c["name"], "query": query, "failed": "0 cards"}
                print(f"  [{i}/{len(todo)}] {pid}  {c['name'][:40]}: SEARCH READ 0 CARDS, "
                      "a failed read, not 'nothing found'")
                continue
            mine = images(pid)
            rows, chosen = [], None
            for x in cards:
                p, err = _read(A, str(x["id"]), tok)
                if err:
                    rows.append({"id": x["id"], "error": str(err)[:60]})
                    continue
                m = photo_match(mine, images(str(x["id"])))
                rows.append({"id": x["id"], "photos": m, "title": (p["title"] or "")[:70],
                             "orders": x.get("orders")})
                if m == "same" and chosen is None:
                    chosen = (str(x["id"]), p)
            report["parts"][pid] = {"name": c["name"], "query": query, "candidates": rows}
            if chosen is None:
                why = "no same-photo candidate" if mine else "the part's own photos were never saved"
                print(f"  [{i}/{len(todo)}] {pid}  {c['name'][:40]}: {why}")
                continue
            cid, p = chosen
            text = " ".join(str(c.get(k, "")) for k in ("name", "note", "variantPick"))
            s = pick_option([s for s in p["skus"] if str(s["stock"]) != "0"], text) \
                if any(str(s["stock"]) != "0" for s in p["skus"]) else None
            if s is None:
                report["parts"][pid]["unrecorded"] = f"{cid} same photos, option unclear"
                print(f"  [{i}/{len(todo)}] {pid}  {c['name'][:40]}: {cid} same photos, "
                      "but which option we buy is unclear. Left for: backups.py add --option")
                continue
            opts, ferr = _read(A, cid, tok, "freight", s["sku_id"])
            row = _row(cid, s, opts, ferr, "same", day, "backups.py find")
            row["store"], row["sharesStock"] = _source(pid, cid)
            ful = load(FULFILLMENT)
            for _, _, cc in components(ful, pid):
                cc["backups"] = [b for b in cc.get("backups", []) if b["supplierItem"] != cid] + [row]
            save(FULFILLMENT, ful)
            report["parts"][pid]["recorded"] = cid
            print(f"  [{i}/{len(todo)}] {pid}  {c['name'][:40]}: RECORDED {cid} "
                  f"{s['props']} ${s['price']} stock {s['stock']}")
    finally:
        ctx.close()
        pw.stop()
        out = HERE / "product data" / "backup_search.json"
        out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
        print(f"\nEvery candidate read is in {out.relative_to(HERE)}.")
    return 0


def _source(part, cid):
    """(candidate's store, whether its stock mirrors the part's). Identical stock on every
    option (seen 2026-09-28 on 3 of 3 same-photo matches, each from a different store) means
    both sell from one stock: a different store survives a store closing or a ship-to ban,
    not a sell-out."""
    import aliexpress_api as A
    def read(pid):
        f = RAW / f"{pid}.product.json"
        if not f.exists():
            return None, None
        r = load(f)
        p, _ = A.parse_product(pid, r)
        return A.find(r, "store_name"), sorted(str(x["stock"]) for x in (p or {}).get("skus", []))
    (ps, pst), (cs, cst) = read(part), read(cid)
    return cs, bool(pst) and pst == cst


def _row(cid, s, opts, ferr, match, day, via):
    fr = {"error": ferr} if ferr else [
        {k: o.get(k) for k in ("code", "ship_from_country", "free_shipping", "shipping_fee_cent",
                               "free_shipping_threshold", "min_delivery_days", "max_delivery_days")}
        for o in (opts or [])[:2]]
    return {"supplierItem": cid, "supplierUrl": f"https://www.aliexpress.us/item/{cid}.html",
            "option": s["props"], "skuId": s["sku_id"], "cost": float(s["price"]),
            "stock": s["stock"], "photoMatch": match, "freight": fr, "read": day,
            "via": f"{via} (aliexpress_api product.get + freight.query)"}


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
            jm = b.get("jevMatch") or {}
            print(f"      backup {b['supplierItem']}  ${b['cost']}  photos {b['photoMatch']}  "
                  f"{'Jev ' + jm['choice'] + ' ' + str(jm.get('confidence')) + '  ' if jm.get('choice') else ''}"
                  f"{'SHARES STOCK  ' if b.get('sharesStock') else ''}"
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


def _swap_group(part, b, group, live, commit, edits, by_hand):
    """Print, and with commit make, the swap of the components in group to their backup b."""
    import clock
    day, _ = clock.today_str()
    pick = b.get("variantPick")   # set by undo: the option text from before the swap
    if not pick:
        o = b.get("option")
        pick = ", ".join(f"{k}: {v}" for k, v in o.items()) if isinstance(o, dict) else str(o)
        pick += f" (sku {b['skuId']})" if b.get("skuId") else ""
    print(f"SWAP {part} -> {b['supplierItem']}  (photos {b['photoMatch']}, "
          f"${b['cost']}, stock {b['stock']}, read {b['read']})")
    paid = [o for o in b["freight"] if isinstance(o, dict) and not o.get("free_shipping")] \
        if isinstance(b["freight"], list) else []
    if paid or not isinstance(b["freight"], list):
        print(f"   SHIPPING NOT FREE on its own ({b['freight']}). The cost below is the item "
              "only; the cart decides whether it pools into free shipping.")
    if b.get("sharesStock"):
        print(f"   SHARES STOCK with the part ({b.get('store')}): it survives the part's store "
              "closing or a ship-to ban, NOT a sell-out. Check its stock first.")
    if b["photoMatch"] != "same":
        print("   PHOTOS ARE NOT THE SAME FILES. Check the listing's gallery and copy against the "
              "backup before swapping; a frozen kit cannot change its gallery.")
    for prod, tier, c in group:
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
        print(f"      variantPick: {c.get('variantPick')} -> {pick}")
        if commit:
            old = {k: c.get(k) for k in ("supplierUrl", "cost", "note", "variantPick", "isChoice")}
            old["replaced"] = day
            c["replaced"] = c.get("replaced", []) + [old]
            c["supplierUrl"], c["cost"] = b["supplierUrl"], b["cost"]
            # The old part's option and sku are wrong for the new part: order_prep.py reads
            # variantPick first (seen 2026-10-11 on the projector swap).
            c["variantPick"], c["isChoice"] = pick, b.get("isChoice")
            # The old part's skuId stayed on the component until 2026-11-17 and order_prep.py reads it first.
            c["skuId"] = b.get("skuId")
            c["note"] = (f"SWAPPED {day} by backups.py from {part} (see `replaced`, do not "
                         f"re-order it). Pick {pick}. Backup read {b['read']}: "
                         f"${b['cost']}, stock {b['stock']}, photos {b['photoMatch']}. "
                         f"Choice not read; the cart is the authority.")
            c["backups"] = [x for x in c.get("backups", [])
                            if x["supplierItem"] != b["supplierItem"]]


def swap(part, backup, commit):
    ful, lst = load(FULFILLMENT), load(LISTINGS)
    live = {str(r["itemId"]): r for r in lst["listings"]}
    hits = list(components(ful, part))
    if not hits:
        print(f"{part} is not a part of any live listing.")
        return 1
    # Each component swaps to ITS OWN backup. Until 2026-11-18 every component took the first
    # component's backup, which would have pointed the blue pliers at a black item.
    def own(c):
        bs = c.get("backups", [])
        return next((x for x in bs if x["supplierItem"] == backup), None) if backup else (bs[0] if bs else None)
    groups = {}
    for h in hits:
        b = own(h[2])
        if b is None:
            print(f"No backup {'named ' + backup + ' ' if backup else ''}on record for {part} in "
                  f"{h[1].get('tier', '')[:40]}. Add one with: python backups.py add {part} <candidate>")
            return 1
        groups.setdefault((b["supplierItem"], b.get("skuId")), (b, []))[1].append(h)
    edits, by_hand = [], []
    for b, group in groups.values():
        _swap_group(part, b, group, live, commit, edits, by_hand)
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


def margins_after(part, b):
    """{listing key: lowest net margin across its tiers after swapping to b}, or None per key
    whose order and listing tiers do not map one to one. verify.py's own fee model."""
    import verify as V
    lst = load(LISTINGS)
    m, live = lst["feesModel"], {str(r["itemId"]): r for r in lst["listings"]}
    out = {}
    for prod, tier, c in components(load(FULFILLMENT), part):
        listing = live[str(prod["itemId"])]
        tm = tier_map(prod, listing)
        lt = tm.get(tier.get("tier", "")) if tm else None
        if lt is None or not lt.get("costBeforeTax"):
            out[listing["key"]] = None
            continue
        cost = lt["costBeforeTax"] + b["cost"] - float(c.get("cost") or 0)
        landed = cost * lt["landed"] / lt["costBeforeTax"]
        price = float(lt["price"])
        net = price - landed - V.fees(price, m, listing.get("promotedPct", m["promotedPct"]))
        if out.get(listing["key"], 1) is not None:
            out[listing["key"]] = min(out.get(listing["key"], 1), net / price)
    return out


def ready_backups(info, state, today, seen=()):
    """The backups of one part that an unattended swap may use, cheapest first: the SAME photo
    files (so the listing's gallery and copy stay true), read ALIVE, and read within
    suppliers.STALE_DAYS. `seen` names backups whose photos Claude compared in a session and
    found to be the same product (owner 'Yes', 2026-11-18): they count like same photo files.
    Anything else is a proposal for the owner, never a swap."""
    import suppliers as S
    from datetime import date
    from supplier_audit import canon

    def fresh(b):
        # The read of a backup is stored under the id as recorded (1005... or 3256...): look under both.
        row = state.get(canon(b["supplierItem"])) or state.get(b["supplierItem"]) or {}
        try:
            age = (today - date.fromisoformat(row["read"])).days
        except (KeyError, ValueError, TypeError):
            return False
        return row.get("status") == S.ALIVE and 0 <= age <= S.STALE_DAYS
    return sorted((b for b in info["backups"].values() if (b["photoMatch"] == "same" or b["supplierItem"] in seen) and fresh(b)),
                  key=lambda b: b["cost"])


def auto(seen=()):
    """Swap every DEAD part whose same-photo backup is ALIVE, through the autonomy gate.

    The charter dial SUPPLIER_SWAP and the 12% floor decide; a refusal leaves the swap as a
    proposal with its reason. Records only, never eBay. Undo: backups.py undo <new part>.
    """
    import autonomy
    import clock
    import journal
    import suppliers as S
    from datetime import date
    from supplier_audit import canon
    state = S.load_state()
    today = clock.today()[0] or date.today()
    done = 0
    for pid, info in sorted(S.parts()[0].items()):
        if state.get(pid, {}).get("status") != S.DEAD:
            continue
        ready = ready_backups(info, state, today, seen)
        print(f"DEAD {pid}  {info['name'][:50]}")
        if not ready:
            print("   PROPOSAL ONLY: no same-photo backup read ALIVE in the last "
                  f"{S.STALE_DAYS} days. See: python backups.py")
            continue
        b = ready[0]
        margins = margins_after(pid, b)
        how = "photos same" if b["photoMatch"] == "same" else "photos compared by Claude, same product"
        action = f"swap part {pid} -> {b['supplierItem']} (${b['cost']}, {how})"
        refusals = []
        for key, mg in margins.items():
            if mg is None:
                refusals.append(f"{key}: order and listing tiers do not map one to one")
                continue
            d = autonomy.authorize("SUPPLIER_SWAP", key, action, margin_after=mg,
                                   reversal=f"python backups.py undo {b['supplierItem']}")
            if not d.ok:
                refusals.append(f"{key}: {d.reason}")
        if refusals:
            print(f"   PROPOSAL ONLY, needs the owner's yes: {action}")
            for r in refusals:
                print(f"   refused: {r}")
            print(f"   To make it after a yes: python backups.py swap {pid} {b['supplierItem']} --commit")
            continue
        if swap(pid, b["supplierItem"], True):
            print("   PROPOSAL ONLY: the swap did not go through (see above).")
            continue
        for key, mg in margins.items():
            journal.record("SUPPLIER_SWAP", key, action,
                           f"part read DEAD ({state[pid]['reason']}); backup {how}, "
                           f"margin after {mg:.1%}", f"python backups.py undo {b['supplierItem']}",
                           before=pid, after=b["supplierItem"], play="dead-part-swap")
        print(f"   SWAPPED without a per-swap yes (dial SUPPLIER_SWAP=auto): {action}")
        done += 1
    print(f"\n{done} swap(s) made. Each is in the journal and undone by: python backups.py undo <new part>")
    return 0


def undo(new_part):
    """Put back the supplier a swap replaced, from the component's `replaced` history."""
    ful = load(FULFILLMENT)
    hits = list(components(ful, new_part))
    if not hits or not hits[0][2].get("replaced"):
        print(f"{new_part} has no swap on record to undo.")
        return 1
    old = hits[0][2]["replaced"][-1]
    oid = item_id(old["supplierUrl"])
    row = {"supplierItem": oid, "supplierUrl": old["supplierUrl"], "cost": old["cost"],
           "option": "as before the swap", "stock": None, "photoMatch": "same",
           "freight": [], "read": old["replaced"], "via": "backups.py undo",
           "variantPick": old.get("variantPick"), "isChoice": old.get("isChoice")}
    if not old.get("variantPick"):
        print(f"   NOTE this swap was recorded before variantPick was kept: after the undo it "
              f"reads 'as before the swap'. Set it to {oid}'s option and sku by hand.")
    for _, _, c in hits:
        c["backups"] = [x for x in c.get("backups", []) if x["supplierItem"] != oid] + [row]
    save(FULFILLMENT, ful)
    print(f"UNDO: putting {oid} back in place of {new_part}.")
    return swap(new_part, oid, True)


def main():
    ap = argparse.ArgumentParser(description="Checked backup suppliers for every part")
    ap.add_argument("cmd", nargs="?", choices=["add", "swap", "find", "auto", "undo"])
    ap.add_argument("part", nargs="?")
    ap.add_argument("other", nargs="?")
    ap.add_argument("--option", help="text that picks one option, e.g. orange")
    ap.add_argument("--commit", action="store_true")
    ap.add_argument("--seen", default="", help="auto: backup ids, comma separated, whose photos you "
                    "compared with the listing's and found to be the same product")
    ap.add_argument("--api", action="store_true", help="find through the search API and Jev (works from the cloud)")
    a = ap.parse_args()
    if a.cmd == "add":
        if not (a.part and a.other):
            ap.error("add needs <part> <candidate>")
        return add(a.part, a.other, a.option)
    if a.cmd == "find":
        return find_api(a.part) if a.api else find(a.part)
    if a.cmd == "auto":
        return auto(tuple(x for x in a.seen.split(",") if x))
    if a.cmd == "undo":
        if not a.part:
            ap.error("undo needs <new part>")
        return undo(a.part)
    if a.cmd == "swap":
        if not a.part:
            ap.error("swap needs <part>")
        return swap(a.part, a.other, a.commit)
    return show()


def selftest():
    """The rules an unattended supplier swap must pass, pinned with fixtures. Nothing is read from
    AliExpress and no record is written."""
    import contextlib
    import io
    import unittest.mock as um
    from datetime import date
    import autonomy
    import clock
    import journal
    import suppliers as S
    me = sys.modules[__name__]
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    day = date(2026, 11, 10)
    bk = lambda item, cost, photo="same": {"supplierItem": item, "cost": cost, "photoMatch": photo}
    alive = lambda read: {"status": S.ALIVE, "read": read}
    info = {"name": "part", "kits": {"k"}, "backups": {"201": bk("201", 5.0), "202": bk("202", 4.0),
                                                       "203": bk("203", 1.0, "similar"), "204": bk("204", 2.0),
                                                       "205": bk("205", 3.0), "206": bk("206", 0.5)}}
    state = {"201": alive("2026-11-10"), "202": alive("2026-11-01"), "203": alive("2026-11-10"),
             "204": {"status": S.DEAD, "read": "2026-11-10"}, "205": alive("2026-10-20"), "206": alive("not a date")}
    got = [b["supplierItem"] for b in ready_backups(info, state, day)]
    want("only same-photo backups read ALIVE within 14 days may be swapped in, cheapest first",
         got == ["202", "201"])
    want("a look-alike, a dead one, a stale read and an unreadable date are all left out",
         not {"203", "204", "205", "206"} & set(got))

    prod = {"tiers": [{"tier": "Single", "sku": "S1"}]}
    listing = {"tiers": [{"tier": "Single", "skus": ["S1"]}]}
    want("an order tier is tied to its one listing tier",
         tier_map(prod, listing) == {"Single": listing["tiers"][0]})
    want("two order tiers on one listing tier map to nothing, so its cost is never guessed",
         tier_map({"tiers": [{"tier": "Single", "sku": "S1"}, {"tier": "Single blue", "sku": "S1"}]}, listing) is None)
    want("an order tier with no listing tier maps to nothing",
         tier_map({"tiers": [{"tier": "Other", "sku": "Z9"}]}, listing) is None)

    lst = {"feesModel": {"feePct": 0.1554, "fixedFee": 0.40, "promotedPct": 0.02},
           "listings": [{"itemId": "1", "key": "k", "promotedPct": 0.02,
                         "tiers": [{"tier": "Single", "skus": ["S1"], "price": "20.00",
                                    "costBeforeTax": 8.0, "landed": 9.0}]}]}
    ful = {"products": [{"itemId": "1", "tiers": [{"tier": "Single", "sku": "S1", "components": [
        {"supplierUrl": "https://www.aliexpress.us/item/100.html", "cost": 6.0}]}]}]}
    import verify as V
    with um.patch.object(me, "load", lambda path: lst if path == LISTINGS else ful), \
            um.patch.object(V, "fees", lambda price, m, promo=None: 4.0):
        same = margins_after("100", {"cost": 6.0})
        dearer = margins_after("100", {"cost": 8.0})
    want("the margin after a swap moves by the cost difference, tax carried in proportion",
         abs(same["k"] - (20 - 9.0 - 4.0) / 20) < 1e-9 and abs(dearer["k"] - (20 - 10.0 * 9.0 / 8.0 - 4.0) / 20) < 1e-9)

    def run(part_state, backups, margins, decision_ok=True):
        swaps, records, asked = [], [], []

        class D:
            ok, reason = decision_ok, "margin under the floor"
        parts = {"100": {"name": "dead part", "kits": {"k"}, "backups": backups}}
        st = {"100": part_state, "201": alive("2026-11-10")}
        buf = io.StringIO()
        with um.patch.object(S, "load_state", lambda: st), um.patch.object(S, "parts", lambda: (parts, set())), \
                um.patch.object(clock, "today", lambda: (day, "test")), \
                um.patch.object(me, "margins_after", lambda pid, b: margins), \
                um.patch.object(autonomy, "authorize", lambda cls, key, action, **k: asked.append((cls, key, k)) or D()), \
                um.patch.object(me, "swap", lambda part, backup, commit: swaps.append((part, backup, commit)) or 0), \
                um.patch.object(journal, "record", lambda *a, **k: records.append(a[:2])), \
                contextlib.redirect_stdout(buf):
            auto()
        return swaps, records, asked, buf.getvalue()
    dead = {"status": S.DEAD, "reason": "item not found (605)", "read": "2026-11-10"}
    good = {"201": bk("201", 5.0)}
    swaps, records, asked, _ = run(dead, good, {"k": 0.30})
    want("a dead part with a same-photo live backup is swapped, written to the journal, and can be undone",
         swaps == [("100", "201", True)] and records == [("SUPPLIER_SWAP", "k")]
         and asked[0][0] == "SUPPLIER_SWAP" and asked[0][2]["margin_after"] == 0.30
         and asked[0][2]["reversal"] == "python backups.py undo 201")
    swaps, records, _, out = run(dead, good, {"k": 0.05}, decision_ok=False)
    want("a refusal from the autonomy gate (the margin floor) leaves a proposal and swaps nothing",
         swaps == [] and records == [] and "PROPOSAL ONLY" in out)
    swaps, _, asked, out = run(dead, good, {"k": None})
    want("a listing whose tiers do not map one to one is never swapped unattended",
         swaps == [] and asked == [] and "do not map one to one" in out)
    swaps, _, _, out = run(dead, {"203": bk("203", 1.0, "similar")}, {"k": 0.30})
    want("a backup that only looks alike is proposed, never swapped", swaps == [] and "PROPOSAL ONLY" in out)
    want("a part that is not dead is left alone", run(alive("2026-11-10"), good, {"k": 0.30})[0] == [])
    want("a part that only failed to read is left alone",
         run({"status": S.UNREADABLE, "read": "2026-11-10"}, good, {"k": 0.30})[0] == [])
    low = autonomy.authorize("SUPPLIER_SWAP", "fixture-key", "selftest", margin_after=0.01,
                             reversal="python backups.py undo x", journal_refusal=False)
    want("the real gate refuses a swap that would leave a 1% margin", low.ok is False)
    return ok


if __name__ == "__main__":
    if "--selftest" in sys.argv[1:]:
        sys.exit(0 if selftest() else 1)
    sys.exit(main())
