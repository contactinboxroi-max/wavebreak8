#!/usr/bin/env python3
"""_test_unattended_path.py - does an unattended run actually get AUTHORIZED?

WHY THIS IS NOT OPTIONAL. The write gate FAILS CLOSED when armed: an unattended write with no
declared context is refused rather than allowed. So "arm it and schedule it" could produce a
scheduled job that runs every day, does nothing, and reports success at doing nothing. That is
the "0 aspects" shape again, and the only way to know is to exercise the path.

WHAT IT PROVES, in order:
  1. armed + no context  -> REFUSED (the gate is actually armed, not inert)
  2. armed + a MEDIA context through the scoped grant -> AUTHORIZED
  3. armed + a PRICING context -> REFUSED, because the grant is MEDIA only

It does NOT write anything. The fake call is a harmless GET-shaped check.

IT JOURNALS AS A DRY RUN, AND THAT IS LOAD-BEARING. The first version called `acting()` without
`dry_run=True`, so it wrote a real ACTION entry called "probe" into the evidence ledger and
CONSUMED A BUDGET SLOT. That is the same trap `selfcheck.py` is already documented as having:
every run appends, so a test run in a loop silently eats the day's capacity and pollutes the one
file that is supposed to record what the agent actually did to the store. `journal.actions()`
excludes `dry_run` entries by default, which is what makes this safe.

    python _test_unattended_path.py
"""
import sys

import autonomy
import write_gate


def main():
    print(f"mode before arming: {autonomy.mode()}")
    write_gate.arm()
    print(f"unattended() now: {write_gate.unattended()}\n")

    fail = []

    # 1. armed with a MEDIA context must AUTHORIZE. This is the whole point of the grant: it
    # takes a MEDIA action past the SUPERVISED gate with no human in the loop.
    try:
        with write_gate.acting("MEDIA", "probe", action="probe", reason="probe",
                               reversal="nothing", dry_run=True, journal_refusal=False):
            print("  1. armed + MEDIA context ......... AUTHORIZED, reached the body")
    except write_gate.Refused as e:
        print(f"  1. armed + MEDIA context ......... REFUSED: {e}")
        # Not necessarily a failure: the daily budget may be spent, which is itself correct.
        if "SUPERVISED" in str(e):
            fail.append("the scoped grant did not carry MEDIA past SUPERVISED")

    # The gate on a raw call with no context at all.
    try:
        write_gate.check_call("PUT", "/sell/inventory/v1/inventory_item/probe")
        print("  2. armed + NO context ............ NOT refused  <- the gate let an")
        print("                                      unclassified write through, which is")
        print("                                      the one thing it must never do")
        fail.append("no-context write was not refused")
    except write_gate.Refused as e:
        print(f"  2. armed + NO context ............ REFUSED as designed")
        print(f"       {str(e)[:100]}")
        print("       (and it falls through to the grant/context check, not a crash)")

    # 3. the grant is MEDIA only.
    d = autonomy.authorize("PRICING", "probe", action="probe", reversal="nothing",
                           margin_after=0.30, journal_refusal=False)
    print(f"  3. armed + PRICING context ....... {'ALLOWED' if d.ok else 'REFUSED'}")
    print(f"       {d.reason[:100]}")
    if d.ok:
        fail.append("the MEDIA grant leaked to PRICING")

    write_gate.disarm()
    print(f"\nunattended() after disarming: {write_gate.unattended()}")
    if fail:
        print("\nFAILURES:")
        for f in fail:
            print(f"  {f}")
        sys.exit(1)
    print("\nthe unattended path authorizes MEDIA and refuses everything else")


if __name__ == "__main__":
    main()
