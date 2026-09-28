#!/usr/bin/env python3
"""jev_label_sheet.py - build the ANSWER KEY the Jev pilot needs before it can be scored.

WHY THIS EXISTS. jev_shadow.py pilots Jev against verify.py's promoted-bid FLAKY call, an
event that fires a handful of times a year. A log that gains one line a quarter can never be
read, which is the same thin-base mistake the promoted-bid A/B already paid for. The
junk-title filter in ctr_scout.py is the opposite: one scan makes hundreds of judgment calls,
it is currently keyword rules, and CLAUDE.md already records that a contaminated median looks
perfectly plausible (113 of 178 rows junk on the 2026-08-03 scout, median surviving "purely by
luck"). So that is where a second opinion is worth testing.

WHAT IT DOES. Runs BOTH filters over a few lanes, then writes two files:
  - the SHEET: titles only, shuffled, no verdicts, for the owner to label by hand.
  - the KEY:   what each filter actually said, held back so labelling stays blind.

THE OWNER MUST LABEL IT, NOT CLAUDE, AND THAT IS THE WHOLE POINT. Scoring Jev against labels
an LLM wrote measures whether two models agree, not whether either is right. There is no
oracle for "is this row in our competitive set", so owner judgment IS the ground truth.
Labelling blind matters for the same reason: seeing a filter's answer first anchors the label
to it, and an anchored key scores the filter against itself.

ONLY THE ROWS THAT MATTER ARE SENT FOR LABELLING. Every row where the two filters DISAGREE
(that is where the winner is decided) plus a random sample of rows where they AGREE (to catch
the case where both are wrong the same way). Labelling all 300 rows would be mostly wasted
effort on rows nobody disputes.

THE THIRD LABEL IS NOT A COP-OUT. "unclear" exists because some rows genuinely are (a cruise
door-decoration set is an arguable member of a cruise-accessory lane). Forcing a binary on a
real coin flip manufactures a right answer and then scores against it. Unclear rows are
excluded from the accuracy count and used instead to check that Jev's CONFIDENCE drops where
a human hesitates, which is the one thing a keyword filter structurally cannot do.

COSTS ABOUT A FIFTH OF A CENT. Jev bills input tokens only, at $0.042/Mtok (docs.typesafe.ai
/models, read 2026-09-21), and batching 10 titles per call measured 174 input tokens per
title against 421 sent one at a time.

REQUIRES `pip install typesafe-sdk` and TYPESAFE_API_KEY, same as jev_shadow.py. Deliberately
NOT in requirements.txt: this is pilot tooling, not a load-bearing dependency.

READ-ONLY against eBay (Browse search, an application token) and against this repo. It writes
only under `product data/jev_eval/`. It changes no listing, no price and no registry.
"""
import argparse
import hashlib
import json
import random
from pathlib import Path

import ctr_scout as CS
import lane_screen as LS

OUT = Path(__file__).with_name("product data") / "jev_eval"

