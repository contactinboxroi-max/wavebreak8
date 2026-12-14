"""Up Again inputs scoreboard (docs/upagain-leverage-plan-2026-12-14.md, AC1 and section 1a). Read-only.

For each input (shopping, search-page, film-ig, film-fb, film-yt, dm-dog, other) over the last 7 and 28 days (UTC,
today included): page visits, checkouts opened, paid, and the deepest step with at least 5 events; film reads from
product data/upagain_reads.jsonl; then the double down verdict over 28 days by section 1a.
Counts come from `python gift_counts.py --up-again --json`; tags, costs, `set` and `counts_from` (no window starts
before it) from product data/upagain_inputs.json.
Exits 1 when a source cannot be read, and prints no number in place of a missing one.

python upagain_inputs.py              the scoreboard
python upagain_inputs.py --selftest   checks on fixtures, no network
"""
import json
import statistics
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LEDGER = ROOT / "product data" / "upagain_inputs.json"
READS = ROOT / "product data" / "upagain_reads.jsonl"
MIN = 5                     # events a step needs before it can be read
MINUTES_CAP = 60            # owner minutes a week above which doubling needs the owner's yes
STEPS = [("paid", "paid"), ("buy", "checkouts opened"), ("visit", "visits")]    # deepest first
FILM_VIEWS = {"film-ig": ("views", "views"), "film-fb": ("fb_plays", "plays")}  # reads field and its word
NOT_SET = "Not set yet (plan 1a): report only, nothing doubles"


class Unreadable(Exception):
    """A source could not be read; the message says which and why."""


def load_ledger(path=LEDGER):
    try:
        led = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Unreadable(f"the ledger {path} is missing")
    except ValueError as e:
        raise Unreadable(f"the ledger {path} is not valid JSON ({e})")
    names = [i.get("name") for i in led.get("inputs", []) if isinstance(i, dict)]
    if "other" not in names or not isinstance(led.get("set"), bool):
        raise Unreadable(f"the ledger {path} needs a boolean set and an input named other")
    counts_from(led)
    return led


def counts_from(ledger):
    """The ledger's first countable day as YYYY-MM-DD, or None when it sets none."""
    cf = ledger.get("counts_from")
    if cf is None:
        return None
    try:
        if isinstance(cf, str) and date.fromisoformat(cf).isoformat() == cf:
            return cf
    except ValueError:
        pass
    raise Unreadable(f"the ledger's counts_from is not a YYYY-MM-DD date: {cf!r}")


def input_for(src, ledger):
    """The input a ?src= tag belongs to, or None for our own checks."""
    s = str(src).lower()
    if s in ledger.get("dropped", []):
        return None
    for inp in ledger["inputs"]:
        code = inp.get("code")
        if s in inp.get("tags", []) or (code and len(s) == 4 and s[0] == code and s[1:].isdigit()):
            return inp["name"]
    return "other"


def parse_counts(text):
    """The rows of gift_counts' JSON, each checked; Unreadable if any part is not as the schema says."""
    try:
        data = json.loads(text)
    except ValueError:
        raise Unreadable("gift_counts.py --up-again --json did not print JSON")
    rows = data.get("rows") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        raise Unreadable("gift_counts.py --up-again --json printed no rows list")
    for r in rows:
        ok = isinstance(r, dict) and all(isinstance(r.get(k), str) for k in ("day", "event", "pack", "src"))
        ok = ok and isinstance(r.get("n"), int) and not isinstance(r.get("n"), bool) and r["n"] >= 0
        try:
            ok = ok and date.fromisoformat(r["day"]).isoformat() == r["day"]
        except ValueError:
            ok = False
        if not ok:
            raise Unreadable(f"gift_counts.py gave a row that cannot be read: {str(r)[:120]}")
    return rows


def gift_rows():
    cmd = [sys.executable, str(ROOT / "gift_counts.py"), "--up-again", "--json"]
    try:
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=900)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise Unreadable(f"gift_counts.py could not be run ({type(e).__name__})")
    if p.returncode != 0:
        last = (p.stderr.strip().splitlines() or ["no message"])[-1][:300]
        raise Unreadable(f"gift_counts.py --up-again --json stopped with exit {p.returncode}: {last}")
    return parse_counts(p.stdout)


