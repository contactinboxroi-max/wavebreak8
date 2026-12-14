"""reel_schedule.py: post approved Reels at set times, for any brand. Runs anywhere (the owner's PC or a cloud routine).

    python reel_schedule.py list                 what is scheduled, posted or waiting
    python reel_schedule.py check                can this machine reach Meta for every brand named in the schedule
    python reel_schedule.py run [--commit]       post what is due (dry run without --commit)
    python reel_schedule.py add <brand> <film> <file> <caption> <at-UTC ISO> "<the owner's words approving it>" [--not-ai] [--story] [--no-dog-ask]
                                                 --not-ai: no AI footage in it (motion graphics, real photos), so no AI label
                                                 --no-dog-ask: keep the Instagram caption as written (a stage 1 film carries no link and no ask)
                                                 --story: post the film as a Story, not a Reel (no-AI films only; the
                                                 film name is the Story's name, recorded in product data/brand_stories.json)

The one list is `product data/reel_schedule.json`. One line per film: brand, film name, file (in the repo, so a cloud run
has it), caption, time (UTC), and the owner's words. Nothing without the owner's words is posted. Each film posts once
(its name is looked up in product data/brand_posts.json), with Meta's AI label, at most one per brand per run, and at
least MIN_GAP_MIN minutes after that brand's last post. Instagram's API cannot schedule a Reel, so a runner calling
this every hour is the schedule. The post goes out through brand_post.publish and is recorded in brand_posts.json.
Right after it, the same film goes to the brand's Facebook Page as a Facebook Reel (owner "Yes", 2026-12-03, after
asking "What about Facebook? Why are we not posting there as well?"), under the charter's facebook_reels_per_day for
the US Eastern day, its id kept on the row as "fb" (or the reason as "fb_error"). A film marked AI-made carries Meta's
own AI label on both (is_ai_generated); no written AI line is needed in the caption or on the video (owner,
2026-12-03: "I don't think we need the AI label written out on the video")."""
import sys, json, datetime
from pathlib import Path
import brand_post as b

HERE = Path(__file__).resolve().parent
LIST = HERE / "product data" / "reel_schedule.json"
REC = b.RECORD
MIN_GAP_MIN = 30


DOG_ASK = "Comment DOG and we will message you the link."   # owner "Yes caption line", 2026-12-08


def ig_caption(brand, caption, no_dog_ask=False):
    """Up Again's Instagram caption ends on the DOG ask (before the hashtags), only while the DOG reply is on
    (comment_reply.DM_LIVE_UPAGAIN), so nobody comments into silence. Facebook sends no message for a comment, so
    the Facebook Reel keeps the caption as written, and so does a row marked no_dog_ask. Test: up-again-dog-comment-2026-12 in product data/brand_ab.json."""
    if brand != "up-again" or not caption or no_dog_ask or DOG_ASK in caption:
        return caption
    import comment_reply
    if not comment_reply.DM_LIVE_UPAGAIN:
        return caption
    paras = caption.split("\n\n")
    if len(paras) > 1 and paras[-1].lstrip().startswith("#"):
        return "\n\n".join(paras[:-1] + [DOG_ASK, paras[-1]])
    return caption + "\n\n" + DOG_ASK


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


def stories(brand):
    return _read(b.STORIES)[0].get(brand, []) if b.STORIES.exists() else []


def state(e):
    done = (any(x.get("card") == e["film"] for x in stories(e["brand"])) if e.get("kind") == "story"
            else any(p.get("film") == e["film"] for p in posted(e["brand"])))
    return "posted" if done else ("due" if _t(e["at"]) <= _now() else "waiting")


def _eastern_day(t):
    """The US Eastern date of a UTC time, as the charter counts a day (EST, UTC-5; close enough for a daily cap)."""
    return (t - datetime.timedelta(hours=5)).date().isoformat()


def facebook_ok(e, rows, now):
    """None if the film may also go to the brand's Facebook Page now, else the reason it may not."""
    if "page" not in b.BRANDS[e["brand"]]:
        return "the brand has no Facebook Page"
    today = sum(1 for p in rows if p.get("fb") and _eastern_day(_t(p["at"])) == _eastern_day(now))
    if today >= b.charter.limit("facebook_reels_per_day"):
        return f"{today} Facebook Reels today already (charter facebook_reels_per_day)"
    return None


