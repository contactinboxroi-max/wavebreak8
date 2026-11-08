#!/usr/bin/env python3
"""verify.py - diff listings.json (source of truth) against LIVE eBay, flag drift.

Read-only: GETs only. Writes nothing. Run any time to catch stale state
(price changed on eBay but not in listings.json, or vice-versa; wrong itemId; etc).

    python verify.py               # SHORT: one IN SYNC line, or only the drift and FLAKY rows
    python verify.py --full        # every row of every check, plus the profit table
    python verify.py --prices-only # price only (the old behaviour), banner says so

SHORT IS THE DEFAULT SINCE 2026-09-24 (efficiency item 1-3, owner go). The full run printed about
20,000 characters, most of them one "GET ... -> 200" line per API call and a profit table nobody
needs when nothing drifted. Short runs every check exactly as before and drops only the
successful-call lines, the OK rows and the profit table. A failed call, a DRIFT or FLAKY row and
the fee warning always print. `--quiet` is still accepted and means the same as the default.

Exit code 0 = all in sync; 1 = at least one drift/error (usable in scripts).

WHY TITLE AND BID ARE CHECKED HERE (added 2026-08-03)
-----------------------------------------------------
This script used to diff PRICE and nothing else, while CLAUDE.md called listings.json
the single source of truth for "itemId/offerIds/price/landed/fees/promotedPct". Three
stale-field bugs surfaced in a single day, and this script printed "IN SYNC. No drift."
through all three:

  1. `title` was wrong on 5 of 16 listings. title_apply.py had never written back, so
     every title it had ever changed left the old string in the registry. Undetected for
     roughly two weeks.
  2. `promotedPct` went stale within MINUTES of the promoted bid A/B going live. The
     profit table then printed those five listings at "12%" with a net computed at 12%,
     overstating margin by 13 percentage points, under a green IN SYNC banner. That is
     not cosmetic: the 6% offers-to-buyers floor and the volume-pricing guard both read
     promotedPct to decide whether a discount is safe.
  3. (not fixable here) title_apply's `beach` target pointed at an ENDED listing for the
     second time, because a dead SKU still resolves on GET.

The shared cause is not three bugs, it is one: a registry field that no script writes
back to and no check verifies WILL rot, and a green banner scoped to price reads as a
guarantee about the whole record. So: verify what you claim to be the source of truth
for, or narrow the claim.

AUTHORITY, per CLAUDE.md, and it differs per field:
  price    -> the Sell Inventory offer GET
  status   -> the same offer GET (listing.listingStatus). Free, was never read.
  title    -> Trading GetItem. The Inventory record is NOT authoritative for the listing.
  bid      -> the Marketing campaign ad GET. Nothing else knows what a promoted bid is.
  sku      -> the same offer GET (offer.sku). Also free, also never read.
  groupKey -> the inventory_item_group GET, BUT existence alone is not evidence. See
              check_groups(): a dead group still returns 200, so the proof is the
              offer -> sku -> variantSKUs chain, not the status code.
  fees     -> Sell Finances, on the apiz.ebay.com host. Money that already moved, not a
              published rate card. See check_fees(): this one currently REPORTS DRIFT,
              because feesModel is genuinely wrong, and it should stay loud until fixed.
  landed   -> a rendered supplier page plus a live cart, WHICH THIS SCRIPT CANNOT REACH.

WHY THE LANDED CHECK IS WEAKER THAN THE OTHER THREE, AND MUST STAY LABELLED THAT WAY
------------------------------------------------------------------------------------
The first three compare a registry against eBay. The landed check compares listings.json
against fulfillment.json, and BOTH are offline files in this repo. It can prove the two
registries agree. It cannot prove either one matches what the supplier charges today.
That gap is not hypothetical: between 2026-07-22 and 2026-08-02 the Beach v3 BOM broke
in two places (one component went dead, another went $3.32 -> $7.12) and nothing here
could have seen it, because an AliExpress PDP returns an SPA shell that looks identical
for a live item, a dead item and a redirect. Liveness needs Chrome MCP and a rendered page.

So the check is a FLOOR, not an equality: landed >= summed component cost. See
check_landed() for why equality is impossible (the `cost` field means three different
things across the registry) and why a tighter check would manufacture false positives.
The banner says "landed floor", not "landed", on purpose. Do not promote it.
"""
import contextlib
import html
import io
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import list as L
from active_listings import trading, tag

STATE = Path(__file__).with_name("listings.json")
CAMPAIGN = "92119803014"   # WB8 COST_PER_SALE campaign
READERS = 8   # one-at-a-time reads made the daily message's store check take 3 of its 4.5 minutes (2026-10-17)


def read_all(fn, keys):
    """{key: fn(key)}, read READERS at a time. Same calls as a plain loop, just side by side."""
    with ThreadPoolExecutor(READERS) as pool:
        return dict(zip(keys, pool.map(fn, keys)))


def live_title(item_id, token, retry=True):
    """Listing title per Trading GetItem, the only resource authoritative for a LISTING.

    RE-QUERIES ONCE ON MISMATCH. GetItem is known to flake on this account: on 2026-08-02
    two consecutive calls returned no VideoDetails for a listing that demonstrably had a
    video, which produced a confident and wrong write-up about a new failure mode.
    video_audit.py carries the same re-query for the same reason. A single read is not
    evidence, and a check that cries drift on a flake trains people to ignore it.
    """
    xml = trading("GetItem", token, f"<ItemID>{item_id}</ItemID>")
    if tag(xml, "Ack") not in ("Success", "Warning"):
        return None, tag(xml, "Ack")
    t = tag(xml, "Title")
    return (html.unescape(t) if t else None), "Success"


