"""carousel_post.py: post one carousel (2 to 10 picture cards) to a brand Instagram account through Meta's Graph API.

    python carousel_post.py post <piece> [--commit] [--brand=up-again]
        dry run by default: prints the cards, the public address of each, the caption and every check, sends nothing.
        --commit posts it, only when every check is ok.
    python carousel_post.py record <piece> <instagram-permalink-or-code> [--commit] [--brand=up-again]
        for a carousel posted BY HAND in the Instagram app: finds it in the brand's recent media (read only), checks it is a
        carousel with the piece's number of cards and the piece's caption, and records it as post() does, with "by_hand": true.
        Dry run by default: prints the row and every check. --commit writes the row. Posts nothing.
    python carousel_post.py --selftest      mocked Meta, a temp record, no network and no post

The cards are brand/carousels/<brand>/<piece>/card-1.jpg.. (made by brand/carousels/up-again/make_cards.py). Instagram
fetches each from a public address, <CAROUSEL_BASE_URL>/carousels/<piece>/card-N.jpg, so the folder must be deployed
there first (the Up Again Pages project upagaindogs: put the cards under cloudflare/upagain/public/carousels/<piece>/).
The caption is the `## Caption` section (or a `Caption:` line) of the piece's 5-check.md.

Checks before anything is sent: the piece's six stages are done (pieces.py), 6-yes.md holds a yes line, the SOCIAL_POST
dial is auto, the charter's up_again_posts_per_day and social_post_min_gap_minutes hold, every card passes make_cards.check,
the caption passes the same words check, the piece is not already recorded, and (with --commit) each address answers.
Meta's order: one child container per picture (is_carousel_item), one CAROUSEL container holding them with the caption,
then media_publish. The post is recorded in product data/brand_posts.json with kind "carousel"."""
import contextlib
import datetime as dt
import io
import json
import os
import re
import sys
import tempfile
import urllib.request
from pathlib import Path

import brand_post as b
import charter
import pieces

HERE = Path(__file__).resolve().parent
CARDS = HERE / "brand" / "carousels"
BASE = os.environ.get("CAROUSEL_BASE_URL", "https://upagaindogs.pages.dev").rstrip("/")
sys.path.insert(0, str(CARDS / "up-again"))
import make_cards                       # noqa: E402


def address(piece, i):
    return f"{BASE}/carousels/{piece}/card-{i}.jpg"


def caption_of(brand, piece):
    f = pieces.folder(brand, piece) / "5-check.md"
    text = f.read_text(encoding="utf-8") if f.exists() else ""
    found = pieces.sections(text).get("Caption") or (re.search(r"^Caption: *(.+)$", text, re.M) or [None, ""])[1]
    return found.strip()


def yes_line(brand, piece):
    f = pieces.folder(brand, piece) / "6-yes.md"
    lines = [x.strip() for x in f.read_text(encoding="utf-8").splitlines()] if f.exists() else []
    return next((x for x in lines if x and not x.startswith("#")), "")


def stamp(s):
    return dt.datetime.fromisoformat(s)


def limit_problems(brand, t):
    rows = b.load().get(brand, [])
    day = t.astimezone(b.ET).date()
    cap, gap = charter.limit("up_again_posts_per_day"), charter.limit("social_post_min_gap_minutes")
    why = []
    if sum(stamp(r["at"]).astimezone(b.ET).date() == day for r in rows) >= cap:
        why.append(f"{cap} posts already went out today (charter up_again_posts_per_day, US Eastern day)")
    stories = json.loads(b.STORIES.read_text(encoding="utf-8")) if b.STORIES.exists() else {}
    last = max([stamp(r["at"]) for r in rows] + [stamp(s["at"]) for s in stories.get(brand, [])], default=None)
    if last and (t - last).total_seconds() < gap * 60:
        why.append(f"the last post went out under {gap} minutes ago (charter social_post_min_gap_minutes)")
    return why


def reachable(u):
    """"" when the address answers with a picture, else why not. Read only."""
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, method="HEAD", headers={"User-Agent": "Mozilla/5.0"}), timeout=20)
        return "" if r.status == 200 and r.headers.get("Content-Type", "").startswith("image/") else f"{u} answered {r.status} {r.headers.get('Content-Type')}"
    except Exception as e:
        return f"{u} does not answer ({e})"


