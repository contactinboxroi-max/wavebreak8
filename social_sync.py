#!/usr/bin/env python3
"""social_sync.py - posts about products that are no longer live. READ-ONLY.

Owner, 2026-10-01: Facebook, Instagram and Pinterest stay in step with the live eBay listings,
and the owner is told when a dead product's post needs removing. Posting is already safe
(meta_post.py refuses a product that is not live); this covers what was posted, or planned,
before the listing ended. It tells; it removes nothing (a post's removal is the owner's call).

Live means a key in listings.json, the registry of live listings. Read here:
  product data/meta_posted.json      Facebook and Instagram posts made (meta_post.py)
  product data/meta_batch.json       Facebook and Instagram posts planned, not yet made
  docs/marketing/pinterest_posted.json   pins made (marketing_pins_post.py)
  product data/pin_schedule.json     pins posted from the schedule

    python social_sync.py              # one line per post to remove; exit 10 if any, else 0
    python social_sync.py --selftest
    python social_sync.py --commit     # the daily routine: does what it can by itself
    python social_sync.py pin-removed <pinId>   # the owner removed a pin by hand

REMOVAL NEEDS NO YES (owner, 2026-10-01: "a dead product's post doesn't need my approval to be
removed"). --commit deletes the Facebook post (the SOCIAL_POST dial, through tickets.allowed)
and drops a planned post from the batch. Two cannot be done from here and stay as lines in the
owner's message until done: Instagram (its API has no delete; the line goes by itself once the
post is gone) and Pinterest (no API access yet, and a removed pin cannot be told apart from a
live one from the cloud, so the owner replies "pin removed").
inbox.py puts these lines in the owner's daily message.
"""
import datetime as dt
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent


