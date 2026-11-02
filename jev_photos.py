#!/usr/bin/env python3
"""jev_photos.py - Jev (TypeSafe system_one) compares our listing photo with a buyer's photo.

Owner, 2026-11-02: "Yes both optional decisions" (Jev on photos), then "Add the permission". Jev's
image input is experimental: TypeSafe asks for the header TypeSafe-Danger-Zone-Images: true (its
own opt-in name; it switches nothing off). Answers: match same / similar / different / unclear, and
face yes / no, each with Jev's confidence. Images go as plain JPEG (Jev refuses anything else).

    python jev_photos.py test     # 4 pairs whose answer is known: 3 same, 1 different
    python jev_photos.py eyetest  # replay Jev over the daily search's past eye decisions (scout_eye.jsonl)
    python jev_photos.py sort     # every fetched buyer photo in product data/footage.json not yet
                                  # sorted; same fields as footage.py sort, model "jev"

Owner "yes switch to Jev", 2026-11-02, after the test went 4 of 4: the sort footage.py started
through route.py (about 19 seconds a photo) is finished here (about 1 second). It saves every 20
photos, so a stop loses little, and skips a photo that already has an answer, so it resumes.
"""
import io
import json
import sys
import time
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
WORK = HERE / "reels" / "drafts-2026-11" / "work"
HEADER = {"TypeSafe-Danger-Zone-Images": "true"}


def _jpeg(path):
    """Plain JPEG bytes from a file path, raw image bytes, or an http(s) address."""
    if isinstance(path, str) and path.startswith("http"):
        import requests
        path = requests.get(path, timeout=40, headers={"User-Agent": "Mozilla/5.0", "Accept": "image/jpeg,image/png"}).content
    im = Image.open(io.BytesIO(path) if isinstance(path, bytes) else path).convert("RGB")
    im.thumbnail((800, 800))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=85)
    return buf.getvalue()


def compare(client, ours, theirs, state="Image ours is our listing photo of a product. Image theirs is a buyer's photo."):
    import typesafe_sdk as t
    return client.system_one(
        state=state,
        questions={
            "match": t.Choice(instructions="Is the item in image theirs the same item, same design and colour, as in image ours?",
                              criteria={"same": "the same item, same design and colour",
                                        "similar": "the same kind of item, different design or colour",
                                        "different": "a different item", "unclear": "cannot tell"}),
            "face": t.Choice(instructions="Is a real person's face visible in image theirs?",
                             criteria={"yes": None, "no": None}),
            "shows": t.Choice(instructions="What does image theirs mostly show?",
                              criteria={"product alone": None, "product worn or used": None,
                                        "packaging": None, "other": None})},
        assets={"ours": t.Image(_jpeg(ours)), "theirs": t.Image(_jpeg(theirs))},
        extra_headers=HEADER)


def test():
    import typesafe_sdk as t
    c = t.TypeSafeClient()
    pairs = [("gap", "gap-14", "same"), ("catbowl", "catbowl-31", "same"),
             ("remote", "remote-31", "same"), ("gap", "mirror-25", "different")]
    right = 0
    for ours, theirs, want in pairs:
        t0 = time.time()
        r = compare(c, WORK / "ours" / f"{ours}.jpg", WORK / "buyer" / f"{theirs}.jpg")
        got = r.answers["match"]
        ok = got.choice == want
        right += ok
        print(f"{ours} vs {theirs}: want {want}, Jev {got.choice} ({got.confidence:.2f}), face "
              f"{r.answers['face'].choice}, {time.time() - t0:.1f}s {'OK' if ok else 'WRONG'}")
    print(f"{right} of {len(pairs)} right")
    return 0 if right == len(pairs) else 1