def checks(brand, piece, t, online):
    """(label, problems) for every check; every list empty means it may go out."""
    folder = CARDS / brand / piece
    spec = folder / "spec.json"
    cards = json.loads(spec.read_text(encoding="utf-8")) if spec.exists() else None
    caption = caption_of(brand, piece)
    out = [("SOCIAL_POST dial is auto", [] if charter.dial("SOCIAL_POST")[0] == "auto" else ["the dial is not auto"]),
           ("six stages done", pieces.gate(brand, piece, 6, on_disk=False)),
           ("6-yes.md holds a yes", [] if yes_line(brand, piece) else ["6-yes.md holds no yes line"]),
           ("cards pass the card check", [f"no {spec.relative_to(HERE)}"] if cards is None else make_cards.check(cards, folder)),
           ("caption present and clean", ([] if caption else ["5-check.md has no Caption"])
            + [f"caption: {w}" for w in make_cards.words_bad(caption)] + (["caption over 2200 characters"] if len(caption) > 2200 else [])),
           ("daily limit and gap", limit_problems(brand, t)),
           ("not posted before", [f"{piece} is already in the record"] if any(r["film"] == piece for r in b.load().get(brand, [])) else [])]
    if online:
        out.append(("every address answers", [x for x in (reachable(address(piece, i)) for i in range(1, len(cards or []) + 1)) if x]))
    return out


def log(*a, **k):
    import journal
    journal.record(*a, **k)


def send(brand, piece, n, caption):
    """Meta's order: a child container for each card, the CAROUSEL container over them, then publish. Returns the id."""
    ig = b.BRANDS[brand]["ig"]
    kids = []
    for i in range(1, n + 1):
        kids.append(b.call(brand, "POST", f"{ig}/media", image_url=address(piece, i), is_carousel_item="true")["id"])
        b.wait(brand, kids[-1])
    box = b.call(brand, "POST", f"{ig}/media", media_type="CAROUSEL", children=",".join(kids), caption=caption)["id"]
    b.wait(brand, box)
    return b.call(brand, "POST", f"{ig}/media_publish", creation_id=box)["id"]


def post(brand, piece, commit=False, t=None):
    """Print the plan and every check, send only with commit and only when all are ok. Returns the problems found."""
    t = t or b.now()
    cards = json.loads((CARDS / brand / piece / "spec.json").read_text(encoding="utf-8")) \
        if (CARDS / brand / piece / "spec.json").exists() else []
    n, caption = len(cards), caption_of(brand, piece)
    print(f"CAROUSEL {piece} for @{b.BRANDS[brand]['handle']}: {n} cards ({'COMMIT' if commit else 'DRY RUN, nothing is sent'})")
    for i in range(1, n + 1):
        print(f"  card {i}: brand/carousels/{brand}/{piece}/card-{i}.jpg -> {address(piece, i)}")
    print(f"  caption:\n{caption}\n  yes: {yes_line(brand, piece)}")
    results = checks(brand, piece, t, online=commit)
    for label, bad in results:
        print(f"  {label}: " + ("ok" if not bad else "REFUSED: " + "; ".join(bad)))
    if not commit:
        print("  addresses are not checked in a dry run; --commit checks each one first")
    why = [x for _, bad in results for x in bad]
    if why or not commit:
        print("NOT SENT" + ("" if commit else ": dry run") + (f" ({len(why)} problem(s))" if why else ""))
        return why
    mid = send(brand, piece, n, caption)
    try:
        url = b.call(brand, "GET", mid, fields="permalink").get("permalink")
    except Exception:
        url = None
    entry = {"film": piece, "at": t.isoformat(), "id": mid, "url": url, "ai_label": False, "kind": "carousel", "cards": n}
    data = b.load()
    data.setdefault(brand, []).append(entry)
    b.RECORD.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    log("SOCIAL_POST", b.BRANDS[brand]["key"], f"posted carousel {piece} on @{b.BRANDS[brand]['handle']}: {url}",
        "the owner's yes in the piece's 6-yes.md; how many a day: charter up_again_posts_per_day",
        f"remove by hand in the Instagram app (no delete for apps): {url}", metric="views", window_days=3)
    print(f"POSTED {piece}: {url}")
    return []


def code_of(ref):
    """The shortcode in an Instagram address (/p/CODE/, /reel/CODE/) or a bare code."""
    m = re.search(r"/(?:p|reel|tv)/([A-Za-z0-9_-]+)", ref)
    return m.group(1) if m else ref.strip().strip("/")


def find_media(brand, ref):
    """The brand's recent media row whose address holds the code, else None. Read only."""
    code = code_of(ref)
    rows = b.call(brand, "GET", f"{b.BRANDS[brand]['ig']}/media", limit=50,
                  fields="id,permalink,media_type,caption,timestamp,children{id}").get("data") or []
    return next((r for r in rows if code_of(r.get("permalink") or "") == code), None)