# VAGUE LANES, AUTHORED HERE, NOT FROM THE REGISTRIES. These are the query shape CLAUDE.md
# documents as junk-flooded: on the 2026-08-03 scout `swim training kit` pulled gym tracksuits
# and kids float vests and `sup accessories set` pulled billiard aiming trainers, 113 of 178
# rows junk. No lane spec exists for them, so the must/must_not below are hand-authored as a
# scout would write them on first pass. THAT IS THE HONEST WEAKNESS OF THE KEYWORD ARM HERE
# and it is also the real comparison: on a lane nobody has authored yet, a first-pass keyword
# list is exactly what the keyword filter IS. Jev is given only the query, never these lists.
PROBE = {
    "swim-training-kit": {
        "q": "swim training kit", "cat": None,
        "must": [("swim", "goggle", "kickboard", "paddle", "pull buoy", "fin")],
        "must_not": ("tracksuit", "shoe", "vest kids", "watch"),
    },
    "sup-accessories-set": {
        "q": "sup accessories set", "cat": None,
        "must": [("sup", "paddle board", "paddleboard", "kayak")],
        "must_not": ("billiard", "pool cue", "aiming"),
    },
    # Confirmation-set probes. Same authoring standard as the two above: a scout's honest
    # first pass, written WITHOUT looking at what either filter says about these rows.
    "beach-accessories-set": {
        "q": "beach accessories set", "cat": None,
        "must": [("beach", "sand", "umbrella", "towel", "cooler")],
        "must_not": ("bikini", "swimsuit", "dress", "sandal"),
    },
    "tackle-accessories-kit": {
        "q": "fishing tackle accessories kit", "cat": None,
        "must": [("tackle", "fishing", "lure", "hook", "swivel", "rig")],
        "must_not": ("rod only", "reel only", "clothing", "boot"),
    },
    "travel-essentials-kit": {
        "q": "travel essentials kit", "cat": None,
        "must": [("travel", "passport", "toiletry", "organizer", "adapter", "pillow")],
        "must_not": ("baby", "pet", "dog"),
    },
    "pool-accessories-set": {
        "q": "pool accessories set", "cat": None,
        "must": [("pool", "swim", "float", "skimmer")],
        "must_not": ("billiard", "cue", "table"),
    },
    "camping-gear-set": {
        "q": "camping gear set", "cat": None,
        "must": [("camp", "tent", "hik", "outdoor")],
        "must_not": ("toy", "doll", "kids play"),
    },
    # ROUND 3, added 2026-09-21. Every probe above tests the same failure shape: a keyword
    # filter with real exclusions beats Jev on a query where one word means two different
    # ACTIVITIES (pool = swimming or billiards). This one tests the opposite direction: a
    # naive first-pass filter with NO exclusions, on a query where the modifier word is too
    # generic and the noun ("belt") is a huge unrelated retail category on its own. "beach
    # belt" returns pages of Tommy Bahama and generic fashion belts, zero dive/beach gear.
    # `must=("belt",)` alone KEEPS all of it; the question is whether Jev, given only the
    # lane name, correctly rejects fashion belts a keyword match cannot tell apart.
    "beach-belt": {
        "q": "beach belt", "cat": None,
        "must": [("belt",)], "must_not": (),
    },
}

# WHY THIS LANE SET, MEASURED 2026-09-21 RATHER THAN CHOSEN BY TASTE. A first run over ten
# well-specified lanes produced 26 disputed rows in 863, about 3%, because eBay Best Match
# already returns mostly on-topic results for a precise query: the keyword filter kept 100% of
# rows on 5 of those 10 lanes, so it was close to a no-op and there was nothing for a second
# opinion to be second about. The two VAGUE queries above disagree on 35% and 26%, and Jev is
# the arm keeping FEWER rows (62 vs 77, 75 vs 99), which is the documented failure direction:
# a filter that waves junk through and leaves a contaminated median looking plausible.
# So the set is deliberately mixed. The vague lanes are where the decision actually gets made;
# the precise ones are carried to check the filters are not agreeing on a shared mistake.
LANES = ["swim-training-kit", "sup-accessories-set",       # vague, high dispute
         "luggage-scale", "neck-pillow", "surf-changing-mat-kit"]  # precise, low dispute

# CONFIRMATION SET, added 2026-09-21 after the V2 re-score. V2's 91% is IN-SAMPLE: the labels
# that exposed the accessories fault are the labels that scored the fix. These lanes have
# never been scored, so V2's question was not tuned against them, and they are the only clean
# read available. Two are vague and ACCESSORIES-shaped on purpose, because that is exactly
# what V2 changed and therefore what most needs testing somewhere it cannot have been fitted.
# packing-cubes is the precise control: if V2 has quietly become loose, a tidy lane is where
# that shows up as junk kept.
# The first attempt at this set drew all 40 disputed rows from ONE lane, because
# tackle-accessories-kit and packing-cubes returned zero disagreements: both filters keep
# essentially everything a precise query returns. A confirmation carried by a single lane
# would repeat the thin-base mistake this whole exercise exists to avoid, so three more vague
# lanes were added until the disputes came from several.
CONFIRM = ["beach-accessories-set", "travel-essentials-kit", "pool-accessories-set",
           "camping-gear-set", "tackle-accessories-kit", "packing-cubes"]

