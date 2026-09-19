#!/usr/bin/env python3
"""_check_budget.py - how much of today's velocity budget is left, and why.

WHY THIS IS A SCRIPT: the budget is counted off the journal, and a FAILED action counts,
because a crashed run cannot forget what it already spent. That is deliberate, but it means
a run that died before writing still consumes a slot, which is worth being able to see.

It also ASKS THE GATE whether another action would be allowed, rather than inferring it from
the arithmetic. Inferring is how you end up telling someone they can do something the code
will refuse.

    python _check_budget.py
    python _check_budget.py --class MEDIA
"""
import sys

import autonomy
import journal

PROACTIVE = ("PRICING", "PROMO", "COPY", "LISTING", "MEDIA")
# READ FROM THE POLICY, never hardcoded. This said 3 and reported the store at 3/3 a full three
# slots before the gate would actually refuse, which is a report that contradicts the thing it is
# supposed to be reporting on.
CAP = autonomy.DAILY_STORE_WIDE_CAP


def main():
    cls_to_test = "MEDIA"
    if "--class" in sys.argv:
        cls_to_test = sys.argv[sys.argv.index("--class") + 1]

    day, src = journal.clock.today_str()
    print(f"BUDGET for {day} ({src})\n")
    for cls in PROACTIVE:
        print(f"  {cls:9} {journal.spent_today(cls)}")

    wide = sum(journal.spent_today(c) for c in PROACTIVE)
    print(f"\n  store-wide proactive: {wide}/{CAP}")

    print(f"\n  {cls_to_test} actions recorded today:")
    for a in journal.actions(cls=cls_to_test):
        if a.get("date") != day:
            continue
        print(f"    {a['id']}  {a.get('action')}")

    # ASK THE GATE. Do not infer from the arithmetic above: the arithmetic and the policy can
    # disagree, and only one of them refuses the write.
    d = autonomy.authorize(cls_to_test, "budget-check-probe", action="probe",
                           reversal="nothing to undo, this is a probe",
                           journal_refusal=False)
    print(f"\n  a further {cls_to_test} action right now: "
          f"{'ALLOWED' if d.ok else 'REFUSED'}")
    print(f"    {d.reason}")


if __name__ == "__main__":
    main()