def trading_available(item_id, token):
    """Units left on a listing Trading reads as Active, else 0 (also on a failed read, so a
    doubt stays drift). The second opinion when the offer summary says OUT_OF_STOCK."""
    try:
        x = trading("GetItem", token, f"<ItemID>{item_id}</ItemID>")
        if tag(x, "ListingStatus") != "Active":
            return 0
        return max(0, int(tag(x, "Quantity") or 0) - int(tag(x, "QuantitySold") or 0))
    except Exception:
        return 0


def live_offer(oid, token, tries=4):
    """The offer GET, re-read before a failure is believed. Returns (body or None, err).

    SAME REASON AS live_title, AND MEASURED 2026-09-26. This endpoint answers 404 "This Offer
    is not available" and 500 "A system error has occurred" for an offer that serves 200
    seconds later: three back-to-back GETs on offer 276470391011 returned 200, 404, 200, and
    5 of 20 calls in a row failed. The daily message read that as `PRICING ACTION: 1 drift
    row(s)` on a registry that was in sync, which is the exact failure check_titles' docstring
    warns about: a check that cries drift on a flake trains people to ignore it.

    Tries is 4 BECAUSE OF THAT RATE, not for luck. At p=0.25 a single retry (2 reads) still
    reports a false ERROR on 1 offer in 16, which is about 2 per run of 29 offers, and 5 of 20
    is what was measured, not a worst case. 4 reads put it at 1 in 250 offers. Reads only
    repeat on failure, so a healthy call pays nothing.

    err is "-" when the first read answered, the errorId seen on the failed read when a later
    read answered, and the LAST errorId when every read failed (body None, a real ERROR).
    """
    err = "-"
    for _ in range(tries):
        ok, off = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
        if ok:
            return off, err
        err = (off.get("errors") or [{}])[0].get("errorId") or "?"
    return None, err


def live_group(gk, token, tries=4):
    """The inventory_item_group GET, re-read before a failure is believed. (body, err).

    Same measurement and same rate as live_offer (2026-09-26): this endpoint throws 25001 on
    random resources on this account, which audit_specifics.py retries for the same reason,
    and a single hiccup on any of the grouped listings made store_status.py print NEEDS
    ATTENTION with the store perfectly in sync. Grouped listings are few, so the extra reads
    cost nothing.
    """
    err = "-"
    for _ in range(tries):
        ok, grp = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{gk}", token)
        if ok:
            return grp, err
        err = group_err(grp)
    return None, err


def live_bids(token):
    """{listingId: bidPercentage} for the campaign. One call, not one per listing."""
    ok, r = L.api("GET", f"/sell/marketing/v1/ad_campaign/{CAMPAIGN}/ad?limit=500", token)
    if not ok:
        return None
    return {str(a["listingId"]): str(a.get("bidPercentage"))
            for a in (r.get("ads") or []) if a.get("listingId")}


def group_err(body):
    """errorId out of a failed inventory_item_group GET, for the FLAKY/DRIFT row."""
    if isinstance(body, dict):
        return (body.get("errors") or [{}])[0].get("errorId") or "?"
    return "?"


def fees(price, m, promoted_pct=None):
    pp = m["promotedPct"] if promoted_pct is None else promoted_pct
    return round(m["fvfPct"] * price + m["fvfFixed"] + pp * price, 2)


def check_titles(state, token, quiet):
    """Diff listings.json `title` against Trading GetItem. Returns (rows, drift)."""
    rows, drift = [], 0
    first = read_all(lambda i: live_title(i, token), [lst["itemId"] for lst in state["listings"]])
    for lst in state["listings"]:
        want = lst.get("title")
        live, ack = first[lst["itemId"]]
        if live is not None and want is not None and live != want:
            # GetItem flakes. A second read before crying drift (see live_title docstring).
            live2, ack2 = live_title(lst["itemId"], token)
            if live2 != live:
                rows.append((lst["key"], want, f"FLAKY {live!r} then {live2!r}", "FLAKY"))
                drift += 1
                continue
            live, ack = live2, ack2
        if live is None:
            rows.append((lst["key"], want, f"GETITEM-{ack}", "ERROR"))
            drift += 1
            continue
        if want is None:
            rows.append((lst["key"], "(none in registry)", live, "MISSING"))
            drift += 1
            continue
        st = "OK" if live == want else "DRIFT"
        if st != "OK":
            drift += 1
        if not quiet or st != "OK":
            rows.append((lst["key"], want, live, st))
    return rows, drift