def _load(rel, empty):
    try:
        return json.loads((HERE / rel).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return empty


def live_keys():
    """Live eBay listings, and the Etsy designs posted as "etsy-<slug>" (owner "Yes 1 to 7 plus
    drafts", 2026-10-24); a retired design leaves, so its posts are removed like a dead product's.
    A page post (meta_post.PAGES, 2026-11-01) is live while every listing on its page is."""
    from meta_post import PAGES
    etsy = {f"etsy-{x['slug']}" for x in _load("product data/etsy/listings.json", []) if not x.get("retired")}
    live = {l["key"] for l in _load("listings.json", {"listings": []})["listings"] if l.get("key")} | etsy
    return live | {k for k, pg in PAGES.items() if set(pg["items"]) <= live}


def ig_exists(media_id):
    """True, False (gone), or None (could not tell). Instagram has no API delete, but a removed
    post's id stops resolving ("does not exist"), measured 2026-10-01."""
    try:
        import meta_post as M
        M.call("GET", media_id, fields="id")
        return True
    except Exception as e:  # noqa: BLE001, any failure is reported as "could not tell"
        return False if "does not exist" in str(e) else None


def stale(live, posted, planned, pins, schedule, ig=ig_exists):
    """[plain lines] for every post or planned post about a key not in `live` that is still up."""
    out = []
    done = {str(p.get("n")) for p in posted}
    for p in posted:
        if p.get("key") in live:
            continue
        if not p.get("deleted"):
            out.append(f"Facebook and Instagram post {p['n']} shows {p['key']}, which is no longer "
                       f"live. The daily run removes the Facebook post: {p['facebook']['url']}")
        there = ig(p["instagram"]["id"]) if not p.get("instagram_gone") else False
        if there:
            out.append(f"Remove Instagram post {p['n']} by hand ({p['key']} is no longer live; "
                       f"Instagram has no delete for apps): {p['instagram']['url']}")
        elif there is None:
            out.append(f"Could not check whether Instagram post {p['n']} ({p['key']}, no longer "
                       f"live) is still up: {p['instagram']['url']}")
    for p in planned:
        if p.get("key") not in live and str(p.get("n")) not in done and not p.get("dropped"):
            out.append(f"Planned post {p['n']} ({p.get('when', '')[:10]}) is for {p['key']}, which "
                       f"is no longer live. The daily run drops it from the batch.")
    seen = set()
    rows = [(k.split("::")[0], r) for k, r in pins.items()] + [(r.get("listing"), r) for r in schedule]
    for listing, rec in rows:
        pin = rec.get("pinId")
        if listing not in live and pin and pin not in seen and not rec.get("removed"):
            seen.add(pin)
            out.append(f"Remove Pinterest pin {pin} by hand ({listing} is no longer live), then "
                       f"reply \"pin removed\": https://www.pinterest.com/pin/{pin}/")
    return out


POSTED = "product data/meta_posted.json"
BATCH = "product data/meta_batch.json"
PINS = "docs/marketing/pinterest_posted.json"
SCHEDULE = "product data/pin_schedule.json"


def _save(rel, data):
    """Written back in the file's own indent (the meta files use 1, the Pinterest files 2), so a
    one-field change stays a one-line diff."""
    old = (HERE / rel).read_text(encoding="utf-8") if (HERE / rel).exists() else ""
    ind = len(old.split("\n")[1]) - len(old.split("\n")[1].lstrip(" ")) if old.count("\n") > 1 else 1
    (HERE / rel).write_text(json.dumps(data, indent=ind or 1, ensure_ascii=False) + "\n",
                            encoding="utf-8")


def commit():
    """What can be done from here, done: the Facebook post deleted, a planned post dropped, an
    Instagram post the owner removed marked gone. [plain lines] of what was done."""
    import meta_post as M
    import tickets
    live, out = live_keys(), []
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    data = _load(POSTED, {"posts": []})
    for p in data["posts"]:
        if p.get("key") in live:
            continue
        if not p.get("deleted"):
            ok, why, card = tickets.allowed("SOCIAL_POST", p["key"], remove=f"post {p['n']}")
            if not ok:
                out.append(f"Facebook post {p['n']} ({p['key']}) NOT removed: {why}")
                continue
            M.call("DELETE", p["facebook"]["id"])
            p["deleted"], p["removedBecause"] = now, "listing no longer live"
            tickets.redeem(card["id"])
            out.append(f"Removed Facebook post {p['n']} ({p['key']}, no longer live).")
        if not p.get("instagram_gone") and ig_exists(p["instagram"]["id"]) is False:
            p["instagram_gone"] = now
            out.append(f"Instagram post {p['n']} ({p['key']}) is gone.")
    _save(POSTED, data)
    batch = _load(BATCH, {"posts": []})
    done = {str(p.get("n")) for p in data["posts"]}
    for p in batch.get("posts", []):
        if p.get("key") not in live and str(p.get("n")) not in done and not p.get("dropped"):
            p["dropped"] = f"{now[:10]}: {p['key']} no longer live"
            out.append(f"Dropped planned post {p['n']} ({p['key']}, no longer live) from the batch.")
    _save(BATCH, batch)
    return out


def pin_removed(pin):
    """The owner removed a pin by hand: mark it, so its line stops."""
    hit = 0
    for rel, rows in ((PINS, lambda d: d.get("posted", {}).values()), (SCHEDULE, lambda d: d.get("rows", []))):
        d = _load(rel, {})
        for r in rows(d):
            if str(r.get("pinId")) == str(pin):
                r["removed"] = dt.date.today().isoformat()
                hit += 1
        _save(rel, d)
    return hit


def read():
    return stale(live_keys(), _load(POSTED, {"posts": []}).get("posts", []),
                 _load(BATCH, {"posts": []}).get("posts", []),
                 _load(PINS, {"posted": {}}).get("posted", {}),
                 _load(SCHEDULE, {"rows": []}).get("rows", []))


def selftest():
    fb = {"url": "f", "id": "live-ig"}
    posted = [{"n": 1, "key": "live-one", "facebook": fb, "instagram": fb},
              {"n": 2, "key": "gone", "facebook": fb, "instagram": fb},
              {"n": 3, "key": "gone", "facebook": fb, "instagram": fb, "deleted": "2026-10-01"}]
    planned = [{"n": 2, "key": "gone"}, {"n": 4, "key": "gone", "when": "2026-10-05T01:00:00Z"},
               {"n": 5, "key": "live-one"}]
    pins = {"gone::P3a": {"pinId": "9"}, "live-one": {"pinId": "8"}}
    schedule = [{"listing": "gone", "pinId": "9"}, {"listing": "gone2", "pinId": None}]
    posted[2]["instagram"] = {"url": "i", "id": "gone-ig"}
    lines = stale({"live-one"}, posted, planned + [{"n": 6, "key": "gone", "dropped": "x"}],
                  pins, schedule, ig=lambda i: i != "gone-ig")
    removed = stale(set(), [], [], {"x": {"pinId": "7", "removed": "2026-10-01"}}, [], ig=lambda i: True)
    checks = [
        ("a live product's post is left alone", not any("live-one" in l for l in lines)),
        ("a dead product's Facebook post is reported once", sum("post 2 shows" in l for l in lines) == 1),
        ("its Instagram post asks for removal by hand while it is up",
         any("Remove Instagram post 2" in l for l in lines)),
        ("a deleted post whose Instagram is gone is not reported", not any("post 3" in l for l in lines)),
        ("a planned post for a dead product is reported", any("Planned post 4" in l for l in lines)),
        ("a planned post already made is not reported twice", not any("Planned post 2" in l for l in lines)),
        ("a dropped planned post is not reported", not any("post 6" in l for l in lines)),
        ("a dead product's pin is reported once", sum("pin 9" in l for l in lines) == 1),
        ("an unposted pin row is not reported", not any("gone2" in l for l in lines)),
        ("a pin the owner removed is not reported", removed == []),
    ]
    for label, ok in checks:
        print(f"  {label} {'OK' if ok else 'FAIL'}")
    return all(ok for _, ok in checks)


def main():
    if "--selftest" in sys.argv[1:]:
        return 0 if selftest() else 1
    a = sys.argv[1:]
    if a[:1] == ["pin-removed"] and len(a) > 1:
        n = pin_removed(a[1])
        print(f"Marked pin {a[1]} removed in {n} record(s)." if n else f"No record of pin {a[1]}.")
        return 0 if n else 1
    if "--commit" in a:
        for line in commit():
            print(line)
    lines = read()
    print("\n".join(lines) if lines else "Every post is about a live listing.")
    return 10 if lines else 0


if __name__ == "__main__":
    sys.exit(main())
