#!/usr/bin/env python3
"""selfcheck.py - the loop that improves the TOOLING, not the store.

CLAUDE.md states the rule this file exists to enforce, and states it as a rule for
humans to remember:

    "a registry field that no script writes back to and no check verifies WILL rot,
     silently, for weeks. Before adding a field to listings.json, name what writes it
     and what verifies it. If either answer is 'nothing', it is a stale comment that
     happens to be valid JSON."

That rule was written after `title` was found wrong on 5 of 16 listings and
`promotedPct` went stale within MINUTES, both because a script shipped without a
write-back. The rule is correct. Relying on everyone remembering it is what failed,
twice, in the same shape. So it is executable now.

THE SAME LOGIC APPLIES TO THE AUTONOMY MACHINERY ITSELF, AND MORE SHARPLY. An
unattended agent is governed by policy files, suppression lists and rule tables that
nothing reads back. A cap nobody enforces, a play with no metric, a suppression whose
review date passed six weeks ago: each rots exactly like a registry field, and each
rots INTO the unattended path where no human is looking. This is the checker for the
checkers.

WHAT IT DOES WITH WHAT IT FINDS. Prints them, writes them to the journal as a note,
and exits 10 so a scheduled run can branch. It does NOT fix anything: a tool that
silently repairs its own governance is a tool whose governance means nothing.

    python selfcheck.py            # every check
    python selfcheck.py --brief    # findings only
    python selfcheck.py --selftest
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
# .ae_profile is the gitignored chromium profile for the supplier checks. Its internals are
# Chrome's own bookkeeping (Crashpad, component_crx_cache, and 60 more), so warning that they
# lack a CONTEXT.md is noise, and noise in a governance report trains people to ignore it.
SKIP_DIRS = {".git", "__pycache__", ".claude", "node_modules", "firebase", "brand", ".ae_profile"}

OK, WARN, FAIL = "ok", "WARN", "FAIL"
# listings.json fields verified outside verify.py: field -> (file, the function that checks it).
CHECKED_ELSEWHERE = {"lifecycle": ("lifecycle.py", "def check(listing)")}
# Tools that write to the live store under an auto dial (no yes) and have no selftest. A ratchet: a
# NEW untested auto-writer fails at once; one named here warns from KNOWN_UNTESTED_BY. Four were found
# on 2026-11-10 (backups.py, meta_ad.py, video_attach.py, watchers_send.py) and tested the same day,
# so the list is empty: keep it that way.
KNOWN_UNTESTED = set()
KNOWN_UNTESTED_BY = "2026-11-24"
SELFTEST_WORKERS = 4


class Findings:
    def __init__(self):
        self.rows = []

    def add(self, level, check, msg, fix=None):
        self.rows.append({"level": level, "check": check, "msg": msg, "fix": fix})

    def failed(self):
        return [r for r in self.rows if r["level"] == FAIL]

    def warned(self):
        return [r for r in self.rows if r["level"] == WARN]


def _read(p):
    try:
        return (HERE / p).read_text(encoding="utf-8")
    except OSError:
        return ""


def _py_files():
    return sorted(p for p in HERE.glob("*.py"))


# --------------------------------------------------------------------- the checks

def check_policy_integrity(f):
    """Every action class must declare a cap and an undo path, and owner-only classes
    must be structurally unreachable rather than merely disallowed."""
    import autonomy
    for name, spec in autonomy.CLASSES.items():
        for field in ("disposition", "daily_cap", "undo", "what"):
            if field not in spec:
                f.add(FAIL, "policy", f"class {name} has no {field!r}",
                      "add it to autonomy.CLASSES")
        if spec.get("disposition") == autonomy.AUTO and spec.get("undo") == autonomy.NO_UNDO:
            f.add(FAIL, "policy",
                  f"class {name} is autonomous but has no undo path at all",
                  "make it owner-only or give it a reversal")
        if spec.get("disposition") == autonomy.AUTO and not spec.get("daily_cap"):
            f.add(FAIL, "policy", f"autonomous class {name} has a zero or missing cap",
                  "an uncapped autonomous class has no velocity guard")
    for must in ("PURCHASE", "TERMS", "CREDENTIAL", "ACCOUNT"):
        spec = autonomy.CLASSES.get(must)
        if not spec or spec.get("disposition") != autonomy.OWNER_ONLY:
            f.add(FAIL, "policy", f"{must} is no longer owner-only",
                  "this is a hard boundary. Restore it.")
    f.add(OK, "policy", f"{len(autonomy.CLASSES)} classes, all with cap and undo path")


def check_charter(f):
    """The owner's charter (product data/autonomy/charter.json): it loads under its own rules,
    the four owner-only kinds stay 'never', every action class has a dial, no rule the charter
    owns is re-defined in code, every freeze names a live registry listing, every goal that
    reads a diary item finds it, and every goal's gauge exists in goals.py.
    docs/goal-driven-design.md section 9 is why each exists."""
    import autonomy
    import charter
    try:
        c = charter.load()
    except charter.CharterError as e:
        f.add(FAIL, "charter", str(e)[:200], "fix product data/autonomy/charter.json")
        return
    missing = [k for k in autonomy.CLASSES if k not in c["dials"]]
    if missing:
        f.add(FAIL, "charter", f"action class(es) with no dial: {', '.join(missing)}",
              "add a dial; an unknown kind reads 'ask', but say so explicitly")
    dup = charter.duplicates()
    if dup:
        f.add(FAIL, "charter", "rule re-defined outside the charter: "
              + ", ".join(f"{a} {b}" for a, b in dup), "read it with charter.limit() instead")
    keys = {l.get("key") for l in json.loads(_read("listings.json") or "{}").get("listings", [])}
    ghosts = sorted({k for fz in c.get("freezes") or [] for k in fz["keys"] if k not in keys})
    if ghosts:
        f.add(WARN, "charter", f"freeze names listing(s) not in listings.json: {', '.join(ghosts)}",
              "a listing ended or was renamed; update the freeze")
    cal = {o.get("id") for o in json.loads(
        _read("product data/autonomy/calendar.json") or "{}").get("obligations", [])}
    lost = [g["id"] for g in c["goals"] if g.get("obligation") and g["obligation"] not in cal]
    if lost:
        f.add(FAIL, "charter", f"goal(s) point at a diary item that does not exist: {', '.join(lost)}",
              "the gauge would read unknown forever")
    import goals as G
    unimplemented = [g["id"] for g in c["goals"] if g["gauge"] not in G.GAUGES]
    if unimplemented:
        f.add(FAIL, "charter", f"goal(s) name a gauge no code implements: {', '.join(unimplemented)}",
              "the gauge would read unknown forever")
    due = charter.due_for_review()
    if due:
        f.add(WARN, "charter", "due for the owner's review: "
              + ", ".join(f"{a} {b} ({d})" for a, b, d in due), "ask the owner: keep, change or drop?")
    f.add(OK, "charter", f"{len(c['goals'])} goals, {len(c['limits'])} limits, "
          f"{len(c.get('freezes') or [])} freezes, {len(c['dials'])} dials")


def check_plays_are_learnable(f):
    """A play with no metric can never be scored, so it can never be improved on.

    A handful of these is fine and honest (a diagnosis produces no metric). A majority
    of them means the feedback loop is decorative.
    """
    import autopilot
    state = {"days": 30, "unshipped": True, "errors": [], "lessons": {"plays": {}},
             "ages": {"1": 40, "2": 40}, "listings": [
                 {"key": "a", "itemId": "1", "promotedPct": 0.12,
                  "tiers": [{"price": "34.99", "landed": 14.65}]},
                 {"key": "b", "itemId": "2", "promotedPct": 0.12,
                  "tiers": [{"price": "24.99", "landed": 11.00}]}],
             "traffic": {"1": {"impressions": 100, "views": 0, "txn": 0},
                         "2": {"impressions": 5, "views": 20, "txn": 0}}}
    cands = autopilot.propose(state)
    unmeasurable = [c.play for c in cands if not c.metric and c.executor != autopilot.BLOCKED]
    if len(unmeasurable) > len(cands) / 2:
        f.add(WARN, "learnable",
              f"{len(unmeasurable)} of {len(cands)} candidate plays carry no metric, "
              f"so most of what the agent does can never be scored",
              "give each play a metric and window in autopilot.cand()")
    else:
        f.add(OK, "learnable",
              f"{len(cands) - len(unmeasurable)} of {len(cands)} plays are measurable")

    for c in cands:
        if c.metric and not c.window_days:
            f.add(FAIL, "learnable", f"play {c.play} has a metric but no window",
                  "learn.py can never mature it")
        if c.executor == autopilot.SCRIPT and not c.command:
            f.add(FAIL, "learnable", f"play {c.play} claims SCRIPT but carries no command",
                  "it would silently do nothing")
        if c.executor != autopilot.BLOCKED and not (c.reversal or c.correction):
            f.add(FAIL, "learnable", f"play {c.play} has no undo path",
                  "autonomy.authorize will refuse it at run time")


def check_registry_fields_have_a_checker(f):
    """CLAUDE.md's rule, made executable: name what verifies each listings.json field."""
    reg = json.loads(_read("listings.json") or "{}")
    listings = reg.get("listings") or []
    if not listings:
        f.add(FAIL, "registry", "listings.json has no listings", None)
        return
    fields = set()
    for l in listings:
        fields |= set(l.keys())
        for t in l.get("tiers") or []:
            fields |= {f"tier.{k}" for k in t.keys()}

    verify_src = _read("verify.py")
    unchecked = []
    for name in sorted(fields):
        bare = name.split(".")[-1]
        # A leading underscore means documentation, by convention throughout this repo
        # (listings.json _note, feesModel _note). Prose is not a field to verify.
        if bare.startswith("_"):
            continue
        # A field whose checker lives beside its writer: the named function must still exist.
        # (`lifecycle` warned here every day from 2026-09-28 though lifecycle.check reads every row.)
        if bare in CHECKED_ELSEWHERE:
            path, needle = CHECKED_ELSEWHERE[bare]
            if needle not in _read(path):
                unchecked.append(f"{name} (its checker {needle!r} is gone from {path})")
            continue
        if not re.search(rf'["\']{re.escape(bare)}["\']', verify_src):
            unchecked.append(name)
    if unchecked:
        f.add(WARN, "registry",
              f"listings.json fields not referenced anywhere in verify.py: "
              f"{', '.join(unchecked)}",
              "either verify it or delete it. CLAUDE.md: an unverified field is a "
              "stale comment that happens to be valid JSON.")
    else:
        f.add(OK, "registry", f"all {len(fields)} registry fields are named in verify.py")