def check_bids(state, token, quiet):
    """Diff listings.json `promotedPct` against the campaign ad GET. Returns (rows, drift).

    Only TRACKED listings are checked. The neck fan 156815585795 is deliberately live and
    UNPROMOTED and is not in listings.json, so it is out of scope here by construction. Do
    not "fix" that by adding it.

    RE-QUERIES ONCE ON MISMATCH, SAME AS check_titles. THE CAMPAIGN AD GET LAGS ITS OWN
    WRITES. Caught 2026-08-03: `promoted_bid_ab.py --commit` POSTed five bid changes, its
    own GET-VERIFY on this exact endpoint returned 25.0 for all five, and the verify.py run
    seconds later reported DRIFT on exactly the two listings that had just been written
    (surf-changing-mat 12 -> 25 and adventure-drybag 25 -> 12), each showing the PRE-write
    value. Three runs a minute later were clean. So the endpoint served a stale ad list
    briefly after accepting a write.

    A verifier that flaps is worse than one that is merely wrong, because the first false
    DRIFT teaches everyone to re-run until it goes green, and that habit is what would let a
    REAL drift get waved through. Two disagreeing reads print FLAKY and do NOT count as
    drift; a mismatch that survives the second read is real.

    A Jev shadow classifier was wired in here on 2026-09-21 and REMOVED the same day. It was
    sound in shape (log a second opinion, never let it change a verdict) and wrong in place:
    this branch fires a handful of times a year, so its log would have gained a line a quarter
    and there would never have been enough of it to check the heuristic against. Jev moved to
    the lane junk-title filter, which makes hundreds of calls per scan. See jev_label_sheet.py.
    DO NOT re-add a second opinion here without first answering how many times it will run.
    """
    rows, drift = [], 0
    bids = live_bids(token)
    if bids is None:
        return [("(campaign)", "-", "AD-GET-FAIL", "ERROR")], 1
    refetched = False
    for lst in state["listings"]:
        want_pct = lst.get("promotedPct")
        want = "-" if want_pct is None else f"{round(100 * want_pct, 1)}"
        live = bids.get(str(lst["itemId"]))
        ok = live is not None and want != "-" and float(live) == float(want)
        if not ok and not refetched:
            # One re-read of the whole ad list, reused for every remaining listing.
            refetched = True
            again = live_bids(token)
            if again is not None:
                bids = again
                live2 = bids.get(str(lst["itemId"]))
                if live2 is not None and want != "-" and float(live2) == float(want):
                    if not quiet:
                        rows.append((lst["key"], want, f"{live} then {live2}", "FLAKY"))
                    continue
                live = live2
        if live is None:
            rows.append((lst["key"], want, "NOT-ADVERTISED", "DRIFT"))
            drift += 1
            continue
        st = "OK" if want != "-" and float(live) == float(want) else "DRIFT"
        if st != "OK":
            drift += 1
        if not quiet or st != "OK":
            rows.append((lst["key"], want, live, st))
    return rows, drift


def live_fee_facts(token):
    """Every FINAL_VALUE_FEE eBay has actually charged this account. None on failure.

    THE HOST IS apiz.ebay.com, NOT api.ebay.com. Sell Finances is one of the few eBay APIs
    served off the `apiz` host, and `api.ebay.com` answers it with a bare 404 and an EMPTY
    body, which reads exactly like "blocked on this account" and is why this was written off
    as unavailable. It is not blocked. The token already carries enough scope. L.api() is
    hardcoded to the api host, so this goes direct, same as video_attach.py does.

    Returns (line_items, orders) where a line item is (basis, {feeType: amount}) and basis
    is the LINE ITEM feeBasisAmount, which is TAX-INCLUSIVE. That distinction is the whole
    point of this check: see check_fees().
    """
    import requests
    items, orders, offset = [], [], 0
    while True:
        try:
            r = requests.get(
                f"https://apiz.ebay.com/sell/finances/v1/transaction"
                f"?limit=200&offset={offset}&filter=transactionType:{{SALE}}",
                headers={"Authorization": f"Bearer {token}"}, timeout=30)
        except Exception:
            return None
        if r.status_code != 200:
            return None
        j = r.json()
        tx = j.get("transactions") or []
        for x in tx:
            price = float((x.get("totalFeeBasisAmount") or {}).get("value") or 0)
            paid = float((x.get("totalFeeAmount") or {}).get("value") or 0)
            if price:
                orders.append((price, paid))
            for li in x.get("orderLineItems") or []:
                basis = float((li.get("feeBasisAmount") or {}).get("value") or 0)
                fees = {}
                for m in li.get("marketplaceFees") or []:
                    fees[m["feeType"]] = fees.get(m["feeType"], 0.0) + float(m["amount"]["value"])
                if basis:
                    items.append((basis, fees))
        offset += 200
        if offset >= int(j.get("total") or 0):
            break
    return (items, orders) if items else None


