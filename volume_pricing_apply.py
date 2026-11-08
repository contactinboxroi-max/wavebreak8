#!/usr/bin/env python3
"""volume_pricing_apply.py - create / maintain the VOLUME_DISCOUNT ("volume pricing")
promotion across every tracked live listing, via the eBay Marketing API. Free promo type
(not Store-gated). Tiers: buy 2 = 5% off, buy 3+ = 10% off. The discount triggers ONLY on
a multi-qty purchase, so it costs nothing until a buyer takes 2+.

THE TARGET SET IS COMPUTED, NOT HARDCODED (changed 2026-08-02). It used to be a literal
LISTING_IDS list that did not read listings.json, so every kit built after the last hand
edit was invisible and the script would report "All listings already enrolled" while a
live kit sat outside the promo. wanted_ids() now derives the set from listings.json and
margin-guards every tier at the deepest discount (MARGIN_FLOOR), so a new kit is picked up
the moment it lands in the registry.

Reconciliation is ADD + PRUNE-ENDED. See sync_listings().

REQUIRES sell.marketing scope. Without it the API returns 403 -> run
marketing_scope_grant.py first (owner OAuth re-consent).

SAFE BY DEFAULT: dry-run prints the exact POST body + any existing promotions, writes
nothing. Live create only with --commit, then GET-verifies by listing promotions.
--commit needs an explicit per-action go. Since 2026-08-05 it can be RUN from a cloud session
too (settings commit 045591b lifted the auto-mode classifier block); the confirm still stands.

NOTE ON SCHEMA: body follows eBay Marketing createItemPromotion for VOLUME_DISCOUNT.
If a field is rejected, the --commit response prints the full 400 detail -> adjust and
re-run (no promotion is created on a 400, so retries are safe).

    python volume_pricing_apply.py            # dry-run: print body + existing promos
    python volume_pricing_apply.py --commit    # create LIVE + verify
"""
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import active_listings as A
import list as L

MARKETPLACE = "EBAY_US"
PROMO_NAME = "WB8 Volume Pricing - buy more save more"

# GUARD CONSTANTS. Note carefully: the 6% net-margin floor in CLAUDE.md is the
# OFFERS-TO-BUYERS floor and it does NOT transfer here. That floor governs a discount
# applied to a SINGLE-unit sale, where every point of discount is pure margin destroyed.
# A volume discount only ever fires when the buyer takes 2 or 3+, so the right questions
# are different, and a margin-percentage test gets them wrong twice over:
#   1. it charges the $0.40 final-value fee PER UNIT when eBay charges it PER ORDER, so
#      it understates a multi-unit order's profit,
#   2. it reads a thinner PERCENTAGE as worse when the seller is paid in DOLLARS.
# On 2026-08-02 a naive 6% test refused pro-dive-kit at "5.4%", when a 3-unit order there
# actually nets $9.30 against $7.15 for a 1-unit sale. Refusing it would have cost money.
# So the guard is now the two questions that actually matter:
MIN_UNIT_NET = 0.50   # a unit must still make real money at the deepest discount
# ...and a deepest-tier order must not net LESS than a plain single-unit sale. That is
# the only shape that is genuinely bad: a discount deep enough that selling three is
# worse than selling one.

# HISTORICAL, KEPT ONLY AS A COMMENT. This list used to be the target set and it was a
# standing maintenance trap: it did not read listings.json, so any kit built after the
# last hand-edit was invisible while the script cheerfully reported "All listings already
# enrolled." That is exactly what it printed on 2026-07-31 (enrolled 14 / wanted 14) with
# 15 kits live. The target set is now COMPUTED from listings.json by wanted_ids(), so a
# new kit is picked up the moment it lands in the registry and nobody has to remember.
_LEGACY_HARDCODED = [
    "157159947957",  # pro-dive-kit
    "158086617150",  # snorkel-care-kit
    "158091394019",  # kids-snorkel-set
    "158092139802",  # family-bundle
    "158112804122",  # dive-nav-kit
    "158117343063",  # cruise-kit
    # added 2026-07-28 - the 7 listings built after the original promo was created.
    # Per-unit net stays positive at every tier (thinnest = pool-swim 9.2% at 3+,
    # and absolute profit still rises vs a single-unit sale).
    "158119731817",  # pool-swim-kit      THINNEST: 15.8% -> 12.7% @2 -> 9.2% @3+
    "158121294734",  # adventure-drybag-kit
    "158124328784",  # swim-buoy-kit
    "158124480574",  # dive-light-kit
    "158124606956",  # kayak-deck-bag-kit
    "158125441569",  # scuba-mesh-gear-bag-kit
    "158128630249",  # surf-changing-mat-kit
    # added 2026-07-31. Margin at every tier: 26.9% @1 -> 24.4% @2 -> 21.6% @3+,
    # clear of the 6% floor with room. Seasonal park-and-wait listing, so a multi-qty
    # sale here is unlikely before ~November either way.
    "158137955003",  # ski-snowboard-travel-kit
    # added 2026-08-01. Margin at every tier: 26.5% @1 -> 24.0% @2 -> 21.2% @3+, clear of
    # the 6% floor with room. Lowest landed cost in the store ($11.59), so even the 3+ tier
    # still nets $4.77 a unit. Multi-qty is plausible here in a way it is not for the ski
    # kit: hand tools get bought as gifts and as boat spares.
    "158144109700",  # fishing-tool-kit
    # added 2026-08-02. beach-dry-set-v4 REPLACED beach-dry-set-v3, so 158106701694 was
    # REMOVED from this list on the same edit (a withdrawn listing left here just makes the
    # PUT noisy). Margin at every tier and every volume step clears the 6% floor with room:
    # thinnest is 6L at 3+ (~18.5%). The 24L tier is the fattest in the store at 36.9%,
    # because the bigger bag is what tips the supplier cart over the $10 free-ship line.
    "158144213253",  # beach-dry-set-v4  (3 size variations, ONE ItemID)
]

