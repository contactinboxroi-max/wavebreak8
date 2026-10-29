#!/usr/bin/env python3
"""title_set.py - change one live single listing's title, under the owner's approved COPY card.

WHY IT EXISTS (2026-10-28). Test T3's title half (a listing's first fix copies the selling twin's
search words) and the visibility fix of 2026-10-28 (shown under 100 times in 28 days: title or
category) make a live title change a regular step. The first one (bike mirror, 2026-10-25) was a
hand-written PUT; this is that PUT, once, with its checks. price_set.py is its twin for prices.

One change, in order: the product file's honesty guard on the new title (banned words, 80
characters), an approved, unexpired COPY card for exactly that title (tickets.allowed), the kill
switch, the day's COPY budget and the store-wide one (description_apply.budget), the live
inventory item read and PUT back whole with only product.title changed (so photos, aspects and any
video are carried as eBay holds them; an invalid zero weight is dropped, drop_bad_weight), a GET
that must read the new title back, the registry and the product file, the journal with its undo,
`lifecycle.py fixed <key> visibility` so the next 28 days start, then the card used up.
A listing with options (a groupKey, such as a colour pick) changes the inventory_item_group's
title the same way, as description_apply.py does for its description (2026-10-29, mop holder).

    python title_set.py <key> "<title>"            # dry run
    python title_set.py <key> "<title>" --commit
"""
import json
import sys

import registry


def drop_bad_weight(t, rec):
    """Drop stale/invalid packageWeightAndSize before PUT.

    Bulk migration left some inventory items at weight 0.0 POUND, which the
    Inventory API rejects on write with 25709 "Invalid value for weight.value."
    even when the title is the only field changing. These listings are FLAT_RATE
    free ship, so the block is not needed. Items only (groups carry no weight).
    Moved here from title_apply.py when that was deleted (2026-10-28); reskin_apply.py,
    video_attach.py and the gallery and size fixes import it from here.
    """
    if t["kind"] != "item":
        return
    pw = rec.get("packageWeightAndSize")
    if not pw:
        return
    wv = (pw.get("weight") or {}).get("value")
    if not wv or float(wv) <= 0:
        rec.pop("packageWeightAndSize", None)
        print(f"  (dropped invalid packageWeightAndSize weight={wv} to avoid 25709)")


def apply(key, title, commit=False):
    """[plain lines]. Dry run unless commit."""
    import ad_rate
    import autonomy
    import list as L
    import products
    import tickets
    row = ad_rate._row(key)
    group = row and row.get("groupKey")
    if not row or (not group and (len(row["tiers"]) != 1 or len(row["tiers"][0]["skus"]) != 1)):
        return [f"{key}: not a live single-option or group listing; nothing changed."]
    sku = group or row["tiers"][0]["skus"][0]
    path = f"/sell/inventory/v1/{'inventory_item_group' if group else 'inventory_item'}/{sku}"
    title_of = (lambda r: r.get("title")) if group else (lambda r: (r.get("product") or {}).get("title"))
    f = registry.DIR / f"{key}.json"
    rec = registry._read(f)
    trial = json.loads(json.dumps(rec))
    trial["listing"]["title"] = title
    bad = products.guard(trial)
    if bad:
        return [f"{key}: not changed, the new title fails the copy guard: {'; '.join(bad)}"]
    token = L.mint_access_token()
    ok, it = L.api("GET", path, token)
    old = title_of(it) if ok else None
    if old is None:
        return [f"{key}: could not read its live title; nothing changed."]
    head = f"{key} ({sku}): {old!r} -> {title!r} ({len(title)} characters)"
    if old == title:
        return [f"{key}: eBay already holds that title; nothing changed."]
    if not commit:
        try:
            c = tickets.check("COPY", key, title=title)
            return [f"DRY RUN {head}. Card {c['id']} covers it."]
        except tickets.TicketError as e:
            return [f"DRY RUN {head}. {e}"]
    ok, why, card = tickets.allowed("COPY", key, title=title)
    if not ok:
        return [f"{key}: not changed. {why}"]
    halted, reason = autonomy.stopped()
    if halted:
        return [f"{key}: not changed, the kill switch is on: {reason}"]
    import description_apply
    room, why = description_apply.budget()   # COPY's own cap and the store-wide one
    if not room:
        return [f"{key}: not changed, {why}; card {card['id']} waits."]
    if group:
        it["title"] = title
    else:
        it["product"]["title"] = title
        drop_bad_weight({"kind": "item"}, it)
    ok, res = L.api("PUT", path, token, it)
    if not ok:
        return [f"{key}: eBay refused the change ({json.dumps(res)[:200]}); card {card['id']} unused."]
    ok, back = L.api("GET", path, token)
    after = title_of(back) if ok else None
    if after != title:
        return [f"{key}: eBay answered 200 but reads {after!r} back. Look in Seller Hub before "
                f"anything else; card {card['id']} left unused."]
    data = json.loads(registry.LISTINGS.read_text(encoding="utf-8"))
    next(r for r in data["listings"] if r["key"] == key)["title"] = title
    registry.save_listings(data)
    rec = registry._read(f)
    rec["listing"]["title"] = title
    registry._write(f, rec)
    import clock
    import journal
    import lifecycle
    undo = f"python title_set.py {key} {json.dumps(old)} --commit (needs a new yes)"
    journal.record("COPY", key, f"title {old!r} -> {title!r}", f"owner '{card.get('quote')}', card {card['id']}",
                   undo, before={"title": old}, after={"title": title}, metric="impressions",
                   window_days=28, play="COPY/title-twin")
    lifecycle.fixed(key, "visibility", f"title to the selling twin's search words (card {card['id']}): "
                    f"{title!r}", clock.today()[0])
    tickets.redeem(card["id"])
    return [f"Set {head}. Read back on eBay; card {card['id']} used; its next 28 days start today."]


def main():
    a = sys.argv[1:]
    commit = "--commit" in a
    a = [x for x in a if x != "--commit"]
    if len(a) != 2:
        print(__doc__)
        return 2
    print("\n".join(apply(a[0], a[1], commit)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
