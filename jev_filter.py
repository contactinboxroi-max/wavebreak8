#!/usr/bin/env python3
"""jev_filter.py - Jev as a SECOND OPINION on ctr_scout's junk-title filter. It does not
decide anything. The keyword filter still picks the rows; this logs where the two disagree.

WHY IT IS NOT THE DECIDER, AND THIS IS A MEASURED VERDICT RATHER THAN CAUTION FOR ITS OWN
SAKE. Three win conditions were written down before any labels existed (see jev_score.py).
Jev passed all three on the first 110 labelled rows, then was re-scored on 55 rows from six
lanes it had never seen, and **failed condition 3**: the lane median it produced was closer to
the owner's on 2 lanes, further on 2, tied on 2, where the bar was "closer in most". It
carried conditions 1 and 2 out of sample (71% of disputed rows against the keyword filter's
29%, p=0.0083; confidence gap +0.425). The preregistered rule was all three or nothing, so it
did not graduate, and the rule is worth more than the result.

THE LANE IT LOST IS THE WHOLE LESSON AND IT IS NOT A BUG IN JEV. On `pool accessories set`
Jev went 3 of 11 while the keyword filter went 8 of 11, because the query dragged in BILLIARDS
gear (pool tables, cue sets, ball sets) and Jev kept it. Read literally, that is a correct
reading of the English: "pool accessories" really can mean billiards. The keyword filter beat
it because a human had written `must_not: ("billiard", "cue", "table")`, which encodes
something Jev cannot infer from a query string, namely that THIS store sells swimming gear.
**So the two filters are not rivals doing the same job.** The keyword lists carry store
context and disambiguate the query; Jev carries open-ended judgment inside whatever set that
leaves. That reading is a HYPOTHESIS from one lane, not a finding, and the honest way to test
it is a fresh labelled lane, never another re-tune against the rows that produced it.

WHAT IT IS FOR. The owner chose "keep the keyword filter, replace it gradually and
accordingly". This is the gradual part: every scan writes the rows the two filters disagree
about to an append-only log, so the evidence accumulates at zero labelling cost and a later
session can score a real sample instead of re-deriving the question. Disagreements are the
only rows worth keeping; agreement is not information.

LOW CONFIDENCE IS REPORTED, NEVER ACTED ON. Across both labelled runs, Jev's mistakes sit at
much lower confidence than its correct answers (0.49 vs 0.81 in-sample, 0.33 vs 0.75 out), and
on the billiards lane 6 of its 8 errors were below 0.50. So the count of shaky rows says how
much of a lane reading rests on guesses. It does not drop them: dropping about a fifth of a
lane would shrink the lane-size figure, which is a number this repo reads for its own sake.

ROUTED SINCE 2026-09-22, AND JEV IS STILL FIRST. `second_opinion` goes through
`route.choose`, which tries Jev, then an OpenRouter free model, then a cheap paid one. Jev
leads because it is the only rung MEASURED on this exact job; the fallbacks exist so the
disagreement log keeps accumulating when Jev is unreachable, which used to mean the second
opinion was simply skipped. EVERY LOGGED ROW NOW CARRIES `provider`. Do not score a sample
without grouping on it: rows from a free model are not evidence about Jev, and pooling them
would answer a different question than the one jev_score.py asks.

FIVE SCRIPTS CALL IT SINCE 2026-09-23, AND EVERY ROW CARRIES `source`. ctr_scout.py was the
only caller until then. sold_scout.py was added first and had to pass a bar set BEFORE the run:
replayed over the 333 saved Terapeak rows in `sold_scout.json` (all already KEPT by the keyword
filter), Jev returned a verdict for every distinct title on all 10 lanes and flagged 26 as junk,
of which 23 were judged off-lane by hand (bar was half). The 3 misses sat at 0.03, 0.06 and 0.34
confidence, the same low-confidence shape as before. The case that justified it: on "waterproof
phone pouch", 15 of 40 kept sold rows were bike bags, fanny packs and armbands that genuinely say
"waterproof", "phone" and "pouch", and dropping them moved the median $8.79 -> $7.49. No keyword
list catches that. competitor_scout.py, lane_screen.py, lane_deep.py and appearance_audit.py
followed. `lane_spec_diff.py` is left out ON PURPOSE: it compares two keyword spec sets and has to
hold the filter constant. Rows logged before 2026-09-23 carry no `source`; they are all
ctr_scout. Group on `source` AND `provider` before scoring: the scripts search different shelves
(docs/lane-spec-drift.md), so pooling them answers a different question.

INERT WITHOUT EITHER HALF. No `TYPESAFE_API_KEY` or no `typesafe-sdk` and Jev's own path here
returns None, silently. `typesafe-sdk` is deliberately NOT in requirements.txt and must not
become a dependency of this repo, because Jev failed one of its three bars and a lane scan has
to work identically without it. It is installed best-effort by `.claude/hooks/session-start.sh`
step 4, only when the key is set, in a branch that can never fail the hook. So it is normally
present without anyone doing anything, and its absence is still a normal skip rather than a
fault.

QUESTION V3, 2026-09-28 (owner: "Update Jev's instructions"), AFTER ROUND 4 FAILED. Two parts of
the question described the store as it WAS. The junk examples named "decorations", written when
every lane was water sports gear, and Jev then dropped 25 of 40 wind chime rows, including the
exact item searched. And it was never told what the store sells at all, which the in-sample
diagnostic in `product data/jev_eval/claude_labeler_test.md` found cost it most of its gap to
Claude. V3 removes "decorations" and passes `store()`, the titles in `listings.json`, read on
every call. A TYPED store sentence is not an option: the one round 4 froze still said water
sports gear, and the store had moved on. V3 is UNTESTED on fresh lanes; a round scored with
`jev_score.py` decides whether it counts. Its one in-sample run is in `docs/jev.md`. Every logged row carries `question`; rows without it
were asked the V2 question with no store, so never pool the two.

COSTS ABOUT A CENT PER FULL SCAN. Jev bills input tokens only, $0.042/Mtok, and batching 10
titles per call measures ~174 input tokens per title. `ctr_scout.py --all` is 16 lanes of up
to 100 rows, so roughly 280k tokens. V3's store list adds about 2,400 characters to each call of
10, estimated from its length, not metered.
"""
import json
import os
from datetime import datetime, timezone
from pathlib import Path

