#!/usr/bin/env python3
"""price_set.py - change one live single listing's price, under the owner's approved PRICING card.

WHY IT EXISTS (owner "Yes 1 to 7 plus drafts", 2026-10-24, idea 3). Four listings priced $0.50 under
the cheapest identical one still had far more room above the $3.00 floor, and the owner approved a
deeper cut for each at its day-28 step: the dragon light, the gold watch, the steam brush and the
peacock. A planned cut must wait for that day and must not happen if the listing sold in the
meantime, so it is a card with a planned day that this script carries out, as ad_rate.py does for ads.

One change, in order: an approved, unexpired PRICING card for exactly that price (tickets.allowed),
the listing still in TEST or FIX DUE with no sale (lifecycle_status.json: a listing that sold is
KEEP and its card is voided, never used), the kill switch, the day's PRICING budget, a worst-case net
of $1.00 or more at the live ad for a buyer at the highest US tax (a cost that rose since the yes
stops it), eBay's price endpoint, a GET that must read the new price back, the registry and the
product file, the journal with its undo, `lifecycle.py fixed <key> offer` so the next 28 days start,
then the card used up. Single-option listings only.

    python price_set.py <key> <price>             # dry run
    python price_set.py <key> <price> --commit
    python price_set.py <key> <price> --cost --commit   # a supplier cost rose (suppliers.py COST WATCH):
                                                       # any live stage, its 28-day clock left alone,
                                                       # worst case checked at today's supplier cost
    python price_set.py <key> <price> --sale black-friday-2026 [--commit]   # a dated sale's cut, or its
                                                       # price going back: any live stage, clock left alone
    python price_set.py due [--commit]            # approved PRICING cards whose day has come
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
MIN_NET = 1.00   # the cut floor test T3 set on 2026-10-12: never leave under $1.00 worst case


def _stage(key):
    s = json.loads((HERE / "product data" / "lifecycle_status.json").read_text(encoding="utf-8"))
    return (s["listings"].get(key) or {}).get("stage")


def apply(key, price, commit=False, cost_rise=False, sale=None):
    """[plain lines]. Dry run unless commit. cost_rise (owner "Yes 3", 2026-11-02): a raise that
    puts back the $1.00 floor after a supplier's cost rose, so the stage gate and the lifecycle
    reset, which belong to an offer fix, do not apply, and the net is checked at today's cost.
    sale (owner "Pages and 6 listings", 2026-11-15): the name of a dated sale. Its card carries the
    same name, the cut and the price going back are one card each, and like a cost rise it runs at
    any live stage and leaves the 28-day clock alone: a sale is not a fix and must not use up one."""
    card_fields = {"price": f"{float(price):.2f}", **({"sale": sale} if sale else {})}
    import ad_rate
    import autonomy
    import charter
    import list as L
    import registry
    import tickets
    row = ad_rate._row(key)
    if not row or len(row["tiers"]) != 1 or len(row["tiers"][0]["offers"]) != 1:
        return [f"{key}: not a live single-option listing; nothing changed."]
    t, new = row["tiers"][0], f"{float(price):.2f}"
    offer, sku = t["offers"][0], t["skus"][0]
    token = L.mint_access_token()
    ok, off = L.api("GET", f"/sell/inventory/v1/offer/{offer}", token)
    old = ((off.get("pricingSummary") or {}).get("price") or {}).get("value") if ok else None
    if old is None:
        return [f"{key}: could not read its live price; nothing changed."]
    cost = float(t["costBeforeTax"])
    if cost_rise:   # today's item plus shipping, from the last suppliers.py --live read
        import suppliers
        cost = max([cost] + [r[2] for r in suppliers.cost_watch()[0] if r[0] == key])
    net = L.net_at_tax(float(new), cost, charter.limit("buyer_tax_ceiling"), row["promotedPct"], cat=L.category_of(key))
    head = (f"{key} offer {offer}: ${float(old):.2f} -> ${new}, worst case ${net:.2f} a sale at its "
            f"{row['promotedPct']:.0%} ad")
    if float(old) == float(new):
        return [f"{key}: already ${new} on eBay; nothing changed."]
    if not commit:
        try:
            c = tickets.check("PRICING", key, **card_fields)
            return [f"DRY RUN {head}. Card {c['id']} covers it; stage now {_stage(key)}."]
        except tickets.TicketError as e:
            return [f"DRY RUN {head}. {e}"]
    ok, why, card = tickets.allowed("PRICING", key, **card_fields)
    if not ok:
        return [f"{key}: not changed. {why}"]
    if not (cost_rise or sale) and _stage(key) not in ("TEST", "FIX DUE"):
        tickets.void(card["id"], f"the listing is {_stage(key)} on its day, not unsold, so the cut is not made")
        return [f"{key}: not changed, it is {_stage(key)}, not unsold; card {card['id']} voided."]
    halted, reason = autonomy.stopped()
    if halted:
        return [f"{key}: not changed, the kill switch is on: {reason}"]
    if autonomy.CLASSES["PRICING"]["daily_cap"] - __import__("journal").spent_today("PRICING") <= 0:
        return [f"{key}: not changed, today's PRICING budget is used up; card {card['id']} waits."]
    if net < MIN_NET:
        return [f"{key}: not changed, {head}, under ${MIN_NET:.2f}. Card {card['id']} waits for the owner."]
    ok, res = L.api("POST", "/sell/inventory/v1/bulk_update_price_quantity", token, {"requests": [
        {"sku": sku, "offers": [{"offerId": offer, "price": {"value": new, "currency": "USD"}}]}]})
    codes = [x.get("statusCode") for x in (res or {}).get("responses", [])] if ok else []
    if not (codes and all(c == 200 for c in codes)):
        return [f"{key}: eBay refused the change ({json.dumps(res)[:200]}); card {card['id']} unused."]
    ok, off = L.api("GET", f"/sell/inventory/v1/offer/{offer}", token)
    after = ((off.get("pricingSummary") or {}).get("price") or {}).get("value") if ok else None
    if after is None or float(after) != float(new):
        return [f"{key}: eBay answered 200 but reads ${after} back, not ${new}. Look in Seller Hub "
                f"before anything else; card {card['id']} left unused."]
    data = json.loads(registry.LISTINGS.read_text(encoding="utf-8"))
    next(r for r in data["listings"] if r["key"] == key)["tiers"][0]["price"] = new
    registry.save_listings(data)
    f = registry.DIR / f"{key}.json"
    rec = registry._read(f)
    rec["money"]["price"] = new
    registry._write(f, rec)
    import clock
    import journal
    import lifecycle
    journal.record("PRICING", key, f"price {old} -> {new}", f"owner '{card.get('quote')}', card {card['id']}",
                   f"python price_set.py {key} {old} --commit (needs a new yes)",
                   before={"price": str(old)}, after={"price": new}, metric="views", window_days=28,
                   play="PRICING/cost-rise" if cost_rise else f"PRICING/sale {sale}" if sale else "PRICING/price-down")
    if cost_rise or sale:
        tickets.redeem(card["id"])
        return [f"Set {head}. Read back ${after} on eBay; card {card['id']} used; its stage and 28-day clock unchanged."]
    lifecycle.fixed(key, "offer", f"price {old} -> {new} (owner idea 3, card {card['id']})", clock.today()[0])
    tickets.redeem(card["id"])
    return [f"Set {head}. Read back ${after} on eBay; card {card['id']} used; its next 28 days start today."]


def due(commit=False):
    """Apply (or, without commit, list) the approved PRICING cards whose day has come. [lines]"""
    import ad_rate
    import autonomy
    import clock
    import journal
    import tickets
    today = clock.today()[0].isoformat()
    room = autonomy.CLASSES["PRICING"]["daily_cap"] - journal.spent_today("PRICING")
    out = []
    for c in ad_rate.pick(tickets.cards(), today, room if commit else 99, kind="PRICING"):
        f = c["fields"]
        if "price" not in f or set(f) - {"price", "sale"}:
            continue
        out += apply(c["key"], f["price"], commit, sale=f.get("sale")) if commit else \
            [f"Price change due: {c['key']} to ${f['price']:.2f} (card {c['id']}, day {c.get('day', c['date'])})."]
    return out


def main():
    a = sys.argv[1:]
    commit, cost_rise = "--commit" in a, "--cost" in a
    sale = a.pop(a.index("--sale") + 1) if "--sale" in a[:-1] else None
    a = [x for x in a if x not in ("--commit", "--cost", "--sale")]
    if a[:1] == ["due"]:
        lines = due(commit)
    elif len(a) == 2:
        lines = apply(a[0], a[1], commit, cost_rise, sale)
    else:
        print(__doc__)
        return 2
    print("\n".join(lines) or "Nothing due.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
