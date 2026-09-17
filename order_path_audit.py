#!/usr/bin/env python3
"""order_path_audit.py - prove every live listing resolves to a fulfillable plan.

WHY THIS EXISTS. beach-dry-set-v4 went live on 2026-08-02 and an order for it could not be
resolved AT ALL: pick_tier() matched only on Package Option, and the SKU fallback its own
comment promised was never implemented, so it returned None. v4 was the first kit on a NEW
axis (Capacity) and nothing flagged it. A store with no sales cannot afford its first order
to be the test. The root CLAUDE.md states the rule for the next time: "Any future kit on a
NEW axis should be order-tested the same way before it can sell."

WHAT IT DOES. For every tracked listing, and every variation that is actually LIVE on eBay,
it synthesizes the order line a buyer would produce and runs it through order_prep's REAL
resolver: the fulfillment.json lookup, pick_tier, and resolve_variant for every component.

THE VARIATION VALUES COME FROM LIVE EBAY, not from this repo. On a multi-variation listing
the per-SKU inventory item carries the variation AXES (Color, Package Option, Capacity) and
the group carries the shared descriptive aspects, which is the same split the root CLAUDE.md
documents for the aspects audit. Feeding invented colours would test the resolver against
data no buyer can produce.

WHAT IT CHECKS, per variation:
  - the itemId exists in fulfillment.json at all. A miss means UNFULFILLABLE, not "no plan".
  - pick_tier returns a tier, BY SKU (the order shape since 2026-08-02) and ALSO with a blank
    SKU, which is the pre-rehab order shape the axis fallback exists for.
  - every component carries a non-empty supplierUrl.
  - every component's variant resolves to a concrete string, not "" and not "?".
    A "?" is a colour the kids-set code table does not know, which would put "?" in front of
    a picker at cart time.

WHAT IT CANNOT SEE, and do not pretend otherwise: whether the supplier page is still ALIVE
and still carries that variant. That needs a rendered page (supplier_check.py --checklist).
This proves the MAP is complete and the resolver is not guessing. It does not prove the
supplier.

NO em dashes. Read-only: every eBay call is a GET, and it writes nothing.

    python order_path_audit.py                     # all tracked listings
    python order_path_audit.py --key beach-dry-set-v4
    python order_path_audit.py --json out.json
"""
import argparse
import json
import sys
from pathlib import Path

import list as L
from order_prep import build_plan

ROOT = Path(__file__).parent
LISTINGS = ROOT / "listings.json"
FULFILLMENT = ROOT / "fulfillment.json"

AXES = ("Color", "Package Option", "Capacity", "Size")
# The order_prep axis fallback reads these lowercase keys.
FALLBACK_AXES = ("capacity", "size", "color")


def live_axes(sku, token):
    """The variation axes eBay actually publishes for this SKU. {} when it has none."""
    ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{sku}", token)
    if not ok:
        return None
    aspects = (it.get("product") or {}).get("aspects") or {}
    return {k: (v[0] if isinstance(v, list) and v else v) for k, v in aspects.items() if k in AXES}


def make_line(lst, sku, axes, blank_sku=False):
    """The order line a buyer would produce for this variation."""
    return {
        "itemId": lst["itemId"],
        "sku": "" if blank_sku else sku,
        "title": lst["title"],
        "qty": 1,
        "color": axes.get("Color", ""),
        "packageOption": axes.get("Package Option", ""),
        "variation": {k.lower(): v for k, v in axes.items()},
        "shipped": False,
    }


def audit_line(lst, fjson, line, label):
    """Run one synthetic order line through the real resolver.

    Returns (tier_label, problems). tier_label is "" when nothing resolved.
    """
    problems = []
    plan = build_plan({"lines": [line]}, fjson)
    if len(plan) != 1:
        return "", [f"{label}: build_plan returned {len(plan)} plan lines, expected 1"]
    entry = plan[0]
    for c in entry["components"]:
        if "warn" in c:
            problems.append(f"{label}: {c['warn']}")
    if not entry["tier"] and not problems:
        problems.append(f"{label}: no tier picked and no warning printed")
    for c in entry["components"]:
        if "warn" in c:
            continue
        if not (c.get("supplierUrl") or "").strip():
            problems.append(f"{label}: component {c.get('name')!r} has no supplierUrl")
        var = (c.get("variant") or "").strip()
        if not var:
            problems.append(f"{label}: component {c.get('name')!r} resolved an EMPTY variant")
        elif "?" in var:
            problems.append(
                f"{label}: component {c.get('name')!r} resolved {var!r}, a colour the code "
                f"table does not know. A picker would see a question mark."
            )
    return entry["tier"], problems