def record(brand, piece, ref, commit=False):
    """Record a carousel posted by hand. Prints the row and every check; writes only with commit and only when all are ok.
    Returns the problems found."""
    spec = CARDS / brand / piece / "spec.json"
    n = len(json.loads(spec.read_text(encoding="utf-8"))) if spec.exists() else 0
    caption = caption_of(brand, piece)
    m = find_media(brand, ref)
    kids = len(((m or {}).get("children") or {}).get("data") or [])
    same = " ".join(((m or {}).get("caption") or "").split()) == " ".join(caption.split())
    t = b.now()
    if m and m.get("timestamp"):
        t = dt.datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
    results = [("six stages done", pieces.gate(brand, piece, 6, on_disk=False)),
               ("6-yes.md holds a yes", [] if yes_line(brand, piece) else ["6-yes.md holds no yes line"]),
               ("not recorded before", [f"{piece} is already in the record"] if any(r["film"] == piece for r in b.load().get(brand, [])) else []),
               ("found in the recent media", [] if m else [f"no media with code {code_of(ref)} among the last 50 posts"]),
               ("is a carousel", [] if not m or m.get("media_type") == "CAROUSEL_ALBUM" else [f"media type is {m.get('media_type')}"]),
               (f"{n} cards in it", [] if not m or (n and kids == n) else [f"it has {kids} children, the piece has {n} cards"])]
    for label, bad in results:
        print(f"  {label}: " + ("ok" if not bad else "REFUSED: " + "; ".join(bad)))
    print("  caption equals the piece's: " + ("not checked, media not found" if not m else "yes" if same else "NO, reported only (it is not a refusal):\n    live:  "
                                              + repr((m.get("caption") or "")[:300]) + "\n    piece: " + repr(caption[:300])))
    print("  daily limit and gap, for information (already posted): " + ("ok" if not limit_problems(brand, t) else "; ".join(limit_problems(brand, t))))
    why = [x for _, bad in results for x in bad]
    entry = {"film": piece, "at": t.isoformat(), "id": (m or {}).get("id"), "url": (m or {}).get("permalink"),
             "ai_label": False, "kind": "carousel", "cards": n, "by_hand": True}
    if m and not same:
        entry["caption_differs"] = True
    print(f"  row: {json.dumps(entry)}")
    if why or not commit:
        print("NOT RECORDED" + ("" if commit else ": dry run") + (f" ({len(why)} problem(s))" if why else ""))
        return why
    data = b.load()
    data.setdefault(brand, []).append(entry)
    b.RECORD.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    log("SOCIAL_POST", b.BRANDS[brand]["key"], f"recorded carousel {piece} posted by hand on @{b.BRANDS[brand]['handle']}: {entry['url']}",
        "the owner's yes in the piece's 6-yes.md; posted by hand in the app (no Schedule there)",
        f"remove by hand in the Instagram app (no delete for apps): {entry['url']}", metric="views", window_days=3)
    print(f"RECORDED {piece}: {entry['url']}")
    return []