def load_reads(path=READS):
    """Film reads as a list, or None when the file does not exist yet."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except FileNotFoundError:
        return None
    reads = []
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            raise Unreadable(f"{Path(path).name} line {n} is not valid JSON")
        if not isinstance(row, dict):
            raise Unreadable(f"{Path(path).name} line {n} is not a JSON object")
        reads.append(row)
    return reads


def latest_cost(inp):
    """The input's newest weekly cost entry as (owner_minutes, dollars, week), or None when none is logged."""
    entries = inp.get("cost") or []
    for c in entries:
        if not (isinstance(c, dict) and isinstance(c.get("week"), str)
                and all(isinstance(c.get(k), (int, float)) and not isinstance(c.get(k), bool)
                        for k in ("owner_minutes", "dollars"))):
            raise Unreadable(f"the ledger's cost entry for {inp['name']} cannot be read: {c}")
    if not entries:
        return None
    c = max(entries, key=lambda c: c["week"])
    return c["owner_minutes"], c["dollars"], c["week"]


def tally(rows, ledger, start, end):
    """Visits, checkouts opened and paid per input for days start to end (ISO strings, both included)."""
    t = {i["name"]: {"visit": 0, "buy": 0, "paid": 0} for i in ledger["inputs"]}
    for r in rows:
        name = input_for(r["src"], ledger)
        if name is not None and start <= r["day"] <= end and r["event"] in ("visit", "buy", "paid"):
            t[name][r["event"]] += r["n"]
    return t


def deepest(c):
    return next((label for key, label in STEPS if c[key] >= MIN), "none at 5")


def film_line(name, reads, start, end):
    if name not in FILM_VIEWS or not reads:
        return f"{name}: no reads yet"
    field, word = FILM_VIEWS[name]
    when = lambda r: str(r.get("at") or r.get("posted_at") or r.get("read_at") or "")[:10]
    got = [r for r in reads if start <= when(r) <= end and (name == "film-ig" or r.get(field) is not None)]
    if not got:
        return f"{name}: no reads yet"
    late = sum(1 for r in got if r.get("late") is True)
    seen = [r[field] for r in got if isinstance(r.get(field), (int, float))]
    line = f"{name}: {len(got)} reads ({late} late), {word} {sum(seen)}"
    if len(seen) < len(got):
        line += f" ({word} missing on {len(got) - len(seen)})"
    if name == "film-fb":
        return line + ", skip rate not read on Facebook"
    skips = [r["skip_rate"] for r in got if isinstance(r.get("skip_rate"), (int, float))]
    return line + (f", median skip rate {statistics.median(skips):g}%" if skips else ", skip rate not read")


def verdict(t28, ledger):
    """Section 1a over 28 days: (lines, info) where info holds step, ranked, too_few and top."""
    costs = {i["name"]: latest_cost(i) for i in ledger["inputs"]}
    rankable = [i["name"] for i in ledger["inputs"] if i["name"] != "other"]
    too_few = [n for n in rankable if t28[n]["visit"] < MIN]
    compared = [n for n in rankable if n not in too_few]
    nums = lambda c: f"visits {c['visit']}, checkouts {c['buy']}, paid {c['paid']}"
    lines = [f"{n}: too few to read ({nums(t28[n])})" for n in too_few]
    lines.append(f"other: shown, never ranked ({nums(t28['other'])})")
    info = {"step": None, "ranked": [], "too_few": too_few, "top": None}
    if not compared:
        lines.append("No verdict: no input has 5 visits in these 28 days.")
        return lines, info
    key, label = next((k, lab) for k, lab in STEPS if all(t28[n][k] >= MIN for n in compared))
    cost_key = lambda n: (costs[n][0], costs[n][1]) if costs[n] else (float("inf"), float("inf"))
    ranked = sorted(compared, key=lambda n: (-t28[n][key],) + cost_key(n))
    info.update(step=label, ranked=ranked)
    lines.append(f"Compared at one shared step: {label} (every compared input has at least {MIN}).")
    for i, n in enumerate(ranked, 1):
        c = costs[n]
        cost = f"{c[0]:g} owner minutes and ${c[1]:g} in the week of {c[2]}" if c else "cost not logged"
        lines.append(f"{i}. {n}: {label} {t28[n][key]} ({cost})")
    top = ranked[0]
    if len(ranked) > 1 and t28[ranked[1]][key] == t28[top][key]:
        a, b = costs[top], costs[ranked[1]]
        if not (a and b and a[:2] != b[:2]):
            tied = [n for n in ranked if t28[n][key] == t28[top][key]]
            lines.append(f"No input doubles: {', '.join(tied)} tie at {t28[top][key]} {label}, and cost does not break it.")
            return lines, info
    info["top"] = top
    lines.append(f"twice the volume: {top}")
    c = costs[top]
    if c is None:
        lines.append(f"  {top}'s cost is not logged, so it is doubled only with the owner's yes.")
    elif c[0] > MINUTES_CAP or c[1] > 0:
        lines.append(f"  {top} costs {c[0]:g} owner minutes and ${c[1]:g} a week: doubled only with the owner's yes.")
    return lines, info