def check_fees(state, token, quiet):
    """Diff feesModel against what eBay ACTUALLY charged. Returns (rows, drift).

    AUTHORITY IS THE PAYOUT, NOT A PUBLISHED RATE CARD. Every other field here is checked
    against a listing resource; this one is checked against money that has already moved,
    which is the only thing that settles what a fee is.

    THREE WAYS THE MODEL IS STRUCTURALLY WRONG, not just numerically off. `fees()` computes
    `fvfPct * price + fvfFixed + promotedPct * price`, and:

      1. THE FVF BASIS IS NOT THE PRICE. eBay charges FVF on the line item feeBasisAmount,
         which INCLUDES the sales tax it collected from the buyer (and shipping, though every
         listing here is free-ship so that term is zero). Measured: a $29.99 sale with $2.10
         tax was charged on $32.09. The model charges it on $29.99, so it understates by the
         tax rate, and the tax rate is a property of the BUYER's state and is unknowable at
         listing time. Any single fvfPct is therefore an average, never an identity.
      2. INTERNATIONAL_FEE IS NOT MODELLED AT ALL. It appears on nearly every line item with
         the memo "Charged because the delivery address is in United States", because the
         seller is not in the United States. It is a standing cost of this account's shape,
         not an edge case, and nothing in this repo has ever accounted for it.
      3. fvfFixed IS TIERED, NOT FLAT. It is $0.40 above $10 and $0.30 at or below. Every
         current kit is above $10 so $0.40 is right today, but it is right by accident.

    SO THERE IS EXACTLY ONE ASSERTION HERE, AND IT IS NOT ANY INDIVIDUAL RATE. Since
    2026-08-03 `fvfPct` is 0.1554, an EFFECTIVE rate on PRICE that deliberately absorbs all
    three distortions above. Comparing it to eBay's raw 13.60% FVF-on-basis would be
    comparing two different quantities and would print a permanent false DRIFT. The thing
    that governs every margin in the store is total fees as a share of price, so THAT is
    what this asserts. The component lines below it are INFO: they explain where the
    effective rate comes from and let a future reader re-derive it, but they are not
    independent claims and they never count as drift.

    THE ONE EXCEPTION IS A FEE TYPE NOBODY HAS SEEN BEFORE. INTERNATIONAL_FEE is knowingly
    folded into fvfPct, so it prints ABSORBED. Any OTHER unmodelled feeType is real drift:
    it means eBay started charging something this store has never accounted for, and it
    would otherwise hide inside an averaged effective rate until the average moved enough
    to trip the tolerance.

    SAMPLE SIZE IS THE HONEST CAVEAT. This account has ~55 orders, most of them pre-rehab
    singles at $9.97, and none of the 16 current kits has sold. The measured rate is stable
    across all of them, but it is not evidence about categories nothing has sold in yet. In
    particular the tax component is a property of the BUYER's state, so a shift in where
    buyers live moves this number without anything being wrong.
    """
    m = state["feesModel"]
    facts = live_fee_facts(token)
    if facts is None:
        return [("(sell/finances)", "-", "GET-FAIL", "BLIND")], 1
    items, orders = facts
    rows, drift = [], 0

    # THE ASSERTION. Total fees as a share of price, which is what the profit table needs.
    # Promoted fees are billed separately and are NOT in this figure, matching the model,
    # which adds promotedPct on top.
    price_sum = sum(p for p, _ in orders)
    paid_sum = sum(c for _, c in orders)
    eff = paid_sum / price_sum
    pred = sum(m["fvfPct"] * p + m["fvfFixed"] for p, _ in orders) / price_sum
    st = "OK" if abs(eff - pred) <= 0.005 else "DRIFT"
    if st != "OK":
        drift += 1
    if not quiet or st != "OK":
        rows.append(("EFFECTIVE fee % of price (ex promoted)", f"{pred * 100:.2f}% modelled",
                     f"{eff * 100:.2f}% charged  n={len(orders)} orders", st))

    # fvfFixed is a real per-order dollar amount, so it IS checkable on its own terms.
    # Compare against the top tier seen: every current kit prices above the $10 boundary.
    fixed = sorted({round(f.get("FINAL_VALUE_FEE_FIXED_PER_ORDER", 0.0), 2) for _, f in items})
    hi = max(fixed) if fixed else 0.0
    st = "OK" if abs(hi - m["fvfFixed"]) <= 0.005 else "DRIFT"
    if st != "OK":
        drift += 1
    if not quiet or st != "OK":
        seen_txt = "/".join(f"{x:.2f}" for x in fixed) + (" (tiered by order value)"
                                                          if len(fixed) > 1 else "")
        rows.append(("fvfFixed", f"{m['fvfFixed']:.2f}", seen_txt, st))

    # THE UNAVERAGED RATES list.net_at_tax() uses (added 2026-09-24): each fee as a share of the
    # tax-inclusive basis, and the small-order tier. These ARE independent claims, so they drift.
    basis = sum(b for b, _ in items)
    # Each rate is read over the sales it was CHARGED on: the international fee missed 6 of the
    # first 55, and averaging it over those would understate what one US order pays.
    for field, ft in (("fvfBasisPct", "FINAL_VALUE_FEE"), ("intlFeeBasisPct", "INTERNATIONAL_FEE")):
        hit = [(b, f) for b, f in items if ft in f]
        seen_rate = sum(f[ft] for _, f in hit) / (sum(b for b, _ in hit) or 1)
        st = "OK" if abs(seen_rate - m[field]) <= 0.005 else "DRIFT"
        if st != "OK":
            drift += 1
        if not quiet or st != "OK":
            rows.append((field, f"{m[field] * 100:.2f}% of basis",
                         f"{seen_rate * 100:.2f}% charged  n={len(items)} line items", st))
    small = {round(f.get("FINAL_VALUE_FEE_FIXED_PER_ORDER", 0.0), 2) for b, f in items
             if b <= m["smallOrderMax"]}
    st = "OK" if small <= {round(m["fvfFixedSmall"], 2)} else "DRIFT"
    if st != "OK":
        drift += 1
    if not quiet or st != "OK":
        rows.append(("fvfFixedSmall", f"{m['fvfFixedSmall']:.2f} at or under ${m['smallOrderMax']:.2f}",
                     "/".join(f"{x:.2f}" for x in sorted(small)) or "none seen", st))

    # A charged fee type with no term in the model. INTERNATIONAL_FEE is knowingly absorbed
    # into fvfPct; anything else is a cost this store has never accounted for.
    absorbed = {"INTERNATIONAL_FEE"}
    modelled = {"FINAL_VALUE_FEE", "FINAL_VALUE_FEE_FIXED_PER_ORDER"}
    for ft in sorted({k for _, f in items for k in f} - modelled):
        n = sum(1 for _, f in items if ft in f)
        amt = sum(f.get(ft, 0.0) for _, f in items)
        known = ft in absorbed
        if not known:
            drift += 1
        rows.append((ft, "(folded into fvfPct)" if known else "(no term in feesModel)",
                     f"{amt / basis * 100:.2f}% of basis, on {n}/{len(items)}",
                     "ABSORBED" if known else "UNMODELLED"))

    # INFO ONLY, never drift. These are the components fvfPct averages over. Kept so the
    # 0.1554 can be re-derived from a later run rather than taken on faith from a comment.
    if not quiet:
        fvf = sum(f.get("FINAL_VALUE_FEE", 0.0) for _, f in items)
        rows.append(("  info: raw FVF rate on tax-incl basis", "(absorbed)",
                     f"{fvf / basis * 100:.2f}%  n={len(items)} line items", "INFO"))
        rows.append(("  info: tax embedded in FVF basis", "(absorbed)",
                     f"{(basis - price_sum) / price_sum * 100:.2f}% of price", "INFO"))
    return rows, drift


