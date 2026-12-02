#!/usr/bin/env python3
"""research.py - the research machine: a queue of questions, one finding per answer, and a check
that every finding lands in each part of the business it touches.

Built 2026-11-22 (owner: "research like there's no tomorrow. I want a non stop machine. integrate
all the research into all other areas of the business", then "I want to post the best possible
content and Mark said it stems from the research"). The method is research/CLAUDE.md.

WHY A CHECK AND NOT A HABIT. Until now research was a dated doc per ask (docs/*-research-*.md, 15+
of them), read once by the session that wrote it. A finding that changes nothing in the file where
the work is decided is lost the day its session ends. So a finding is not done until its "Lands
in" names, for every area it touches, what happened there: a file changed that points back to the
finding (changed), a store action waiting for the owner's yes through tickets.py (card), a decision
only the owner can make (owner, shown in the daily message), or why nothing (none). `check` fails
otherwise.

A question's state is worked out from the findings, never stored: answered when a finding names
it, so the queue cannot say "open" about something already answered.

    python research.py                 # one line per area: open, answered in 7 days, last answer
    python research.py next [n]        # what to research next (default 1)
    python research.py ask <area>[,<area>] "<question>" --done-when "<what a right answer shows>" [--why "..."] [--p 1|2|3]
    python research.py for <area> [n]  # the area's latest answers: read before deciding work there
    python research.py owner           # decisions research is waiting on from the owner
    python research.py areas           # every area and the file its findings land in
    python research.py check           # form check of the queue and every finding (exit 1 on a fault)
    python research.py --selftest
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
DIR = HERE / "research"
QUEUE = DIR / "queue.json"
FINDINGS = DIR / "findings"

# Every part of the business, the charter goal it serves (python charter.py; "brand" is the brand
# account's loop, social/CLAUDE.md), and the one file where a finding about it is written so the
# work there changes. One home per area.
AREAS = {
    "films":       ("brand",           "experts/brands/old-man-winter/evidence.md", "proven film shapes, hooks and references for the brand"),
    "audience":    ("brand",           "experts/brands/old-man-winter/audience.md", "who buys the masks and whom they send films to"),
    "upagain-films":    ("up-again",  "experts/brands/up-again/evidence.md", "proven film shapes for Up Again: old dogs, beds, steps"),
    "upagain-audience": ("up-again",  "experts/brands/up-again/audience.md", "owners of small old dogs: their words, doubts and whom they send films to"),
    "platforms":   ("brand",           "experts/04_platforms/METHOD.md",            "Instagram and TikTok rules, limits and rewards"),
    "pages":       ("brand",           "docs/shop.md",                              "the brand's own pages and checkout"),
    "ebay-search": ("feedback-runway", "docs/traffic.md",                           "where the listings sit in eBay search and why buyers click and buy"),
    "products":    ("feedback-runway", "docs/lanes.md",                             "new products and the second brand"),
    "profit":      ("profit",          "docs/strategy.md",                          "prices, fees, spend, what the store keeps"),
    "orders":      ("orders-arrive",   "docs/delivery.md",                          "shipping times, carriers, what buyers are promised and get"),
    "suppliers":   ("no-loss",         "docs/us-suppliers.md",                      "suppliers, US stock, backups, landed cost"),
    "standing":    ("standing",        "docs/account-standing.md",                  "seller level, feedback, defects"),
}
VERBS = ("changed", "card", "owner", "decided", "none")
SECTIONS = ("Answer", "Sources", "Trust", "Lands in")
DASHES = (chr(0x2014), chr(0x2013))


class ResearchError(Exception):
    pass


def load_queue():
    if not QUEUE.exists():
        return []
    try:
        return json.loads(QUEUE.read_text(encoding="utf-8"))["questions"]
    except (ValueError, KeyError) as e:
        raise ResearchError(f"{QUEUE.name} is not a valid queue: {e}")


def save_queue(questions):
    QUEUE.write_text(json.dumps({"_note": "The research queue (research/CLAUDE.md, python research.py). A question's "
                                 "state is worked out from research/findings/, never stored here.",
                                 "questions": questions}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def parse(path):
    """A finding file into its header fields, its sections and its 'Lands in' lines."""
    text = path.read_text(encoding="utf-8")
    head = dict(re.findall(r"^(Question|Areas|Date): *(.+)$", text, re.M))
    sections, name = {}, None
    for line in text.splitlines():
        m = re.match(r"^## (.+?)\s*$", line)
        if m:
            name = m.group(1)
            sections[name] = ""
        elif name:
            sections[name] += line + "\n"
    return {"path": path, "id": head.get("Question", "").strip(), "date": head.get("Date", "").strip(),
            "areas": [a.strip() for a in head.get("Areas", "").split(",") if a.strip()], "sections": sections,
            "lands": re.findall(r"^- *([\w-]+): *(\w+) *(.*)$", sections.get("Lands in", ""), re.M)}


def findings():
    return [parse(p) for p in sorted(FINDINGS.glob("*.md"))] if FINDINGS.exists() else []


def faults(questions, found):
    out, ids = [], set()
    for q in questions:
        for k in ("id", "areas", "question", "done_when", "asked"):
            if not q.get(k):
                out.append(f"queue {q.get('id', '?')}: no {k}")
        bad = [a for a in q.get("areas", []) if a not in AREAS]
        if bad:
            out.append(f"queue {q.get('id')}: unknown area {', '.join(bad)} (python research.py areas)")
        if q.get("id") in ids:
            out.append(f"queue {q['id']}: id used twice")
        ids.add(q.get("id"))
    for f in found:
        name = f["path"].name
        if f["id"] not in ids:
            out.append(f"{name}: Question: {f['id'] or '(none)'} is not in the queue")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", f["date"]):
            out.append(f"{name}: no Date: YYYY-MM-DD")
        for s in SECTIONS:
            if not f["sections"].get(s, "").strip():
                out.append(f"{name}: section '## {s}' missing or empty")
        if "http" not in f["sections"].get("Sources", ""):
            out.append(f"{name}: no source link")
        landed = {a for a, _, _ in f["lands"]}
        for a in f["areas"]:
            if a not in AREAS:
                out.append(f"{name}: unknown area {a}")
            elif a not in landed:
                out.append(f"{name}: does not say where it lands in {a}")
        for a, verb, rest in f["lands"]:
            if verb not in VERBS:
                out.append(f"{name}: '{a}: {verb}' must be one of {', '.join(VERBS)}")
            elif verb == "changed":
                path = rest.split(" ", 1)[0].strip("`")
                target = HERE / path
                if not target.is_file():
                    out.append(f"{name}: changed {path}, which does not exist")
                elif name not in target.read_text(encoding="utf-8", errors="ignore"):
                    out.append(f"{name}: {path} does not point back to this finding")
            elif not rest.strip():
                out.append(f"{name}: '{a}: {verb}' says nothing")
    for p in [QUEUE, DIR / "CLAUDE.md", *(FINDINGS.glob("*.md") if FINDINGS.exists() else [])]:
        if p.exists() and any(d in p.read_text(encoding="utf-8") for d in DASHES):
            out.append(f"{p.name}: has an em or en dash")
    return out


def open_questions(questions, found):
    done = {f["id"] for f in found}
    return [q for q in questions if q["id"] not in done and not q.get("dropped")]


def pick(questions, found, n=1):
    """Most urgent first (p1 before p3), then the area researched longest ago so no area starves,
    then the oldest question."""
    last = {}
    for f in found:
        for a in f["areas"]:
            last[a] = max(last.get(a, ""), f["date"])
    return sorted(open_questions(questions, found),
                  key=lambda q: (q.get("p", 2), min(last.get(a, "") for a in q["areas"]), q["asked"]))[:n]


def owner_lines(found):
    return [(f, rest) for f in found for _, verb, rest in f["lands"] if verb == "owner"]


def summary(today=None):
    """One line for the daily message (inbox.py)."""
    today = today or dt.date.today()
    try:
        questions, found = load_queue(), findings()
    except ResearchError as e:
        return f"could not read the research queue: {e}"
    week = str(today - dt.timedelta(days=7))
    bad = faults(questions, found)
    return (f"{len(open_questions(questions, found))} question(s) open, "
            f"{sum(f['date'] >= week for f in found)} answered in 7 days, "
            f"{len(owner_lines(found))} waiting on the owner's decision (python research.py owner)"
            + (f"; {len(bad)} fault(s), python research.py check" if bad else ""))


def main(argv):
    if "--selftest" in argv:
        return 0 if selftest() else 1
    cmd, args = (argv[0], argv[1:]) if argv else ("status", [])
    try:
        questions, found = load_queue(), findings()
    except ResearchError as e:
        print(f"COULD NOT READ: {e}")
        return 1
    if cmd == "status":
        open_q = open_questions(questions, found)
        week = str(dt.date.today() - dt.timedelta(days=7))
        for a in AREAS:
            mine = [f for f in found if a in f["areas"]]
            print(f"{a:<12} open {sum(a in q['areas'] for q in open_q):>2}  answered 7d "
                  f"{sum(f['date'] >= week for f in mine):>2}  last {max((f['date'] for f in mine), default='never')}")
        print(summary())
        return 1 if faults(questions, found) else 0
    if cmd == "next":
        for q in pick(questions, found, int(args[0]) if args else 1):
            print(f"{q['id']} [p{q.get('p', 2)}] {','.join(q['areas'])}: {q['question']}\n"
                  f"   done when: {q['done_when']}" + (f"\n   why: {q['why']}" if q.get("why") else ""))
        return 0
    if cmd == "ask":
        if len(args) < 2 or "--done-when" not in args:
            print(__doc__)
            return 1
        opt = {k: args[args.index(k) + 1] for k in ("--done-when", "--why", "--p") if k in args}
        areas = args[0].split(",")
        if any(a not in AREAS for a in areas):
            print(f"unknown area; one of: {', '.join(AREAS)}")
            return 1
        n = max([int(q["id"][2:]) for q in questions] or [0]) + 1
        q = {"id": f"q-{n:04d}", "areas": areas, "question": args[1], "done_when": opt["--done-when"],
             "why": opt.get("--why", ""), "p": int(opt.get("--p", 2)), "asked": str(dt.date.today())}
        save_queue(questions + [q])
        print(f"added {q['id']}")
        return 0
    if cmd == "for":
        if not args or args[0] not in AREAS:
            print(f"which area? one of: {', '.join(AREAS)}")
            return 1
        mine = sorted((f for f in found if args[0] in f["areas"]), key=lambda f: f["date"], reverse=True)
        for f in mine[:int(args[1]) if len(args) > 1 else 5]:
            print(f"{f['date']} {f['path'].relative_to(HERE).as_posix()}\n{f['sections'].get('Answer', '').strip()}\n")
        if not mine:
            print(f"no findings for {args[0]} yet")
        return 0
    if cmd == "owner":
        for f, rest in owner_lines(found):
            print(f"- {rest} ({f['path'].relative_to(HERE).as_posix()})")
        return 0
    if cmd == "areas":
        for a, (goal, home, plain) in AREAS.items():
            print(f"{a:<12} goal {goal:<16} lands in {home}  ({plain})")
        return 0
    if cmd == "check":
        bad = faults(questions, found)
        print("\n".join(bad) or f"ok: {len(questions)} questions, {len(found)} findings, every finding lands")
        return 1 if bad else 0
    print(__doc__)
    return 1


def selftest():
    import tempfile
    global DIR, QUEUE, FINDINGS
    keep = DIR, QUEUE, FINDINGS
    ok = True
    with tempfile.TemporaryDirectory() as t:
        DIR = Path(t)
        QUEUE, FINDINGS = DIR / "queue.json", DIR / "findings"
        FINDINGS.mkdir()
        f = FINDINGS / "2026-11-03-q-0002.md"
        try:
            save_queue([{"id": "q-0001", "areas": ["profit"], "question": "a?", "done_when": "b", "asked": "2026-11-01", "p": 2},
                        {"id": "q-0002", "areas": ["films", "audience"], "question": "c?", "done_when": "d", "asked": "2026-11-02", "p": 1}])
            assert [q["id"] for q in pick(load_queue(), [], 2)] == ["q-0002", "q-0001"], "p1 first"
            good = ("# c?\nQuestion: q-0002\nAreas: films, audience\nDate: 2026-11-03\n\n## Answer\nyes\n\n"
                    "## Sources\n- https://x.example (read 2026-11-03)\n\n## Trust\nseen\n\n## Lands in\n"
                    "- films: owner pick the shape\n- audience: none nothing new\n")
            f.write_text(good, encoding="utf-8")
            assert faults(load_queue(), findings()) == [], faults(load_queue(), findings())
            assert [q["id"] for q in open_questions(load_queue(), findings())] == ["q-0001"], "answered is derived"
            assert len(owner_lines(findings())) == 1
            f.write_text(good.replace("- audience: none nothing new\n", "").replace("https://x.example", "x"), encoding="utf-8")
            bad = faults(load_queue(), findings())
            assert any("lands in audience" in b for b in bad) and any("source link" in b for b in bad), bad
            f.write_text(good.replace("none nothing new", "changed nofile.md x"), encoding="utf-8")
            assert any("does not exist" in b for b in faults(load_queue(), findings()))
            f.write_text(good.replace("none nothing new", "changed CLAUDE.md x"), encoding="utf-8")
            assert any("point back" in b for b in faults(load_queue(), findings())), "a changed file must cite the finding"
            f.write_text(good + "a " + DASHES[0] + " b\n", encoding="utf-8")
            assert any("dash" in b for b in faults(load_queue(), findings()))
        except AssertionError as e:
            print(f"SELFTEST FAILED: {e}")
            ok = False
        finally:
            DIR, QUEUE, FINDINGS = keep
    if ok:
        print("selftest ok")
    return ok


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
