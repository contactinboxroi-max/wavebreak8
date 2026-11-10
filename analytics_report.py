#!/usr/bin/env python3
"""analytics_report.py - per-listing traffic + conversion via eBay Analytics API
(getTrafficReport). Read-only. Prints views, impressions, click-through rate,
sales-conversion rate, transactions, quantity sold for each wavebreak8 listing over a
date window. Labels rows from listings.json.

SCOPE: needs sell.analytics.readonly. GRANTED and working as of 2026-07-29 (first
successful pull). The re-consent steps below are kept only in case the token is ever
re-minted without the scope; the script still detects a 403 and prints them.

DATE GOTCHA: eBay rejects TODAY as the end date (errorId 50018, "cannot be in the
future") because the day is not closed. daterange() ends on YESTERDAY.

Re-consent (owner-only; OAuth/credentials):
  1. eBay dev portal: enable sell.analytics.readonly on the App ID.
  2. Run the user-consent (authorization code) flow granting the added scope.
  3. Exchange the code for a NEW refresh token; put it in .env EBAY_REFRESH_TOKEN.
Nothing here is needed once inventory/account already work EXCEPT the added scope.

Usage:
    python analytics_report.py                 # last 14 days
    python analytics_report.py --days 30
    python analytics_report.py --from 20260721 --to 20260804
"""
import argparse
import base64
import datetime as dt
import json
import re
import sys
from pathlib import Path

import list as L

ANALYTICS_SCOPE = "https://api.ebay.com/oauth/api_scope/sell.analytics.readonly"

# Metrics we care about for the conversion-watch. Names per eBay Analytics API
# getTrafficReport (QUANTITY_SOLD is NOT a valid traffic_report metric -> use TRANSACTION).
METRICS = [
    "LISTING_IMPRESSION_TOTAL",
    "LISTING_VIEWS_TOTAL",
    "LISTING_VIEWS_SOURCE_OFF_EBAY",   # Instagram, Facebook, Pinterest, Google (owner "Yes all", 2026-10-14)
    "CLICK_THROUGH_RATE",
    "SALES_CONVERSION_RATE",
    "TRANSACTION",
]


def mint_analytics_token():
    """Mint an access token scoped for analytics. The refresh grant narrows the token
    to scopes the refresh token was consented for, so if analytics wasn't granted the
    returned token simply won't carry it -> the API call 403s (handled by caller)."""
    import requests
    tok = L.cfg("EBAY_OAUTH_TOKEN")
    if tok:
        return tok  # a manually-set token; assume owner scoped it correctly
    refresh = L.cfg("EBAY_REFRESH_TOKEN", required=True)
    app = L.cfg("EBAY_APP_ID", required=True)
    cert = L.cfg("EBAY_CERT_ID", required=True)
    basic = base64.b64encode(f"{app}:{cert}".encode()).decode()
    r = requests.post(
        f"{L.base_url()}/identity/v1/oauth2/token",
        headers={"Authorization": f"Basic {basic}",
                 "Content-Type": "application/x-www-form-urlencoded"},
        data={"grant_type": "refresh_token", "refresh_token": refresh,
              "scope": ANALYTICS_SCOPE},
        timeout=30,
    )
    if r.status_code != 200:
        print(f"Token refresh failed {r.status_code}: {r.text[:400]}")
        print_reconsent()
        sys.exit(1)
    return r.json()["access_token"]


def print_reconsent():
    print("\n--- sell.analytics.readonly NOT granted on the current token. ---")
    print("Owner re-consent needed (OAuth/credentials - owner does this):")
    print("  1. eBay dev portal: enable sell.analytics.readonly on the App ID.")
    print("  2. Run the authorization-code consent flow granting the added scope.")
    print("  3. Put the NEW refresh token in .env EBAY_REFRESH_TOKEN, then re-run.")


def daterange(args):
    if args.__dict__["from"] and args.to:
        return args.__dict__["from"], args.to
    # eBay rejects TODAY as an end date: errorId 50018 "Neither the start date
    # nor the end date can be in the future." Today counts as future because the
    # day is not closed yet. End on YESTERDAY. Without this the default
    # invocation 400s, which is how the scheduled Aug-4 conversion check
    # (analytics_report.py --days 14) would have failed on the day it mattered.
    end = dt.date.today() - dt.timedelta(days=1)
    start = end - dt.timedelta(days=args.days)
    return start.strftime("%Y%m%d"), end.strftime("%Y%m%d")


def labels():
    """itemId -> 'key / tier' from listings.json, for readable rows."""
    p = Path(__file__).with_name("listings.json")
    data = json.loads(p.read_text(encoding="utf-8"))
    out = {}
    for lst in data.get("listings", []):
        iid = str(lst.get("itemId", ""))
        tiers = lst.get("tiers", [])
        tlabel = tiers[0]["tier"] if tiers else ""
        out[iid] = f"{lst.get('key','')} / {tlabel}" if tlabel else lst.get("key", "")
    return out