BATCH = 10           # titles per Jev call; 10 measured at 174 input tokens/title.
DISPUTE_BUDGET = 70  # TOTAL disputed rows carried, sampled across lanes. 70 is set by power,
                     # not comfort: at 70, winning two thirds is distinguishable from a coin
                     # flip (p<0.01), and at the 26 the first run produced it is not.
AGREE_SAMPLE = 40    # TOTAL agreed rows carried, sampled across all lanes, not per lane.
SEED = 8             # fixed so a re-run reproduces the same sheet.

# V1, the question the 2026-09-21 labelling run was scored on. Kept because the committed key
# was produced with it and a scored question is evidence, not a draft.
CRITERIA_V1 = {
    "keep": "A genuine competitor in this lane: the kind of product a shopper typing this "
            "search query is actually looking for.",
    "junk": "Something else the keyword query dragged in: a different product category, an "
            "accessory for an unrelated item, clothing, or a loosely related theme.",
}

# V2, ONE CHANGE, MADE FOR A DIAGNOSED REASON AND NOT BY TUNING. Scored against the owner's
# labels, V1 went 11 of 22 on sup-accessories-set, and every single error there was the same
# one: it dropped a kayak or SUP ACCESSORY (valve adapters, a nozzle kit, a safety flag) as
# junk, where the owner counts parts as in-lane. V1's junk criterion literally said "an
# accessory for an unrelated item", and the qualifier did not hold. So the question, not the
# model, was under-specified: it never said whether a part for the thing named in the query
# competes with us. V2 says so, in both directions.
# BE HONEST ABOUT WHAT A V2 SCORE IS. It is measured on the same labels that revealed the
# fault, so it is IN-SAMPLE. It can show the fix works; it cannot re-prove the result.
CRITERIA_V2 = {
    "keep": "A shopper running this exact search could plausibly buy this instead of, or "
            "alongside, the products this lane sells. Parts, accessories, spares and add-ons "
            "FOR the item named in the query DO count as in lane.",
    "junk": "A different product the query dragged in: another category entirely (clothing, "
            "jewellery, decorations, food), gear for an unrelated activity, or a listing "
            "connected to the query by nothing but a shared word.",
}

# V3 (2026-09-28) is the question that RUNS: `jev_filter.CRITERIA` plus the store's listings. build()
# calls `jev_filter.classify` so a new sheet scores that. This V2 default is for --rescore replays.
CRITERIA = CRITERIA_V2


def spec(key):
    """Lane spec from whichever registry owns it. Ours live in ctr_scout, prospective lanes in
    lane_screen, the vague probes above, and all three dicts have the same shape."""
    if key in PROBE:
        return PROBE[key], "vague"
    if key in CS.LANES:
        return CS.LANES[key], "ours"
    if key in LS.CANDIDATES:
        return LS.CANDIDATES[key], "candidate"
    raise SystemExit(f"no lane spec for {key}")


def row_id(lane, item_id, title):
    """Stable across re-runs so labels survive one. itemId alone would be enough until a lane
    returns the same item twice, which Browse does."""
    h = hashlib.sha1(f"{lane}|{item_id}|{title}".encode()).hexdigest()
    return h[:10]


def ebay_url(item_id):
    """A real listing link from a Browse itemId ("v1|<legacyId>|<epid>"). ctr_scout.our_rank
    already relies on this same split, so it is not a new assumption."""
    parts = str(item_id).split("|")
    return f"https://www.ebay.com/itm/{parts[1] if len(parts) > 1 else item_id}"