def sort(only=None):
    import json
    from concurrent.futures import ThreadPoolExecutor
    import requests
    import typesafe_sdk as t
    import footage
    c = t.TypeSafeClient()
    man = json.loads(footage.MANIFEST.read_text(encoding="utf-8"))
    save = lambda: footage.MANIFEST.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    done = 0
    for key, p in sorted(man["products"].items()):
        if only and key not in only:
            continue
        todo = [x for x in p["clips"] if x["source"] == "review-photo" and x.get("fetched") and "ai" not in x]
        if not todo:
            continue
        ours = HERE / "footage" / key / "_ours.jpg"
        if not ours.exists():
            ours.parent.mkdir(parents=True, exist_ok=True)
            ours.write_bytes(requests.get(footage._ours(p["itemId"]), timeout=60).content)

        def one(x):
            f = Path(x["file"]) if Path(x["file"]).exists() else HERE / "footage" / key / Path(x["file"]).name
            try:
                r = compare(c, ours, f)
            except Exception as e:   # one bad photo or a network blip: leave it unsorted, never guess
                return x, f"{type(e).__name__}: {str(e)[:80]}"
            a = r.answers
            x["ai"] = {"match": a["match"].choice, "face": a["face"].choice == "yes", "shows": a["shows"].choice,
                       "confidence": round(a["match"].confidence, 2), "model": "jev", "rung": "jev"}
            return x, None

        n = errs = 0
        with ThreadPoolExecutor(4) as pool:
            for x, err in pool.map(one, todo):
                if err:
                    errs += 1
                    continue
                n += 1
                done += 1
                if done % 20 == 0:
                    save()
        save()
        same = sum(1 for x in p["clips"] if (x.get("ai") or {}).get("match") == "same")
        print(f"{key}: sorted {n}{f', {errs} failed (left unsorted)' if errs else ''}, {same} marked same item", flush=True)
    print(f"done: {done} photos sorted by Jev")
    return 0


EYE_STATE = ("Image ours is the photo of a product listed on eBay. Image theirs is a supplier's photo of one option "
             "it sells.")
EYE_TEST = HERE / "product data" / "jev_eye_test.json"


def eyetest():
    """Replay Jev over every decided case in product data/scout_eye.jsonl (the eye's own record).

    For each case, up to 3 survivor options: eBay photo against the option's photo. Jev would DROP a
    case only when it calls every option it could read 'different'. The bar was written before the
    run (owner "Build all", 2026-11-02): Jev may pre-screen look-alikes only if it would have dropped
    at most 1 of the cases the eye PASSED and at least 30% of the cases it FAILED.
    """
    from concurrent.futures import ThreadPoolExecutor
    import typesafe_sdk as t
    c = t.TypeSafeClient()
    rows = [json.loads(l) for l in (HERE / "product data" / "scout_eye.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

    def one(r):
        got = []
        for s in r["survivors"][:3]:
            try:
                a = compare(c, s["ebayImage"], s["optionImage"], EYE_STATE).answers["match"]
                got.append([a.choice, round(a.confidence, 2)])
            except Exception as e:   # an image that will not load is not a 'different'
                got.append(["error", str(e)[:60]])
        read = [g for g in got if g[0] != "error"]
        return {"key": r["key"], "date": r["date"], "eye": r["verdict"], "code": r.get("code"),
                "jev": got, "drop": bool(read) and all(g[0] == "different" for g in read)}

    with ThreadPoolExecutor(4) as pool:
        out = list(pool.map(one, rows))
    EYE_TEST.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    p = [o for o in out if o["eye"] == "PASS"]
    f = [o for o in out if o["eye"] == "FAIL"]
    pd, fd = sum(o["drop"] for o in p), sum(o["drop"] for o in f)
    print(f"eye PASS cases: {len(p)}, Jev would drop {pd}: " + ", ".join(o["key"] for o in p if o["drop"]))
    print(f"eye FAIL cases: {len(f)}, Jev would drop {fd} ({fd / max(len(f), 1):.0%})")
    by = {}
    for o in f:
        by.setdefault(o["code"], [0, 0])
        by[o["code"]][0] += 1
        by[o["code"]][1] += o["drop"]
    print("  by the eye's reason: " + ", ".join(f"{k} {d}/{n}" for k, (n, d) in sorted(by.items(), key=lambda x: -x[1][0])))
    ok = pd <= 1 and fd >= 0.30 * len(f)
    print("BAR " + ("MET" if ok else "NOT MET") + ": at most 1 pass dropped and at least 30% of fails dropped")
    return 0 if ok else 1


if __name__ == "__main__":
    arg = sys.argv[1:2]
    sys.exit(test() if arg == ["test"] else sort() if arg == ["sort"] else eyetest() if arg == ["eyetest"]
             else print(__doc__) or 2)
