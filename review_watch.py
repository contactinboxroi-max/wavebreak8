#!/usr/bin/env python3
"""review_watch.py - Jev reads our suppliers' newest buyer reviews and flags "not as pictured".

Owner "Build all", 2026-11-02. Jev read 12 balaclava reviews in under a second that morning and the
reviews showed a real risk the listing never had: 2 of 9 option-2 buyers with photos got the
moustache face instead of the toothless grin we sell. Nothing read reviews for every product, so a
supplier shipping the wrong thing would only show up as a buyer of ours complaining.

    python review_watch.py            # read every live product's newest reviews, sort the new ones, report
    python review_watch.py report     # the report from what is saved, no reads
    python review_watch.py worries    # sort every saved review by the worry it raises, write buyer_words.json
    python review_watch.py worries report   # that report again, no reads
    python review_watch.py item <aliexpress id>   # a new card's supplier: its buyers' worries, before the copy is written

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

# BUYER WORRIES (owner "Yes research", then "expand the research system wise", 2026-11-03,
# docs/marketing/buyer-words.md): what a future buyer would worry about after reading the review.
WORRIES = {"smaller than expected": "the item is smaller than the buyer expected from the photos or the listing",
           "bigger than expected": "the item is bigger, longer or looser than the buyer expected",
           "fit": "it does not fit the body, wrist, head, car or device it was bought for, or fits only some sizes",
           "color differs": "the color, shade or finish looks different from the photos",
           "not as pictured": "a different item, design, count or part from what was shown or ordered",
           "arrived broken": "broken, damaged, missing parts or not working when it arrived",
           "poor quality": "cheap or flimsy material, or it broke or wore out with use",
           "hard to use": "hard to install, assemble, adjust or understand",
           "power or battery": "battery life, charging or power problems",
           "slow or lost delivery": "late, lost or stuck in transit",
           "no worry": "the buyer is happy, or says nothing that would worry a future buyer"}
W_MIN_N, W_MIN_SHARE = 2, 0.10   # a worry counts for a product at 2 or more reviews and a tenth of its reviews with words
WORDS_OUT = HERE / "product data" / "buyer_words.json"
SIZE = r"\d[\d.,]*\s*(?:to\s*[\d.,]+\s*)?(?:in\b|inch|cm\b|mm\b|\")"
ANSWERED = {   # does the listing's own copy already answer this worry? None = not checked by words
    "smaller than expected": lambda h: bool(re.search(SIZE, h)),
    "bigger than expected": lambda h: bool(re.search(SIZE, h)),
    "fit": lambda h: bool(re.search(SIZE, h)) and bool(re.search(r"fit|measure|wrist|around", h)),
    "color differs": lambda h: "color" in h or "colour" in h,
    "not as pictured": lambda h: "everything that ships is listed above" in h,
    "arrived broken": lambda h: "full refund" in h,
}


def worry_of(client, text):
    import typesafe_sdk as t
    a = client.system_one(state=f"A buyer's review of a product they bought online: {text}",
                          questions={"worry": t.Choice(instructions="What would this review make a future buyer worry about?",
                                                       criteria=WORRIES)}).answers["worry"]
    return a.choice, round(a.confidence, 2)


def sort_worries(rows):
    """Give every review dict with words and no 'worry' yet its worry, in place. Returns how many were sorted."""
    from concurrent.futures import ThreadPoolExecutor
    import typesafe_sdk as t
    c = t.TypeSafeClient()
    todo = [r for r in rows if len((r.get("text") or "").strip()) > 15 and "worry" not in r]

    def one(r):
        try:
            return r, worry_of(c, r["text"])
        except Exception as e:   # unread is not 'no worry'
            return r, ("unread", 0.0)
    with ThreadPoolExecutor(6) as pool:
        for r, (w, conf) in pool.map(one, todo):
            if w != "unread":
                r.update(worry=w, wconf=conf)
    return len(todo)


def worries(sort=True):
    """Sort every saved review's worry, then write product data/buyer_words.json: per live product, the worries
    buyers name, how often, two examples, and whether the listing copy already answers each one."""
    data = load()
    if sort:
        n = sort_worries([r for row in data["products"].values() for r in row["reviews"].values()])
        OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"sorted {n} review(s) by worry")
    copy = {}
    for f in (HERE / "product data" / "products").glob("*.json"):
        d = json.loads(f.read_text(encoding="utf-8"))
        if d.get("status") == "live":
            copy[d["key"]] = re.sub(r"<[^>]+>", " ", (d.get("listing") or {}).get("descriptionHtml") or "").lower()
    out = {}
    for pid, row in data["products"].items():
        if row["key"] not in copy:
            continue
        said = [r for r in row["reviews"].values() if r.get("worry")]
        p = out.setdefault(row["key"], {"reviewsWithWords": 0, "worries": {}})
        p["reviewsWithWords"] += len(said)
        for r in said:
            if r["worry"] in ("no worry",):
                continue
            w = p["worries"].setdefault(r["worry"], {"count": 0, "examples": []})
            w["count"] += 1
            if len(w["examples"]) < 2 and len(r["text"]) > 25:
                w["examples"].append(r["text"][:160])
    for key, p in out.items():
        n = p["reviewsWithWords"]
        keep = {}
        for w, v in sorted(p["worries"].items(), key=lambda x: -x[1]["count"]):
            if v["count"] >= W_MIN_N and n and v["count"] / n >= W_MIN_SHARE:
                check = ANSWERED.get(w)
                keep[w] = dict(v, share=round(v["count"] / n, 2), answered=check(copy[key]) if check else None)
        p["worries"] = keep
    WORDS_OUT.write_text(json.dumps({"_note": "WRITTEN BY review_watch.py worries. Per live product: the worries its supplier's buyers name "
                                     f"(at least {W_MIN_N} reviews and {W_MIN_SHARE:.0%} of those with words), and whether the listing copy "
                                     "answers each (true, false, or null when words cannot tell). docs/marketing/buyer-words.md.",
                                     "products": dict(sorted(out.items()))}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return words_report()


def words_report():
    d = json.loads(WORDS_OUT.read_text(encoding="utf-8"))["products"]
    open_ = [(k, w, v) for k, p in d.items() for w, v in p["worries"].items() if v["answered"] is False]
    print(f"BUYER WORDS  {len(d)} live product(s); {sum(1 for p in d.values() if p['worries'])} with a worry buyers name; "
          f"{len(open_)} worry/listing pair(s) the copy does not answer yet.")
    for k, p in sorted(d.items(), key=lambda x: -sum(v["count"] for v in x[1]["worries"].values())):
        if p["worries"]:
            ws = "; ".join(f"{w} {v['count']}/{p['reviewsWithWords']}{'' if v['answered'] is None else (' answered' if v['answered'] else ' NOT ANSWERED')}"
                           for w, v in p["worries"].items())
            print(f"  {k}: {ws}")
    return 10 if open_ else 0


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
    rc = report(data)
    print()
    worries()   # the weekly run keeps buyer_words.json fresh (owner, 2026-11-03)
    return rc


def item(pid):
    """A product not listed yet (a new card): its supplier's buyer reviews, sorted by worry, so the
    listing copy can answer the worries before it goes live (docs/feedback-batch.md step 7)."""
    from supplier_audit import canon
    got = feed(canon(pid))
    if got is None:
        print(f"The review feed did not answer for {pid}: a failed read, not 'no worries'.")
        return 1
    sort_worries(got)
    said = [r for r in got if r.get("worry")]
    count = {}
    for r in said:
        count.setdefault(r["worry"], []).append(r["text"])
    print(f"BUYER WORRIES  item {pid}: {len(got)} reviews, {len(said)} with words")
    for w, texts in sorted(count.items(), key=lambda x: -len(x[1])):
        if w != "no worry":
            flag = "  ANSWER IT" if len(texts) >= W_MIN_N and len(texts) / max(len(said), 1) >= W_MIN_SHARE else ""
            print(f"  {w}: {len(texts)}{flag}   e.g. {texts[0][:120]}")
    return 0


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
    cmd = sys.argv[1:3]
    if cmd == ["worries", "report"]:
        sys.exit(words_report())
    if cmd[:1] == ["worries"]:
        sys.exit(worries())
    if cmd[:1] == ["item"]:
        sys.exit(item(cmd[1]))
    sys.exit(report() if cmd[:1] == ["report"] else run())