def all_active(token):
    """itemId -> (title, ageDays) for EVERY active listing, not just tracked ones.

    WHY THIS EXISTS: this report used to source its listing_ids from
    listings.json only. That made the store's single largest traffic source
    invisible. On 2026-07-29 the untracked USB neck fan (156815585795) turned
    out to be pulling ~1200 impressions and 166 views per 30 days, roughly 4x
    the entire 14-kit catalogue combined, while the report cheerfully showed
    only the kits and their ~1.3 views/day. Same blind-spot class as verify.py:
    a tool that iterates listings.json can never show you what it omits.
    """
    import active_listings as A
    from datetime import datetime, timezone
    xml = A.trading("GetMyeBaySelling", token,
                    "<ActiveList><Include>true</Include>"
                    "<Pagination><EntriesPerPage>200</EntriesPerPage>"
                    "<PageNumber>1</PageNumber></Pagination></ActiveList>")
    out = {}
    for it in re.findall(r"<Item>(.*?)</Item>", xml, re.S):
        iid = re.search(r"<ItemID>(.*?)</ItemID>", it)
        if not iid:
            continue
        ti = re.search(r"<Title>(.*?)</Title>", it, re.S)
        st = re.search(r"<StartTime>(.*?)</StartTime>", it)
        age = None
        if st:
            try:
                d = datetime.fromisoformat(st.group(1).replace("Z", "+00:00"))
                age = (datetime.now(timezone.utc) - d).days
            except ValueError:
                pass
        out[iid.group(1)] = ((ti.group(1) if ti else ""), age)
    return out


def traffic(tok, ids, start, end):
    """{itemId: {"views", "impressions"}} for these listings over start..end (YYYYMMDD, end no
    later than yesterday). A listing with no traffic reads 0. Raises RuntimeError on a failed
    read, so a caller can never mistake it for zero traffic. Same query as main()."""
    mp = L.cfg("EBAY_MARKETPLACE_ID", default="EBAY_US")
    q = (f"/sell/analytics/v1/traffic_report?dimension=LISTING"
         f"&filter=marketplace_ids:{{{mp}}},date_range:[{start}..{end}],"
         f"listing_ids:{{{'|'.join(ids)}}}"
         f"&metric=LISTING_IMPRESSION_TOTAL,LISTING_VIEWS_TOTAL")
    ok, resp = L.api("GET", q, tok)
    if not ok:
        raise RuntimeError(f"traffic report failed: {str(resp)[:300]}")
    keys = [m.get("key") for m in resp.get("header", {}).get("metrics", [])]
    out = {str(i): {"views": 0, "impressions": 0} for i in ids}
    for rec in resp.get("records", []):
        iid = str(rec["dimensionValues"][0]["value"])
        mv = {keys[i]: x.get("value") for i, x in enumerate(rec.get("metricValues", []))
              if i < len(keys)}
        out[iid] = {"views": int(mv.get("LISTING_VIEWS_TOTAL") or 0),
                    "impressions": int(mv.get("LISTING_IMPRESSION_TOTAL") or 0)}
    return out


def selftest():
    """traffic(): the numbers the life cycle's fix kind and tests t3 and t5 are judged on."""
    import unittest.mock as um
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    def reply(keys, rows):
        return True, {"header": {"metrics": [{"key": k} for k in keys]},
                      "records": [{"dimensionValues": [{"value": i}], "metricValues": [{"value": v} for v in vals]}
                                  for i, vals in rows]}
    seen = []

    def api(method, q, tok):
        seen.append(q)
        return reply(["LISTING_VIEWS_TOTAL", "LISTING_IMPRESSION_TOTAL"], [("11", [7, 151])])
    with um.patch.object(L, "api", api), um.patch.object(L, "cfg", lambda *a, **k: "EBAY_US"):
        got = traffic("t", ["11", "22"], "20261013", "20261109")
    want("views and showings are told apart by eBay's own column names, whatever their order",
         got["11"] == {"views": 7, "impressions": 151})
    want("a listing eBay sends no row for reads 0, never missing", got["22"] == {"views": 0, "impressions": 0})
    want("the question names both listings, the dates and both numbers",
         "listing_ids:{11|22}" in seen[0] and "date_range:[20261013..20261109]" in seen[0]
         and "LISTING_IMPRESSION_TOTAL,LISTING_VIEWS_TOTAL" in seen[0])
    with um.patch.object(L, "api", lambda *a: reply(["LISTING_IMPRESSION_TOTAL", "LISTING_VIEWS_TOTAL"], [("11", [151, 7])])),             um.patch.object(L, "cfg", lambda *a, **k: "EBAY_US"):
        want("the other column order gives the same numbers",
             traffic("t", ["11"], "a", "b")["11"] == {"views": 7, "impressions": 151})
    with um.patch.object(L, "api", lambda *a: (False, "429")), um.patch.object(L, "cfg", lambda *a, **k: "EBAY_US"):
        try:
            traffic("t", ["11"], "a", "b")
            raised = False
        except RuntimeError:
            raised = True
    want("a failed read raises, it is never read as zero traffic", raised)
    return ok