def report(rows, ledger, reads, today):
    """The scoreboard as lines, and the verdict's info."""
    end, cf = today.isoformat(), counts_from(ledger)
    out = [f"Up Again inputs, today {end} (UTC). Our own checks (src test) are left out."]
    for days in (7, 28):    # 28 last: the verdict below reads its window line and its tally t
        own = (today - timedelta(days=days - 1)).isoformat()
        start = max(own, cf) if cf else own
        window = f"Last {days} days, {start} to {end}"
        if cf and cf > own:
            window += f" (counts start {cf}: robot visits before then are not filtered)"
        t = tally(rows, ledger, start, end)
        out += ["", window,
                f"{'input':<12}{'visits':>7}{'checkouts':>11}{'paid':>6}  deepest step with {MIN}+"]
        for name, c in t.items():
            out.append(f"{name:<12}{c['visit']:>7}{c['buy']:>11}{c['paid']:>6}  {deepest(c)}")
        out.append("Film reads, films posted in these days:")
        out += ["  " + film_line(n, reads, start, end) for n in t if n.startswith("film-")]
    lines, info = verdict(t, ledger)
    out += ["", NOT_SET if not ledger["set"] else "Verdict (plan 1a)", window]
    out += lines
    return out, info


def selftest():
    today = date(2026, 12, 14)
    d = lambda back: (today - timedelta(days=back)).isoformat()
    row = lambda event, src, n, back=0, pack="": {"day": d(back), "event": event, "pack": pack, "src": src, "n": n}
    try:
        ledger = load_ledger()
    except Unreadable as e:
        print(f"FAIL ledger: {e}")
        return 1
    ledger = json.loads(json.dumps(ledger))
    ledger["set"] = False
    ledger.pop("counts_from", None)
    for inp in ledger["inputs"]:
        inp["cost"] = []
    results = []
    check = lambda ok, what: results.append((bool(ok), what))

    a = [row("visit", "gs", 40), row("buy", "gs", 6, pack="1"), row("visit", "ig", 30), row("buy", "ig", 1, pack="1"),
         row("visit", "", 100), row("visit", "ig", 500, back=40)]
    text, info = report(a, ledger, None, today)
    joined = "\n".join(text)
    check(info["step"] == "visits", "A: shopping and film-ig are compared at the shared step visits")
    check(info["ranked"][:1] == ["shopping"], "A: shopping (40 visits) ranks above film-ig (30)")
    check("twice the volume: shopping" in text, "A: the verdict says twice the volume: shopping")
    check("other" not in info["ranked"], "A: other (100 visits) is shown but not ranked")
    check(NOT_SET in text, "A: with set false the verdict sits under 'Not set yet'")

    b = [row("visit", "gs", 4), row("buy", "gs", 1, pack="1"), row("visit", "ig", 3), row("visit", "dm", 1),
         row("visit", "", 2)]
    text, info = report(b, ledger, None, today)
    names = [i["name"] for i in ledger["inputs"] if i["name"] != "other"]
    check(all(any(t.startswith(f"{n}: too few to read") for t in text) for n in names),
          "B: under 5 events everywhere: too few to read for each input")
    check(info["top"] is None and not any("twice the volume" in t for t in text), "B: no verdict is given")

    c = [row("visit", "gs", 100), row("buy", "gs", 6, pack="1"), row("paid", "gs", 1, pack="1"),
         row("visit", "ig", 50), row("buy", "ig", 8, pack="2")]
    text, info = report(c, ledger, None, today)
    check(info["step"] == "checkouts opened", "C: both have 5+ checkouts, so they are compared at checkouts opened")
    check(info["top"] == "film-ig" and "twice the volume: film-ig" in text,
          "C: film-ig (8 checkouts, 50 visits) beats shopping (6 checkouts, 100 visits)")

    dd = [row("visit", "test", 50), row("buy", "test", 9, pack="1"), row("visit", "d012", 7), row("visit", "y003", 9),
          row("visit", "tt", 2), row("visit", "", 3), row("visit", "d012", 3, back=10)]
    t7, t28 = tally(dd, ledger, d(6), d(0)), tally(dd, ledger, d(27), d(0))
    check(input_for("d012", ledger) == "dm-dog" and t7["dm-dog"]["visit"] == 7 and t28["dm-dog"]["visit"] == 10,
          "D: d012 maps to dm-dog (7 in 7 days, 10 in 28)")
    check(input_for("y003", ledger) == "film-yt" and t28["film-yt"]["visit"] == 9, "D: y003 maps to film-yt")
    check(input_for("test", ledger) is None and sum(v["visit"] + v["buy"] for v in t28.values()) == 24,
          "D: test rows are dropped (24 counted, not 83)")
    check(t28["other"]["visit"] == 5, "D: tt and untagged visits go to other")

    try:
        parse_counts("visits 3")
        check(False, "E: text that is not JSON makes the source unreadable")
    except Unreadable:
        check(True, "E: text that is not JSON makes the source unreadable")
    reads = load_reads(ROOT / "product data" / "no_such_reads_file.jsonl")
    check(reads is None and film_line("film-ig", reads, d(6), d(0)) == "film-ig: no reads yet",
          "E: a missing reads file reads as no reads yet")
    fx = [{"film": "x", "at": d(1) + "T10:00:00Z", "views": 100, "skip_rate": 40, "late": False, "fb_plays": 7},
          {"film": "y", "at": d(2) + "T10:00:00Z", "views": 50, "skip_rate": 60, "late": True}]
    check(film_line("film-ig", fx, d(6), d(0)) == "film-ig: 2 reads (1 late), views 150, median skip rate 50%"
          and film_line("film-fb", fx, d(6), d(0)).startswith("film-fb: 1 reads (0 late), plays 7"),
          "E: film reads are counted per input in the window")

    fl = dict(ledger, counts_from=d(3))
    f = [row("visit", "gs", 20, back=4), row("visit", "gs", 6, back=3)]
    text, info = report(f, fl, None, today)
    shop = [int(t.split()[1]) for t in text if t.startswith("shopping ")]
    windows = [t for t in text if t.startswith("Last ")]
    check(shop == [6, 6], "F: a row the day before counts_from is left out of both windows, one on it is counted")
    check(len(windows) == 3 and all(f"(counts start {d(3)}" in t for t in windows) and windows[0].startswith(
          f"Last 7 days, {d(3)} to"), "F: each window starts at counts_from and says so")
    try:
        counts_from(dict(ledger, counts_from="Dec 8"))
        check(False, "F: a counts_from that is not YYYY-MM-DD is unreadable")
    except Unreadable:
        check(True, "F: a counts_from that is not YYYY-MM-DD is unreadable")

    for ok, what in results:
        print(("ok   " if ok else "FAIL ") + what)
    failed = sum(1 for ok, _ in results if not ok)
    print(f"{len(results) - failed} of {len(results)} checks passed.")
    return 1 if failed else 0


def main():
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    try:
        ledger = load_ledger()
        rows = gift_rows()
        reads = load_reads()
        lines, _ = report(rows, ledger, reads, datetime.now(timezone.utc).date())
    except Unreadable as e:
        print(f"Cannot read a source: {e}.")
        print("No scoreboard printed: a missing number is never guessed.")
        sys.exit(1)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
