"""Judaica lanes read for the aJudaica dropship test (docs/lanes.md, 2026-09-23).
Usage: python judaica_lanes.py [lane ...]"""
import json, sys
sys.path.insert(0, "/home/user/wavebreak8")
import lane_deep as LD, competitor_scout as CS
SPECS = {
 "acrylic-tallit": dict(q="acrylic tallit", must=[("tallit","talit","tallis")], must_not=("messianic","yeshua","clip","katan","bag only")),
 "tzitzit": dict(q="tzitzit tallit katan", must=[("tzitzit","tallit katan","tzitzis","arba kanfot")], must_not=("strings","string only")),
 "dead-sea-mud": dict(q="dead sea mud mask", must=[("dead sea",),("mud",)], must_not=()),
 "dead-sea-salt": dict(q="dead sea salt", must=[("dead sea",),("salt",)], must_not=()),
 "challah-cover": dict(q="challah cover", must=[("challah","challa","hallah"),("cover",)], must_not=()),
 "havdalah-set": dict(q="havdalah set", must=[("havdalah","havdala")], must_not=()),
 "dreidel": dict(q="dreidel", must=[("dreidel",)], must_not=("candy","gnome","plush","costume")),
 "kippah": dict(q="kippah", must=[("kippah","kippa","yarmulke","kipa","kippot")], must_not=()),
 "tallit-bag": dict(q="tallit bag", must=[("tallit bag","tefillin bag","tallis bag","talit bag")], must_not=()),
 "mezuzah-case": dict(q="mezuzah case", must=[("mezuzah","mezuza","mezuzza")], must_not=("scroll only","necklace","pendant","charm")),
 "mezuzah-scroll": dict(q="kosher mezuzah scroll", must=[("scroll","klaf","parchment")], must_not=("case only",)),
 "shofar": dict(q="shofar", must=[("shofar",)], must_not=("pendant","necklace","charm","stand only","bag only")),
}
keys = sys.argv[1:] or list(SPECS)
OUT = "/home/user/wavebreak8/product data/israel_dropship_lanes_%s.json" % ("rest" if sys.argv[1:] else "20260923")
tok = CS.token(); out = {}
for k in keys:
    s = SPECS[k]
    LD.CANDIDATES[k] = dict(q=s["q"], cat=None, must=s["must"], must_not=s["must_not"])
    try:
        r = LD.read_lane(tok, k, 30, use_jev=False)
    except Exception as e:
        print(k, "ERR", e, flush=True); continue
    locs = {}
    tot, rows = CS.search(tok, q=s["q"], limit=100)
    for x in rows:
        if CS.keep(x.get("title") or "", s["must"], s["must_not"]):
            locs[x["country"]] = locs.get(x["country"], 0) + 1
    out[k] = {"read": r, "locations": locs}
    il = [t for t in r.get("top", []) if t.get("country") == "IL" and t.get("sold")]
    print(f'{k:15} sold% {r.get("soldShare")} units/mo {r.get("unitsPerMoTotal")} sellingMed ${r.get("medPriceSelling")} kept {r.get("kept")} locs {locs} IL-selling-in-sample {len(il)}', flush=True)
json.dump(out, open(OUT, "w"), indent=1)
print("DONE", flush=True)