# (minQuantity, percentOffOrder) as STRINGS. eBay volume pricing REQUIRES a baseline
# rule at qty 1 / 0%, then ascending tiers (each % strictly higher than the last).
# buy 1 = 0%, buy 2 = 5%, buy 3+ = 10%.
TIERS = [("1", "0"), ("2", "5"), ("3", "10")]

DEEPEST_Q = int(TIERS[-1][0])
DEEPEST_PCT = max(int(p) for _, p in TIERS) / 100.0


def order_net(price, cost, disc, qty, tax, promo, cat=None):
    """Net dollars on ONE order of `qty` units at `disc` off, for a buyer paying `tax`. The
    fixed fee is charged once per ORDER, which is the whole reason a multi-unit order can beat
    a single sale even at a thinner headline percentage. cost is before tax (costBeforeTax);
    list.net_at_tax puts the tax on the supplier charge and on eBay's fee basis."""
    return L.net_at_tax(price * (1 - disc), cost, tax, promo, qty, cat=cat)


def wanted_ids(verbose=True):
    """Target set, COMPUTED from listings.json, guarded per listing.

    A listing is enrolled only if EVERY one of its tiers passes both guards at the
    deepest volume step. Multi-variation kits matter here: volume pricing discounts every
    variation, so the weakest variation governs the whole listing.

    Returns (ids, skipped) where skipped is [(itemId, key, reason)].
    """
    d = json.loads(Path(__file__).with_name("listings.json").read_text(encoding="utf-8"))
    fees = d.get("feesModel") or {}
    # Fees via L.net_at_tax (list.fees_basis hard-exits rather than defaulting: a fallback
    # rate once sat here 2.0 points too generous). Since 2026-09-24 (owner go) both guards are
    # judged for a buyer at the charter's highest US tax, the worst case, because a volume
    # discount that only works for an average buyer loses money on the rest.
    import charter
    tax = charter.limit("buyer_tax_ceiling")
    default_promo = float(fees.get("promotedPct", 0.04))

    ids, skipped = [], []
    for row in d["listings"]:
        iid = str(row["itemId"])
        key = row.get("key")
        promo = float(row.get("promotedPct", default_promo))
        tiers = row.get("tiers") or []
        if not tiers:
            skipped.append((iid, key, "no tiers in listings.json"))
            continue
        reason = None
        for t in tiers:
            price, cost = float(t["price"]), float(t["costBeforeTax"])
            cat = L.category_of(key) if key else None
            deep = order_net(price, cost, DEEPEST_PCT, DEEPEST_Q, tax, promo, cat)
            single = order_net(price, cost, 0.0, 1, tax, promo, cat)
            # Per unit WITHOUT the per-order fee, as before 2026-09-24: that fee is charged
            # once per order, so it is not a unit's cost. Only the tax basis changed here.
            _, _, small, fixed, small_max = L.fees_basis()
            basis = price * (1 - DEEPEST_PCT) * DEEPEST_Q * (1 + tax)
            unit_net = (deep + (small if basis <= small_max else fixed)) / DEEPEST_Q
            label = t.get("name") or t.get("sku") or f"${price:.2f}"
            if unit_net < MIN_UNIT_NET:
                reason = (f"tier {label}: unit net ${unit_net:.2f} at "
                          f"{int(DEEPEST_PCT*100)}% off for a buyer at the highest US tax, "
                          f"under ${MIN_UNIT_NET:.2f}")
                break
            if deep < single:
                reason = (f"tier {label}: a {DEEPEST_Q}-unit order nets ${deep:.2f}, "
                          f"LESS than a single sale at ${single:.2f}")
                break
        if reason:
            skipped.append((iid, key, reason))
            continue
        ids.append(iid)
    if verbose and skipped:
        print(f"\nGUARD refused {len(skipped)} listing(s) at the "
              f"{int(DEEPEST_PCT*100)}% / qty{DEEPEST_Q} step:")
        for iid, key, why in skipped:
            print(f"  - {key} ({iid})  {why}")
    return ids, skipped


