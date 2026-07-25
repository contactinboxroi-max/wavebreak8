#!/usr/bin/env python3
"""handling_time_apply.py - set handling (dispatch) time on the shared fulfillment
policy "WB8 Intl Free" (417882274022). All 7 live listings reference this policy, so
one PUT propagates to every listing automatically (business-policy edit = no per-
listing republish needed).

Handling time is a Cassini + buyer-trust signal. Lower handling = better rank + a
faster stated delivery estimate. Requires you actually order from AliExpress within
the window (dropship handling clock).

SAFE BY DEFAULT: dry-run shows current -> target, writes nothing. Live PUT only with
--commit, then GET-verifies. Owner runs --commit.

    python handling_time_apply.py            # dry-run
    python handling_time_apply.py --commit    # PUT live + verify
"""
import sys

import list as L

POLICY_ID = "417882274022"   # WB8 Intl Free (all 7 listings use it)
TARGET_DAYS = 2


def main():
    commit = "--commit" in sys.argv[1:]
    mode = "COMMIT (LIVE)" if commit else "DRY-RUN"
    tok = L.mint_access_token()
    print(f"ENV {L.env_name()}  mode={mode}\n")

    ok, p = L.api("GET", f"/sell/account/v1/fulfillment_policy/{POLICY_ID}", tok)
    if not ok:
        print(f"GET failed -> {p}")
        return
    cur = (p.get("handlingTime") or {}).get("value")
    print(f"policy {POLICY_ID} '{p.get('name')}'  handlingTime {cur} -> {TARGET_DAYS} DAY")

    if cur == TARGET_DAYS:
        print("already at target. nothing to do.")
        return
    if not commit:
        print("\nDRY-RUN. Nothing written. Re-run with --commit.")
        return

    p["handlingTime"] = {"value": TARGET_DAYS, "unit": "DAY"}
    ok, resp = L.api("PUT", f"/sell/account/v1/fulfillment_policy/{POLICY_ID}", tok, p)
    print(f"PUT {'OK' if ok else 'FAIL -> ' + str(resp)}")
    if not ok:
        return
    ok, v = L.api("GET", f"/sell/account/v1/fulfillment_policy/{POLICY_ID}", tok)
    now = (v.get("handlingTime") or {}).get("value") if ok else None
    print(f"verify: handlingTime now {now}  {'MATCH' if now == TARGET_DAYS else 'MISMATCH'}")


if __name__ == "__main__":
    main()