def check_skus(state, seen, quiet):
    """Diff listings.json `skus` against the SKU each offer actually carries. (rows, drift).

    FREE. The offer GET already returns `sku`, and the price loop already GETs every offer,
    so this adds no API calls at all. It was never checked purely because nobody looked at
    the field.

    `skus` and `offers` are PARALLEL ARRAYS in listings.json (skus[i] is sold through
    offers[i]), so this checks position, not just set membership. A same-set-wrong-order
    registry would still mis-resolve a buyer's variation to the wrong AliExpress colour in
    order_prep.py, which is a shipped-the-wrong-item defect on an 83.3% account.
    """
    rows, drift = [], 0
    for lst in state["listings"]:
        for t in lst["tiers"]:
            want, offers = t.get("skus") or [], t["offers"]
            label = f"{lst['key']} / {t['tier']}"
            if len(want) != len(offers):
                rows.append((label, f"{len(want)} skus", f"{len(offers)} offers",
                             "LENGTH-MISMATCH"))
                drift += 1
                continue
            for sku, oid in zip(want, offers):
                off = seen.get(oid)
                if off is None:
                    rows.append((f"{label} [{oid}]", sku, "GET-FAIL", "BLIND"))
                    drift += 1
                    continue
                live = off.get("sku")
                st = "OK" if live == sku else "DRIFT"
                if st != "OK":
                    drift += 1
                if not quiet or st != "OK":
                    rows.append((f"{label} [{oid}]", sku, live, st))
    return rows, drift


def check_groups(state, token, seen, quiet):
    """Diff listings.json `groupKey` against the live inventory_item_group. (rows, drift).

    A 200 ON THE GROUP GET PROVES ALMOST NOTHING ON ITS OWN, and that is the whole reason
    this check is shaped the way it is. An inventory record outlives its listing: the ENDED
    Beach v3 group resolved fine on GET twice, which is exactly how title_apply.py came to
    point at a dead listing for the second time. So a bare existence check would have
    reported green through the bug it is supposed to catch.

    What ties the group to the LIVE listing is the SKU chain:
        tier offers -> offer.sku -> must all appear in group.variantSKUs
        and offer.listing.listingId -> must equal the tracked itemId (checked in main)
    Both halves are needed. Existence alone is not evidence.

    EXTRA-SKUS is reported but NOT counted as drift: a variation live on eBay that the
    registry does not track is worth seeing, but it is the coverage_audit.py direction of
    problem, not a wrong-value-in-the-registry problem.

    THE GROUP GET RE-QUERIES ONCE ON FAILURE, for the same reason check_titles and
    check_bids do. A read that fails says nothing about the registry, and counting one as
    DRIFT is how a healthy store gets reported as broken. One transient failure now prints
    FLAKY and does not count; a failure that survives the second read still counts, because
    a check that cannot see its resource is BLIND, not green.
    """
    rows, drift = [], 0
    for lst in state["listings"]:
        gk = lst.get("groupKey", "")
        tier_skus = {s for t in lst["tiers"] for s in (t.get("skus") or [])}
        if not gk:
            # Single-SKU listing. Nothing to resolve, so the assertion is that it really is
            # single. More than one SKU behind an empty groupKey means the registry has lost
            # track of a variation listing.
            st = "OK" if len(tier_skus) <= 1 else "DRIFT"
            if st != "OK":
                rows.append((lst["key"], "(single, no group)",
                             f"{len(tier_skus)} skus", "DRIFT"))
                drift += 1
            elif not quiet:
                rows.append((lst["key"], "(single, no group)", "1 sku", "OK"))
            continue
        grp, err = live_group(gk, token)
        if grp is None:
            # Every read failed, so stay LOUD: BLIND is not the same thing as green, and an
            # unreadable resource must never print as a clean one. A failed READ is not
            # evidence of a wrong REGISTRY either, which is why the reads repeat first
            # (live_group). This branch used to count a single hiccup as DRIFT, and a hiccup
            # on any of the grouped listings printed NEEDS ATTENTION with the store in sync.
            rows.append((lst["key"], gk, f"GET-FAIL {err}", "DRIFT"))
            drift += 1
            continue
        if err != "-" and not quiet:
            rows.append((lst["key"], gk, f"FLAKY GET-FAIL {err} then OK", "FLAKY"))
        live = set(grp.get("variantSKUs") or [])
        missing = sorted(tier_skus - live)
        extra = sorted(live - tier_skus)
        if missing:
            # A 200 whose body carries no variantSKUs is one more read that is not evidence.
            # MEASURED 2026-09-26: one verify.py run reported NOT IN GROUP for all four SKUs
            # of kids-snorkel-set, and the same group then answered with all four on four
            # straight GETs. Second read before crying drift, same rule as check_titles.
            ok2, grp2 = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{gk}", token)
            live2 = set(grp2.get("variantSKUs") or []) if ok2 else set()
            if ok2 and not (tier_skus - live2):
                rows.append((lst["key"], gk,
                             f"FLAKY {len(live)} then {len(live2)} variantSKUs", "FLAKY"))
                continue
            rows.append((lst["key"], gk, f"NOT IN GROUP: {', '.join(missing)}", "DRIFT"))
            drift += 1
        elif extra:
            rows.append((lst["key"], gk, f"untracked variants: {', '.join(extra)}", "EXTRA-SKUS"))
        elif not quiet:
            rows.append((lst["key"], gk, f"{len(live)} variantSKUs match", "OK"))
    return rows, drift