def cmd_list():
    for e in sorted(entries(), key=lambda e: e["at"]):
        print(f"{e['at']}  {e['brand']:<14} {e['film']:<18} {state(e)}" + ("  (Story)" if e.get("kind") == "story" else ""))


def cmd_check():
    ok = True
    for br in sorted({e["brand"] for e in entries()}):
        try:
            u = b.call(br, "GET", b.BRANDS[br]["ig"], fields="username")["username"]
            print(f"OK {br}: Meta reaches @{u}")
            if "page" in b.BRANDS[br]:
                n = b.call(br, "GET", b.BRANDS[br]["page"], fields="name")["name"]
                print(f"OK {br}: Meta reaches the Facebook Page {n}")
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
        if e.get("kind") == "story":                     # one Story a day (owner "yes 4, now", 2026-12-04); no AI label exists
            if e.get("ai", True):                        # for a Story, so only films with no AI footage go out as one
                print(f"SKIP {e['film']}: a Story cannot carry the AI label"); continue
            mid = b.send_story(e["brand"], f)
            data, nl = _read(b.STORIES) if b.STORIES.exists() else ({}, chr(10))
            data.setdefault(e["brand"], []).append({"card": e["film"], "file": e["file"], "at": _now().isoformat(), "id": mid,
                                                    "by_hand": "reel_schedule.py, owner approved: " + e["approved"]})
            _write(b.STORIES, data, nl, 1)
            print("STORY POSTED", e["brand"], e["film"], mid); did = True; did_brands.add(e["brand"]); continue
        mid = b.publish(e["brand"], "REELS", f, caption=ig_caption(e["brand"], e["caption"], e.get("no_dog_ask", False)), ai=e.get("ai", True))
        r = b.call(e["brand"], "GET", mid, fields="permalink,is_ai_generated")
        data, nl = _read(REC)
        data.setdefault(e["brand"], []).append({"film": e["film"], "at": _now().isoformat(), "id": mid, "url": r["permalink"],
                                                "ai_label": bool(r.get("is_ai_generated")), "by_hand": "reel_schedule.py, owner approved: " + e["approved"]})
        ai_ok = bool(r.get("is_ai_generated")) == e.get("ai", True)
        _write(REC, data, nl, 1)
        print("POSTED", e["brand"], e["film"], r["permalink"], "" if ai_ok else "AI LABEL WRONG: expected " + str(e.get("ai", True))); did = True; did_brands.add(e["brand"])
        why = facebook_ok(e, data[e["brand"]][:-1], _now())                     # the Instagram Reel is live either way
        row = data[e["brand"]][-1]
        if why:
            row["fb_skipped"] = why
            print("FACEBOOK not posted:", why)
        else:
            try:
                row["fb"] = b.facebook_reel(e["brand"], f, e["caption"], ai=e.get("ai", True))
                print("FACEBOOK REEL out: video", row["fb"])
            except Exception as ex:
                row["fb_error"] = str(ex)
                print("FACEBOOK REEL did not go out:", ex)
        _write(REC, data, nl, 1)
    if not did:
        print("NOTHING DUE")
    try:
        import upagain_reads
        upagain_reads.run()
    except Exception as ex:
        print("UP AGAIN READS did not run:", ex)
    try:
        import filmcodes
        filmcodes.assign()
    except Exception as ex:
        print("FILM CODES did not run:", ex)


def cmd_add(brand, film, file, caption, at, words, not_ai=False, story=False, no_dog_ask=False):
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
    if story:
        line["kind"] = "story"
    if no_dog_ask:
        line["no_dog_ask"] = True
    data["entries"].append(line)
    _write(LIST, data, nl, 1)
    print("scheduled", brand, film, at)


did_brands = set()
FLAGS = ("--not-ai", "--story", "--no-dog-ask")
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["list"]: cmd_list()
    elif a[:1] == ["check"]: cmd_check()
    elif a[:1] == ["run"]: cmd_run("--commit" in a)
    elif a[:1] == ["add"] and len([x for x in a if x not in FLAGS]) == 7:
        cmd_add(*[x for x in a[1:] if x not in FLAGS], not_ai="--not-ai" in a, story="--story" in a, no_dog_ask="--no-dog-ask" in a)
    else: sys.exit(__doc__)