def active_item_ids(token):
    """ItemIDs eBay currently reports as ACTIVE. Used to prune ENDED listings from the
    promotion. Returns None if the call fails, and callers must then prune NOTHING."""
    inner = ("<ActiveList><Include>true</Include>"
             "<Pagination><EntriesPerPage>200</EntriesPerPage>"
             "<PageNumber>1</PageNumber></Pagination></ActiveList>")
    xml = A.trading("GetMyeBaySelling", token, inner)
    if not xml or A.tag(xml, "Ack") not in ("Success", "Warning"):
        return None
    return set(re.findall(r"<ItemID>(\d+)</ItemID>", xml))


def _iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def build_body(ids=None):
    # ids defaults to the computed target set. Only ever used on FIRST creation; an
    # existing promotion goes through sync_listings() instead.
    ids = list(ids) if ids is not None else wanted_ids()[0]
    # VOLUME_DISCOUNT schema (confirmed via API 400s): discountRules (not
    # selectedInventoryDiscounts), inventoryCriterion at TOP level, start/end dates
    # required, promotionStatus SCHEDULED (RUNNING is a runtime-only status).
    now = datetime.now(timezone.utc) + timedelta(minutes=5)  # startDate must be >= now
    end = now + timedelta(days=365)
    rules = []
    for i, (minq, pct) in enumerate(TIERS, start=1):
        rules.append({
            "ruleOrder": str(i),
            "discountBenefit": {"percentageOffOrder": pct},
            "discountSpecification": {"minQuantity": minq},
        })
    return {
        "marketplaceId": MARKETPLACE,
        "name": PROMO_NAME,
        "promotionType": "VOLUME_DISCOUNT",
        "promotionStatus": "SCHEDULED",
        "startDate": _iso(now),
        "endDate": _iso(end),
        "inventoryCriterion": {
            "inventoryCriterionType": "INVENTORY_BY_VALUE",
            "listingIds": ids,
        },
        "discountRules": rules,
    }


def existing(token):
    # getPromotions lists ALL promotion types; /item_promotion has no collection GET.
    ok, r = L.api("GET",
                  f"/sell/marketing/v1/promotion?marketplace_id={MARKETPLACE}",
                  token)
    if not ok:
        return None, r  # r holds error detail (e.g. 403 no scope)
    return (r.get("promotions") or []), None


