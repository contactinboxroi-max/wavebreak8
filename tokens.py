#!/usr/bin/env python3
"""tokens.py - where this repo's Claude tokens go, and the loop that cuts them.

WHY, measured 2026-12-09 on all 54 local session transcripts (6,080 model calls):
  every reply re-reads the whole chat, so the cost of a call is the chat's size, not the reply.
  Median call carried 305,647 tokens (p90 744,806). Calls above 200k tokens were 74% of calls
  and 90% of all tokens. Session start alone was ~100k (p50 of first calls). Tool output was
  ~1% of the total: a big read costs little once, a lot when 1,000 later calls carry it.
So the first lever is chat length (one job per chat, fresh chat or /compact between jobs),
the second is big outputs that later calls carry, the third is what loads at start.

The method is three published ones put together (inference from their work, not their words):
  Anthropic, "Effective context engineering for AI agents" (2025): the smallest set of
    high-signal tokens; long context degrades answers; compaction, notes in files, subagents
    that return a summary, tools whose default output is short.
  Kem (kem_glitch): rules in code (a hook), not prose that fades as a chat grows; measure,
    change one thing, measure again.
  Jake Van Clief (ICM): state lives in files, so a fresh agent per stage loses nothing; the
    entry file routes and holds no content.

THE LOOP (recursive: each round's result picks the next round's fix):
  1. python tokens.py              measure the last 7 days, name the top offenders and the fix kind
  2. fix ONE offender with its fix kind
  3. python tokens.py --log --note "what was changed"   one row in product data/token_log.jsonl
  4. next week the row is compared with the last one: better keeps the fix, worse says so
  python tokens.py --check   exit 0 when this week has a row and the median is under target or
                             better than the row before (calendar item token-review uses it)
  python tokens.py hook      UserPromptSubmit hook: one line into the chat when it crosses each
                             100k band past 200k, so the rule fires in code, not from memory
"""
import argparse, collections, datetime as dt, glob, json, os, re, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).parent
LOG = HERE / "product data" / "token_log.jsonl"
TARGET_P50 = 200_000     # Claude's working target, not an owner limit: the line above which 90% went
WARN_FROM = 200_000      # hook speaks from here, once per 100k band
BIG_OUT = 3_000          # chars: a command output this size repeated is worth a short default
BIG_READ = 15_000        # chars: a file read this size is worth reading by section
ALWAYS_LOADED = ["CLAUDE.md"]

FIX = {
    "chat":   "one job per chat: write state to the calendar, then a fresh chat or /compact (hook enforces)",
    "output": "give the command a short default (summary first, --full for the rest)",
    "read":   "read the section (offset/limit, grep), or split the file into an index plus parts",
    "repeat": "the same thing fetched again and again: put the answer in a command or keep the part needed",
    "browse": "page reads: send to a subagent that returns the answer, not the page",
}


def transcript_dir():
    d = os.environ.get("TOKENS_TRANSCRIPTS")
    if d:
        return Path(d)
    slug = re.sub(r"[^A-Za-z0-9]", "-", str(HERE.resolve()))
    return Path.home() / ".claude" / "projects" / slug


def call_key(name, inp):
    if name in ("Bash", "PowerShell"):
        cmd = inp.get("command", "")
        m = re.search(r"python3?(?: -\w+)* ([\w/.\\-]+\.py)(?: ([a-z][\w-]*))?", cmd)
        if m:
            return f"{Path(m.group(1)).name}{' ' + m.group(2) if m.group(2) else ''}"
        cmd = re.sub(r'^\s*cd\s+("[^"]*"|\S+)\s*(&&|;)\s*', "", cmd)
        return (cmd.split() or ["?"])[0]
    if name == "Read":
        return "Read " + Path(inp.get("file_path", "")).name
    return name


def kind(key, chars, n):
    if "browser" in key or "Browser" in key or "chrome" in key or key in ("WebSearch", "WebFetch"):
        return "browse"
    if key.split()[0] in ("sed", "cat", "head", "tail", "type", "Get-Content") or (
            key.startswith("Read ") and chars / n >= BIG_READ):
        return "read"
    if n >= 10 and chars / n >= BIG_OUT:
        return "output"
    return "repeat"


def scan(days):
    since = time.time() - days * 86400
    calls, firsts, out = [], [], collections.Counter()
    count = collections.Counter()
    for f in glob.glob(str(transcript_dir() / "*.jsonl")):
        if os.path.getmtime(f) < since:
            continue
        seen, pending, first = set(), {}, True
        for line in open(f, encoding="utf-8", errors="replace"):
            try:
                e = json.loads(line)
            except ValueError:
                continue
            ts = e.get("timestamp")
            if ts and dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp() < since:
                continue
            m = e.get("message") or {}
            if e.get("type") == "assistant":
                for c in m.get("content") or []:
                    if isinstance(c, dict) and c.get("type") == "tool_use":
                        pending[c["id"]] = call_key(c["name"], c.get("input") or {})
                if m.get("id") in seen:
                    continue
                seen.add(m.get("id"))
                u = m.get("usage") or {}
                size = sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
                if size:
                    calls.append(size)
                    if first:
                        firsts.append(size)
                        first = False
            elif e.get("type") == "user" and isinstance(m.get("content"), list):
                for c in m["content"]:
                    if isinstance(c, dict) and c.get("type") == "tool_result":
                        r = c.get("content")
                        if isinstance(r, list):
                            r = "".join(x.get("text", "") for x in r if isinstance(x, dict))
                        k = pending.get(c.get("tool_use_id"), "?")
                        out[k] += len(r or "")
                        count[k] += 1
    return calls, firsts, out, count


