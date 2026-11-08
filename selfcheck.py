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
    missing = []
    for p in sorted(HERE.rglob("*")):
        if not p.is_dir():
            continue
        parts = set(p.relative_to(HERE).parts)
        if parts & SKIP_DIRS or p.name.startswith("."):
            continue
        # An ancestor's contract covers its subtree. That is how ICM nesting works:
        # "Aliexpress suppliers/CONTEXT.md" describes the whole photo tree beneath it,
        # and demanding one per leaf folder would be busywork that trains people to
        # ignore this check, which is worse than not having it.
        covered, probe = False, p
        while probe != HERE:
            if (probe / "CONTEXT.md").exists() or (probe / "CLAUDE.md").exists():
                covered = True
                break
            probe = probe.parent
        if not covered and any(x.is_file() for x in p.iterdir()):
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


def check_spine_selftests_pass(f, run=True):
    """Actually run them. A selftest that exists but fails is worse than none."""
    if not run:
        return
    spine = ["clock.py", "journal.py", "autonomy.py", "write_gate.py", "metrics.py",
             "learn.py", "autopilot.py", "selfcheck.py", "charter.py", "goals.py",
             "tickets.py", "inbox.py"]
    for name in spine:
        try:
            r = subprocess.run([sys.executable, str(HERE / name), "--selftest"],
                               capture_output=True, text=True, timeout=180, cwd=str(HERE))
            if r.returncode != 0 or "FAIL" in r.stdout:
                bad = [l.strip() for l in r.stdout.splitlines() if "FAIL" in l]
                f.add(FAIL, "selftest-run", f"{name} selftest FAILED: "
                      f"{bad[0] if bad else 'exit ' + str(r.returncode)}", None)
            else:
                f.add(OK, "selftest-run", f"{name} selftest passes")
        except subprocess.TimeoutExpired:
            f.add(WARN, "selftest-run", f"{name} selftest timed out", None)
        except Exception as e:
            f.add(WARN, "selftest-run", f"{name} selftest could not run: {e}", None)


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
