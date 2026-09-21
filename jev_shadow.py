#!/usr/bin/env python3
"""jev_shadow.py - PILOT, added 2026-09-21. SHADOW MODE ONLY. Changes nothing verify.py
reports; it only logs a second opinion next to the one verify.py already trusts.

WHAT THIS IS: Jev is TypeSafe AI's `system_one` decision model (https://typesafe.ai,
launched into early access 2026-09-15, six days old as of this pilot). Given a state and a
set of typed questions, it returns a choice/score/probability instead of generated text.
That shape is a close match for the FLAKY-vs-DRIFT call verify.py's check_bids() already
makes with a hardcoded heuristic: two disagreeing live reads print FLAKY, no exception, no
confidence score, no second opinion. This module asks Jev the same question independently
and logs both answers so the heuristic can be checked against something, instead of trusted
on the strength of the docstring that first justified it.

WHY SHADOW MODE, NOT A REAL SWITCH: this repo's own standing lessons are "a verifier that
flaps is worse than one that is merely wrong" (verify.py, check_bids docstring) and "a
passing probe does not predict a real write" (CLAUDE.md, autonomy section). Jev has zero
track record on this account. Letting its answer flip a verdict before it has been checked
against a run of known outcomes would repeat the exact mistake this repo already made once,
just with a new vendor's name on it. So: classify_bid_flaky() returns Jev's answer to the
caller for logging and printing only. It must never be used to change `rows` or `drift` in
verify.py, and nothing in this file writes to listings.json or calls any eBay endpoint.

REQUIRES, both optional, both "absence is a normal skip":
  - `pip install typesafe-sdk`. Not added to requirements.txt on purpose: this is a pilot,
    not a load-bearing dependency, and the session-start hook installs requirements.txt on
    every session. An ImportError here is a skip, not an error.
  - `TYPESAFE_API_KEY` environment variable, an early-access key from console.typesafe.ai.
    GETTING ONE MEANS SIGNING UP FOR TYPESAFE AND ACCEPTING ITS TERMS OF SERVICE, WHICH IS
    AN OWNER-ONLY ACTION PER CLAUDE.MD ("ACCEPTING TERMS stays owner-only, no exception").
    This file cannot obtain the key and must never be changed to try. Until the owner sets
    it, every call below is a no-op that only writes a "skipped" log line.

Any other failure (network, auth, malformed response) is caught and logged as a failed
call. Nothing in this module ever raises into its caller: verify.py runs inside
store_status.py on a phone-operated store, and a six-day-old external model being briefly
unreachable must never turn "how is my store" into COULD NOT CHECK.
"""
import json
import os
from datetime import datetime, timezone
from pathlib import Path

LOG = Path(__file__).with_name("product data") / "jev_shadow_log.jsonl"


def _log(entry):
    """Append-only, same convention as product data/autonomy/journal.jsonl. Never raises;
    a logging failure must not be able to take down the real check it is shadowing."""
    try:
        LOG.parent.mkdir(exist_ok=True)
        with LOG.open("a") as f:
            f.write(json.dumps(entry) + "\n")
    except OSError:
        pass


def classify_bid_flaky(item_key, registry_pct, first_read_pct, second_read_pct):
    """Shadow-classify one verify.py check_bids() FLAKY case (a mismatch that resolved on
    the second GET). Returns Jev's choice string ("flaky" or "drift") plus confidence for
    the caller to print, or None if the pilot could not run at all (no key, no package, any
    error along the way). ALWAYS logs a line to jev_shadow_log.jsonl, whether or not it ran,
    so the log itself shows how often the pilot is even reachable.
    """
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "check": "check_bids",
        "listing": item_key,
        "registry_pct": registry_pct,
        "first_read_pct": first_read_pct,
        "second_read_pct": second_read_pct,
        "heuristic_verdict": "FLAKY",
    }
    api_key = os.environ.get("TYPESAFE_API_KEY")
    if not api_key:
        entry["skipped"] = "no TYPESAFE_API_KEY (owner has not signed up for Jev yet)"
        _log(entry)
        return None
    try:
        from typesafe_sdk import Choice, TypeSafeClient
        client = TypeSafeClient()
        resp = client.system_one(
            state={
                "listing": item_key,
                "registry_value_pct": registry_pct,
                "first_live_read_pct": first_read_pct,
                "second_live_read_pct": second_read_pct,
                "context": (
                    "verify.py re-queried a promoted ad-bid GET after the first read did "
                    "not match the registry. The second read matched the registry. This "
                    "eBay endpoint has a documented lag where it sometimes serves one stale "
                    "read immediately after accepting a write."
                ),
            },
            questions={
                "verdict": Choice(
                    instructions=(
                        "Given only these two live reads and no other evidence, is the "
                        "first read better explained by a transient stale-read lag "
                        "(flaky), or by a real value change in progress that the second "
                        "read also caught mid-transition (drift)?"
                    ),
                    criteria={
                        "flaky": "Best explained by one stale read of an unchanged value.",
                        "drift": "Best explained by a real change in progress.",
                    },
                )
            },
        )
        verdict = resp.answers["verdict"]
        entry["jev_choice"] = verdict.choice
        entry["jev_confidence"] = verdict.confidence
        entry["jev_probabilities"] = verdict.probabilities
    except ImportError:
        entry["skipped"] = "typesafe-sdk not installed"
        _log(entry)
        return None
    except Exception as exc:
        entry["jev_error"] = f"{type(exc).__name__}: {exc}"
        _log(entry)
        return None
    _log(entry)
    return entry["jev_choice"], entry["jev_confidence"]