def main():
    ap = argparse.ArgumentParser(description="Per-listing traffic + conversion report")
    ap.add_argument("--days", type=int, default=14, help="window size (default 14)")
    ap.add_argument("--from", dest="from", default=None, help="YYYYMMDD start (with --to)")
    ap.add_argument("--to", default=None, help="YYYYMMDD end (with --from)")
    ap.add_argument("--all", action="store_true",
                    help="ALL active listings, not just those in listings.json. "
                         "Adds listing age, which is the confound to watch: a new "
                         "listing ranks poorly regardless of how busy its lane is.")
    args = ap.parse_args()

    if L.env_name() != "production":
        print(f"WARN env={L.env_name()} (expected production).")

    start, end = daterange(args)
    print(f"ENV {L.env_name()}  traffic report {start}..{end}")

    tok = mint_analytics_token()

    lab = labels()
    ages = {}
    if args.all:
        live = all_active(L.mint_access_token())
        for iid, (title, age) in live.items():
            ages[iid] = age
            if iid not in lab:
                lab[iid] = f"[UNTRACKED] {title}"
        our_ids = list(live.keys())
    else:
        our_ids = [i for i in lab.keys() if i]

    mp = L.cfg("EBAY_MARKETPLACE_ID", default="EBAY_US")
    flt = f"marketplace_ids:{{{mp}}},date_range:[{start}..{end}]"
    if our_ids:
        # restrict to our listings (account also has unrelated active listings)
        flt += f",listing_ids:{{{'|'.join(our_ids)}}}"
    q = (f"/sell/analytics/v1/traffic_report"
         f"?dimension=LISTING"
         f"&filter={flt}"
         f"&metric={','.join(METRICS)}"
         f"&sort=LISTING_VIEWS_TOTAL")
    ok, resp = L.api("GET", q, tok)
    if not ok:
        body = json.dumps(resp, ensure_ascii=False) if isinstance(resp, dict) else str(resp)
        # Only a scope/permission problem warrants the re-consent steps. Other 4xx
        # (bad metric, bad date range) are request bugs - surface them plainly.
        scope_err = ("scope" in body.lower()
                     or "insufficient" in body.lower()
                     or ("access" in body.lower() and "denied" in body.lower()))
        print(body[:600])
        if scope_err:
            print_reconsent()
        sys.exit(1)

    # eBay returns metrics in ITS OWN order under header.metrics - map by returned key.
    metric_keys = [m.get("key") for m in resp.get("header", {}).get("metrics", [])]
    agecol = f"{'AGEd':>6}" if args.all else ""
    print(f"\n{'LISTING':<40}{'VIEWS':>7}{'OFFEB':>7}{'IMPR':>8}{agecol}{'CTR%':>8}{'CVR%':>8}{'TXN':>5}")
    for rec in resp.get("records", []):
        dv = [x.get("value") for x in rec.get("dimensionValues", [])]
        iid = str(dv[0]) if dv else "?"
        mv = {metric_keys[i]: x.get("value")
              for i, x in enumerate(rec.get("metricValues", []))
              if i < len(metric_keys)}
        def g(k):
            v = mv.get(k)
            return v if v is not None else "-"
        name = lab.get(iid, iid)[:38]
        agev = ""
        if args.all:
            a = ages.get(iid)
            agev = f"{a:>6}" if a is not None else f"{'?':>6}"
        print(f"{name:<40}"
              f"{str(g('LISTING_VIEWS_TOTAL')):>7}"
              f"{str(g('LISTING_VIEWS_SOURCE_OFF_EBAY')):>7}"
              f"{str(g('LISTING_IMPRESSION_TOTAL')):>8}"
              f"{agev}"
              f"{str(g('CLICK_THROUGH_RATE')):>8}"
              f"{str(g('SALES_CONVERSION_RATE')):>8}"
              f"{str(g('TRANSACTION')):>5}")
    if not resp.get("records"):
        print("(no records - listings may have zero traffic in window, or data lag ~1 day)")
    print("\nOFFEB = views from outside eBay (Instagram, Facebook, Pinterest, Google and the like).")
    print("CTR = impressions->click. CVR = sales conversion rate (sales / listing page "
          "views), eBay definition.")
    print("Low-traffic rows are noisy; need ~100+ views before CVR means much.")


if __name__ == "__main__":
    if "--selftest" in sys.argv[1:]:
        sys.exit(0 if selftest() else 1)
    main()
