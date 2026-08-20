#!/usr/bin/env python3
"""cred_health.py - how long before the credential that runs everything stops working.

THE SINGLE WORST FAILURE THIS SYSTEM CAN HAVE, and until this file existed nothing
watched for it.

eBay refresh tokens expire, at roughly 18 months. When one does, EVERY script in this
repo stops at once: no reads, no writes, no autopilot, no store_status, nothing. And the
fix is `CREDENTIAL` class, which is OWNER-ONLY by deliberate design and cannot be done
from here. So it is a dated, silent, total-stop failure whose only remedy requires the
one person who might be away. That combination is exactly what an unattended system must
warn about early and loudly.

THE TRAP THAT MAKES IT INVISIBLE: A REFRESH GRANT DOES NOT TELL YOU THE EXPIRY.
Measured 2026-08-20 against production. The refresh call returns:

    {"access_token": "...", "expires_in": 7200, "token_type": "..."}

and `refresh_token_expires_in` is ABSENT. Only the original authorization-code exchange
returns it. So there is no read that answers "how long has this token got", and a
healthy-looking 200 every day tells you nothing about the cliff you are walking toward.

THEREFORE THE MINT DATE MUST BE RECORDED WHEN THE TOKEN IS MINTED, and this is precisely
CLAUDE.md's own rule applied to a credential: name what writes the field and what checks
it, or it will rot. `oauth.py` writes it. This checks it. Neither half is optional.

AN UNKNOWN EXPIRY IS NOT A PASS. The token in use today was minted before this file
existed, so its date is genuinely unknown, and it reports UNKNOWN rather than OK. This
repo has been bitten repeatedly by a failed or absent read wearing the costume of a clean
result (the "0 aspects" store-wide alarm, GetItem's phantom missing video, GetMyMessages
returning nothing when queried wrong). A credential whose life we cannot measure is a
risk we cannot see, and it should read that way.

    python cred_health.py                      # the verdict
    python cred_health.py --record 2026-02-14  # record a known mint date
    python cred_health.py --selftest
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

import clock

HERE = Path(__file__).parent
STORE = HERE / "product data" / "autonomy" / "credential.json"

# eBay's documented refresh-token life. Kept as a constant with the source named, because
# a magic 547 buried in a comparison is how a wrong assumption survives review.
REFRESH_LIFETIME_DAYS = 547        # ~18 months, eBay OAuth documentation

# Warn early enough that a person who is travelling still has room to act.
WARN_DAYS = 60
CRITICAL_DAYS = 21

OK, WARN, CRITICAL, UNKNOWN = "OK", "WARN", "CRITICAL", "UNKNOWN"


def load():
    try:
        return json.loads(STORE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def record_mint(day=None, note=None):
    """Record that a refresh token was minted on `day`. Called by oauth.py after a rotation."""
    if day is None:
        day, _ = clock.today_str()
    d = load()
    d["minted_on"] = str(day)
    d["expires_on"] = (dt.date.fromisoformat(str(day))
                       + dt.timedelta(days=REFRESH_LIFETIME_DAYS)).isoformat()
    d["lifetime_days"] = REFRESH_LIFETIME_DAYS
    d["note"] = note or ("Written by oauth.py at mint time. A refresh grant does NOT "
                         "return refresh_token_expires_in, so this date cannot be "
                         "recovered later by asking eBay. If it is wrong, re-record it.")
    STORE.parent.mkdir(parents=True, exist_ok=True)
    STORE.write_text(json.dumps(d, indent=1), encoding="utf-8")
    return d


def status():
    """(level, days_left_or_None, message)."""
    d = load()
    minted = d.get("minted_on")
    if not minted:
        return (UNKNOWN, None,
                "refresh token mint date was never recorded, so its remaining life "
                "cannot be measured. A refresh grant does not return it. Record it with "
                "`python cred_health.py --record YYYY-MM-DD`, or rotate now via oauth.py "
                "and start the clock.")
    today, src = clock.today()
    if today is None:
        return (UNKNOWN, None, "no date available to measure against")
    try:
        expires = dt.date.fromisoformat(d.get("expires_on"))
    except (TypeError, ValueError):
        return (UNKNOWN, None, f"expires_on in {STORE.name} is not a readable date")

    left = (expires - today).days
    if left <= 0:
        return (CRITICAL, left,
                f"refresh token EXPIRED on {expires}. Every script in this repo is dead "
                f"until the owner rotates it. This is OWNER-ONLY by design.")
    if left <= CRITICAL_DAYS:
        return (CRITICAL, left,
                f"refresh token expires in {left} days ({expires}). Rotation is "
                f"OWNER-ONLY and nothing here can do it. Tell the owner NOW.")
    if left <= WARN_DAYS:
        return (WARN, left,
                f"refresh token expires in {left} days ({expires}). Plan the rotation "
                f"while it is still comfortable.")
    return (OK, left, f"refresh token good for {left} more days (to {expires})")


def line():
    lvl, left, msg = status()
    return f"{lvl:<9}{msg}"


def selftest():
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    import os
    import tempfile
    global STORE
    saved = STORE
    with tempfile.TemporaryDirectory() as td:
        STORE = Path(td) / "credential.json"
        os.environ["WAVEBREAK_FAKE_TODAY"] = "2026-08-20"

        lvl, left, msg = status()
        want("an unrecorded mint date reports UNKNOWN, never OK", lvl == UNKNOWN)
        want("and says why it cannot be recovered", "does not return it" in msg)

        record_mint("2026-08-01")
        lvl, left, _ = status()
        want("a fresh token reads OK", lvl == OK and left > WARN_DAYS)

        record_mint((dt.date(2026, 8, 20) - dt.timedelta(days=REFRESH_LIFETIME_DAYS - 40)).isoformat())
        lvl, left, _ = status()
        want(f"40 days out reads WARN (got {left}d)", lvl == WARN)

        record_mint((dt.date(2026, 8, 20) - dt.timedelta(days=REFRESH_LIFETIME_DAYS - 10)).isoformat())
        lvl, left, _ = status()
        want(f"10 days out reads CRITICAL (got {left}d)", lvl == CRITICAL)

        record_mint((dt.date(2026, 8, 20) - dt.timedelta(days=REFRESH_LIFETIME_DAYS + 5)).isoformat())
        lvl, left, msg = status()
        want("an already-expired token reads CRITICAL", lvl == CRITICAL and left < 0)
        want("and names the owner-only remedy", "OWNER-ONLY" in msg)

        os.environ.pop("WAVEBREAK_FAKE_TODAY", None)
    STORE = saved
    return ok


def main():
    ap = argparse.ArgumentParser(description="Refresh-token remaining life")
    ap.add_argument("--record", metavar="YYYY-MM-DD", default=None,
                    help="record the date the current refresh token was minted")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest() else 1
    if a.record:
        d = record_mint(a.record)
        print(f"recorded: minted {d['minted_on']}, expires {d['expires_on']}")
        return 0
    lvl, left, msg = status()
    print(f"CREDENTIAL {lvl}")
    print(f"  {msg}")
    if lvl == UNKNOWN:
        print("\n  This does NOT mean the token is fine. It means nothing here can tell.")
    return 0 if lvl == OK else 10


if __name__ == "__main__":
    sys.exit(main())
