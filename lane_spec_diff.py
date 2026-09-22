"""Run every shared lane through BOTH spec sets, identical code path, and report how
far apart they land. Read-only. Writes one JSON to the scratchpad, never to the repo."""
import json, statistics as st, sys
import competitor_scout as CS, ctr_scout as C

OUT = sys.argv[1]
tok = CS.token()
rows = []
for key in [k for k in C.LANES if k in CS.LANES]:
    rec = {"lane": key}
    sets = {}
    for name, spec in (("cs", CS.LANES[key]), ("ct", C.LANES[key])):
        total, res = CS.search(tok, q=spec["q"], cat=spec["cat"], limit=100)
        kept = [r for r in res if CS.keep(r.get("title") or "", spec["must"], spec["must_not"])]
        pr = sorted(r["price"] for r in kept if r.get("price"))
        sets[name] = {r["itemId"] for r in kept}
        rec[name] = {"q": spec["q"], "cat": spec["cat"], "total": total,
                     "fetched": len(res), "kept": len(kept),
                     "median": round(st.median(pr), 2) if pr else None}
    a, b = sets["cs"], sets["ct"]
    both = a & b
    rec["overlapPct"] = round(100.0 * len(both) / max(1, len(a | b)), 1)
    rec["onlyCS"], rec["onlyCT"], rec["shared"] = len(a - b), len(b - a), len(both)
    rec["totalRatio"] = round(max(rec["cs"]["total"], rec["ct"]["total"]) /
                              max(1, min(rec["cs"]["total"], rec["ct"]["total"])), 1)
    rows.append(rec)
    print(f"{key:26} cs total {rec['cs']['total']:5} kept {rec['cs']['kept']:3} "
          f"med {rec['cs']['median']}  |  ct total {rec['ct']['total']:5} kept "
          f"{rec['ct']['kept']:3} med {rec['ct']['median']}  |  overlap {rec['overlapPct']:5}%",
          flush=True)

json.dump({"lanes": rows}, open(OUT, "w"), indent=1)
print("\nwrote", OUT)
print("\nWORST DISAGREEMENTS BY OVERLAP:")
for r in sorted(rows, key=lambda r: r["overlapPct"])[:6]:
    print(f"  {r['lane']:26} overlap {r['overlapPct']:5}%  lane total "
          f"{r['cs']['total']} vs {r['ct']['total']} ({r['totalRatio']}x)")