def check_honesty_claims_absent_from_live_copy(f):
    """No banned claim may appear in a live listing title.

    This is the honesty gate pointed at the store as it stands, rather than at a
    proposed edit. If one is already live, the gate would never catch it, because the
    gate only sees changes.
    """
    import autonomy
    reg = json.loads(_read("listings.json") or "{}")
    hits = 0
    for l in reg.get("listings") or []:
        for pat, why in autonomy.copy_violations(l.get("title", ""), l.get("key")):
            hits += 1
            f.add(FAIL, "honesty",
                  f"live title on {l.get('key')} matches banned claim {pat}: {why}",
                  f"retitle via title_set.py (an approved COPY card)")
    if not hits:
        f.add(OK, "honesty",
              f"no banned claim appears in any of "
              f"{len(reg.get('listings') or [])} live titles")


def check_decisions_are_fresh(f):
    """A suppression whose review date has passed is a decision governing facts it was
    never made about."""
    import autopilot
    import clock
    today, _ = clock.today_str()
    d = autopilot.decisions()
    stale, forever = [], []
    for s in d.get("suppress", []):
        if "review_on" not in s:
            f.add(FAIL, "decisions",
                  f"suppression for {s.get('key')} has no review_on field at all",
                  "add a date, or null for never")
            continue
        r = s.get("review_on")
        if r is None:
            forever.append(s.get("key"))
        elif today and r <= today:
            stale.append(f"{s.get('key')} ({r})")
    if stale:
        f.add(WARN, "decisions",
              f"suppression(s) past their review date and now inert: {', '.join(stale)}",
              "re-decide and either extend the date or delete the entry")
    f.add(OK, "decisions",
          f"{len(d.get('suppress', []))} standing decisions, {len(forever)} permanent")