LOG = Path(__file__).with_name("product data") / "jev_eval" / "second_opinion.jsonl"
BATCH = 10
SHAKY = 0.50   # below this, Jev's own answer is flagged rather than trusted.
QUESTION = "v3"  # logged on every row; change it whenever CRITERIA, store() or the wording changes.

CRITERIA = {
    "keep": "A shopper running this exact search could plausibly buy this instead of, or "
            "alongside, the products this lane sells. Parts, accessories, spares and add-ons "
            "FOR the item named in the query DO count as in lane.",
    "junk": "A different product the query dragged in: another category entirely (clothing, "
            "jewellery, food), gear for an unrelated activity, or a listing "
            "connected to the query by nothing but a shared word.",
}


def store():
    """The store's listing titles, read from the registry each call so it cannot go stale."""
    reg = json.loads(Path(__file__).with_name("listings.json").read_text(encoding="utf-8"))
    return [x["title"] for x in reg["listings"]]


def _client():
    """The SDK and the key, or None. Absence is a normal skip, never an error."""
    if not os.environ.get("TYPESAFE_API_KEY"):
        return None
    try:
        from typesafe_sdk import TypeSafeClient
        return TypeSafeClient()
    except Exception:
        return None


def classify(lane, query, titles):
    """{title: (choice, confidence)} for a list of titles, or None if the pilot cannot run.

    Jev is given the QUERY and nothing else, deliberately: the keyword filter's must/must_not
    lists are the hand-authored half, and feeding them in would make the comparison circular.
    The billiards result above is what that costs, and measuring the cost is the point.
    """
    client = _client()
    if client is None:
        return None
    try:
        from typesafe_sdk import Choice
        sells = store()
        out = {}
        for i in range(0, len(titles), BATCH):
            chunk = titles[i:i + BATCH]
            keys = {f"t{j}": t for j, t in enumerate(chunk)}
            resp = client.system_one(
                state={"lane": lane, "search_query": query, "store_listings": sells,
                       "titles": keys},
                questions={
                    k: Choice(
                        instructions=(
                            f"A shopper searched eBay for '{query}'. Is the listing at key "
                            f"{k} a genuine competitor in that lane, or adjacent junk the "
                            f"keyword query dragged in? Judge only the title at that key. "
                            f"The store running this search is the eBay store whose current "
                            f"listings are under store_listings."
                        ),
                        criteria=CRITERIA,
                    )
                    for k in keys
                },
            )
            for k, t in keys.items():
                a = resp.answers[k]
                out[t] = (a.choice, a.confidence)
        return out
    except Exception:
        return None


