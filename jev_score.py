#!/usr/bin/env python3
"""jev_score.py - score the keyword filter and Jev against the owner's labels.

READ jev_label_sheet.py FIRST. It built the blind sheet and the held-back key; this scores
them. The win conditions below were written down BEFORE the labels existed, which is the
whole point: the promoted-bid A/B was read after the fact and produced "INCONCLUSIVE", and a
bar set after seeing the data is not a bar.

THE THREE CONDITIONS, all measured against the owner's labels, never against each other:
  1. DISPUTED ROWS. On rows where the two filters disagreed and the owner gave a clear label,
     Jev must be right at least 2 times in 3. Below half is a coin flip, and keywords are
     free and deterministic, so a tie goes to keywords.
  2. CALIBRATION. Jev's mean confidence on rows it got WRONG must be clearly below its mean
     on rows it got RIGHT. This can fail Jev even when condition 1 passes. The only reason to
     prefer a model over keyword rules here is the confidence number; confidently wrong means
     that number is decoration and nothing was gained.
  3. THE NUMBER THE FILTER FEEDS. Per lane, the median price of each filter's kept set is
     compared against the owner-corrected kept set. CLAUDE.md already records a scan where
     113 of 178 rows were junk and the median survived "purely by luck", so row accuracy and
     the figure the lane decision actually rests on are not the same thing.

WHY CONDITION 3 NEEDS AN ASSUMPTION, STATED HERE RATHER THAN BURIED. The owner labelled 110
rows, not all 455, so there is no complete owner verdict for any lane. The owner-corrected
set therefore takes the owner's label where one exists and falls back to the filters' SHARED
verdict where they agreed. That fallback is only sound if the filters are actually right when
they agree, which is exactly what the 40 agreed rows in the sheet were carried to test. This
script measures that rate first and prints it beside the medians. A low rate does not
invalidate the medians so much as relocate the finding: it would mean both filters share a
blind spot, which is worse news than either losing.

UNCLEAR ROWS ARE NOT SCORED FOR ACCURACY and that is deliberate. They are used once, to check
whether Jev's confidence drops where a human hesitated.

READ-ONLY. Takes labels exported from the label-sheet artifact, writes nothing anywhere.
"""
import argparse
import json
import statistics as st
from math import comb
from pathlib import Path

HERE = Path(__file__).parent
EVAL = HERE / "product data" / "jev_eval"


def binom_p(wins, n):
    """One-sided exact binomial against a coin flip: P(X >= wins | p=0.5)."""
    if n == 0:
        return 1.0
    return sum(comb(n, k) for k in range(wins, n + 1)) / 2 ** n


def load_labels(d):
    out = {}
    for f in Path(d).rglob("*.json"):
        r = json.loads(f.read_text(encoding="utf-8"))
        body = r.get("data", r)
        rid = body.get("rid") or f.stem
        if body.get("label"):
            out[rid] = body["label"]
    return out


def accuracy(rows, labels, field):
    """Share of clear-labelled rows where `field`'s verdict matches the owner."""
    clear = [r for r in rows if labels.get(r["rid"]) not in (None, "unclear")]
    ok = sum(labels[r["rid"]] == r[field] for r in clear)
    return ok, len(clear)


def compare(key, other, labels, v1_disputed):
    """Side-by-side on the FIXED labelled set, so two questions are comparable.

    Condition 1 was defined on "rows the two filters disagree about", and that set MOVES when
    Jev's question changes, so it cannot be the yardstick twice. The labelled rows are fixed,
    so accuracy over them is the comparable measure, reported both over everything labelled
    and over the original disputed rows.
    """
    print("\nRE-SCORE  (same rows, same labels, reworded question)")
    print(f"  {'':22s} {'all labelled':>14s} {'v1-disputed only':>18s}")
    for name, rows, field in (("keywords", key, "keyword"),
                              ("Jev v1", other, "jev"),
                              ("Jev v2", key, "jev")):
        a, an = accuracy(list(rows.values()), labels, field)
        d = [r for r in rows.values() if r["rid"] in v1_disputed]
        b, bn = accuracy(d, labels, field)
        print(f"  {name:22s} {a:3d}/{an:3d} ({a / an:4.0%}) "
              f"{b:5d}/{bn:3d} ({b / bn:4.0%})" if an and bn else f"  {name}: no rows")


