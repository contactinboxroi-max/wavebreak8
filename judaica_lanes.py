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
 # 2026-09-24 second batch, off the owner's scroll through aJudaica's whole menu
 "tefillin": dict(q="tefillin", must=[("tefillin","tefilin","tfilin","phylacteries")], must_not=("bag","cover","case only","pendant")),
 "hanukkah-menorah": dict(q="hanukkah menorah", must=[("menorah","hanukiah","chanukiah")], must_not=("pendant","necklace","candles only","charm","ornament")),
 "shabbat-candlesticks": dict(q="shabbat candlesticks", must=[("candlestick","candle holder","candle sticks")], must_not=()),
 "wash-cup": dict(q="netilat yadayim wash cup", must=[("wash cup","washing cup","netilat","natla")], must_not=()),
 "torah-pointer": dict(q="torah pointer yad", must=[("pointer","yad")], must_not=()),
 "tzedakah-box": dict(q="tzedakah box", must=[("tzedakah","tzedaka","charity box")], must_not=()),
 "star-of-david-necklace": dict(q="star of david necklace", must=[("star of david","magen david"),("necklace","pendant","chain")], must_not=()),
 "chai-necklace": dict(q="chai necklace", must=[("chai",),("necklace","pendant")], must_not=("tea","masala")),
 "hamsa-necklace": dict(q="hamsa necklace", must=[("hamsa","hamesh","hand of fatima"),("necklace","pendant")], must_not=()),
 "hebrew-name-necklace": dict(q="hebrew name necklace", must=[("hebrew",),("name",),("necklace","pendant")], must_not=()),
 "mezuzah-necklace": dict(q="mezuzah necklace", must=[("mezuzah","mezuza"),("necklace","pendant")], must_not=()),
 "kabbalah-red-string": dict(q="kabbalah red string bracelet", must=[("red string","kabbalah")], must_not=()),
 "jewish-ring": dict(q="hebrew ring jewish", must=[("ring",)], must_not=("earring","keyring","key ring")),
 "seder-plate": dict(q="seder plate", must=[("seder",)], must_not=()),
 "matzah-plate": dict(q="matzah plate", must=[("matzah","matzo","matza")], must_not=("ball","meal","crackers")),
 "megillah": dict(q="megillah esther scroll", must=[("megillah","megilla","esther scroll","megilat")], must_not=()),
 "grogger": dict(q="purim grogger", must=[("grogger","gragger","ra'ashan","noisemaker")], must_not=()),
 "etrog-box": dict(q="etrog box", must=[("etrog","esrog")], must_not=()),
 "honey-dish": dict(q="rosh hashanah honey dish", must=[("honey",),("dish","jar","bowl","pot")], must_not=()),
 "kittel": dict(q="kittel", must=[("kittel",)], must_not=()),
 "snood": dict(q="jewish snood tichel", must=[("snood","tichel","headscarf","head covering")], must_not=()),
 "israeli-tshirt": dict(q="israel t-shirt", must=[("israel","idf","hebrew")], must_not=()),
 "idf-cap": dict(q="idf cap", must=[("idf","israel defense","israeli army","tzahal")], must_not=()),
 "israel-flag": dict(q="israel flag", must=[("israel",),("flag",)], must_not=("pin","sticker","patch")),
 "anointing-oil": dict(q="anointing oil israel", must=[("anointing",)], must_not=()),
 "biblical-perfume": dict(q="biblical perfume frankincense myrrh", must=[("frankincense","myrrh","biblical","spikenard")], must_not=()),
 "dead-sea-cream": dict(q="dead sea cream", must=[("dead sea",),("cream","lotion","serum")], must_not=()),
 "ein-gedi": dict(q="ein gedi dead sea", must=[("ein gedi",)], must_not=()),
 "hamsa-wall": dict(q="hamsa wall hanging", must=[("hamsa",),("wall","hanging","home blessing","decor")], must_not=("necklace","pendant","earring")),
 "home-blessing": dict(q="jewish home blessing wall", must=[("blessing",)], must_not=()),
 "havdalah-candle": dict(q="havdalah candle", must=[("havdalah","havdala")], must_not=("set","spice box")),
 "judaica-keychain": dict(q="judaica keychain", must=[("keychain","key chain","key ring","keyring")], must_not=()),
}
keys = sys.argv[1:] or list(SPECS)
OUT = "/home/user/wavebreak8/product data/israel_dropship_lanes_%s.json" % (__import__("os").environ.get("JL_OUT") or ("rest" if sys.argv[1:] else "20260923"))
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
