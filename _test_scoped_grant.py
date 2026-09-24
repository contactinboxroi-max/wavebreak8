#!/usr/bin/env python3
"""_test_scoped_grant.py - prove the MEDIA dial lets MEDIA through and NOTHING else.

SINCE 2026-09-24 THE "SCOPED GRANT" IS THE MEDIA DIAL IN THE OWNER'S CHARTER ('auto' until
2026-10-16), replacing autonomy.SCOPED_GRANTS. The file keeps its name so its history reads on.

THE ASSERTIONS THAT MATTER, and the second is the one that would catch a mistake:

  1. MEDIA is allowed while SUPERVISED, and the reason names the grant.
  2. PRICING, PROMO, COPY and LISTING are STILL REFUSED. A grant that leaked to another
     class would be the whole failure this design exists to avoid: it would mean the
     owner's "pictures only" decision had silently become "everything".
  3. A refused class still refuses for its OWN reason when it has one, so the grant has
     not replaced the real checks with a blanket pass.
  4. The grant expires. Faking a date past the expiry must close the door again, or the
     expiry is decoration.
  5. Every check still runs on a granted action: a MEDIA action with banned copy is still
     refused, because a grant removes the human confirm and NOT the honesty gate.

    python _test_scoped_grant.py
"""
import json
import os
import sys
import tempfile
from pathlib import Path

import autonomy as A
import charter

def refused_for_supervision(reason):
    """True when the refusal is BECAUSE the store is supervised, as opposed to any other reason.

    IT LOOKS FOR THE REFUSAL PHRASE, NOT THE WORD. The first version tested
    `"SUPERVISED" not in reason`, and that broke the moment the grant worked: the SUCCESS message
    reads "allowed by scoped grant ... while SUPERVISED", so a correct implementation failed a
    test designed to detect a broken one. `autonomy.authorize`'s refusal says "SUPERVISED until
    <date>", which is what this matches. A test that fails on correct code is worse than no test,
    because it teaches you to ignore a red line.
    """
    return "SUPERVISED until" in reason


FAIL = []


def check(label, got, want):
    ok = got == want
    print(f"  {'OK  ' if ok else 'FAIL'}  {label}")
    if not ok:
        print(f"          got {got!r}, wanted {want!r}")
        FAIL.append(label)


def main():
    print(f"mode is {A.mode()}, ACTIVATION {A.ACTIVATION}\n")
    if A.mode() != A.SUPERVISED:
        sys.exit("This test assumes SUPERVISED. It is meaningless in another mode.")

    print("1. MEDIA gets PAST the SUPERVISED gate (the grant's whole job)")
    d = A.authorize("MEDIA", "kayak-seat-kit", action="replace gallery images",
                    reversal="python reskin_apply.py kayak-seat-kit --restore --commit",
                    journal_refusal=False)
    # THE ASSERTION IS ABOUT *WHY*, NOT JUST *WHETHER*, and that distinction was learned the
    # hard way. The first version asserted d.ok and passed only while the daily budget was
    # empty. Once the cap filled, this test failed and it looked like a regression when nothing
    # had broken: MEDIA was refused for the CAP, which proves the grant had already carried it
    # past the SUPERVISED check and into the velocity check. A test that only passes on an
    # empty day is a test that lies on a busy one.
    if d.ok:
        check("MEDIA allowed", True, True)
        check("reason names the MEDIA dial", "charter dial MEDIA=auto" in d.reason, True)
    else:
        check("MEDIA got past SUPERVISED (refused later, by the cap)",
              not refused_for_supervision(d.reason), True)
    print(f"        reason: {d.reason}")

    print("\n2. every OTHER class is still refused (the important one)")
    for cls in ("PRICING", "PROMO", "COPY", "LISTING"):
        d = A.authorize(cls, "kayak-seat-kit", action="x", reversal="x",
                        margin_after=0.30, journal_refusal=False)
        check(f"{cls} still refused", d.ok, False)
        check(f"{cls} refused BECAUSE SUPERVISED", "SUPERVISED" in d.reason, True)

    print("\n3. owner-only classes stay owner-only regardless of the grant")
    for cls in ("PURCHASE", "TERMS", "CREDENTIAL", "ACCOUNT"):
        d = A.authorize(cls, None, action="x", journal_refusal=False)
        check(f"{cls} owner-only", d.ok, False)
        check(f"{cls} says OWNER-ONLY", "OWNER-ONLY" in d.reason, True)

    print("\n4. the expiry actually closes the door")
    with tempfile.TemporaryDirectory() as td:
        c = json.loads(charter.PATH.read_text(encoding="utf-8"))
        c["dials"]["MEDIA"]["until"] = "2020-01-01"
        (Path(td) / "c.json").write_text(json.dumps(c), encoding="utf-8")
        os.environ["WAVEBREAK_CHARTER"] = str(Path(td) / "c.json")
        d = A.authorize("MEDIA", "kayak-seat-kit", action="x", reversal="x",
                        journal_refusal=False)
        check("expired dial refuses MEDIA for supervision",
              refused_for_supervision(d.reason), True)
        os.environ.pop("WAVEBREAK_CHARTER")
    d = A.authorize("MEDIA", "kayak-seat-kit", action="x", reversal="x",
                    journal_refusal=False)
    # Expired must mean SUPERVISED refuses it. Restored must mean it is NOT refused for being
    # supervised. Both are budget-independent, which the earlier "allowed" assertion was not.
    check("restored grant gets MEDIA past SUPERVISED again",
          not refused_for_supervision(d.reason), True)

    print("\n5. a granted action still gets every other check")
    # THE HONESTY GATE IS TESTED DIRECTLY, BECAUSE authorize() CANNOT REACH IT TODAY.
    # The check order in authorize() is mode -> undo -> VELOCITY -> money -> HONESTY, so with
    # the daily cap full every call is refused for the cap and the honesty gate is never
    # exercised. Asserting on the reason there produced a failure that said nothing about
    # honesty. So the property is asserted on the gate itself, which is budget-independent,
    # and the authorize() call is kept only to document the ordering.
    hits = A.copy_violations("airline grade padded protection", "ski-snowboard-travel-kit")
    check("the honesty gate still catches a banned claim on this listing", bool(hits), True)
    if hits:
        print(f"        {hits[0][0]!r}: {hits[0][1][:70]}")
    d = A.authorize("MEDIA", "ski-snowboard-travel-kit", action="x", reversal="x",
                    copy="airline grade padded protection",
                    journal_refusal=False)
    check("a granted class is NOT refused for being supervised",
          "SUPERVISED" not in d.reason, True)
    print(f"        authorize() refused it for: {d.reason}")
    print("        (the kit freeze until 2026-10-16, which runs first; after it, the cap on a")
    print("         full day, or the banned-claim reason on an empty one)")

    print("\n6. MEDIA has no reversal -> refused even with the grant")
    d = A.authorize("MEDIA", "kayak-seat-kit", action="x", journal_refusal=False)
    check("no reversal refused", d.ok, False)

    print()
    if FAIL:
        print(f"{len(FAIL)} FAILURE(S): {FAIL}")
        sys.exit(1)
    print("all scoped-grant assertions pass")


if __name__ == "__main__":
    main()