def selftest():
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'PASS' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    global CARDS, reachable, log
    real = dict(CARDS=CARDS, reachable=reachable, log=log, call=b.call, wait=b.wait, RECORD=b.RECORD, STORIES=b.STORIES,
                ROOT=pieces.ROOT, dial=charter.dial, limit=charter.limit)
    calls = []

    def fake(brand, method, path, **kw):
        calls.append((method, path, {k: v for k, v in kw.items() if k != "access_token"}))
        return {"id": f"id{len(calls)}"} if method == "POST" else {"permalink": "https://www.instagram.com/p/TEST/"}
    utc, brand, piece = dt.timezone.utc, "up-again", "tip-test"
    t0 = dt.datetime(2026, 12, 14, 18, 0, tzinfo=utc)
    good = {
        "1-idea.md": '## Tests\nA\n\n## Proven reference\npeek-a, 1,499 views\n\n## Research\n"for my friends" (reviews)\n\n'
                     '## Go\n"go" (owner, 2026-11-22)\n',
        "2-chain.md": "| Beat | Shown | Answers | Leaves open |\n|---|---|---|---|\n| 0 s | a | opens | why? |\n"
                      "| 1 s | b | why: c | who? |\n| 2 s | d | who: e | send it |\n\n## Read off the chain\n"
                      "- Joke: j\n- Hook: h\n- Payoff on the product: p\n- Proven hook, moved: m\n",
        "3-shots.md": "| Shot | File | Checked against | Seen |\n|---|---|---|---|\n| one | `clip.mp4` | the photo | the face holds |\n",
        "4-cut.md": "# 4. Cut\n\nThe tool's check passes.\n",
        "5-check.md": "## Seen\n`sheet.jpg`, 4 a second\n\n## Guessed\nthe sound\n\n## Caption\nThree tips for old dogs. Ask your vet first.\n",
        "6-yes.md": '"Yes, send it" (owner, 2026-12-13)\n'}
    spec = [{"text": ["Tip one."], "source": "the Up Again page"}, {"text": ["Tip two."], "source": "the Up Again page"},
            {"text": ["Come and meet the others."], "club": True}]
    try:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            pieces.ROOT = tmp / "experts" / "brands"
            CARDS = tmp / "cards"
            d = pieces.folder(brand, piece)
            d.mkdir(parents=True)
            for k, v in good.items():
                (d / k).write_text(v, encoding="utf-8")
            (CARDS / brand / piece).mkdir(parents=True)
            (CARDS / brand / piece / "spec.json").write_text(json.dumps(spec), encoding="utf-8")
            make_cards.make(CARDS / brand / piece)
            b.RECORD, b.STORIES = tmp / "brand_posts.json", tmp / "brand_stories.json"
            b.call, b.wait, reachable, log = fake, lambda *a: None, lambda u: "", lambda *a, **k: None
            charter.dial = lambda kind, today=None: ("auto", {})
            charter.limit = lambda name, today=None: {"up_again_posts_per_day": 4, "social_post_min_gap_minutes": 50}[name]

            def run(commit, t=t0):
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    why = post(brand, piece, commit, t)
                return why, out.getvalue()

            why, text = run(False)
            want("dry run sends nothing and writes nothing", why == [] and not calls and not b.RECORD.exists())
            want("dry run prints every address, the caption and the checks",
                 all(address(piece, i) in text for i in (1, 2, 3)) and "Ask your vet first" in text and "daily limit and gap: ok" in text)
            (d / "6-yes.md").write_text("# 6. Yes: tip-test\n\n", encoding="utf-8")
            why, _ = run(True)
            want("an empty 6-yes.md is refused and nothing is sent", any("no yes line" in x for x in why) and not calls and not b.RECORD.exists())
            (d / "6-yes.md").write_text(good["6-yes.md"], encoding="utf-8")
            row = lambda at: {"film": "x", "at": at.isoformat(), "id": "1", "kind": "reel"}
            b.RECORD.write_text(json.dumps({brand: [row(t0 - dt.timedelta(hours=h)) for h in (5, 4, 3, 2)]}), encoding="utf-8")
            why, _ = run(True)
            want("4 posts already today is refused over the daily limit", any("already went out today" in x for x in why) and not calls)
            b.RECORD.write_text(json.dumps({brand: [row(t0 - dt.timedelta(minutes=10))]}), encoding="utf-8")
            why, _ = run(True)
            want("a post 10 minutes ago is refused over the gap", any("minutes ago" in x for x in why) and not calls)
            b.RECORD.write_text(json.dumps({brand: [row(t0 - dt.timedelta(hours=3))]}), encoding="utf-8")
            why, _ = run(True)
            ig = b.BRANDS[brand]["ig"]
            want("3 cards go out in Meta's order: 3 children, the CAROUSEL container, publish", why == [] and calls[:5] == [
                ("POST", f"{ig}/media", {"image_url": address(piece, 1), "is_carousel_item": "true"}),
                ("POST", f"{ig}/media", {"image_url": address(piece, 2), "is_carousel_item": "true"}),
                ("POST", f"{ig}/media", {"image_url": address(piece, 3), "is_carousel_item": "true"}),
                ("POST", f"{ig}/media", {"media_type": "CAROUSEL", "children": "id1,id2,id3", "caption": good["5-check.md"].split("## Caption\n")[1].strip()}),
                ("POST", f"{ig}/media_publish", {"creation_id": "id4"})])
            rows = json.loads(b.RECORD.read_text(encoding="utf-8"))[brand]
            want("the record row is written with kind carousel, film, id, url and time",
                 len(rows) == 2 and rows[-1]["kind"] == "carousel" and rows[-1]["film"] == piece and rows[-1]["id"] == "id5"
                 and rows[-1]["url"].startswith("https://www.instagram.com/") and rows[-1]["at"] == t0.isoformat())
            n = len(calls)
            why, _ = run(True, t0 + dt.timedelta(hours=2))
            want("the same piece is refused a second time", any("already in the record" in x for x in why) and len(calls) == n)
            # record: a carousel posted by hand
            b.RECORD.write_text(json.dumps({brand: []}), encoding="utf-8")
            live = {"id": "m9", "permalink": "https://www.instagram.com/p/HAND1/", "media_type": "CAROUSEL_ALBUM",
                    "caption": good["5-check.md"].split("## Caption\n")[1].strip(), "timestamp": "2026-12-21T18:00:05+0000",
                    "children": {"data": [{"id": "c1"}, {"id": "c2"}, {"id": "c3"}]}}
            other = {"id": "m8", "permalink": "https://www.instagram.com/p/OTHER/", "media_type": "IMAGE"}
            media, n0 = [other, live], len(calls)
            b.call = lambda brand, method, path, **kw: {"data": media} if method == "GET" and path.endswith("/media") else fake(brand, method, path, **kw)

            def rec(ref="https://www.instagram.com/p/HAND1/?img_index=1", commit=False):
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    why = record(brand, piece, ref, commit)
                return why, out.getvalue()

            why, text = rec()
            want("record dry run writes nothing and prints the row with by_hand", why == [] and '"by_hand": true' in text and not b.load()[brand])
            why, _ = rec(commit=True)
            row = b.load()[brand][-1] if b.load()[brand] else {}
            want("record --commit writes the carousel row, by hand, id and url from the lookup, time from Instagram",
                 why == [] and row.get("kind") == "carousel" and row.get("by_hand") is True and row.get("id") == "m9"
                 and row.get("cards") == 3 and row.get("film") == piece and row.get("at") == "2026-12-21T18:00:05+00:00"
                 and "caption_differs" not in row)
            want("record sent nothing to Meta but the one read", all(c[0] == "GET" for c in calls[n0:]) and len(b.load()[brand]) == 1)
            why, _ = rec(commit=True)
            want("record refuses a piece already recorded", any("already in the record" in x for x in why) and len(b.load()[brand]) == 1)
            b.RECORD.write_text(json.dumps({brand: []}), encoding="utf-8")
            media[1] = dict(live, children={"data": [{"id": "c1"}, {"id": "c2"}]})
            why, _ = rec(commit=True)
            want("record refuses a different number of children", any("2 children" in x for x in why) and not b.load()[brand])
            media[1] = dict(live, media_type="IMAGE")
            why, _ = rec(commit=True)
            want("record refuses a media that is not a carousel", any("media type is IMAGE" in x for x in why) and not b.load()[brand])
            media[1] = dict(live, caption="Another caption.")
            why, text = rec("HAND1", commit=True)
            want("record reports a different caption, still records by bare code, and marks it",
                 why == [] and "NO, reported only" in text and b.load()[brand][-1].get("caption_differs") is True)
            b.RECORD.write_text(json.dumps({brand: []}), encoding="utf-8")
            why, _ = rec("https://www.instagram.com/p/NOPE/", commit=True)
            want("record refuses an address not in the recent media", any("no media with code NOPE" in x for x in why) and not b.load()[brand])
            (d / "6-yes.md").write_text("# 6. Yes: tip-test\n\n", encoding="utf-8")
            why, _ = rec(commit=True)
            want("record refuses a piece with no yes", any("no yes line" in x for x in why) and not b.load()[brand])
    finally:
        CARDS, reachable, log = real["CARDS"], real["reachable"], real["log"]
        b.call, b.wait, b.RECORD, b.STORIES = real["call"], real["wait"], real["RECORD"], real["STORIES"]
        pieces.ROOT, charter.dial, charter.limit = real["ROOT"], real["dial"], real["limit"]
    print("PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = [a for a in sys.argv[1:] if a.startswith("--")]
    brand = next((f.split("=", 1)[1] for f in flags if f.startswith("--brand=")), "up-again")
    if "--selftest" in flags:
        sys.exit(0 if selftest() else 1)
    if brand not in b.BRANDS or not (len(args) == 2 and args[0] == "post" or len(args) == 3 and args[0] == "record"):
        raise SystemExit(__doc__)
    try:
        if args[0] == "record":
            sys.exit(1 if record(brand, args[1], args[2], "--commit" in flags) else 0)
        sys.exit(1 if post(brand, args[1], "--commit" in flags) else 0)
    except (b.Stop, RuntimeError) as e:
        raise SystemExit(f"STOPPED: {e}")