def main(labels_dir, key_path, vs_path):
    labels = load_labels(labels_dir)
    key = {r["rid"]: r for r in json.loads(Path(key_path).read_text(encoding="utf-8"))}
    lanes = list(dict.fromkeys(r["lane"] for r in key.values()))

    scored = [key[rid] for rid in labels if rid in key]
    print(f"labels {len(labels)}, matched to key {len(scored)}, key rows {len(key)}\n")

    # --- shared blind spot: were the filters right where they AGREED? -------------------
    agreed = [r for r in scored if not r["disputed"] and labels[r["rid"]] != "unclear"]
    agreed_ok = sum(labels[r["rid"]] == r["keyword"] for r in agreed)
    rate = agreed_ok / len(agreed) if agreed else 0.0
    print("AGREED ROWS (both filters said the same thing)")
    print(f"  owner agreed with them {agreed_ok} of {len(agreed)}  ({rate:.0%})")
    if agreed:
        wrong = [r for r in agreed if labels[r["rid"]] != r["keyword"]]
        for r in wrong[:6]:
            print(f"    both said {r['keyword']:5s} owner said {labels[r['rid']]:5s}  "
                  f"{r['title'][:58]}")

    # --- condition 1: disputed rows -----------------------------------------------------
    disputed = [r for r in scored if r["disputed"] and labels[r["rid"]] != "unclear"]
    jev_w = sum(labels[r["rid"]] == r["jev"] for r in disputed)
    kw_w = sum(labels[r["rid"]] == r["keyword"] for r in disputed)
    n = len(disputed)
    print("\nCONDITION 1  DISPUTED ROWS  (bar: Jev right >= 2 of 3)")
    print(f"  n = {n} disputed rows with a clear label")
    print(f"  Jev right      {jev_w:3d}  ({jev_w / n:.0%})" if n else "  none")
    print(f"  keywords right {kw_w:3d}  ({kw_w / n:.0%})" if n else "")
    if n:
        print(f"  exact binomial vs a coin flip: p = {binom_p(max(jev_w, kw_w), n):.4f}")
        print(f"  VERDICT: {'PASS' if jev_w / n >= 2 / 3 else 'FAIL'}")
    for lane in lanes:
        sub = [r for r in disputed if r["lane"] == lane]
        if sub:
            jw = sum(labels[r["rid"]] == r["jev"] for r in sub)
            print(f"    {lane:24s} Jev {jw:2d}/{len(sub):2d}   keywords "
                  f"{len(sub) - jw:2d}/{len(sub):2d}")

    # --- condition 2: calibration -------------------------------------------------------
    clear = [r for r in scored if labels[r["rid"]] != "unclear"]
    right = [r["jev_confidence"] for r in clear if labels[r["rid"]] == r["jev"]]
    wrong = [r["jev_confidence"] for r in clear if labels[r["rid"]] != r["jev"]]
    print("\nCONDITION 2  CALIBRATION  (bar: confidence lower where Jev is wrong)")
    print(f"  Jev right  n={len(right):3d}  mean confidence {st.mean(right):.3f}"
          if right else "  no correct rows")
    print(f"  Jev wrong  n={len(wrong):3d}  mean confidence {st.mean(wrong):.3f}"
          if wrong else "  Jev got every clear row right")
    if right and wrong:
        gap = st.mean(right) - st.mean(wrong)
        print(f"  gap {gap:+.3f}   VERDICT: {'PASS' if gap > 0.05 else 'FAIL'}")

    unclear = [r for r in scored if labels[r["rid"]] == "unclear"]
    if unclear:
        print(f"  owner said unclear on {len(unclear)} rows, "
              f"Jev mean confidence there {st.mean(r['jev_confidence'] for r in unclear):.3f}")

    # --- condition 3: the median the lane decision rests on ------------------------------
    print("\nCONDITION 3  LANE MEDIAN  (bar: Jev closer to owner-corrected in most lanes)")
    print(f"  {'lane':24s} {'owner':>8s} {'keyword':>8s} {'jev':>8s} {'closer':>8s}")
    wins = {"jev": 0, "keyword": 0, "tie": 0}
    for lane in lanes:
        rows = [r for r in key.values() if r["lane"] == lane]
        truth = []
        for r in rows:
            lab = labels.get(r["rid"])
            if lab == "unclear":
                continue
            if lab:
                verdict = lab                      # owner's own call
            elif not r["disputed"]:
                verdict = r["keyword"]             # filters agreed; see the caveat above
            else:
                continue                           # disputed, unlabelled: no determination
            if verdict == "keep":
                truth.append(r["price_total"])
        kwp = [r["price_total"] for r in rows if r["keyword"] == "keep"]
        jvp = [r["price_total"] for r in rows if r["jev"] == "keep"]
        if not truth or not kwp or not jvp:
            continue
        t, k, j = st.median(truth), st.median(kwp), st.median(jvp)
        closer = "tie" if abs(k - t) == abs(j - t) else ("jev" if abs(j - t) < abs(k - t)
                                                         else "keyword")
        wins[closer] += 1
        print(f"  {lane:24s} {t:8.2f} {k:8.2f} {j:8.2f} {closer:>8s}")
    print(f"  lanes won: Jev {wins['jev']}, keywords {wins['keyword']}, tied {wins['tie']}")
    print(f"  VERDICT: {'PASS' if wins['jev'] > wins['keyword'] else 'FAIL'}")

    if vs_path:
        other = {r["rid"]: r for r in json.loads(Path(vs_path).read_text(encoding="utf-8"))}
        compare(key, other, labels, {r["rid"] for r in other.values() if r["disputed"]})


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("labels_dir", help="directory of label JSON files exported from the sheet")
    ap.add_argument("--key", default=str(EVAL / "key.json"), help="the key to score")
    ap.add_argument("--vs", help="an earlier key to compare against on the same labels")
    a = ap.parse_args()
    main(a.labels_dir, a.key, a.vs)