def check_folders_have_contracts(f):
    """The ICM convention this repo adopted: every folder states what it is for."""
    # Only folders git tracks (2026-11-10): walking the disk counted 275 npm cache folders, the
    # gitignored footage and Python libraries, so this warned about 456 folders every day and the 9
    # real ones (cloudflare, reels) were never seen. A README.md is a contract too (plugins/wb8).
    try:
        out = subprocess.run(["git", "ls-files", "-z"], cwd=HERE, capture_output=True, text=True,
                             encoding="utf-8", timeout=60, check=True).stdout
    except (OSError, subprocess.SubprocessError) as e:
        f.add(WARN, "contracts", f"could not list the tracked files ({type(e).__name__}); folders not checked",
              "run inside the git checkout")
        return
    tracked = sorted({HERE / Path(x).parent for x in out.split("\0") if x and Path(x).parent != Path(".")})
    missing = []
    for p in tracked:
        if not p.is_dir():
            continue
        parts = p.relative_to(HERE).parts
        if set(parts) & SKIP_DIRS or any(x.startswith(".") for x in parts):
            continue
        # An ancestor's contract covers its subtree. That is how ICM nesting works:
        # "Aliexpress suppliers/CONTEXT.md" describes the whole photo tree beneath it,
        # and demanding one per leaf folder would be busywork that trains people to
        # ignore this check, which is worse than not having it.
        covered, probe = False, p
        while probe != HERE:
            if any((probe / n).exists() for n in ("CONTEXT.md", "CLAUDE.md", "README.md")):
                covered = True
                break
            probe = probe.parent
        if not covered:
            missing.append(str(p.relative_to(HERE)))
    if missing:
        f.add(WARN, "contracts",
              f"folder(s) with files but no CONTEXT.md: {', '.join(missing[:8])}"
              + (f" and {len(missing) - 8} more" if len(missing) > 8 else ""),
              "add a CONTEXT.md saying what lives there and what reads it")
    else:
        f.add(OK, "contracts", "every populated folder carries a contract")


