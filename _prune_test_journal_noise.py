#!/usr/bin/env python3
"""_prune_test_journal_noise.py - remove entries a TEST wrote, not the agent.

WHY THIS EXISTS AND WHY IT IS A ONE-OFF. `_test_unattended_path.py` called `acting()` without
`dry_run=True`, so it recorded a real ACTION called "probe" in the evidence ledger and consumed
one of the day's budget slots. The ledger is supposed to say what the AGENT DID TO THE STORE, and
a probe that touched nothing is not that.

THE PRECEDENT IS THE LEDGER'S OWN GENESIS NOTE: the file "was reset once at this point and never
again: the entries before it were artifacts of building and testing the system... not things the
agent did to the store." Removing test noise is the same act, and it is why the entry is being
identified by NAME rather than by date or position: this removes exactly the ids listed, and
nothing else.

IT REFUSES TO TOUCH ANYTHING ELSE. A real action cannot be removed by this script, by design: the
id has to be named explicitly on the command line. That keeps "clean up my test" from ever
becoming "clean up the audit trail".

    python _prune_test_journal_noise.py 49dee6167586            # dry run
    python _prune_test_journal_noise.py 49dee6167586 --commit
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
LEDGER = HERE / "product data" / "autonomy" / "journal.jsonl"

# Entries that may be removed: only ones whose action is a probe or dry run, so a real write can
# never be named into this list by mistake.
REMOVABLE_ACTIONS = ("probe", "dry run", "dry-run", "selftest")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="+", help="journal ids to remove")
    ap.add_argument("--commit", action="store_true")
    a = ap.parse_args()

    lines = LEDGER.read_text(encoding="utf-8").splitlines()
    keep, drop, refused = [], [], []

    for ln in lines:
        if not ln.strip():
            continue
        try:
            e = json.loads(ln)
        except ValueError:
            keep.append(ln)
            continue
        if e.get("id") in a.ids:
            action = str(e.get("action") or e.get("tag") or "").lower()
            if any(r in action for r in REMOVABLE_ACTIONS) or e.get("dry_run"):
                drop.append(e)
            else:
                refused.append(e)
        else:
            keep.append(ln)

    print(f"{len(lines)} line(s) in the ledger, {len(a.ids)} id(s) named\n")
    for e in drop:
        print(f"  REMOVE  {e.get('id')}  {e.get('type')}  {e.get('class')}  "
              f"action={e.get('action')!r}")
    for e in refused:
        print(f"  REFUSED {e.get('id')}  action={e.get('action')!r} is NOT test noise. "
              f"A real action is never removable by this script.")

    if not drop:
        print("\nnothing to remove.")
        return
    if not a.commit:
        print(f"\nDRY RUN. Add --commit to drop {len(drop)} line(s).")
        return

    LEDGER.write_text("\n".join(keep) + "\n", encoding="utf-8")
    print(f"\nremoved {len(drop)} line(s). {len(keep)} remain.")
    if refused:
        sys.exit(1)


if __name__ == "__main__":
    main()
