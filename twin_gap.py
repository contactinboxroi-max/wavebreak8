"""twin_gap.py - read-only. For every live listing, reads our listing and the eBay listing it copied
(its twin, from the NEW_LISTING card) with Trading GetItem, and saves the facts eBay search is known
to weigh: item location, handling and shipping days, price, seller feedback and Top Rated, returns,
category, photos, item details, sales. Uses Trading calls only, never the Browse reads scout.py needs.
Built 2026-11-08 for the distribution diagnosis (docs/traffic.md). Usage: python twin_gap.py [out.json]"""
import collections
import datetime as dt
import glob
import json
import re
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import active_listings as A  # noqa: E402
import list as L  # noqa: E402

ROOT = str(__import__("pathlib").Path(__file__).resolve().parent) + "/"
OUT = sys.argv[1] if len(sys.argv) > 1 else ROOT + "product data/diagnosis/twins_latest.json"
NOW = dt.datetime.now(dt.timezone.utc)


def t(name, s):
    m = re.search(rf"<{name}[^>]*>(.*?)</{name}>", s, re.S)
    return m.group(1) if m else None


def facts(tok, item_id):
    x = A.trading("GetItem", tok, f"<ItemID>{item_id}</ItemID><DetailLevel>ReturnAll</DetailLevel>"
                  "<IncludeItemSpecifics>true</IncludeItemSpecifics><IncludeWatchCount>true</IncludeWatchCount>")
    if t("Ack", x) not in ("Success", "Warning"):
        return {"error": t("ShortMessage", x) or "no answer"}
    seller = t("Seller", x) or ""
    dom = re.findall(r"<ShippingServiceOptions>(.*?)</ShippingServiceOptions>", x, re.S)
    first = dom[0] if dom else ""
    var = re.findall(r"<Variation>(.*?)</Variation>", x, re.S)
    sold = sum(int(t("QuantitySold", v) or 0) for v in var) if var else int(t("QuantitySold", t("SellingStatus", x) or "") or 0)
    start = t("StartTime", x)
    age = (NOW - dt.datetime.fromisoformat(start.replace("Z", "+00:00"))).days if start else None
    rp = t("ReturnPolicy", x) or ""
    return {
        "status": t("ListingStatus", x),
        "price": float(t("CurrentPrice", x) or 0),
        "country": t("Country", x), "location": t("Location", x),
        "handlingDays": int(t("DispatchTimeMax", x) or 0) if t("DispatchTimeMax", x) else None,
        "shipService": t("ShippingService", first), "shipCost": float(t("ShippingServiceCost", first) or 0),
        "shipMin": int(t("ShippingTimeMin", first)) if t("ShippingTimeMin", first) else None,
        "shipMax": int(t("ShippingTimeMax", first)) if t("ShippingTimeMax", first) else None,
        "freeShip": t("FreeShipping", first) == "true",
        "sold": sold, "ageDays": age,
        "seller": t("UserID", seller), "feedback": int(t("FeedbackScore", seller) or 0),
        "positivePct": float(t("PositiveFeedbackPercent", seller) or 0),
        "topRatedSeller": t("TopRatedSeller", seller) == "true",
        "returns": t("ReturnsAcceptedOption", rp), "returnDays": t("ReturnsWithinOption", rp),
        "returnPayer": t("ShippingCostPaidByOption", rp),
        "category": t("CategoryID", t("PrimaryCategory", x) or ""),
        "pictures": len(re.findall("<PictureURL>", x)),
        "specifics": len(re.findall("<NameValueList>", t("ItemSpecifics", x) or "")),
        "variations": len(var), "watchers": int(t("WatchCount", x) or 0) if (t("WatchCount", x) or "").isdigit() else None,
        "title": t("Title", x),
    }


def twins():
    cards = collections.defaultdict(list)
    for line in open(ROOT + "product data/autonomy/tickets.jsonl"):
        try:
            c = json.loads(line)
        except ValueError:
            continue
        if c.get("kind") == "NEW_LISTING" and c.get("type") == "card":
            cards[c.get("key")].append(c)
    pat = re.compile(r"\((\d{12})(?:[^)]*?)?,\s*(\d+) in (\d+) days\)")
    out = []
    for f in sorted(glob.glob(ROOT + "product data/products/*.json")):
        p = json.load(open(f))
        if p.get("status") != "live" or not p.get("ebay", {}).get("itemId"):
            continue
        tw = None
        for c in cards.get(p["key"], []):
            m = pat.search(c.get("summary", ""))
            if m:
                tw = {"id": m.group(1), "soldAtCard": int(m.group(2)), "daysAtCard": int(m.group(3))}
                break
        if not tw:
            m = re.search(r"(?:ebay-|listing |look-alike of the listing |twin )(\d{12})", json.dumps(p.get("evidence", {})))
            if m:
                tw = {"id": m.group(1)}
        out.append({"key": p["key"], "ours": p["ebay"]["itemId"], "twin": tw})
    return out


def main():
    tok = L.mint_access_token()
    rows = twins()
    for i, r in enumerate(rows):
        r["o"] = facts(tok, r["ours"])
        if r["twin"]:
            r["t"] = facts(tok, r["twin"]["id"])
        print(i + 1, r["key"], "ok", flush=True)
    json.dump(rows, open(OUT, "w"), indent=1)


if __name__ == "__main__":
    main()