def google_url(title):
    """Fallback ONLY, for a row whose itemId this repo never captured (every round before
    2026-09-21 did not store it, see the CLAUDE.md note). Round 3 onward always has a real
    itemId, so this path should stay cold going forward."""
    import urllib.parse
    return "https://www.google.com/search?q=" + urllib.parse.quote(title)


def jev_verdicts(lane, query, rows, criteria=CRITERIA):
    """Batched Choice call, BATCH titles per request. Returns {row_id: (choice, confidence)}.

    Jev is given the SEARCH QUERY as the definition of the lane and nothing else. That is
    deliberate: the keyword filter encodes hand-authored per-lane judgment, and the thing
    worth finding out is whether Jev reaches the same place WITHOUT that authoring step. Feed
    it the must/must_not lists and the comparison becomes circular.
    """
    from typesafe_sdk import Choice, TypeSafeClient
    client = TypeSafeClient()
    out = {}
    for i in range(0, len(rows), BATCH):
        chunk = rows[i:i + BATCH]
        keys = {f"t{j}": r for j, r in enumerate(chunk)}
        resp = client.system_one(
            state={
                "lane": lane,
                "search_query": query,
                "titles": {k: r["title"] for k, r in keys.items()},
            },
            questions={
                k: Choice(
                    instructions=(
                        f"A shopper searched eBay for '{query}'. Is the listing at key {k} a "
                        "genuine competitor in that lane, or adjacent junk the keyword query "
                        "dragged in? Judge only the title at that key."
                    ),
                    criteria=criteria,
                )
                for k in keys
            },
        )
        for k, r in keys.items():
            a = resp.answers[k]
            out[r["rid"]] = (a.choice, a.confidence)
    return out


def build(lanes, limit, dispute_budget=DISPUTE_BUDGET, agree_sample=AGREE_SAMPLE, prefix=""):
    tok = CS.token()
    sheet, key, agreed = [], [], []
    for lane in lanes:
        sp, origin = spec(lane)
        total, rows = CS.search(tok, q=sp["q"], cat=sp["cat"], limit=limit)
        for r in rows:
            r["rid"] = row_id(lane, r["itemId"], r["title"])
        print(f"{lane:24s} {origin:9s} fetched {len(rows):3d} of {total} live")

        kw = {r["rid"]: CS.keep(r["title"], sp["must"], sp["must_not"]) for r in rows}
        import jev_filter
        v = jev_filter.classify(lane, sp["q"], [r["title"] for r in rows])
        if v is None:
            raise SystemExit("Jev did not answer (key, SDK or network); no sheet written")
        jv = {r["rid"]: v[r["title"]] for r in rows if r["title"] in v}

        agree, disagree = [], []
        for r in rows:
            rid = r["rid"]
            if rid not in jv:
                continue
            kw_keep = kw[rid]
            jv_keep = jv[rid][0] == "keep"
            (agree if kw_keep == jv_keep else disagree).append(r)
            key.append({
                "rid": rid, "lane": lane, "title": r["title"], "price_total": r["total"],
                "itemId": r["itemId"], "url": ebay_url(r["itemId"]),
                "keyword": "keep" if kw_keep else "junk",
                "jev": jv[rid][0], "jev_confidence": jv[rid][1],
                "disputed": kw_keep != jv_keep,
            })

        sheet.extend({"rid": r["rid"], "lane": lane, "query": sp["q"], "title": r["title"],
                      "price_total": r["total"], "url": ebay_url(r["itemId"])}
                     for r in disagree)
        agreed.extend({"rid": r["rid"], "lane": lane, "query": sp["q"], "title": r["title"],
                       "price_total": r["total"], "url": ebay_url(r["itemId"])}
                      for r in agree)
        print(f"{'':24s} {'':9s} disagree {len(disagree):3d} of {len(rows)}")

    # BOTH pools are sampled ONCE across every lane, never per lane. Sampling per lane made
    # the sheet grow with the lane count, which is backwards: more lanes should buy a more
    # representative sample, not a longer afternoon. Disputed rows are where the winner is
    # decided; agreed rows exist only to catch both filters being wrong the same way.
    rng = random.Random(SEED)
    disputed = rng.sample(sheet, min(dispute_budget, len(sheet)))
    sheet = disputed + rng.sample(agreed, min(agree_sample, len(agreed)))

    # GROUPED BY LANE, SHUFFLED WITHIN IT. Judging "is this row in the lane" means holding one
    # search query in mind, and a globally shuffled sheet makes the labeller re-load the lane
    # on every row. Blindness is preserved by the within-lane shuffle: disputed and agreed rows
    # interleave, so no row's position hints at whether the filters argued about it.
    rng.shuffle(sheet)
    order = {k: i for i, k in enumerate(lanes)}
    sheet.sort(key=lambda r: order[r["lane"]])
    print(f"\n{len(disputed)} disputed + {len(sheet) - len(disputed)} agreed "
          f"= {len(sheet)} to label")
    OUT.mkdir(parents=True, exist_ok=True)
    sf, kf = OUT / f"{prefix}sheet.json", OUT / f"{prefix}key.json"
    sf.write_text(json.dumps(sheet, indent=1), encoding="utf-8")
    kf.write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(f"\nsheet {len(sheet)} rows -> {sf}")
    print(f"key   {len(key)} rows -> {kf}  (do NOT read before labelling)")


