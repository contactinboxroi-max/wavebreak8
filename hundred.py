#!/usr/bin/env python3
"""hundred.py - the rule of 100: how many primary actions went out on a day, against 100. READ-ONLY.

Owner, 2026-11-22: "I want to apply the rule of 100 of Alex Hormozi on as many daily actions as I can
with your automations." The rule, and what counts as a primary action: research/findings/2026-11-22-q-0005.md.
A primary action here is one shot that can reach a new person or move a buyer, done by the store's
automations and recorded where its tool records it. Each kind's daily ceiling is the owner's (python
charter.py); this only counts, so the gap to 100 shows which ceiling holds the count down.

    python hundred.py              # yesterday (UTC), by kind
    python hundred.py 2026-11-21   # that day
    python hundred.py --selftest
"""
import datetime as dt
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "product data"
TARGET = 100


def _brand_rows(name, field, only=None):
    try:
        d = json.loads((DATA / name).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return [(r.get(field) or "")[:10] for rows in d.values() if isinstance(rows, list) for r in rows
            if (only is None or r.get(only)) and not r.get("failed")]   # a failed schedule never posted


def _journal(kind):
    out = []
    try:
        for line in (DATA / "autonomy" / "journal.jsonl").read_text(encoding="utf-8").splitlines():
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if e.get("class") == kind and not e.get("dry_run"):
                out.append(e.get("date", ""))
    except OSError:
        return None
    return out


def _join(*parts):
    """Rows from several records; None only when none of them could be read."""
    read = [p for p in parts if p is not None]
    return None if not read else [d for p in read for d in p]


def counts(day, sources=None):
    """{kind: count or None when its record could not be read} for one day."""
    if sources is None:
        import research
        sources = {
            "Instagram posts (Reels and stills)": _brand_rows("brand_posts.json", "at"),
            "Facebook Reels": _brand_rows("brand_posts.json", "at", only="fb"),
            "TikTok films": _brand_rows("tiktok_posts.json", "scheduled_for"),
            # the day's Story (the noon Reel shared again) is recorded on its Reel's row; profile cards in their own file
            "Instagram Stories": _join(_brand_rows("brand_stories.json", "at"),
                                       _brand_rows("brand_posts.json", "at", only="story")),
            "comment replies": _journal("COMMENT_REPLY"),
            "offers to watchers": _journal("GROWTH"),
            "research findings": [f["date"] for f in research.findings()],
        }
    return {k: (None if v is None else v.count(day)) for k, v in sources.items()}


def line(day):
    c = counts(day)
    total = sum(v for v in c.values() if v)
    return f"{total} of {TARGET} primary actions on {day} (python hundred.py {day})"


def main(argv):
    if "--selftest" in argv:
        c = counts("2026-11-21", {"a": ["2026-11-21", "2026-11-21", "2026-11-20"], "b": None, "c": []})
        ok = c == {"a": 2, "b": None, "c": 0}
        print("selftest ok" if ok else f"SELFTEST FAILED: {c}")
        return 0 if ok else 1
    day = argv[0] if argv else str(dt.datetime.now(dt.timezone.utc).date() - dt.timedelta(days=1))
    c = counts(day)
    for k, v in c.items():
        print(f"  {k:<36} {'could not read' if v is None else v}")
    total = sum(v for v in c.values() if v)
    print(f"{total} of {TARGET} primary actions on {day}" + ("" if total >= TARGET else f", {TARGET - total} short"))
    return 1 if None in c.values() else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
