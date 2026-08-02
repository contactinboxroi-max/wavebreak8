#!/usr/bin/env python3
"""supplier_audit.py - structural audit of every supplier link in fulfillment.json.

WHY THIS EXISTS. Supplier link rot has broken two listings so far and both failed
SILENTLY, because the page still loads:
  - the USB neck fan's AliExpress URL now redirects to a DIFFERENT fan, so the listing
    photos no longer match anything buyable,
  - Beach Dry Set v3's floating pouch 3256811467458989 went dead under US ship-to and its
    card pouch lost the photographed colour and doubled in price, between 2026-07-22 and
    2026-08-02.
Nothing flagged either one. A sale we cannot source is the worst outcome available to an
85.7% account, so the link set needs checking on a schedule, not on a hunch.

WHAT THIS SCRIPT DOES AND DOES NOT DO.
This is the OFFLINE half: identity, duplication and cost-drift across the registry. It is
deterministic and safe to run any time.

It does NOT check liveness, and it deliberately does not try. A plain HTTP GET against an
AliExpress PDP returns an SPA shell that looks identical for a healthy item, a dead item
and a redirect, so a fetch-based checker reports PASS on exactly the failures that matter.
Liveness requires a RENDERED page (Chrome MCP: navigate, then read location.href and the
variant list). Procedure and the 2026-08-02 results are in docs/strategy.md.

    python supplier_audit.py
"""
import collections
import json
import re
import sys
from pathlib import Path

# AliExpress serves the same listing under two ids: the global (.com) id starting 1005...
# and the US (.us) id starting 3256... The relation is EXACT and deterministic:
#     us_id = global_id + 2**51
# Verified 2026-08-02 against all 7 legacy 1005... links in the registry, every one of
# which redirected to the predicted 3256... id with the same title and product.
# This matters because a 1005 link redirecting to a 3256 page LOOKS like the neck fan
# failure and is not. Canonicalise before concluding anything about a redirect.
US_OFFSET = 2 ** 51

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass


def canon(item_id):
    """Global (1005...) id -> the US (3256...) id that AliExpress actually serves."""
    s = str(item_id)
    if s.startswith("1005") and len(s) == 16:
        return str(int(s) + US_OFFSET)
    return s


def rows():
    d = json.loads(Path(__file__).with_name("fulfillment.json").read_text(encoding="utf-8"))
    for p in d["products"]:
        kit = p.get("key") or str(p.get("itemId"))
        for t in (p.get("tiers") or []):
            tier = t.get("tier") or t.get("name") or "-"
            for c in (t.get("components") or []):
                m = re.search(r"/item/(\d+)", c.get("supplierUrl", "") or "")
                note = (c.get("note") or "")[:60]
                if not m:
                    yield kit, tier, None, None, c.get("name"), c.get("cost"), note
                    continue
                raw = m.group(1)
                yield kit, tier, canon(raw), raw, c.get("name"), c.get("cost"), note


def main():
    data = list(rows())
    missing = [r for r in data if r[2] is None]
    ids = collections.defaultdict(lambda: {"raw": set(), "cost": set(), "kits": set()})
    per_cart = collections.defaultdict(list)
    by_variant = collections.defaultdict(set)   # (product, variant note) -> costs
    for kit, tier, cid, raw, name, cost, note in data:
        if cid is None:
            continue
        e = ids[cid]
        e["raw"].add(raw)
        e["cost"].add(cost)
        e["kits"].add(kit)
        e.setdefault("name", name)
        per_cart[(kit, tier)].append(cid)
        by_variant[(cid, note)].add(cost)

    print(f"{len(data)} component rows across {len({r[0] for r in data})} kits")
    print(f"{len(ids)} DISTINCT supplier products after canonicalising ids\n")

    if missing:
        print(f"NO SUPPLIER URL on {len(missing)} row(s):")
        for kit, tier, _, _, name, _, _ in missing:
            print(f"  - {kit} / {tier} / {name}")
        print()

    # A cart is one Choice order. The same product twice in one cart means the quantity
    # should be merged, and the free-ship subtotal maths is wrong if it is not.
    dup_cart = False
    for (kit, tier), cids in per_cart.items():
        for cid, n in collections.Counter(cids).items():
            if n > 1:
                dup_cart = True
                print(f"SAME PRODUCT TWICE IN ONE CART: {kit} / {tier} / {cid} x{n}")
    if not dup_cart:
        print("OK  no cart lists the same product twice.")

    # The same product recorded under BOTH id forms. Not an error by itself, but it hides
    # reuse: it makes one product look like two independent sourcing risks, and it lets
    # two different costs for one thing sit in the registry unnoticed.
    aliased = {c: e for c, e in ids.items() if len(e["raw"]) > 1}
    if aliased:
        print(f"\nRECORDED UNDER BOTH ID FORMS ({len(aliased)}):")
        for cid, e in aliased.items():
            print(f"  {cid}  {str(e.get('name'))[:40]}")
            print(f"    raw ids {sorted(e['raw'])}")
            print(f"    costs   {sorted(x for x in e['cost'] if x is not None)}")
            print(f"    kits    {len(e['kits'])}")
    else:
        print("\nOK  no product recorded under two id forms.")

    # Cost drift, but only where the VARIANT is the same. A product bought in two sizes
    # (the Beach bag at 6L/12L/24L) or two tiers (the pro-dive base as Mask Mount vs Set
    # Mount) is SUPPOSED to carry different costs, and flagging that trains you to ignore
    # the check. Same product AND same variant note at two prices is the real signal:
    # that is a price rise hiding behind a stale cheap number that still justifies a
    # margin the current price no longer supports.
    drift = {k: sorted(x for x in v if x is not None)
             for k, v in by_variant.items()
             if len({x for x in v if x is not None}) > 1}
    if drift:
        print(f"\nCOST DRIFT, SAME product and SAME variant at different costs ({len(drift)}):")
        for (cid, note), cs in sorted(drift.items(), key=lambda kv: -(kv[1][-1] - kv[1][0])):
            print(f"  {cid}  {cs}  spread ${cs[-1]-cs[0]:.2f}  "
                  f"{str(ids[cid].get('name'))[:34]}")
    else:
        print("\nOK  no product carries two costs for the same variant.")

    multi = {c: sorted(x for x in e["cost"] if x is not None)
             for c, e in ids.items()
             if len({x for x in e["cost"] if x is not None}) > 1
             and not any(k[0] == c for k in drift)}
    if multi:
        print(f"\nFYI different costs, but different VARIANTS, expected ({len(multi)}):")
        for cid, cs in multi.items():
            print(f"  {cid}  {cs}  {str(ids[cid].get('name'))[:40]}")

    shared = sorted(((len(e["kits"]), c, e) for c, e in ids.items() if len(e["kits"]) > 1),
                    reverse=True)
    if shared:
        print(f"\nSHARED PARTS, blast radius if one of these dies ({len(shared)}):")
        for n, cid, e in shared:
            print(f"  {n} kits  {cid}  {str(e.get('name'))[:44]}")

    print("\nLIVENESS IS NOT CHECKED HERE. A fetch sees an SPA shell and passes a dead "
          "link.\nRender each URL in Chrome, then compare the FINAL location.href id "
          "(canonicalised)\nagainst the requested one, and confirm the variant you buy "
          "still exists.")


if __name__ == "__main__":
    main()