def bom_floor(state, fulfil):
    """Map each listings.json tier -> the summed component cost of its fulfillment.json BOM.

    Yields (listing_key, tier_label, landed, floor, note). floor is None when unjoinable.

    JOIN: fulfillment tier labels are FREE PROSE and do NOT match listings.json tier names
    ("COMPLETE PRO DIVE KIT ($59.99, offers .../918011/...)" vs "Complete Pro Dive Kit"), and
    the counts differ (family-bundle is 5 fulfillment tiers against 1 registry tier). So the
    join is on OFFER IDS scraped out of the prose label, which every multi-tier product carries.
    Products whose labels carry no id are all 1-tier-vs-1-tier, where index 0 is unambiguous.
    Anything else is reported UNJOINED rather than guessed. Those prose labels are themselves
    stale in places (pro-dive's says $59.99, live price is $57.99), which is exactly why the
    join must not read prices or names out of them.
    """
    fmap = {str(p.get("itemId") or ""): p for p in fulfil["products"]}
    for lst in state["listings"]:
        prod = fmap.get(str(lst["itemId"]))
        if prod is None:
            yield (lst["key"], "-", None, None, "NO-BOM")
            continue
        ftiers = prod.get("tiers") or []
        for t in lst["tiers"]:
            offers = {str(o) for o in t["offers"]}
            hits = [ft for ft in ftiers
                    if offers & set(re.findall(r"\b\d{9,}\b", ft.get("tier", "")))]
            if not hits and len(ftiers) == 1 and len(lst["tiers"]) == 1:
                hits = ftiers
            if not hits:
                yield (lst["key"], t["tier"], t["landed"], None, "UNJOINED")
                continue
            sums = [round(sum(c["cost"] for c in ft["components"]), 2) for ft in hits]
            # Many fulfillment tiers to one registry tier (family-bundle): the registry stores
            # ONE landed for all 5 combos, so the worst combo is the one that has to clear.
            note = "" if len(set(sums)) == 1 else f"{len(hits)} BOMs {min(sums)}-{max(sums)}"
            yield (lst["key"], t["tier"], t["landed"], max(sums), note)


def check_landed(state, quiet):
    """Diff listings.json `landed` against the fulfillment.json BOM. Returns (rows, drift).

    THIS IS A FLOOR CHECK, NOT AN EQUALITY CHECK, AND THAT IS DELIBERATE. Do not "tighten"
    it into equality: it would print 11 false DRIFT rows today and every one of them would be
    wrong. The `cost` field means THREE different things across this registry:
      - pro-dive components are fully landed (item + tax + ship), so sum == landed exactly.
      - snorkel-care components include tax but NOT ship, so landed is sum + $1.99.
      - beach-dry-set-v4 components are bare item price, so landed is sum + ship + ~8.3% tax.
    Same shape as the aspect trap: a store-wide equality diff over a field whose meaning is
    per-product MANUFACTURES false positives, and a check that cries wolf gets ignored.

    What IS sound regardless of which semantics a product uses: shipping and tax are never
    negative, so landed must be at least the summed goods cost. A violation means landed
    UNDERSTATES what the kit costs, which inflates every margin in the profit table. That is
    the dangerous direction, and it is the only direction this check claims to catch.

    BE CLEAR ABOUT THE SCOPE: fulfillment.json is ALSO an offline registry. This proves the
    two registries agree with each other. It does NOT prove either matches a live supplier
    price. Both of Beach v3's components changed price and availability under nobody's nose
    (one went dead, one went $3.32 -> $7.12) and no offline check could have caught it. Real
    landed authority is a rendered supplier page plus a cart, and that is still manual.
    """
    fpath = Path(__file__).with_name("fulfillment.json")
    if not fpath.exists():
        return [("(fulfillment.json)", "-", "-", "-", "MISSING")], 1
    fulfil = json.loads(fpath.read_text(encoding="utf-8"))
    rows, drift = [], 0
    for key, tier, landed, floor, note in bom_floor(state, fulfil):
        label = f"{key} / {tier}" if tier != "-" else key
        if floor is None:
            # NO-BOM means a live listing nobody can fulfil. UNJOINED means the check is
            # blind here. Neither is "fine", so both count as drift.
            rows.append((label, landed if landed is not None else "-", "-", "-", note))
            drift += 1
            continue
        gap = round(landed - floor, 2)
        # Component costs are rounded to the cent, so a 3-part BOM carries up to ~1.5c of
        # rounding. 0.02 absorbs that without hiding a real shortfall.
        st = "UNDER-BOM" if gap < -0.02 else "OK"
        if st != "OK":
            drift += 1
        if not quiet or st != "OK":
            rows.append((label, landed, floor, f"{gap:+.2f}", (note + " " + st).strip()))

    # costBeforeTax (added 2026-09-24) against the same tier's landed. Sales tax is never
    # negative and never above the charter's buyer_tax_ceiling, so the two can only disagree
    # by that much: landed / (1 + ceiling) <= costBeforeTax <= landed. Outside it, one of the
    # two was edited without the other (a re-source, a reprice of a part).
    import charter
    ceil = charter.limit("buyer_tax_ceiling")
    for lst in state["listings"]:
        for t in lst["tiers"]:
            cost, landed = t.get("costBeforeTax"), t["landed"]
            label = f"{lst['key']} / {t['tier']} costBeforeTax"
            ok = cost is not None and landed / (1 + ceil) - 0.02 <= cost <= landed + 0.02
            if not ok:
                drift += 1
            if not quiet or not ok:
                rows.append((label, landed, cost if cost is not None else "MISSING",
                             f"{(cost or 0) - landed:+.2f}", "OK" if ok else "COST-MISMATCH"))
    return rows, drift


SHORT = False            # set by main(): print only what is not OK
QUIET_OK = ("OK", "ABSORBED")
API_OK = re.compile(r"^\s+(GET|POST|PUT|DELETE|PATCH) \S.* -> 2\d\d$")


