#!/usr/bin/env python3
"""cj_screen.py - screen the measured lanes through CJdropshipping's US warehouses.

WHY THIS EXISTS
---------------
docs/us-suppliers.md: the AliExpress US-warehouse route read about 30 products across three
screens on 2026-09-23 and ONE cleared cost (out of season). eBay's dropshipping page also reads
buying from "another retailer or marketplace" after the sale as NOT ALLOWED. CJ sells TO
dropshippers, so it is the candidate fix for both. This script asks the first question only:
does CJ hold the lane's product in a US warehouse at a cost that clears `lane_screen.price_gate`.

WHAT IT DOES, PER LANE
----------------------
1. `GET /product/list` with `countryCode=US`, one-word keywords (see KW for why), every page
   up to MAX_PAGES, then the lane's own must / must_not title filter, the same
   `competitor_scout.keep` the eBay side uses.
2. LANE MATCH, ROUTED. The under-budget titles go to `route.ask("junk-filter", ...)` with a
   `check` that rejects any reply missing a verdict for a title, so a cheap rung that
   answers nine of ten climbs the ladder. The prompt is this file's, not `route.choose()`'s,
   ON PURPOSE: choose() counts accessories FOR the searched item as a keep, which is right
   for reading an eBay lane and wrong for a supplier, where a phone pouch that says "dry bag"
   must be rejected. Jev is therefore not used here (ask() skips it by design, and its one
   measured job is the eBay-side filter). Only "keep" rows get detail reads. No key or cap
   reached -> every row is read and marked UNMATCHED, never silently kept.
3. For rows the router kept: `GET /product/query` with
   `features=enable_inventory`, which returns stock PER VARIANT PER COUNTRY in one call.
   **The US filter is PRODUCT-level.** Measured 2026-09-23: a duffle bag it returned for
   "dry bag" had 49 variants, 5 US units in total, and the first variant read held stock in
   China only. So only a variant with US stock counts.
4. `POST /logistic/freightCalculate` US -> US (zip 10001) for the cheapest US-stocked variant.
   **Freight QUOTES WHETHER OR NOT THE VARIANT IS IN US STOCK** (it quoted $13.23 US->US on that
   China-only variant), which is why step 3 comes first and a quote alone proves nothing.
5. landed = variant price + cheapest freight. net and margin as `lane_screen.price_gate`
   (fees from `list.fees_model()`, 12% promoted), at the lane's SELLING price where a deep read
   measured one, else the 2026-09-16 screen median. The script prints which. NOT ROUTED:
   margin is `money`, which the router refuses by design.

WHAT IT DOES NOT SAY
--------------------
- A CJ price is a candidate cost, not an order. Nothing here was bought. A supplier that passes
  still needs a test order to a US address (the owner lives in Israel: a US contact or a US package-forwarding address with photos) before any listing (docs/us-suppliers.md).
- The title filter is loose in both directions. Every survivor still needs the "is this the
  product the lane actually sells" read (the hammock trap, docs/lanes.md).
- One read. Stock and price move.

    python cj_screen.py                 # every lane, writes product data/cj_us_screen.json
    python cj_screen.py --lanes dry-bag-single headlamp

Needs CJ_API_KEY in the environment. The key and the token are never printed.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import time
from pathlib import Path

import requests

import competitor_scout as CS
import lane_screen as LS
import list as L
import route

HERE = Path(__file__).parent
BASE = "https://developers.cjdropshipping.com/api2.0/v1"
TOKEN_CACHE = Path.home() / ".cache" / "wavebreak8" / "cj_token.json"   # outside the repo
PAUSE = 1.1          # CJ enforces a per-second limit
SHIP_ZIP = "10001"
SHALLOW = 20         # US units on the chosen variant below this is flagged, as in docs/lanes.md
MAX_DETAIL = 15      # detail reads per lane, cheapest first
MAX_PAGES = 5        # x 200 rows per keyword; a bigger result set is flagged truncated

# Keywords CJ is searched with. ONE WORD EACH, on purpose. Measured 2026-09-23: CJ ORs the
# words of a query and has no phrase match, so "dry bag" returns 1,904 US rows (handbags,
# speaker stands) and none of the first 200 is a dry bag, while "dry" returns 273. Its
# listV2 search is worse still ("headlamp" with no filter at all: 4 products; the v1
# /product/list: 418). So each word's full result set is read and the lane filter decides.
KW = {
    "dry-bag-single": ["dry", "sack"],
    "phone-pouch-single": ["pouch"],
    "swim-goggles": ["goggles", "swim"],
    "swim-cap": ["swim", "swimming"],
    "snorkel-fins": ["fins", "snorkel", "diving"],
    "wetsuit-gloves": ["gloves", "diving", "neoprene"],
    "dive-boots": ["boots", "diving", "neoprene"],
    "beach-towel-sand": ["towel"],
    "beach-blanket": ["blanket", "beach"],
    "cooler-bag": ["cooler", "insulated"],
    "paddle-leash": ["leash", "paddle"],
    "kayak-seat": ["kayak"],
    "waterproof-backpack": ["backpack"],
    "camping-hammock": ["hammock"],
    "headlamp": ["headlamp"],
    "camp-cookset": ["cookware", "camping"],
    "trekking-poles": ["trekking", "hiking", "poles"],
    "packing-cubes": ["cubes", "packing"],
    "travel-bottles": ["bottles", "toiletry"],
    "compression-socks": ["compression", "socks"],
    "luggage-scale": ["luggage", "scale"],
    "neck-pillow": ["pillow"],
    "fishing-pliers": ["pliers", "fishing"],
    "tackle-box": ["tackle", "fishing"],
    "fish-grip": ["gripper", "grip", "fishing"],
    "landing-net": ["landing", "fishing"],
    "sup-pump": ["pump", "sup"],
    "surf-wax": ["wax", "traction", "surfboard"],
    "waterproof-watch-band": ["watchband", "band", "strap"],
    "underwater-camera-mount": ["gopro", "mount", "grip"],
    "snorkel-mask-single": ["snorkel", "diving", "mask"],
    "pool-float": ["float", "lounger", "pool"],
    "water-shoes": ["shoes", "aqua"],
    "rash-guard": ["rash", "guard", "swim"],
    "waterproof-speaker": ["speaker"],
    "beach-umbrella-anchor": ["anchor", "umbrella"],
    "snorkel-gear-bag": ["mesh", "diving", "dive"],
    "swim-training-paddle": ["paddles", "kickboard", "buoy"],
    "waterproof-case-hard": ["case"],
}

# Lanes read on 2026-09-23 by lane_deep with AD-HOC specs that were never saved to code
# (docs/lanes.md, the winter and $25+ sections). Restated here from their names; the prices
# come from the saved rows, the specs are this file's own.
EXTRA = {
    "ski-goggles": dict(q="ski goggles", kw=["goggles", "ski"], must=[("goggle",)],
                        must_not=("motorcycle", "motocross", "swim", "safety")),
    "ski-gloves": dict(q="ski gloves", kw=["gloves", "ski"], must=[("glove",)],
                       must_not=("heated", "work glove", "garden")),
    "ice-cleats": dict(q="ice cleats", kw=["cleats", "crampons", "spikes", "ice"],
                       must=[("cleat", "crampon", "spike", "gripper", "traction")],
                       must_not=("golf", "football")),
    "snowshoes": dict(q="snowshoes", kw=["snowshoes", "snowshoe"], must=[("snowshoe", "snow shoe")], must_not=()),
    "ice-fishing-rod": dict(q="ice fishing rod", kw=["ice", "fishing"], must=[("ice fishing",)], must_not=()),
    "windshield-cover": dict(q="windshield snow cover", kw=["windshield"],
                             must=[("windshield", "windscreen")], must_not=("wiper",)),
    "snow-sled": dict(q="snow sled", kw=["sled", "snow"], must=[("sled", "sledge", "toboggan")], must_not=("dog",)),
    "ski-boot-bag": dict(q="ski boot bag", kw=["ski", "boot"], must=[("boot bag",)], must_not=()),
    "snow-gaiters": dict(q="snow gaiters", kw=["gaiters", "gaiter"], must=[("gaiter",)],
                         must_not=("neck",)),
    "ski-bag": dict(q="ski bag", kw=["ski", "snowboard"], must=[("ski bag", "snowboard bag")],
                    must_not=()),
    "fabric-pool-lounger": dict(q="fabric pool lounger", kw=["lounger", "float"], must=[("lounger", "float")],
                                must_not=("baby",)),
    "cooler-lunch-bag": dict(q="cooler lunch bag", kw=["lunch"], must=[("lunch",)], must_not=()),
    "neck-pillow-inflatable": dict(q="inflatable neck pillow", kw=["pillow", "inflatable"],
                                   must=[("pillow",)], must_not=("bed pillow",)),
}
# What the lane actually SELLS, where a measured trap says the query alone is not enough
# (docs/lanes.md). Everything else is described by its eBay search query.
SELLS = {
    "dry-bag-single": "a roll-top waterproof dry bag or dry sack for gear (NOT a phone pouch)",
    "phone-pouch-single": "a waterproof phone pouch or dry case for a phone",
    "camping-hammock": "a nylon or parachute-fabric camping hammock with tree straps (NOT a "
                       "canvas or cotton rope garden hammock, NOT a hammock stand)",
    "neck-pillow": "a memory foam travel neck pillow",
    "neck-pillow-inflatable": "an inflatable travel neck pillow",
    "trekking-poles": "trekking or hiking poles",
    "cooler-bag": "an insulated soft cooler bag or cooler tote for the beach",
    "cooler-lunch-bag": "an insulated lunch bag",
    "fabric-pool-lounger": "a fabric-covered inflatable pool lounger or pool float for adults",
    "windshield-cover": "a car windshield snow and frost cover",
    "ice-cleats": "ice cleats or traction spikes that strap over shoes",
    "snow-gaiters": "leg gaiters for snow and hiking (NOT a neck gaiter)",
}
SKIP = {"life-vest": "flotation is a safety claim, excluded in every earlier screen"}


def load(name):
    p = HERE / "product data" / name
    d = json.loads(p.read_text(encoding="utf-8"))
    return d.get("lanes", d)


def lane_prices():
    """lane -> (price, source). A deep read's SELLING median beats the screen's asking median,
    because it is the price the lane actually pays."""
    out = {r["lane"]: (r["medPrice"], "screen-median 09-16")
           for r in load("lane_screen.json")}
    for f in ("lane_deep.json", "lane_deep_winter_20260923.json",
              "lane_deep_adhoc_20260923.json"):
        rows = load(f)
        rows = rows.values() if isinstance(rows, dict) else rows
        for r in rows:
            if r.get("medPriceSelling"):
                out[r["lane"]] = (r["medPriceSelling"], f"selling-median {f}")
    out["neck-pillow-inflatable"] = (12.99, "selling-median docs/lanes.md 09-23")
    return out


def token():
    key = os.environ.get("CJ_API_KEY", "").strip()
    if not key:
        sys.exit("CJ_API_KEY is not set. Refusing to run.")
    try:
        c = json.loads(TOKEN_CACHE.read_text())
        if c["exp"] > time.time() + 3600:
            return c["tok"]
    except (OSError, ValueError, KeyError):
        pass
    r = requests.post(f"{BASE}/authentication/getAccessToken", json={"apiKey": key}, timeout=30)
    j = r.json()
    d = j.get("data") or {}
    if not d.get("accessToken"):
        sys.exit(f"CJ token refused: HTTP {r.status_code} code {j.get('code')} {j.get('message')}")
    exp = dt.datetime.fromisoformat(d["accessTokenExpiryDate"]).timestamp()
    TOKEN_CACHE.parent.mkdir(parents=True, exist_ok=True)
    TOKEN_CACHE.write_text(json.dumps({"tok": d["accessToken"], "exp": exp}))
    TOKEN_CACHE.chmod(0o600)
    return d["accessToken"]


class CJ:
    def __init__(self, tok):
        self.h = {"CJ-Access-Token": tok}
        self.calls = 0

    def _go(self, method, path, **kw):
        time.sleep(PAUSE)
        self.calls += 1
        r = requests.request(method, BASE + path, headers=self.h, timeout=40, **kw)
        j = r.json()
        if j.get("code") != 200:
            raise RuntimeError(f"{path}: HTTP {r.status_code} code {j.get('code')} {j.get('message')}")
        return j["data"]

    def search(self, kw, pages=MAX_PAGES):
        """Every US-stock product whose name matches the word, up to pages x 200.
        Returns (rows, total) so a truncated read is visible rather than silent."""
        rows, total = [], 0
        for page in range(1, pages + 1):
            d = self._go("GET", "/product/list", params={
                "productNameEn": kw, "countryCode": "US", "pageNum": page, "pageSize": 200})
            total = d.get("total") or 0
            rows += d.get("list") or []
            if len(rows) >= total or not d.get("list"):
                break
        return rows, total

    def detail(self, pid):
        return self._go("GET", "/product/query",
                        params={"pid": pid, "features": "enable_inventory"})

    def freight(self, vid):
        d = self._go("POST", "/logistic/freightCalculate", json={
            "startCountryCode": "US", "endCountryCode": "US", "zip": SHIP_ZIP,
            "products": [{"quantity": 1, "vid": vid}]})
        opts = [o for o in d or [] if o.get("logisticPrice") is not None]
        return min(opts, key=lambda o: o["logisticPrice"]) if opts else None


def low_price(s):
    """listV2 sellPrice is '9.99' or a range '2.42 -- 5.15'."""
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", str(s or ""))]
    return min(nums) if nums else None


def us_units(variant):
    return sum(i.get("totalInventory") or 0 for i in variant.get("inventories") or []
               if i.get("countryCode") == "US")


def lane_match(lane, spec, titles, batch=40):
    """{title: (choice, confidence)} from the router, or None when no rung could answer.
    A None is reported as UNMATCHED by the caller, never read as a pass."""
    what = SELLS.get(lane) or f"the product an eBay shopper searching '{spec['q']}' buys"
    out = {}
    for i in range(0, len(titles), batch):
        chunk = titles[i:i + batch]
        prompt = (
            f"We sell on eBay in a lane whose buyers want {what}. Each numbered title is a "
            f"product a SUPPLIER could ship to us. Answer 'keep' ONLY if it IS that kind of "
            f"product and a buyer in the lane would accept it as what they searched for. "
            f"Answer 'junk' if it is a different product that shares a word, an accessory "
            f"or part for it, or something for pets, cars, beauty or the home that borrows "
            f"the name.\nReply with ONLY a JSON object mapping every number to "
            f'{{"choice":"keep"|"junk","confidence":0.0-1.0}}.\n\n'
            + "\n".join(f"{n}. {t}" for n, t in enumerate(chunk)))
        text, _ = route.ask("junk-filter", prompt, json_mode=True,
                            check=lambda t, c=chunk: route._parse(t, c) is not None)
        if text is None:
            return None
        out.update(route._parse(text, chunk))
    return out


def screen_lane(cj, lane, spec, price, fvf_pct, fvf_fixed):
    net_at, budget = LS.price_gate(price, fvf_pct, fvf_fixed)
    seen, hits, truncated = {}, [], []
    for kw in spec["kw"]:
        rows, total = cj.search(kw)
        if len(rows) < total:
            truncated.append(f"{kw} {len(rows)}/{total}")
        for p in rows:
            seen.setdefault(p["pid"], p)
    for p in seen.values():
        if CS.keep(p.get("productNameEn") or "", spec["must"], spec["must_not"]):
            hits.append(p)
    cheap = sorted((p for p in hits if (low_price(p["sellPrice"]) or 1e9) <= budget),
                   key=lambda p: low_price(p["sellPrice"]))
    reads = []
    verdicts = lane_match(lane, spec, sorted({p["productNameEn"] for p in cheap})) if cheap else {}
    if verdicts is not None:
        for p in cheap:
            c, conf = verdicts[p["productNameEn"]]
            if c == "junk":
                reads.append(dict(pid=p["pid"], title=p["productNameEn"], listPrice=p["sellPrice"],
                                  match="junk", matchConf=conf, verdict="NOT THE LANE (router)"))
        cheap = [p for p in cheap if verdicts[p["productNameEn"]][0] == "keep"]
    for p in cheap[:MAX_DETAIL]:
        d = cj.detail(p["pid"])
        vs = d.get("variants") or []
        us = [v for v in vs if us_units(v) > 0]
        row = dict(pid=p["pid"], title=p["productNameEn"], listPrice=p["sellPrice"],
                   match="keep" if verdicts is not None else "UNMATCHED",
                   matchConf=verdicts[p["productNameEn"]][1] if verdicts else None,
                   variants=len(vs), usVariants=len(us),
                   usUnitsTotal=sum(us_units(v) for v in us))
        if not us:
            row["verdict"] = "NO US STOCK on any variant"
            reads.append(row)
            continue
        # Cheapest option that holds SHALLOW+ US units, else the cheapest US option. Measured
        # 2026-09-23: the cheapest option of a throw had 20 units at 28x39 in, while the size
        # the lane sells was a pricier option, so "cheapest" alone costs the wrong product.
        deep = [x for x in us if us_units(x) >= SHALLOW]
        v = min(deep or us, key=lambda v: v.get("variantSellPrice") or 1e9)
        f = cj.freight(v["vid"])
        row.update(vid=v["vid"], variant=v.get("variantKey"), cost=v.get("variantSellPrice"),
                   usUnits=us_units(v))
        if not f:
            row["verdict"] = "NO FREIGHT QUOTE"
            reads.append(row)
            continue
        landed = round(v["variantSellPrice"] + f["logisticPrice"], 2)
        net = round(net_at - landed, 2)
        row.update(freight=f["logisticPrice"], carrier=f["logisticName"],
                   days=f["logisticAging"], landed=landed, net=net,
                   margin=round(100 * net / price, 1))
        verdict = "PASSES" if landed <= budget else ("thin" if net > 0 else "loss")
        if verdict == "PASSES" and row["usUnits"] < SHALLOW:
            verdict = "passes, SHALLOW stock"
        row["verdict"] = verdict
        reads.append(row)
    prices = sorted(x for x in (low_price(h["sellPrice"]) for h in hits) if x is not None)
    return dict(lane=lane, price=price, budget=round(budget, 2), searched=len(seen),
                cheapestOnTopic=prices[:3],
                onTopic=len(hits), underBudget=len(cheap) + sum(1 for r in reads if r.get("match") == "junk"),
                routerMatched=verdicts is not None, truncated=truncated, reads=reads,
                onTopicTitles=[f"{h['productNameEn'][:70]} ${h['sellPrice']}" for h in hits])


def main():
    specs = {k: dict(q=v["q"], kw=KW[k], must=v["must"], must_not=v["must_not"])
             for k, v in LS.CANDIDATES.items() if k in KW}
    specs.update(EXTRA)
    ap = argparse.ArgumentParser()
    ap.add_argument("--lanes", nargs="*", default=list(specs))
    ap.add_argument("--json", default="product data/cj_us_screen.json")
    a = ap.parse_args()
    missing = [k for k in LS.CANDIDATES if k not in KW and k not in SKIP]
    if missing:
        sys.exit(f"lane_screen lanes with no CJ keyword: {missing}. Add them to KW or SKIP.")
    prices = lane_prices()
    fvf_pct, fvf_fixed = L.fees_model()
    cj = CJ(token())
    out = []
    for lane in a.lanes:
        price, src = prices[lane]
        try:
            r = screen_lane(cj, lane, specs[lane], price, fvf_pct, fvf_fixed)
        except RuntimeError as e:
            r = dict(lane=lane, error=str(e))
        r["priceSource"] = src
        out.append(r)
        if "error" in r:
            print(f"{lane:24s} ERROR {r['error']}")
            continue
        print(f"{lane:24s} @{price:6.2f} budget {r['budget']:6.2f}  US rows {r['searched']:4d}"
              f"  on-topic {r['onTopic']:3d}  under budget {r['underBudget']:3d}"
              f"  cheapest {r['cheapestOnTopic']}{'  TRUNCATED ' + str(r['truncated']) if r['truncated'] else ''}")
        for x in r["reads"]:
            if "landed" in x:
                print(f"    {x['verdict']:22s} landed {x['landed']:6.2f} ({x['cost']}+{x['freight']}"
                      f" {x['carrier']} {x['days']}d)  net {x['net']:6.2f} {x['margin']:5.1f}%"
                      f"  US units {x['usUnits']}  {x['title'][:55]}")
            elif x.get("match") != "junk":
                print(f"    {x['verdict']:22s} {x['title'][:70]}")
        junk = sum(1 for x in r["reads"] if x.get("match") == "junk")
        if junk:
            print(f"    router rejected {junk} under-budget row(s) as not the lane")
        if not r["routerMatched"]:
            print("    ROUTER DID NOT ANSWER: rows above are UNMATCHED")
    doc = dict(measured=dt.date.today().isoformat(), source="CJdropshipping API /product/list countryCode=US",
               shipZip=SHIP_ZIP, feesModel=[fvf_pct, fvf_fixed], promoForGate=LS.PROMO_FOR_GATE,
               keepMargin=LS.KEEP_MARGIN, apiCalls=cj.calls, lanes=out)
    Path(a.json).write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\n{cj.calls} API calls. Rows in {a.json}")


if __name__ == "__main__":
    main()
