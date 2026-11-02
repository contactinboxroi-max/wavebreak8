#!/usr/bin/env python3
"""review_watch.py - Jev reads our suppliers' newest buyer reviews and flags "not as pictured".

Owner "Build all", 2026-11-02. Jev read 12 balaclava reviews in under a second that morning and the
reviews showed a real risk the listing never had: 2 of 9 option-2 buyers with photos got the
moustache face instead of the toothless grin we sell. Nothing read reviews for every product, so a
supplier shipping the wrong thing would only show up as a buyer of ours complaining.

    python review_watch.py            # read every live product's newest reviews, sort the new ones, report
    python review_watch.py report     # the report from what is saved, no reads

Each live product file's parts are read through the supplier's review feed (newest 100 reviews, any
kind). Jev sorts each review's text it has not seen into one of KINDS. Saved per review in
product data/review_watch.json, so a weekly run only sends the new ones. A product is FLAGGED when,
in the last 90 days, 2 or more reviews read "not as pictured", or they are a fifth or more of the
reviews that said anything. Flagged products print the review text, the option the buyer bought,
and the date: whether it is our option is for a person to read, since a review's option label and
ours are often worded differently.
"""
import datetime as dt
import json
import re
import sys
import time
from pathlib import Path

import requests

HERE = Path(__file__).parent
OUT = HERE / "product data" / "review_watch.json"
UA = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
KINDS = {"as pictured": "the item arrived as shown or described, or the buyer is simply happy with it",
         "not as pictured": "a different item, design, colour, size, count or face from what was shown or ordered",
         "quality problem": "the right item, but broken, poorly made or not working",
         "shipping problem": "late, lost, damaged in transit, or the parcel was empty",
         "nothing useful": "no information about the item, such as only a star or a greeting"}
DAYS, MIN_N, MIN_SHARE = 90, 2, 0.20


def feed(pid, pages=2):
    """The newest reviews of one supplier product, any kind, or None when the feed did not answer."""
    out = []
    for page in range(1, pages + 1):
        data = None
        for attempt in range(3):
            try:
                r = requests.get("https://feedback.aliexpress.com/pc/searchEvaluation.do", headers=UA, timeout=40,
                                 params={"productId": pid, "lang": "en_US", "country": "US", "page": page,
                                         "pageSize": 50, "filter": "all", "sort": "complex_default"})
                data = r.json().get("data") or {}
            except Exception:   # an empty or broken answer: a retry usually reads it
                data = None
            if data and data.get("evaViewList") is not None:
                break
            time.sleep(4 * (attempt + 1))
        if not data or data.get("evaViewList") is None:
            return out or None
        for e in data["evaViewList"]:
            text = (e.get("buyerTranslationFeedback") or e.get("buyerFeedback") or "").strip()
            out.append({"id": e.get("evaluationIdStr") or str(e.get("evaluationId")), "date": e.get("evalDate"),
                        "stars": (e.get("buyerEval") or 0) // 20, "option": e.get("skuInfo"),
                        "country": e.get("buyerCountry"), "text": text[:400]})
        if page >= (data.get("totalPage") or 0):
            break
        time.sleep(1)
    return out


def sort_text(client, text):
    import typesafe_sdk as t
    a = client.system_one(state=f"A buyer's review of a product they bought online: {text}",
                          questions={"kind": t.Choice(instructions="What does this review say about the item?",
                                                      criteria=KINDS)}).answers["kind"]
    return a.choice, round(a.confidence, 2)


def parts():
    """(key, title, canonical supplier id) for every part of every live product file."""
    from supplier_audit import canon
    for f in sorted((HERE / "product data" / "products").glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        if d.get("status") != "live":
            continue
        prts = list(d.get("parts") or []) + [p for o in (d.get("variants") or {}).get("options", []) for p in o.get("parts") or []]
        for p in prts:
            m = re.search(r"/item/(\d+)", p.get("supplierUrl") or "")
            if m:
                yield d["key"], (d.get("listing") or {}).get("title", d["key"]), canon(m.group(1))


def load():
    return json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"products": {}}


def run():
    from concurrent.futures import ThreadPoolExecutor
    import clock
    import typesafe_sdk as t
    c = t.TypeSafeClient()
    data, today = load(), clock.today_str()[0]
    seen, failed = set(), []
    for key, title, pid in parts():
        if pid in seen:
            continue
        seen.add(pid)
        got = feed(pid)
        row = data["products"].setdefault(pid, {"key": key, "title": title, "reviews": {}})
        row["key"], row["title"] = key, title
        if got is None:
            failed.append(key)
            row["lastFeed"] = f"no answer {today}"
            continue
        row["lastFeed"] = today
        new = [r for r in got if r["id"] not in row["reviews"]]
        for r in new:
            row["reviews"][r["id"]] = {k: r[k] for k in ("date", "stars", "option", "country", "text")}
        todo = [r for r in new if r["text"]]

        def one(r):
            try:
                return r["id"], sort_text(c, r["text"])
            except Exception as e:   # unread is not 'as pictured'
                return r["id"], ("unread", str(e)[:60])
        with ThreadPoolExecutor(4) as pool:
            for rid, (kind, conf) in pool.map(one, todo):
                row["reviews"][rid].update(kind=kind, confidence=conf)
        print(f"  {key}: {len(got)} reviews read, {len(new)} new, {len(todo)} sorted", flush=True)
        OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        time.sleep(1)
    if failed:
        print(f"\nThe review feed did not answer for {len(failed)}: {', '.join(failed)} (a failed read, not 'no problems')")
    return report(data)


def report(data=None):
    import clock
    data = data or load()
    today = clock.today()[0]
    flagged = []
    for pid, row in data["products"].items():
        recent = []
        for r in row["reviews"].values():
            try:
                d = dt.datetime.strptime(r.get("date") or "", "%d %b %Y").date()
            except ValueError:
                continue
            if (today - d).days <= DAYS and r.get("kind") not in (None, "nothing useful", "unread"):
                recent.append(r)
        bad = [r for r in recent if r["kind"] == "not as pictured"]
        if len(bad) >= MIN_N or (bad and len(bad) / len(recent) >= MIN_SHARE):
            flagged.append((row, bad, recent))
    print(f"REVIEW WATCH  {len(data['products'])} supplier product(s) read; last {DAYS} days, a product is flagged at "
          f"{MIN_N} or more 'not as pictured' reviews or a {MIN_SHARE:.0%} share. Flagged: {len(flagged)}.")
    for row, bad, recent in sorted(flagged, key=lambda x: -len(x[1])):
        print(f"\n  {row['key']}: {len(bad)} of {len(recent)} recent reviews say not as pictured")
        for r in bad[:4]:
            print(f"    {r['date']}  {r['stars']} stars  option {r.get('option') or '?'}: {r['text'][:160]}")
    return 10 if flagged else 0


if __name__ == "__main__":
    sys.exit(report() if sys.argv[1:2] == ["report"] else run())