def second_opinion(lane, query, rows, kw_keep, source="ctr_scout"):
    """Compare Jev against the keyword verdict. Returns a summary dict, or None on a skip.

    `rows` are search() rows; `kw_keep` maps title -> bool, the verdict that actually decides.
    Both maps key on TITLE, so duplicate titles in one lane collapse and the printed count can
    sit below the fetched count. That is a summary, not the filter, so it is left alone.
    Nothing here is returned to the caller as a decision, and the caller must not treat it as
    one: this function's entire output is a printed summary and an append to the log.
    """
    import route
    verdicts, provider = route.choose(lane, query, [r["title"] for r in rows])
    if verdicts is None:
        return None
    disagree, shaky, seen = [], 0, set()
    for r in rows:
        # One count per TITLE, because `n` below is per title. Counting per row let a
        # duplicated title count twice, and family-bundle printed "agrees on -7/88"
        # on 2026-09-23 (100 rows, 88 titles, 95 row-level disputes).
        if r["title"] in seen:
            continue
        seen.add(r["title"])
        v = verdicts.get(r["title"])
        if v is None:
            continue
        choice, conf = v
        if conf < SHAKY:
            shaky += 1
        if (choice == "keep") != bool(kw_keep.get(r["title"])):
            disagree.append({
                "ts": datetime.now(timezone.utc).isoformat(), "lane": lane, "query": query,
                "title": r["title"], "price_total": r.get("total"),
                "keyword": "keep" if kw_keep.get(r["title"]) else "junk",
                "jev": choice, "jev_confidence": conf, "provider": provider,
                "source": source, "question": QUESTION,
            })
    _append(disagree)
    return {"n": len(verdicts), "disagree": len(disagree), "shaky": shaky, "provider": provider,
            "source": source, "jev_keep": sum(1 for c, _ in verdicts.values() if c == "keep")}


def safe_second_opinion(lane, query, rows, kw_keep, source):
    """second_opinion() that can never break the scan it rides on. The scans it was added to
    are slow to redo (sold_scout drives a signed-in browser), so a logged second opinion is not
    worth losing one over. A failure prints and returns None, same as a skip."""
    try:
        return second_opinion(lane, query, rows, kw_keep, source=source)
    except Exception as e:
        print(f"  second opinion skipped ({type(e).__name__}); the scan is unaffected")
        return None


def _append(rows):
    """Append-only, and never able to break the scan it is riding along with."""
    if not rows:
        return
    try:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
    except OSError:
        pass


def line(summary):
    """One printed line for a scan, or None when there is nothing to say."""
    if not summary or not summary["n"]:
        return None
    s = summary
    return (f"SECOND OPINION ({s.get('provider') or '?'}, logged not applied): agrees on "
            f"{s['n'] - s['disagree']}/{s['n']}, disputes {s['disagree']}, "
            f"{s['shaky']} rows under {SHAKY:.2f} confidence")