def summary(days):
    calls, firsts, out, count = scan(days)
    if not calls:
        return None
    calls.sort()
    q = lambda xs, p: sorted(xs)[int(p * (len(xs) - 1))]
    over = [c for c in calls if c > TARGET_P50]
    top = [{"key": k, "chars": v, "n": count[k], "kind": kind(k, v, count[k])} for k, v in out.most_common(6)]
    loaded = {n: (HERE / n).stat().st_size for n in ALWAYS_LOADED if (HERE / n).exists()}
    mem = transcript_dir() / "memory" / "MEMORY.md"
    if mem.exists():
        loaded["memory/MEMORY.md"] = mem.stat().st_size
    return {"days": days, "calls": len(calls), "tokens": sum(calls), "p50": q(calls, .5), "p90": q(calls, .9),
            "over_target_share": round(sum(over) / sum(calls), 3), "start_p50": q(firsts, .5),
            "always_loaded_bytes": loaded, "top": top}


def last_rows(n=2):
    if not LOG.exists():
        return []
    return [json.loads(l) for l in LOG.read_text(encoding="utf-8").splitlines() if l.strip()][-n:]


def show(s, prev):
    print(f"Last {s['days']} days: {s['calls']:,} model calls, {s['tokens']:,} tokens carried.")
    print(f"Median call carried {s['p50']:,} tokens (target {TARGET_P50:,}), p90 {s['p90']:,}; "
          f"{s['over_target_share']:.0%} of tokens were in calls above {TARGET_P50:,}.")
    print(f"Session start p50 {s['start_p50']:,} tokens; repo files loaded at start: "
          + ", ".join(f"{k} {v:,} bytes" for k, v in s["always_loaded_bytes"].items()))
    if prev:
        d = s["p50"] - prev["p50"]
        print(f"Against {prev['date']} (fix tried: {prev.get('note') or 'none noted'}): median "
              f"{'down' if d < 0 else 'up'} {abs(d):,} tokens.")
    lever = "chat" if s["p50"] > TARGET_P50 else s["top"][0]["kind"]
    print(f"\nFix first ({lever}): {FIX[lever]}")
    print("Then the biggest outputs carried (chars, calls, fix kind):")
    for t in s["top"]:
        print(f"  {t['chars']:>9,}  x{t['n']:<4} {t['key']}  -> {t['kind']}: {FIX[t['kind']]}")


def hook():
    """UserPromptSubmit: stdin has transcript_path and session_id. Prints one line or nothing."""
    try:
        data = json.load(sys.stdin)
        path = data["transcript_path"]
        with open(path, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 2_000_000))
            tail = f.read().decode("utf-8", "replace").splitlines()
    except Exception:
        return 0
    size = 0
    for line in reversed(tail):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        u = (e.get("message") or {}).get("usage") if e.get("type") == "assistant" else None
        if u:
            size = sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
            break
    if size < WARN_FROM:
        return 0
    band = size // 100_000
    mark = Path(tempfile.gettempdir()) / f"wb8_tokens_{data.get('session_id', 'x')}.band"
    try:
        if mark.exists() and int(mark.read_text() or 0) >= band:
            return 0
        mark.write_text(str(band))
    except (OSError, ValueError):
        pass
    print(f"[tokens.py] This chat now carries about {size // 1000}k tokens and every reply re-reads all of it "
          f"(here, 90% of tokens went to calls above 200k). If the owner's message starts a new job: save where "
          f"the current one stands (calendar or its file), then tell the owner in one line that a fresh chat for "
          f"the new job is cheaper and sharper, or that /compact shrinks this one. Same job: carry on, and send "
          f"wide reads to a subagent.")
    return 0


def selftest():
    assert call_key("Bash", {"command": 'cd "C:/x" && python due.py claim a'}) == "due.py claim"
    assert call_key("Bash", {"command": "cd x && git status"}) == "git"
    assert call_key("Read", {"file_path": "C:/a/b/CLAUDE.md"}) == "Read CLAUDE.md"
    assert kind("Read big.md", 40_000, 2) == "read"
    assert kind("brand_post.py status", 70_000, 20) == "output"
    assert kind("mcp__Claude_Browser__navigate", 9, 1) == "browse"
    assert kind("sed", 200_000, 55) == "read"
    print("selftest ok")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", choices=["hook"])
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--log", action="store_true")
    ap.add_argument("--note", default="")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.cmd == "hook":
        return hook()
    if a.selftest:
        return selftest()
    if a.check:
        rows = last_rows(2)
        if not rows:
            print("No row in product data/token_log.jsonl: run python tokens.py --log first.")
            return 1
        r = rows[-1]
        age = (dt.date.today() - dt.date.fromisoformat(r["date"])).days
        better = len(rows) == 2 and r["p50"] < rows[0]["p50"]
        ok = age <= 7 and (r["p50"] <= TARGET_P50 or better)
        print(f"{'ok' if ok else 'not yet'}: row {r['date']} ({age} days old), median {r['p50']:,} "
              f"(target {TARGET_P50:,}{', better than the row before' if better else ''}).")
        return 0 if ok else 1
    s = summary(a.days)
    if not s:
        print(f"No transcripts in the last {a.days} days under {transcript_dir()}: could not measure.")
        return 1
    if a.json:
        print(json.dumps(s, indent=1))
    else:
        show(s, (last_rows(1) or [None])[-1])
    if a.log:
        s.update(date=dt.date.today().isoformat(), note=a.note)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(s) + "\n")
        print(f"\nLogged to {LOG.relative_to(HERE)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