def sync_listings(pid, token, commit, add=True):
    """Reconcile an existing promotion against the computed target set.

    eBay's updateItemPromotion is a full PUT: the body must carry the WHOLE promotion,
    not a patch. So GET it, reconcile the listingIds, and PUT the result back.

    Reconciliation is ADD + PRUNE-ENDED, not a plain union. The old union-only version
    could never drop anything, so a replaced listing stayed enrolled forever: on
    2026-08-02 the ENDED Beach v3 (158106701694) was still in the promotion after v4
    replaced it. Pruning is deliberately conservative. An enrolled ID is removed ONLY
    when eBay itself reports the listing as no longer ACTIVE. An active listing that is
    enrolled but outside the target set (a legacy untracked one, say) is KEPT and merely
    flagged, because this script has no landed cost for it and therefore no right to
    judge its margin.
    """
    ok, cur = L.api("GET", f"/sell/marketing/v1/item_promotion/{pid}", token)
    if not ok:
        print("GET promotion detail failed. Nothing changed.")
        return

    live = list((cur.get("inventoryCriterion") or {}).get("listingIds") or [])
    want, refused = wanted_ids()
    why_refused = {i: (k, w) for i, k, w in refused}
    missing = [i for i in want if i not in live]

    active = active_item_ids(token)
    extra = [i for i in live if i not in want]
    if active is None:
        print("\nWARN could not read the active-listing set (Trading GetMyeBaySelling "
              "failed). Pruning NOTHING this run: an unreadable state is not evidence "
              "that a listing ended.")
        ended, stray = [], extra
    else:
        ended = [i for i in extra if i not in active]
        stray = [i for i in extra if i in active]

    print(f"\nenrolled: {len(live)}   wanted: {len(want)}   "
          f"missing: {len(missing)}   ended-to-prune: {len(ended)}")
    for i in missing:
        print(f"  + {i}")
    for i in ended:
        print(f"  - {i}  (no longer ACTIVE on eBay -> pruning)")
    for i in stray:
        if i in why_refused:
            k, w = why_refused[i]
            print(f"  ! {i} ({k})  ACTIVE and ENROLLED but the guard now refuses it: {w}")
            print(f"      KEPT. Un-enrolling is a pricing decision, not a sync decision. "
                  f"Owner removes it in Seller Hub if that is the call.")
        else:
            print(f"  ? {i}  (ACTIVE but not in listings.json -> KEPT, no landed cost to "
                  f"judge it)")

    if not add and missing:
        # listing_events.py prunes on its own: removing an ENDED listing changes no buyer's
        # price. Adding one does, so it waits for the PRICING dial (owner, 2026-10-01).
        print(f"  (not adding {len(missing)} here: adding a listing to the volume discount is a "
              f"price change, behind the charter's PRICING dial)")
        missing = []
    if not missing and not ended:
        print("\nTarget set already matches the promotion. Nothing to do.")
        return

    merged = [i for i in live if i not in ended] + missing
    body = dict(cur)
    body.pop("promotionId", None)
    body["promotionStatus"] = "SCHEDULED"  # RUNNING is runtime-only, PUT rejects it
    body["inventoryCriterion"] = {
        "inventoryCriterionType": "INVENTORY_BY_VALUE",
        "listingIds": merged,
    }

    print(f"\nPUT /sell/marketing/v1/item_promotion/{pid}  ({len(merged)} listings)")
    if not commit:
        print("\nDRY-RUN. Nothing changed. Owner re-runs with --commit.")
        return

    ok, resp = L.api("PUT", f"/sell/marketing/v1/item_promotion/{pid}", token, body)
    if not ok:
        print(f"\nUPDATE FAILED -> {resp}\nPromotion unchanged.")
        return
    ok, after = L.api("GET", f"/sell/marketing/v1/item_promotion/{pid}", token)
    now = list((after.get("inventoryCriterion") or {}).get("listingIds") or []) if ok else []
    print(f"\nOK updated. verify: {len(now)} listings enrolled, "
          f"status {after.get('promotionStatus') if ok else '?'}")

    # A 200 on the PUT does NOT mean every ID stuck. On 2026-08-02 the PUT returned 200
    # with 17 ids in the body and eBay stored 16, silently discarding the newly published
    # Beach v4. So diff what we SENT against what came back, not just the wanted set.
    dropped = [i for i in merged if i not in now]
    if dropped:
        print(f"verify: eBay SILENTLY DROPPED {len(dropped)} id(s) it returned 200 for: "
              f"{dropped}")
        print("        A 200 is not proof of enrolment. Re-run the dry-run later; a "
              "listing published minutes ago may not be promotion-indexed yet.")
    still = [i for i in want if i not in now]
    print("verify: all wanted listings enrolled." if not still
          else f"verify: STILL MISSING {still}")


def main():
    commit = "--commit" in sys.argv[1:]
    mode = "COMMIT (LIVE)" if commit else "DRY-RUN"
    token = L.mint_access_token()
    print(f"ENV {L.env_name()}  mode={mode}\n")

    promos, err = existing(token)
    if err is not None:
        print("GET item_promotion failed (see raw error above).")
        print("A 403, or a 400/errorId 2004 ACCESS 'Invalid request', means the token "
              "lacks sell.marketing. Run marketing_scope_grant.py first, then retry.")
        return
    print(f"existing promotions ({len(promos)}):")
    for p in promos:
        print(f"  - {p.get('name')}  [{p.get('promotionStatus')}]  id={p.get('promotionId')}")
    dup = next((p for p in promos if p.get("name") == PROMO_NAME), None)
    if dup:
        pid = dup.get("promotionId")
        print(f"\nA promotion named '{PROMO_NAME}' already exists (id={pid}).")
        print("Not creating a duplicate. Checking listing coverage instead.")
        return sync_listings(pid, token, commit)

    body = build_body()
    print("\nPOST /sell/marketing/v1/item_promotion body:")
    print(json.dumps(body, indent=2))

    if not commit:
        print("\nDRY-RUN. Nothing created. Re-run with --commit.")
        return

    ok, resp = L.api("POST", "/sell/marketing/v1/item_promotion", token, body)
    if not ok:
        print(f"\nCREATE FAILED -> {resp}")
        print("No promotion created on error; adjust body/scope and re-run.")
        return
    pid = resp.get("promotionId") if isinstance(resp, dict) else None
    print(f"\nOK created promotionId={pid}")
    # verify
    promos, err = existing(token)
    if err is None:
        now = next((p for p in promos if p.get("name") == PROMO_NAME), None)
        print(f"verify: {'FOUND ' + str(now.get('promotionStatus')) if now else 'NOT FOUND'}")


if __name__ == "__main__":
    main()
