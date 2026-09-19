#!/usr/bin/env python3
"""_test_scoped_grant.py - prove the scoped grant lets MEDIA through and NOTHING else.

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
import sys
from datetime import date

import autonomy as A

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

    print("1. MEDIA is allowed while SUPERVISED")
    d = A.authorize("MEDIA", "kayak-seat-kit", action="replace gallery images",
                    reversal="python reskin_apply.py kayak-seat-kit --restore --commit",
                    journal_refusal=False)
    check("MEDIA allowed", d.ok, True)
    check("reason names the grant", "scoped grant" in d.reason, True)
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
    real = A.SCOPED_GRANTS["reskin-2026-09"]["expires"]
    A.SCOPED_GRANTS["reskin-2026-09"]["expires"] = date(2020, 1, 1)
    d = A.authorize("MEDIA", "kayak-seat-kit", action="x", reversal="x",
                    journal_refusal=False)
    check("expired grant refuses MEDIA", d.ok, False)
    A.SCOPED_GRANTS["reskin-2026-09"]["expires"] = real
    d = A.authorize("MEDIA", "kayak-seat-kit", action="x", reversal="x",
                    journal_refusal=False)
    check("restored grant allows MEDIA again", d.ok, True)

    print("\n5. a granted action still gets every other check")
    d = A.authorize("MEDIA", "ski-snowboard-travel-kit", action="x", reversal="x",
                    copy="airline grade padded protection", journal_refusal=False)
    check("banned copy still refused on a granted class", d.ok, False)
    check("refused for the COPY reason, not SUPERVISED",
          "banned" in d.reason and "SUPERVISED" not in d.reason, True)
    print(f"        reason: {d.reason}")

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