def rescore(src, dst, criteria=CRITERIA):
    """Re-ask Jev about the rows ALREADY IN a key, writing a new key with the same rids.

    IT MUST NOT RE-SEARCH eBAY. Browse returns a different result set every run, so a fresh
    search would produce fresh rids and the owner's labels would join to nothing. Re-using the
    committed rows also holds the keyword arm fixed, so the only thing that moved between two
    keys is the question Jev was asked.
    """
    rows = json.loads(Path(src).read_text(encoding="utf-8"))
    out = []
    for lane in dict.fromkeys(r["lane"] for r in rows):
        sub = [r for r in rows if r["lane"] == lane]
        query = spec(lane)[0]["q"]
        jv = jev_verdicts(lane, query, sub, criteria)
        for r in sub:
            n = dict(r)
            n["jev"], n["jev_confidence"] = jv[r["rid"]]
            n["disputed"] = (n["keyword"] == "keep") != (n["jev"] == "keep")
            out.append(n)
        moved = sum(1 for r in sub if jv[r["rid"]][0] != r["jev"])
        print(f"{lane:24s} {len(sub):3d} rows, Jev changed its mind on {moved}")
    Path(dst).write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"\n{len(out)} rows -> {dst}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--lanes", nargs="*", default=LANES)
    ap.add_argument("--limit", type=int, default=100)
    ap.add_argument("--rescore", metavar="KEY",
                    help="re-ask Jev about an existing key's rows instead of searching")
    ap.add_argument("--out", default=str(OUT / "key_v2.json"))
    ap.add_argument("--confirm", action="store_true",
                    help="build the fresh-lane confirmation sheet (CONFIRM lanes, c_ prefix)")
    ap.add_argument("--dispute-budget", type=int, default=DISPUTE_BUDGET)
    ap.add_argument("--agree-sample", type=int, default=AGREE_SAMPLE)
    ap.add_argument("--prefix", default="")
    a = ap.parse_args()
    if a.rescore:
        rescore(a.rescore, a.out)
    elif a.confirm:
        build(CONFIRM, a.limit, 40, 15, "c_")
    else:
        build(a.lanes, a.limit, a.dispute_budget, a.agree_sample, a.prefix)