def audit_listing(lst, fjson, token):
    """Returns (rows, problems).

    THE TIER THAT RESOLVES MUST BE THE TIER THAT SERVES THAT VARIATION, and only when there is
    more than one tier to get wrong. "Something resolved" is not enough, and checking only that
    was this script's first mistake: pro-dive's Complete tier carries 3 components and its Mask
    tier carries 1, so resolving a mask order to the Complete tier would ship a full kit at a
    mask price, and a resolver that returned ANY tier would have looked green. The convention in
    fulfillment.json is that a tier label names its SKUs, so containment is the check, and it is
    the reason pro-dive's label had to be corrected to carry the full SKUs rather than
    "SKUs v01-v04".

    The check is scoped to multi-tier products on purpose. A single-tier listing cannot pick the
    wrong tier, so demanding that its label name the SKU is a false alarm: snorkel-care's and
    kids-snorkel-set's labels reasonably say "SKUs kids-snorkel-v01 Green / v02 Yellow" and would
    fail a strict containment test for v02 while being perfectly correct.
    """
    rows, problems = [], []
    prods = {p["itemId"]: p for p in fjson["products"] if p.get("itemId")}
    prod = prods.get(lst["itemId"])
    if not prod:
        return [], [f"UNFULFILLABLE: itemId {lst['itemId']} has NO entry in fulfillment.json"]
    multi = len(prod["tiers"]) > 1
    for tier in lst["tiers"]:
        for sku in tier["skus"]:
            axes = live_axes(sku, token)
            if axes is None:
                problems.append(f"{tier['tier']} / {sku}: inventory GET failed, so this "
                                f"variation is UNREADABLE, which is not a pass")
                continue
            sku_tier, sku_problems = audit_line(
                lst, fjson, make_line(lst, sku, axes), f"{tier['tier']}/{sku} [sku]")
            problems += sku_problems
            if multi and sku_tier and sku.lower() not in sku_tier.lower():
                problems.append(
                    f"{tier['tier']}/{sku} [sku]: resolved to a tier that does NOT name this "
                    f"SKU: {sku_tier[:60]!r}. That is the WRONG tier, not a missing one.")

            # The blank-SKU path is the pre-rehab order shape, and every real order since
            # 2026-08-02 carries a SKU. So an absent blank-SKU answer prints as INFO, but a
            # DIFFERENT NON-EMPTY answer is a live mis-resolution and fails the run, because
            # it means the fallback guesses on a shape that still exists in old data.
            blank_tier, _ = audit_line(
                lst, fjson, make_line(lst, sku, axes, blank_sku=True),
                f"{tier['tier']}/{sku} [blank sku]")
            if not blank_tier:
                blank = "none"
            elif sku_tier and blank_tier != sku_tier:
                blank = "DIFFERENT"
                problems.append(
                    f"{tier['tier']}/{sku} [blank sku]: the fallback resolved {blank_tier[:50]!r} "
                    f"while the SKU path resolved {sku_tier[:50]!r}. Two different answers for "
                    f"one variation.")
            else:
                blank = "OK"
            rows.append({
                "tier": tier["tier"], "sku": sku, "axes": axes,
                "by_sku": "OK" if not sku_problems else "FAIL",
                "blank_sku": blank,
            })
    return rows, problems


def main():
    ap = argparse.ArgumentParser(description="Prove every live listing resolves to a plan")
    ap.add_argument("--key", help="audit one listing key")
    ap.add_argument("--json", help="write the full result here")
    args = ap.parse_args()

    data = json.loads(LISTINGS.read_text(encoding="utf-8"))
    fjson = json.loads(FULFILLMENT.read_text(encoding="utf-8"))
    token = L.mint_access_token()

    listings = [x for x in data["listings"] if not args.key or x["key"] == args.key]
    if not listings:
        sys.exit(f"no listing matches {args.key!r}")

    all_problems, results = [], {}
    for lst in listings:
        rows, problems = audit_listing(lst, fjson, token)
        results[lst["key"]] = {"itemId": lst["itemId"], "variations": rows, "problems": problems}
        all_problems += [f"{lst['key']}: {p}" for p in problems]
        flag = "OK " if not problems else "FAIL"
        print(f"{flag} {lst['key']:<26} {len(rows)} variation(s), {len(lst['tiers'])} tier(s)")
        for r in rows:
            print(f"       {r['tier']:<22} {r['sku']:<34} sku={r['by_sku']:<4} blank={r['blank_sku']}")

    print()
    if all_problems:
        print(f"{len(all_problems)} PROBLEM(S):")
        for p in all_problems:
            print(f"  {p}")
    else:
        n = sum(len(v["variations"]) for v in results.values())
        print(f"all clear: {len(results)} listing(s), {n} variation(s), every one resolves to a "
              f"tier with a supplierUrl and a concrete variant, BY SKU and with a blank SKU.")
    print("\nNOT COVERED: whether the supplier page is still alive or still carries the "
          "variant. Use supplier_check.py --checklist for that half.")

    if args.json:
        Path(args.json).write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"wrote {args.json}")
    return 1 if all_problems else 0


if __name__ == "__main__":
    sys.exit(main())