def _run_map_checker(f, label, args):
    """Run one of the map's own checkers. Both are read-only under --check."""
    try:
        r = subprocess.run([sys.executable, *args], cwd=HERE, capture_output=True,
                           text=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as e:
        f.add(FAIL, "routing", f"{label} could not run: {type(e).__name__}: {e}",
              f"python {' '.join(args)}")
        return
    lines = (r.stdout or r.stderr).strip().splitlines()
    last = lines[-1][:220] if lines else "(no output)"
    if r.returncode:
        f.add(FAIL, "routing", f"{label}: {last}", f"python {' '.join(args)}")
    else:
        f.add(OK, "routing", f"{label}: {last}")


def check_routing_layer(f):
    """docs/map is a registry whose fields are citations, so it gets the same writer-and-
    checker rule as every other registry here. Until 2026-09-22 nothing checked it, and
    the rot was real: counts a month out of date, a card saying the store was ARMED when
    `autonomy.ACTIVATION` says SUPERVISED, and path:line citations pointing at whatever
    line had moved into that number."""
    _run_map_checker(f, "map twins", ["docs/map/_meta/gen-twins.py", "--check"])
    _run_map_checker(f, "map index", ["docs/map/_meta/gen-index.py", "--check"])


ROUTE = re.compile(r"(?:(?:product data|kit images|Aliexpress suppliers)/)?[\w.\-/]+\.(?:py|md|jsonl|json|yml)\b")


def entry_routes(text):
    """Every file the entry file sends a session to: the paths inside its backticks. A token with a
    placeholder (<key>) or a wildcard names no one file and is skipped."""
    out = set()
    for tok in re.findall(r"`([^`\n]+)`", text):
        if "<" in tok or "*" in tok:
            continue
        out |= set(ROUTE.findall(tok))
    return sorted(out)


def check_entry_routes_resolve(f, text=None):
    """CLAUDE.md routes and holds no facts, so a route to a file that moved is a session sent
    nowhere (ICM's walk test: a fresh agent must find its start from the entry file). A bare name
    may live at the root or in docs/, as the file itself writes them."""
    text = _read("CLAUDE.md") if text is None else text
    routes = entry_routes(text)
    lost = [r for r in routes if not any((HERE / base / r).exists() for base in ("", "docs", "product data"))]
    if lost:
        f.add(FAIL, "routes", f"CLAUDE.md points at file(s) that do not exist: {', '.join(lost)}",
              "fix the route, or restore the file")
    else:
        f.add(OK, "routes", f"all {len(routes)} files CLAUDE.md points at exist")


def check_new_modules_have_selftests(f):
    """Any module in the autonomy spine must be able to prove it still works."""
    spine = ["clock.py", "journal.py", "autonomy.py", "write_gate.py", "metrics.py",
             "learn.py", "autopilot.py", "selfcheck.py", "charter.py", "goals.py",
             "tickets.py", "inbox.py"]
    for name in spine:
        src = _read(name)
        if not src:
            f.add(FAIL, "selftest", f"{name} is missing from the spine", None)
        elif "def selftest" not in src:
            f.add(FAIL, "selftest", f"{name} has no selftest",
                  "a governance module that cannot prove itself is a liability")
    f.add(OK, "selftest", f"{len(spine)} spine modules checked")


def check_journal_integrity(f):
    """Every committed action must carry a reversal, and the ledger must parse.

    A class is known if autonomy.CLASSES or the charter's dials name it (SOCIAL_POST and
    COMMENT_REPLY live only in the charter). The reversal rule is for actions that can run
    without the owner (journal.record): one whose charter dial reads 'ask' ran on a yes and may
    have no undo, as a deleted Instagram comment cannot be restored (2026-10-02, owner)."""
    import autonomy
    import charter
    import journal
    dials = charter.load()["dials"]
    rows = journal.read_all()
    bad_class, no_undo = [], []
    for e in rows:
        if e.get("type") != journal.ACTION or e.get("dry_run"):
            continue
        if e.get("class") not in autonomy.CLASSES and e.get("class") not in dials:
            bad_class.append(e.get("id"))
        # A dial may state why its actions have no undo ("noUndo", owner-set: an eBay offer
        # cannot be withdrawn, only expire); that reason stands in for the reversal.
        dial = dials.get(e.get("class")) or {}
        if not e.get("reversal") and dial.get("dial") != "ask" and not dial.get("noUndo"):
            no_undo.append(e.get("id"))
    if bad_class:
        f.add(FAIL, "journal",
              f"{len(bad_class)} action(s) recorded under an unknown class",
              "a class was renamed or removed without migrating history")
    if no_undo:
        f.add(FAIL, "journal", f"{len(no_undo)} committed action(s) carry no reversal",
              "these cannot be walked back by command")
    f.add(OK, "journal", f"{len(rows)} ledger entries, all parseable")


def check_gate_is_wired(f):
    """The write gate must still be hooked into list.api(). If someone removes it, the
    unattended path silently loses every check at once."""
    src = _read("list.py")
    if "write_gate.check_call" not in src:
        f.add(FAIL, "gate", "list.api() no longer calls write_gate.check_call",
              "without it, an unattended write bypasses every policy check")
    elif "WAVEBREAK_UNATTENDED" not in src:
        f.add(FAIL, "gate", "the gate hook is present but its arming check is gone", None)
    else:
        f.add(OK, "gate", "write gate is wired into list.api()")


def tools_with_selftests():
    """Every top-level tool that answers --selftest (not the _probe and _test scratch files)."""
    return [p.name for p in _py_files() if not p.name.startswith("_")
            and re.search(r'def selftest\(|["\']--selftest["\']', p.read_text(encoding="utf-8", errors="replace"))]


def _a_fail_line(out):
    """The first line of a selftest's output that reports a failure: one that ends in FAIL or says
    "FAIL got ...". A label or a printed example may itself say FAIL ("a FAIL line counts as checked
    OK", "judged PASS, the record says FAIL (a different item)" in scout.py); those are not failures."""
    return next((l.strip() for l in out.splitlines() if re.search(r"\bFAIL(?: got\b.*)?\s*$", l)), None)


def check_spine_selftests_pass(f, run=True):
    """Actually run them: EVERY tool's selftest, not only the autonomy spine's twelve (2026-11-10:
    meta_post.py's selftest had failed for three days, since a listing on the gift page ended, and
    nothing ran it). SELFTEST_WORKERS at a time, each its own process. A selftest that exists but
    fails is worse than none."""
    if not run:
        return

    def one(name):
        try:
            r = subprocess.run([sys.executable, str(HERE / name), "--selftest"], capture_output=True,
                               text=True, timeout=240, cwd=str(HERE), encoding="utf-8", errors="replace")
        except subprocess.TimeoutExpired:
            return name, WARN, "selftest timed out"
        except Exception as e:
            return name, WARN, f"selftest could not run: {e}"
        bad = _a_fail_line(r.stdout or "")
        if r.returncode != 0 or bad:
            return name, FAIL, f"selftest FAILED: {bad or 'exit ' + str(r.returncode)}"
        return name, OK, "selftest passes"
    from concurrent.futures import ThreadPoolExecutor
    names = tools_with_selftests()
    with ThreadPoolExecutor(SELFTEST_WORKERS) as pool:
        rows = list(pool.map(one, names))
    for name, level, msg in rows:
        if level != OK:
            f.add(level, "selftest-run", f"{name} {msg}", f"python {name} --selftest")
    f.add(OK, "selftest-run", f"{sum(1 for r in rows if r[1] == OK)} of {len(rows)} tool selftests pass")


def auto_writers():
    """{tool: [auto dial kinds it writes under]} read from the code: a tool that asks tickets for,
    or journals, a kind whose charter dial reads auto. end_listing.py picks its kind at run time."""
    import charter
    auto = {k for k, d in charter.load()["dials"].items() if d.get("dial") == "auto"}
    out = {}
    for p in _py_files():
        if p.name.startswith("_") or p.name in ("tickets.py", "selfcheck.py", "charter.py"):
            continue
        src = p.read_text(encoding="utf-8", errors="replace")
        kinds = set(re.findall(r'(?:tickets\.(?:allowed|check|propose)|journal\.record)\(\s*"([A-Z_]+)"', src))
        kinds |= {k for k in auto if re.search(rf'kind = "{k}"', src)}
        if kinds & auto:
            out[p.name] = sorted(kinds & auto)
    return out


def check_auto_writers_have_selftests(f, today=None, tested=None, known=None):
    """A tool that changes the live store with no yes must be able to prove its rules still hold.
    Kem's rule made a check: a task the model hands to code is only safe if a test decides it.
    `tested` and `known` are passed by the selftest, so it tests this rule and not today's repo."""
    import clock
    tested = set(tools_with_selftests()) if tested is None else tested
    known = KNOWN_UNTESTED if known is None else known
    # end_listing.py's dead-supplier decision is suppliers.dead_proof, tested in suppliers.py.
    covered_by = {"end_listing.py": "suppliers.py"}
    writers = auto_writers()
    bare = sorted(t for t in writers if t not in tested and covered_by.get(t) not in tested)
    new = [t for t in bare if t not in known]
    old = [t for t in bare if t in known]
    if new:
        f.add(FAIL, "auto-writers", "tool(s) that write live under an auto dial with no selftest: "
              + ", ".join(f"{t} ({', '.join(writers[t])})" for t in new),
              "add a --selftest that pins the rule it enforces, before it runs unattended")
    day = today or (clock.today_str()[0] or "")
    if old and day > KNOWN_UNTESTED_BY:
        f.add(WARN, "auto-writers", f"still no selftest after {KNOWN_UNTESTED_BY}: " + ", ".join(old),
              "write the tests, or turn the dial back to ask")
    gone = sorted(set(known) - set(bare))
    if gone:
        f.add(WARN, "auto-writers", f"now tested or no longer auto, take out of KNOWN_UNTESTED: {', '.join(gone)}",
              "edit selfcheck.KNOWN_UNTESTED")
    f.add(OK, "auto-writers", f"{len(writers)} tools write under an auto dial; {len(writers) - len(bare)} tested, "
          f"{len(old)} known untested (due {KNOWN_UNTESTED_BY}): {', '.join(old) or 'none'}")


CHECKS = [
    check_policy_integrity,
    check_charter,
    check_gate_is_wired,
    check_plays_are_learnable,
    check_registry_fields_have_a_checker,
    check_honesty_claims_absent_from_live_copy,
    check_decisions_are_fresh,
    check_folders_have_contracts,
    check_routing_layer,
    check_new_modules_have_selftests,
    check_journal_integrity,
    check_auto_writers_have_selftests,
    check_entry_routes_resolve,
]


def findings(with_selftests=True):
    """Every check run, nothing printed or journalled. inbox.py reads the failures from here."""
    f = Findings()
    for c in CHECKS:
        try:
            c(f)
        except Exception as e:
            f.add(FAIL, c.__name__, f"the check itself raised {type(e).__name__}: {e}",
                  "a broken check reads exactly like a passing one")
    check_spine_selftests_pass(f, run=with_selftests)
    return f


def run(brief=False, with_selftests=True):
    f = findings(with_selftests)

    print("SELFCHECK  the repo auditing its own governance\n")
    for r in f.rows:
        if brief and r["level"] == OK:
            continue
        tag = {OK: "  ok  ", WARN: " WARN ", FAIL: " FAIL "}[r["level"]]
        print(f"[{tag}] {r['check']:<14} {r['msg']}")
        if r["fix"] and r["level"] != OK:
            print(f"                        fix: {r['fix']}")

    nf, nw = len(f.failed()), len(f.warned())
    print(f"\n  {nf} failure(s), {nw} warning(s), "
          f"{len(f.rows) - nf - nw} passing")
    if nf or nw:
        try:
            import journal
            journal.record_note(
                f"selfcheck: {nf} failure(s), {nw} warning(s). "
                + "; ".join(r["msg"][:90] for r in (f.failed() + f.warned())[:4]),
                tag="selfcheck")
        except Exception:
            pass
    return 10 if nf else 0


def selftest():
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    f = Findings()
    check_gate_is_wired(f)
    want("detects the write gate is wired", not f.failed())

    # A broken policy must be caught, not shrugged at.
    import autonomy
    saved = autonomy.CLASSES["PURCHASE"]
    autonomy.CLASSES["PURCHASE"] = dict(saved, disposition=autonomy.AUTO)
    f2 = Findings()
    check_policy_integrity(f2)
    want("catches PURCHASE being flipped to autonomous", bool(f2.failed()))
    autonomy.CLASSES["PURCHASE"] = saved

    f3 = Findings()
    check_policy_integrity(f3)
    want("passes again once restored", not f3.failed())

    # A charter that unlocks an owner-only kind must be caught.
    import os
    import tempfile
    import charter
    with tempfile.TemporaryDirectory() as td:
        c = json.loads(charter.PATH.read_text(encoding="utf-8"))
        c["dials"]["TERMS"]["dial"] = "auto"
        (Path(td) / "c.json").write_text(json.dumps(c), encoding="utf-8")
        os.environ["WAVEBREAK_CHARTER"] = str(Path(td) / "c.json")
        f5 = Findings()
        check_charter(f5)
        os.environ.pop("WAVEBREAK_CHARTER")
    want("catches the charter unlocking TERMS", bool(f5.failed()))
    f6 = Findings()
    check_charter(f6)
    want("the real charter passes", not f6.failed())

    want("a selftest label that says FAIL but ends OK is a pass, a real FAIL line is caught",
         _a_fail_line("  a FAIL line counts as checked OK\n  k1: the record says FAIL (a different item)") is None
         and _a_fail_line("  the charter passes FAIL") == "the charter passes FAIL"
         and _a_fail_line("  x OK\n  price FAIL got 1 want 2") == "price FAIL got 1 want 2")
    want("meta_post.py, due.py, jobs_watch.py and suppliers.py are among the selftests that run",
         {"meta_post.py", "due.py", "jobs_watch.py", "suppliers.py", "scout.py"} <= set(tools_with_selftests()))
    without = set(tools_with_selftests()) - {"watchers_send.py"}   # as if its test were deleted
    f7 = Findings()
    check_auto_writers_have_selftests(f7, tested=without, known=set())
    want("an untested auto-writer that is not on the known list fails",
         any("watchers_send.py" in r["msg"] for r in f7.failed()))
    f8 = Findings()
    check_auto_writers_have_selftests(f8, today="2026-11-11", tested=without, known={"watchers_send.py"})
    want("a known untested one passes until its date", not f8.failed() and not f8.warned())
    f9 = Findings()
    check_auto_writers_have_selftests(f9, today="2026-11-25", tested=without, known={"watchers_send.py"})
    want("after the date it warns", any("still no selftest" in r["msg"] for r in f9.warned()))
    f13 = Findings()
    check_auto_writers_have_selftests(f13, known={"watchers_send.py"})
    want("a tool left on the known list after it got its test is flagged",
         any("take out of KNOWN_UNTESTED" in r["msg"] for r in f13.warned()))
    f14 = Findings()
    check_auto_writers_have_selftests(f14)
    want("today every tool that acts without a yes has a selftest", not f14.failed() and not f14.warned())
    f10 = Findings()
    check_folders_have_contracts(f10)
    want("every tracked folder has a contract, caches and ignored folders are not counted",
         not f10.warned() and not f10.failed())

    f11 = Findings()
    check_entry_routes_resolve(f11, "Read `docs/gone-file.md`, `python inbox.py --owner`, "
                                    "`product data/autonomy/charter.json`, `product data/products/<key>.json`.")
    want("a route to a missing file fails, real ones and a placeholder pass",
         [r["msg"] for r in f11.failed()] == ["CLAUDE.md points at file(s) that do not exist: docs/gone-file.md"])
    f12 = Findings()
    check_entry_routes_resolve(f12)
    want("every file the real CLAUDE.md points at exists", not f12.failed())

    f4 = Findings()
    check_honesty_claims_absent_from_live_copy(f4)
    want("audits live titles for banned claims", any(r["check"] == "honesty" for r in f4.rows))
    return ok


def main():
    ap = argparse.ArgumentParser(description="Audit this repo's own governance")
    ap.add_argument("--brief", action="store_true", help="findings only")
    ap.add_argument("--no-selftests", action="store_true",
                    help="skip running the spine selftests (faster)")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest() else 1
    return run(brief=a.brief, with_selftests=not a.no_selftests)


if __name__ == "__main__":
    sys.exit(main())
