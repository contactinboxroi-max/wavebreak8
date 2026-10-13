#!/usr/bin/env python3
"""shortlist.py - the weekly product shortlist (docs/sourcing-system.md, steps 1 to 5).

READ-ONLY. It lists nothing, prices nothing, buys nothing. It writes a report; the owner picks.

PER LANE in `product data/lanes_catalog.json` (grow that file to widen the search):
  1. eBay asking price: one search, lane title filter, median (wide_screen.asking's method).
  2. CJ US stock: cj_screen.screen_lane (one-word search, routed lane match, per-variant US
     stock, US-to-US freight). Candidates must make a profit at the asking median x SLACK.
  3. AS-IS MATCH, ROUTED. The hand check of 2026-09-23 (a candy-cane stake light is not a path
     light, a 28x39 in throw is not a 50x60 in one) is automated here: `route.ask("bulk")` turns
     the CJ title plus the option being costed into the eBay search for THAT product, with 1 to 3
     words a matching eBay title must contain. The `check` rejects any answer whose must-words
     are not in the supplier's own title and option, so a model cannot invent a pack size.
  4. eBay sales read of that search (lane_deep.read_lane, n=30), then the pre-registered rule
     (wide_screen.judge): 20% at the typical sold price with 5+ selling listings, profit at the
     top seller's price, in season, 20+ US units.
  5. Report: `product data/shortlist/<date>.md` (plain words) and `.json`. It marks which
     passes are NEW against every earlier report, and counts the runs in a row with none, for
     the stop rule (4 runs with nothing new: stop adding lanes and re-read the definition).

WHAT IT CANNOT DO, AND SAYS SO IN THE REPORT: judge photos, quality or a design-owner (VeRO)
risk; see whether a supplier's price is a one-off promo; guarantee the as-is search found the
same product rather than a near one. Every pass is a CANDIDATE for the owner, never a decision.

    python shortlist.py                        # full weekly run
    python shortlist.py --lanes retractable-leash beanie
    python shortlist.py --max-asis 60          # cap on eBay as-is reads (each is ~31 calls)
"""
import argparse
import datetime as dt
import email.utils
import json
import re
import statistics as st
from pathlib import Path

import requests

import charter
import cj_screen as C
import competitor_scout as CS
import lane_deep as LD
import lane_screen as LS
import list as L
import route
import wide_screen as W

HERE = Path(__file__).parent
CATALOG = HERE / "product data" / "lanes_catalog.json"
OUT_DIR = HERE / "product data" / "shortlist"
SLACK = W.STAGE_B_SLACK
PER_LANE = 3          # as-is reads per lane, cheapest distinct products first
STOP_AFTER = 4        # runs in a row with no new pass (docs/sourcing-system.md section 6)
CARD_AD_LOW = 0.02    # the lowest ad a new card goes at (owner "go 12%", 2026-10-13: 12% where it nets the floor, else 2%)
COLOURS = {"black", "white", "blue", "red", "green", "pink", "grey", "gray", "brown", "purple",
           "yellow", "orange", "beige", "silver", "gold", "navy", "multicolor", "khaki"}


def today():
    """The date from eBay's HTTP Date header: the container clock has lied (CLAUDE.md)."""
    try:
        h = requests.head("https://api.ebay.com", timeout=15).headers["Date"]
        return email.utils.parsedate_to_datetime(h).date().isoformat(), "http"
    except Exception:
        return dt.date.today().isoformat(), "container clock (UNVERIFIED)"


def lane_spec(row):
    return dict(q=row["q"], cat=None, kw=row["kw"], must=[tuple(row["must"])],
                must_not=tuple(row["must_not"]), season=row["season"])


def asking(tok, s):
    total, rows = CS.search(tok, q=s["q"], limit=100)
    kept = [r for r in rows if CS.keep(r["title"], s["must"], s["must_not"])]
    return total, (round(st.median(r["price"] for r in kept), 2) if kept else None)


def asis_query(title, option):
    """(query, must) for the eBay search that describes THIS supplier product, or None."""
    text = f"{title} {option or ''}".lower()
    prompt = (
        "A supplier sells this product. Write the eBay search a shopper would type to find the "
        "SAME product: same type, same size or pack count if the text states one. 3 to 8 words. "
        "Leave out colour, brand and sales words (soft, premium, new).\n"
        "Also give 1 to 3 SHORT product-type words (1 or 2 words each, e.g. \"leash\", \"throw "
        "blanket\") that EVERY matching eBay title must contain, copied from the product text "
        "below. No colours, no adjectives, no sizes.\n"
        'Reply with ONLY JSON: {"query": "...", "must": ["...", "..."]}\n\n'
        f"Product: {title}\nOption being sold: {option or 'n/a'}")

    def parse(t):
        try:
            d = json.loads(t[t.index("{"):t.rindex("}") + 1])
            q, must = d["query"].strip(), [m.strip().lower() for m in d["must"] if m.strip()]
        except (ValueError, KeyError, TypeError, AttributeError):
            return None
        if not 2 <= len(q.split()) <= 10 or not 1 <= len(must) <= 3:
            return None
        if not all(m in text for m in must):
            return None                       # an invented must-word is a failed answer
        # Measured on the first test run 2026-09-23: the model copied "blue" and "automatic
        # retractable dog leash" as must-words, eBay titles rarely carry either, and the leash
        # read a $9.73 typical price against $19.59 by hand. So must-words are short and plain.
        if any(len(m.split()) > 2 or m in COLOURS for m in must):
            return None
        return q, must

    reply, _ = route.ask("bulk", prompt, check=lambda t: parse(t) is not None, json_mode=True)
    return parse(reply) if reply else None