def table(heading, headers, rows):
    """Print rows under headers. Column widths from content, not guessed."""
    if SHORT:
        rows = [r for r in rows if r[-1] not in QUIET_OK]
    if not rows:
        return
    body = [[str(c) for c in r] for r in rows]
    w = [max(len(h), *(len(r[i]) for r in body)) for i, h in enumerate(headers)]
    print(f"\n{heading}")
    print("  ".join(h.ljust(w[i]) for i, h in enumerate(headers)).rstrip())
    for r in body:
        print("  ".join(c.ljust(w[i]) for i, c in enumerate(r)).rstrip())


def _run():
    """Every check. Prints its findings and returns the number of drift issues."""
    quiet = SHORT or "--quiet" in sys.argv[1:]
    prices_only = "--prices-only" in sys.argv[1:]
    fee_warn = False
    state = json.loads(STATE.read_text(encoding="utf-8"))
    m = state["feesModel"]
    token = L.mint_access_token()

    if not SHORT:
        print(f"ENV {L.env_name()}  verify listings.json vs LIVE\n")
    drift = 0
    rows = []  # (label, expected, live, status)
    profit = []  # (label, price, landed, net, margin, promo, worst)
    import charter
    ceil = charter.limit("buyer_tax_ceiling")
    seen = {}  # offerId -> the offer body, reused by check_skus (costs no extra GETs)
    offers = read_all(lambda o: live_offer(o, token),
                      [o for lst in state["listings"] for t in lst["tiers"] for o in t["offers"]])

    for lst in state["listings"]:
        item_id = lst["itemId"]
        for t in lst["tiers"]:
            want = t["price"]
            label = f"{lst['key']} / {t['tier']}"
            live_prices = set()
            for oid in t["offers"]:
                off, err = offers[oid]
                if off is None:
                    rows.append((f"{label} [{oid}]", want, f"GET-FAIL {err}", "ERROR"))
                    drift += 1
                    continue
                if err != "-":
                    # Failed once, answered on the retry. Named, NOT drift: see live_offer.
                    rows.append((f"{label} [{oid}]", want, f"FLAKY {err} then OK", "FLAKY"))
                seen[oid] = off
                p = off.get("pricingSummary", {}).get("price", {}).get("value")
                live_prices.add(p)
                lid = off.get("listing", {}).get("listingId")
                # FREE and previously unchecked: the offer body carries listingStatus. A
                # tracked listing that is no longer ACTIVE is the Beach v3 failure (an ended
                # listing whose inventory records still resolve on GET, so every other check
                # reads green). Catch it here rather than the next time a script writes to it.
                lstat = off.get("listing", {}).get("listingStatus")
                if lstat == "OUT_OF_STOCK" and (left := trading_available(lst["itemId"], token)):
                    # The offer summary can read OUT_OF_STOCK while the listing sells: 2026-11-03 to
                    # 11-08 on 960125990065, Trading Active with 2 left and Browse IN_STOCK 2. Named,
                    # not drift, only when Trading itself says Active with stock (owner, 2026-11-08).
                    rows.append((f"{label} [{oid}] listingStatus", "ACTIVE",
                                 f"OUT_OF_STOCK in the offer, Active with {left} in Trading", "INV-STALE"))
                elif lstat and lstat != "ACTIVE":
                    rows.append((f"{label} [{oid}] listingStatus", "ACTIVE", lstat, "NOT-ACTIVE"))
                    drift += 1
                # listingId should match the listing's itemId (single) or be the
                # group's published id; flag only if present and clearly mismatched.
                # eBay drops a trailing zero ("13.90" is stored and read back as "13.9"): compare amounts.
                same = p is not None and float(p) == float(want)
                st = "OK" if same else "DRIFT"
                if not same:
                    drift += 1
                if not quiet or st != "OK":
                    rows.append((f"{label} [{oid}]", want, p, st))
                if lid and lid != item_id and lst["groupKey"] == "":
                    rows.append((f"{label} [{oid}] listingId", item_id, lid, "ID-DRIFT"))
                    drift += 1
            # profit at the intended price
            price = float(want)
            pp = lst.get("promotedPct", m["promotedPct"])
            net = round(price - t["landed"] - fees(price, m, pp), 2)
            # The same sale for a buyer at the charter's highest US tax, from the before-tax
            # cost: that tax lands on the supplier's charge AND on eBay's fee basis.
            worst = (round(L.net_at_tax(price, t["costBeforeTax"], ceil, pp, cat=L.category_of(lst["key"])), 2)
                     if t.get("costBeforeTax") is not None else "-")
            profit.append((label, want, t["landed"], net, round(100 * net / price, 1), round(100 * pp), worst))

    if rows:
        w = max(len(r[0]) for r in rows)
        print(f"{'OFFER':<{w}}  {'WANT':>7}  {'LIVE':>7}  STATUS")
        for lbl, want, live, st in rows:
            print(f"{lbl:<{w}}  {str(want):>7}  {str(live):>7}  {st}")
    elif quiet:
        print("All offers in sync (quiet mode).")

    if not prices_only:
        trows, tdrift = check_titles(state, token, quiet)
        drift += tdrift
        table("TITLE  (authority: Trading GetItem, NOT the Inventory record)",
              ["LISTING", "REGISTRY", "LIVE", "STATUS"], trows)
        if not trows and quiet:
            print("\nAll titles in sync (quiet mode).")

        brows, bdrift = check_bids(state, token, quiet)
        drift += bdrift
        table(f"PROMOTED BID  (authority: campaign {CAMPAIGN} ad GET)",
              ["LISTING", "REGISTRY%", "LIVE%", "STATUS"], brows)
        if not brows and quiet:
            print("\nAll promoted bids in sync (quiet mode).")

        srows, sdrift = check_skus(state, seen, quiet)
        drift += sdrift
        table("SKU  (authority: the `sku` on each offer GET. Positional, arrays are parallel.)",
              ["TIER / OFFER", "REGISTRY", "LIVE", "STATUS"], srows)
        if not srows and quiet:
            print("\nAll SKUs in sync (quiet mode).")

        grows, gdrift = check_groups(state, token, seen, quiet)
        drift += gdrift
        table("GROUPKEY  (authority: inventory_item_group GET + the offer->sku->variantSKUs chain.\n"
              "           A 200 alone is NOT evidence: the ENDED Beach v3 group still resolved.)",
              ["LISTING", "REGISTRY", "LIVE", "STATUS"], grows)
        if not grows and quiet:
            print("\nAll groupKeys resolve and match (quiet mode).")

        frows, fdrift = check_fees(state, token, quiet)
        drift += fdrift
        fee_warn = fdrift > 0
        table("FEES  (authority: Sell Finances, money already moved. NOT a published rate card.)",
              ["TERM", "MODEL", "CHARGED", "STATUS"], frows)
        if not frows and quiet:
            print("\nFee model matches charged fees (quiet mode).")

        lrows, ldrift = check_landed(state, quiet)
        drift += ldrift
        table("LANDED vs BOM  (fulfillment.json component sum. FLOOR check, both sides OFFLINE.\n"
              "               GAP = ship + tax, and is NOT verified. Real authority is a live cart.)",
              ["LISTING", "REGISTRY", "BOM FLOOR", "GAP", "STATUS"], lrows)
        if not lrows and quiet:
            print("\nAll landed above BOM floor (quiet mode).")

    # Header reads the model rather than restating it. The old hardcoded "13.5%+$0.40"
    # kept claiming the headline rate for a whole session after the registry moved to
    # the measured effective rate, which is the same drift-by-prose problem this whole
    # script exists to catch.
    _m = state["feesModel"]
    if SHORT:
        # The table is left out, the caveat is not.
        if fee_warn:
            print("\nMARGINS FROM THE FEE MODEL ARE OPTIMISTIC: the FEES check found feesModel "
                  "understates what eBay charges. Do not quote margins or clear the 6% offers "
                  "floor against them. `python verify.py --full` shows the table.")
        profit = []
    else:
        print(f"\nPROFIT @ intended price (fees: {_m['fvfPct'] * 100:.2f}% effective on price "
              f"+ ${_m['fvfFixed']:.2f}/order, promoted per-listing)")
        w2 = max(len(p[0]) for p in profit)
        print(f"WORST = net for a buyer at the highest US sales tax ({ceil:.1%}, charter "
              f"buyer_tax_ceiling), from costBeforeTax")
        print(f"{'LISTING':<{w2}}  {'PRICE':>7}  {'LANDED':>7}  {'PROMO':>5}  {'NET':>7}  {'MARGIN':>6}  WORST")
        for lbl, price, landed, net, marg, promo, worst in profit:
            print(f"{lbl:<{w2}}  {price:>7}  {landed:>7}  {promo:>4}%  {net:>7}  {marg:>5}%  {worst}")
    if fee_warn and not SHORT:
        # The FEES check above disagreed with reality, so every margin in this table is
        # computed from a fee model eBay does not use. Say it HERE, next to the numbers
        # people actually read, not only in a table further up that is easy to scroll past.
        print("  ^^ MARGINS ABOVE ARE OPTIMISTIC. The FEES check found feesModel understates "
              "what eBay charges.\n     Read the FEES table. Do not quote these margins, and "
              "do not clear the 6% offers floor against them.")

    # SCOPE THE BANNER. A green line that names what it checked cannot be misread as a
    # guarantee about fields it never looked at. That misreading is exactly what let the
    # title and promotedPct rot go undetected under an "IN SYNC" banner.
    scope = ("price" if prices_only else
             "price + status + title + bid + sku + groupKey + fees + landed floor")
    scope = f"{L.env_name()}: {scope}"
    print(f"\n{'DRIFT: ' + str(drift) + ' issue(s).' if drift else 'IN SYNC (' + scope + '). No drift.'}")
    return drift


