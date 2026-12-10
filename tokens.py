#!/usr/bin/env python3
"""tokens.py - where this repo's Claude tokens go, and the loop that cuts them.

WHY, measured 2026-12-09 on 54 local transcripts (6,080 model calls):
  each call includes the current chat context. Median context was 305,647 tokens (p90 744,806).
  Calls above 200k were 74% of calls and 90% of summed context volume. Session start was
  about 100k context tokens (p50 of first calls). Tool output was about 1% of summed context
  volume. These are token-volume measures; this script does not calculate dollar cost.
The levers are shorter single-job chats, smaller repeated tool outputs, and less startup context.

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
  3. python tokens.py --log --result pass --note "task check and rework outcome"
     record baseline, pass, rework or fail; each row in product data/token_log.jsonl is a week
  4. next week compare median total context per chat; retain a change only when it fell and the
     task check passed without extra rework
  python tokens.py --check   exit 0 only for a recent passing row with lower comparable per-chat
                             context (calendar item token-review uses it)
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
    "chat":   "one job per chat: save state in its file, then use a fresh chat for another job; compact if useful",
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
    calls, firsts, chats, out = [], [], [], collections.Counter()
    usage = collections.Counter()
    count = collections.Counter()
    for f in glob.glob(str(transcript_dir() / "*.jsonl")):
        if os.path.getmtime(f) < since:
            continue
        seen, pending, first, chat_total = set(), {}, True, 0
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
                    for key in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"):
                        usage[key] += u.get(key) or 0
                    calls.append(size)
                    chat_total += size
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
        if chat_total:
            chats.append(chat_total)
    return calls, firsts, chats, out, count, usage


def summary(days):
    calls, firsts, chats, out, count, usage = scan(days)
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
    return {"days": days, "calls": len(calls), "chats": len(chats), "tokens": sum(calls),
            "p50": q(calls, .5), "p90": q(calls, .9), "chat_p50": q(chats, .5),
            "over_target_share": round(sum(over) / sum(calls), 3), "start_p50": q(firsts, .5),
            "usage": dict(usage), "always_loaded_bytes": loaded, "top": top}


def last_rows(n=2):
    if not LOG.exists():
        return []
    return [json.loads(l) for l in LOG.read_text(encoding="utf-8").splitlines() if l.strip()][-n:]


def show(s, prev):
    print(f"Last {s['days']} days: {s['calls']:,} model calls, {s['tokens']:,} input-context tokens summed across calls.")
    u = s["usage"]
    print("These are context-volume measures; dollar cost depends on model pricing and input category.")
    print(f"Input breakdown: uncached {u.get('input_tokens', 0):,}, cache creation {u.get('cache_creation_input_tokens', 0):,}, "
          f"cache read {u.get('cache_read_input_tokens', 0):,}; output {u.get('output_tokens', 0):,}.")
    print(f"Median context per call {s['p50']:,} tokens (working target {TARGET_P50:,}), p90 {s['p90']:,}; "
          f"{s['over_target_share']:.0%} of tokens were in calls above {TARGET_P50:,}.")
    print(f"Session start p50 {s['start_p50']:,} context tokens; listed repo file sizes at start are bytes: "
          + ", ".join(f"{k} {v:,} bytes" for k, v in s["always_loaded_bytes"].items()))
    print(f"Median total input context per chat {s['chat_p50']:,} tokens across {s['chats']} chats; "
          "one chat is used as a proxy for one task.")
    if prev and prev.get("chat_p50") is not None:
        d = s["chat_p50"] - prev["chat_p50"]
        print(f"Against {prev['date']} (fix tried: {prev.get('note') or 'none noted'}): median per-chat context "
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
    print(f"[tokens.py] Latest call included about {size // 1000}k input-context tokens, including cached and uncached tokens. "
          f"This is context volume. Long chats increase context per call. If starting a different job, "
          f"save the current state and use a fresh chat. For the same job, continue or compact if useful.")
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
    ap.add_argument("--result", choices=["baseline", "pass", "rework", "fail"])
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
            print("No row in product data/token_log.jsonl: record a baseline with --log --result baseline --note ...")
            return 1
        r = rows[-1]
        age = (dt.date.today() - dt.date.fromisoformat(r["date"])).days
        comparable = len(rows) == 2 and rows[0].get("chat_p50") is not None and r.get("chat_p50") is not None
        better = comparable and r["chat_p50"] < rows[0]["chat_p50"]
        ok = age <= 7 and r.get("result") == "pass" and better
        reason = (f"median per-chat context {r['chat_p50']:,}, lower than {rows[0]['chat_p50']:,}"
                  if better else "no lower comparable per-chat median with a passing task result")
        print(f"{'ok' if ok else 'not yet'}: row {r['date']} ({age} days old), {reason}; "
              f"task result {r.get('result', 'unrecorded')}.")
        return 0 if ok else 1
    s = summary(a.days)
    if not s:
        print(f"No transcripts in the last {a.days} days under {transcript_dir()}: could not measure.")
        return 1
    if a.log and (not a.result or not a.note.strip()):
        print("Logging requires --result and a concrete --note.")
        return 2
    if a.json:
        print(json.dumps(s, indent=1))
    else:
        show(s, (last_rows(1) or [None])[-1])
    if a.log:
        s.update(date=dt.date.today().isoformat(), result=a.result, note=a.note)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(s) + "\n")
        print(f"\nLogged to {LOG.relative_to(HERE)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
