"""reel_schedule.py: post approved Reels at set times, for any brand. Runs anywhere (the owner's PC or a cloud routine).

    python reel_schedule.py list                 what is scheduled, posted or waiting
    python reel_schedule.py check                can this machine reach Meta for every brand named in the schedule
    python reel_schedule.py run [--commit]       post what is due (dry run without --commit)
    python reel_schedule.py add <brand> <film> <file> <caption> <at-UTC ISO> "<the owner's words approving it>" [--not-ai]
                                                 --not-ai: no AI footage in it (motion graphics, real photos), so no AI label

The one list is `product data/reel_schedule.json`. One line per film: brand, film name, file (in the repo, so a cloud run
has it), caption, time (UTC), and the owner's words. Nothing without the owner's words is posted. Each film posts once
(its name is looked up in product data/brand_posts.json), with Meta's AI label, at most one per brand per run, and at
least MIN_GAP_MIN minutes after that brand's last post. Instagram's API cannot schedule a Reel, so a runner calling
this every hour is the schedule. The post goes out through brand_post.publish and is recorded in brand_posts.json."""
import sys, json, datetime
from pathlib import Path
import brand_post as b

HERE = Path(__file__).resolve().parent
LIST = HERE / "product data" / "reel_schedule.json"
REC = b.RECORD
MIN_GAP_MIN = 30


def _read(p):
    raw = p.read_text(encoding="utf-8")
    return json.loads(raw), ("\r\n" if "\r\n" in raw else "\n")


def _write(p, data, nl, indent):
    p.write_text(json.dumps(data, indent=indent, ensure_ascii=False).replace("\n", nl) + nl, encoding="utf-8")


def _now():
    return datetime.datetime.now(datetime.timezone.utc)


def _t(s):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))


def entries():
    return _read(LIST)[0]["entries"]


def posted(brand):
    return _read(REC)[0].get(brand, [])


def state(e):
    return "posted" if any(p.get("film") == e["film"] for p in posted(e["brand"])) else ("due" if _t(e["at"]) <= _now() else "waiting")


def cmd_list():
    for e in sorted(entries(), key=lambda e: e["at"]):
        print(f"{e['at']}  {e['brand']:<14} {e['film']:<18} {state(e)}")


def cmd_check():
    ok = True
    for br in sorted({e["brand"] for e in entries()}):
        try:
            u = b.call(br, "GET", b.BRANDS[br]["ig"], fields="username")["username"]
            print(f"OK {br}: Meta reaches @{u}")
        except Exception as ex:
            ok = False; print(f"FAIL {br}: {ex}")
    sys.exit(0 if ok else 1)


def cmd_run(commit):
    did = False
    for e in sorted(entries(), key=lambda e: e["at"]):
        if state(e) != "due":
            continue
        if not e.get("approved"):
            print(f"SKIP {e['film']}: no owner words on the line"); continue
        f = HERE / e["file"]
        if not f.exists():
            print(f"SKIP {e['film']}: file {e['file']} is not in the repo"); continue
        last = max((_t(p["at"]) for p in posted(e["brand"])), default=None)
        if last and (_now() - last).total_seconds() < MIN_GAP_MIN * 60:
            print(f"WAIT {e['film']}: {e['brand']} posted less than {MIN_GAP_MIN} minutes ago"); continue
        if did and e["brand"] in did_brands:
            continue
        if not commit:
            print(f"WOULD POST {e['brand']} {e['film']}"); did = True; did_brands.add(e["brand"]); continue
        mid = b.publish(e["brand"], "REELS", f, caption=e["caption"], ai=e.get("ai", True))
        r = b.call(e["brand"], "GET", mid, fields="permalink,is_ai_generated")
        data, nl = _read(REC)
        data.setdefault(e["brand"], []).append({"film": e["film"], "at": _now().isoformat(), "id": mid, "url": r["permalink"],
                                                "ai_label": bool(r.get("is_ai_generated")), "by_hand": "reel_schedule.py, owner approved: " + e["approved"]})
        ai_ok = bool(r.get("is_ai_generated")) == e.get("ai", True)
        _write(REC, data, nl, 1)
        print("POSTED", e["brand"], e["film"], r["permalink"], "" if ai_ok else "AI LABEL WRONG: expected " + str(e.get("ai", True))); did = True; did_brands.add(e["brand"])
    if not did:
        print("NOTHING DUE")


def cmd_add(brand, film, file, caption, at, words, not_ai=False):
    if brand not in b.BRANDS:
        sys.exit(f"unknown brand {brand}")
    if not (HERE / file).exists():
        sys.exit(f"file not in the repo: {file}")
    _t(at)
    data, nl = _read(LIST)
    if any(e["film"] == film and e["brand"] == brand for e in data["entries"]):
        sys.exit(f"{film} is already scheduled for {brand}")
    line = {"brand": brand, "film": film, "file": file, "caption": caption, "at": at, "approved": words}
    if not_ai:
        line["ai"] = False
    data["entries"].append(line)
    _write(LIST, data, nl, 1)
    print("scheduled", brand, film, at)


did_brands = set()
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["list"]: cmd_list()
    elif a[:1] == ["check"]: cmd_check()
    elif a[:1] == ["run"]: cmd_run("--commit" in a)
    elif a[:1] == ["add"] and len([x for x in a if x != "--not-ai"]) == 7: cmd_add(*[x for x in a[1:] if x != "--not-ai"], not_ai="--not-ai" in a)
    else: sys.exit(__doc__)
