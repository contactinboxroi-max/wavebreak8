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
inbox.py puts these lines in the owner's daily message.
"""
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
    return {l["key"] for l in _load("listings.json", {"listings": []})["listings"] if l.get("key")}


def stale(live, posted, planned, pins, schedule):
    """[plain lines] for every post or planned post about a key not in `live`."""
    out = []
    done = {str(p.get("n")) for p in posted}
    for p in posted:
        if p.get("key") not in live and not p.get("deleted"):
            out.append(f"Facebook and Instagram post {p['n']} shows {p['key']}, which is no longer "
                       f"live. Remove it: Facebook {p['facebook']['url']} (or python meta_post.py "
                       f"delete {p['n']}), Instagram {p['instagram']['url']} by hand.")
    for p in planned:
        if p.get("key") not in live and str(p.get("n")) not in done:
            out.append(f"Planned post {p['n']} ({p.get('when', '')[:10]}) is for {p['key']}, which "
                       f"is no longer live. It will not go out; replace it in the batch.")
    seen = set()
    for key, rec in pins.items():
        listing = key.split("::")[0]
        if listing not in live and rec.get("pinId"):
            seen.add(rec["pinId"])
            out.append(f"Pinterest pin {rec['pinId']} links to {listing}, which is no longer live. "
                       f"Remove it in Pinterest: https://www.pinterest.com/pin/{rec['pinId']}/")
    for r in schedule:
        if r.get("listing") not in live and r.get("pinId") and r["pinId"] not in seen:
            out.append(f"Pinterest pin {r['pinId']} links to {r['listing']}, which is no longer "
                       f"live. Remove it in Pinterest: https://www.pinterest.com/pin/{r['pinId']}/")
    return out


def read():
    return stale(live_keys(),
                 _load("product data/meta_posted.json", {"posts": []}).get("posts", []),
                 _load("product data/meta_batch.json", {"posts": []}).get("posts", []),
                 _load("docs/marketing/pinterest_posted.json", {"posted": {}}).get("posted", {}),
                 _load("product data/pin_schedule.json", {"rows": []}).get("rows", []))


def selftest():
    fb = {"url": "f"}
    posted = [{"n": 1, "key": "live-one", "facebook": fb, "instagram": fb},
              {"n": 2, "key": "gone", "facebook": fb, "instagram": fb},
              {"n": 3, "key": "gone", "facebook": fb, "instagram": fb, "deleted": "2026-10-01"}]
    planned = [{"n": 2, "key": "gone"}, {"n": 4, "key": "gone", "when": "2026-10-05T01:00:00Z"},
               {"n": 5, "key": "live-one"}]
    pins = {"gone::P3a": {"pinId": "9"}, "live-one": {"pinId": "8"}}
    schedule = [{"listing": "gone", "pinId": "9"}, {"listing": "gone2", "pinId": None}]
    lines = stale({"live-one"}, posted, planned, pins, schedule)
    checks = [
        ("a live product's post is left alone", not any("live-one" in l for l in lines)),
        ("a dead product's post is reported once", sum("post 2 shows" in l for l in lines) == 1),
        ("a post already deleted is not reported", not any("post 3" in l for l in lines)),
        ("a planned post for a dead product is reported", any("Planned post 4" in l for l in lines)),
        ("a planned post already made is not reported twice", not any("Planned post 2" in l for l in lines)),
        ("a dead product's pin is reported once", sum("pin 9" in l for l in lines) == 1),
        ("an unposted pin row is not reported", not any("gone2" in l for l in lines)),
    ]
    for label, ok in checks:
        print(f"  {label} {'OK' if ok else 'FAIL'}")
    return all(ok for _, ok in checks)


def main():
    if "--selftest" in sys.argv[1:]:
        return 0 if selftest() else 1
    lines = read()
    print("\n".join(lines) if lines else "Every post is about a live listing.")
    return 10 if lines else 0


if __name__ == "__main__":
    sys.exit(main())