def earlier_passes():
    """pid -> first report date, and the list of earlier reports (oldest first)."""
    seen, runs = {}, []
    for f in sorted(OUT_DIR.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        runs.append(d)
        for p in d.get("passes", []):
            seen.setdefault(p["pid"], d["date"])
    return seen, runs


def run(lanes, max_asis):
    fvf_pct, fvf_fixed = L.fees_model()
    etok, cj = CS.token(), C.CJ(C.token())
    rows, asis_cache, asis_used = [], {}, 0
    for key, row in lanes.items():
        s = lane_spec(row)
        rec = dict(lane=key, season=s["season"])
        total, ask = asking(etok, s)
        rec.update(active=total, askMedian=ask)
        if not ask:
            rows.append(dict(rec, stage="no eBay listings")); continue
        C.SELLS[key] = f"a {s['q']}"
        try:
            b = C.screen_lane(cj, key, s, ask * SLACK, fvf_pct, fvf_fixed)
        except RuntimeError as e:
            rows.append(dict(rec, stage=f"CJ error: {e}")); continue
        gate = LS.price_gate(ask * SLACK, fvf_pct, fvf_fixed)[0]
        cands, titles = [], set()
        for r in sorted((r for r in b["reads"] if "landed" in r and r["landed"] < gate),
                        key=lambda r: r["landed"]):
            if r["title"].lower() not in titles:          # the same product listed twice
                titles.add(r["title"].lower()); cands.append(r)
        rec.update(cjOnTopic=b["onTopic"], candidates=len(cands))
        judged = []
        for c in cands[:PER_LANE]:
            if asis_used >= max_asis:
                judged.append(dict(pid=c["pid"], title=c["title"], stage="skipped: as-is cap")); continue
            qm = asis_query(c["title"], c.get("variant"))
            if not qm:
                judged.append(dict(pid=c["pid"], title=c["title"], stage="no valid as-is search")); continue
            q, must = qm
            if q not in asis_cache:
                k = "asis:" + re.sub(r"\W+", "-", q.lower())[:60]
                LD.CANDIDATES[k] = dict(q=q, cat=None, must=[(m,) for m in must], must_not=())
                asis_cache[q] = LD.read_lane(etok, k, 30, use_jev=False)
                asis_used += 1
            read = asis_cache[q]
            j = W.judge(read, c, fvf_pct, fvf_fixed, s["season"])
            top = read["top"][0] if read["top"] else {}
            judged.append(dict(pid=c["pid"], title=c["title"], option=c.get("variant"),
                               asisQuery=q, asisMust=must, days=c.get("days"),
                               topSeller=top.get("title"), **j))
        rec["judged"] = judged
        rows.append(rec)
        best = [j for j in judged if "tests" in j]
        print(f"{key:24s} ask {ask:6.2f}  cands {len(cands):2d}  "
              f"pass {sum(j['pass'] for j in best)}  as-is used {asis_used}")
    return rows


def near_miss(j):
    return "tests" in j and not j["pass"] and sum(not ok for ok in j["tests"].values()) == 1


def clears_new_floor(j):
    """Fails ONLY the pre-registered 20% test, yet makes the owner's new-product floor
    (new_product_min_net_usd, $3.00 since 2026-10-13) at the lowest card ad. A feedback-product candidate, not a pass:
    the 20% rule stays the rule for this shortlist."""
    if "tests" not in j or j["pass"] or not j.get("typical"):
        return False
    failed = [t for t, ok in j["tests"].items() if not ok]
    return (failed == ["20% at typical"] and
            charter.new_product_net(j["typical"], j["landed"], CARD_AD_LOW) >= charter.limit("new_product_min_net_usd"))


def report(date, date_src, rows, seen, runs):
    passes = [dict(lane=r["lane"], **j) for r in rows for j in r.get("judged", []) if j.get("pass")]
    for p in passes:
        p["firstSeen"] = seen.get(p["pid"], date)
        p["new"] = p["pid"] not in seen
    new = [p for p in passes if p["new"]]
    dry = 0
    for d in reversed(runs):
        if d.get("newPasses", 0):
            break
        dry += 1
    dry = 0 if new else dry + 1
    misses = [dict(lane=r["lane"], **j) for r in rows for j in r.get("judged", []) if near_miss(j)]
    feedback = [m for m in misses if clears_new_floor(m)]
    doc = dict(date=date, dateSource=date_src, lanes=len(rows), passes=passes, newPasses=len(new),
               runsWithoutNew=dry, nearMisses=misses, newProductFloor=feedback, rows=rows)

    def line(p):
        return (f"- **{p['title'][:70]}** ({p['lane']})  \n"
                f"  Option: {p.get('option')}. Costs us ${p['landed']} delivered, "
                f"{p['usUnits']} in US stock, {p.get('days')} days.  \n"
                f"  eBay, searched as \"{p['asisQuery']}\": typical sold price ${p['typical']} "
                f"({p['nSelling']} of 30 listings sell), profit {p['marginTypical']}%. "
                f"Top seller ${p['leader']}, profit there ${p['netLeader']}.  \n"
                f"  Top seller's listing: {(p.get('topSeller') or '')[:70]}.  \n"
                f"  CJ product {p['pid']}. {'NEW this week.' if p['new'] else 'First seen ' + p['firstSeen'] + '.'}")

    md = [f"# Weekly shortlist, {date}", "",
          f"**{len(passes)} product(s) pass all four tests; {len(new)} are new this week.** "
          f"{len(rows)} product types checked.", ""]
    if dry >= STOP_AFTER:
        md += [f"**STOP RULE REACHED: {dry} runs in a row with nothing new.** "
               "Stop adding lanes and re-read docs/sourcing-system.md.", ""]
    else:
        md += [f"Runs in a row with nothing new: {dry} (the stop rule is {STOP_AFTER}).", ""]
    md += ["## Passes (you pick; nothing is listed automatically)", ""]
    md += [line(p) for p in sorted(passes, key=lambda p: (not p["new"], -p["marginTypical"]))] or ["None."]
    md += ["", "## Near misses (failed exactly one test)", ""]
    md += [f"- {m['title'][:60]} ({m['lane']}): failed "
           f"{', '.join(t for t, ok in m['tests'].items() if not ok)}" for m in misses] or ["None."]
    floor, ad = charter.limit("new_product_min_net_usd"), CARD_AD_LOW
    md += ["", f"## Fail 20% but make ${floor:.2f} a sale at a {ad:.0%} ad (feedback-product candidates)", ""]
    md += [f"- {m['title'][:60]} ({m['lane']}): typical ${m['typical']}, landed ${m['landed']}, "
           f"${charter.new_product_net(m['typical'], m['landed'], ad):.2f} a sale" for m in feedback] or ["None."]
    md += ["", "## What this report cannot tell you", "",
           "- Whether the product looks good, is well made, or copies someone's design (a takedown risk).",
           "- Whether the supplier's price is a one-off deal. The first real order is the test (owner decision, 2026-09-23).",
           "- Whether the eBay search found exactly the same product or a close one. Read the top seller's title.",
           f"- Date source: {date_src}."]
    return doc, "\n".join(md) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lanes", nargs="*")
    ap.add_argument("--max-asis", type=int, default=120)
    ap.add_argument("--out", help="write here instead of product data/shortlist/<date>")
    a = ap.parse_args()
    cat = json.loads(CATALOG.read_text(encoding="utf-8"))["lanes"]
    lanes = {k: v for k, v in cat.items() if not v.get("exclude") and (not a.lanes or k in a.lanes)}
    date, src = today()
    seen, runs = earlier_passes()
    rows = run(lanes, a.max_asis)
    doc, md = report(date, src, rows, seen, runs)
    base = Path(a.out) if a.out else OUT_DIR / date
    base.parent.mkdir(parents=True, exist_ok=True)
    base.with_suffix(".json").write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    base.with_suffix(".md").write_text(md, encoding="utf-8")
    print(f"\n{len(doc['passes'])} pass, {doc['newPasses']} new. Report: {base.with_suffix('.md')}")


def selftest():
    tests = {"20% at typical": False, "profit at leader": True, "in season": True, "20+ US units": True}
    j = dict(tests=tests, typical=12.99, landed=5.93)
    for label, cond in (
            ("a 20%-only miss that nets $3.37 at 2% (worst-case tax) is a feedback candidate", clears_new_floor(dict(j, **{"pass": False}))),
            ("the same product at a $7.50 landed is not", not clears_new_floor(dict(j, landed=7.50, **{"pass": False}))),
            ("a product failing another test too is not",
             not clears_new_floor(dict(j, tests=dict(tests, **{"in season": False}), **{"pass": False})))):
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        if not cond:
            return 1
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(selftest()) if "--selftest" in sys.argv else main()