def main():
    global SHORT
    SHORT = "--full" not in sys.argv[1:]
    if not SHORT:
        sys.exit(1 if _run() else 0)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        drift = _run()
    keep, blank = [], True
    for line in buf.getvalue().splitlines():
        if API_OK.match(line) or line.endswith("(quiet mode)."):
            continue
        if not line.strip():
            if blank:
                continue
            blank = True
        else:
            blank = False
        keep.append(line)
    print("\n".join(keep).strip("\n"))
    sys.exit(1 if drift else 0)


def selftest():
    """Offline: the short-mode filter keeps every line that matters and drops the noise."""
    global SHORT
    assert API_OK.match("  GET /sell/inventory/v1/offer/1 -> 200")
    assert not API_OK.match("  GET /sell/inventory/v1/offer/1 -> 404"), "a failed call must print"
    buf = io.StringIO()
    SHORT = True
    with contextlib.redirect_stdout(buf):
        table("T", ["A", "STATUS"], [("x", "OK"), ("y", "ABSORBED")])
    assert buf.getvalue() == "", "an all-OK table prints nothing in short mode"
    with contextlib.redirect_stdout(buf):
        table("T", ["A", "STATUS"], [("x", "OK"), ("y", "DRIFT"), ("z", "FLAKY")])
    out = buf.getvalue()
    assert "y" in out and "z" in out and "x  " not in out, out
    SHORT = False
    print("verify selftest OK")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
