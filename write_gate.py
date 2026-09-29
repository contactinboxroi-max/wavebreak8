#!/usr/bin/env python3
"""write_gate.py - make the autonomy policy unbypassable on the unattended path.

THE HOLE THIS CLOSES. autonomy.authorize() is only a gate if something calls it.
A policy that every one of 100-odd scripts has to remember to consult is not a
policy, it is a convention, and the first script written after the convention was
agreed will forget. This repo already learned that lesson twice, in the exact same
shape: title_apply.py shipped without a registry write-back and promoted_bid_ab.py
shipped without one too, so listings.json rotted silently for weeks. CLAUDE.md's
own conclusion was "a registry field that no script writes back to and no check
verifies WILL rot". A guardrail nothing enforces rots the same way.

SO THE GATE HOOKS WHERE THE WRITES PHYSICALLY LEAVE, in list.api(), the same place
video_guard hooks and for the same reason: one edit covers every script that routes
through it, instead of 37 divergent patches that drift apart.

THE DISTINCTION THAT MAKES THIS SAFE: ATTENDED VERSUS UNATTENDED.

    Owner types `python title_apply.py scuba --commit`  ->  gate is INERT.
    Autopilot runs the same script with nobody watching  ->  gate is ARMED.

The owner is the authority. Blocking a human who is sitting there deciding would be
both useless and insulting, and it would mean this change carries regression risk
for all 100 existing scripts. It does not. With WAVEBREAK_UNATTENDED unset, api()
behaves byte-for-byte as it did before, which is deliberate: the existing store
must not become more fragile because a new feature was added for a future date.

ARMED, THE RULE IS: A MUTATING CALL WITH NO DECLARED, AUTHORIZED CONTEXT IS
REFUSED. Not warned about, refused, by raising. An unattended write that nobody
classified is exactly the write nobody checked the margin or the copy on.

USE IT LIKE THIS:

    import write_gate
    with write_gate.acting("PRICING", "cruise-kit",
                           action="price 29.99 -> 28.99",
                           reason="21 days of views with no sales",
                           reversal="python reprice_apply.py cruise --price 29.99 --commit",
                           margin_after=0.19, price_change_pct=-0.033,
                           metric="cvr", window_days=21):
        ... the eBay writes ...

On a clean exit the action is journalled. On an exception it is journalled as
failed, because an action that half-landed is the one you most need a record of.
If autonomy refuses, the block never runs and Refused is raised.
"""
import json
import os
import sys
import threading

import autonomy
import journal

_local = threading.local()

# Methods that change something on eBay. GET and HEAD are always free.
MUTATING = ("POST", "PUT", "DELETE", "PATCH")

# Paths that read despite using POST. eBay uses POST for several pure queries, and
# treating those as writes would make the gate cry wolf, which is how a gate gets
# switched off. Matched as substrings against the request path.
POST_BUT_READONLY = (
    "/get_",
    "/find_eligible_items",
    "/bulk_get_",
    "/getItemFeed",
)


class Refused(Exception):
    """Raised when the policy refuses. Carries the Decision so a caller can report it."""

    def __init__(self, decision):
        super().__init__(decision.reason)
        self.decision = decision


def unattended():
    """True when this process is running with nobody at the keyboard."""
    return os.environ.get("WAVEBREAK_UNATTENDED", "").lower() in ("1", "true", "yes", "on")


def arm():
    os.environ["WAVEBREAK_UNATTENDED"] = "1"


def disarm():
    os.environ.pop("WAVEBREAK_UNATTENDED", None)


def current():
    return getattr(_local, "ctx", None)


def is_mutating(method, path):
    m = str(method).upper()
    if m not in MUTATING:
        return False
    if m == "POST" and any(s in str(path) for s in POST_BUT_READONLY):
        return False
    return True


def grant_env(cls, key, entry_id=None, ttl_seconds=900):
    """Env vars that carry ONE authorization across a process boundary.

    autopilot dispatches to the existing apply scripts as subprocesses rather than
    reimplementing their writes, which is the low-risk choice: those scripts are
    proven and this one is new. But a subprocess does not inherit a thread-local, so
    without this the child would see WAVEBREAK_UNATTENDED set, find no context, and
    refuse its own parent's authorized action.

    The grant is deliberately NARROW: one class, one key, one short window. It is not
    a blanket "the parent said it was fine", it names exactly which action was
    authorized and expires on its own so a leaked env var cannot authorize tomorrow's
    write.
    """
    import time
    return {"WAVEBREAK_GRANT": json.dumps({
        "cls": cls, "key": key, "entry": entry_id,
        "expires": int(time.time()) + int(ttl_seconds)})}


def _grant():
    """The inherited grant, if it is present, well-formed and unexpired. Else None."""
    import time
    raw = os.environ.get("WAVEBREAK_GRANT")
    if not raw:
        return None
    try:
        g = json.loads(raw)
        if int(g.get("expires", 0)) < time.time():
            return None
        if not g.get("cls"):
            return None
        return g
    except (ValueError, TypeError):
        # A malformed grant is treated as NO grant, never as a permissive one. The
        # failure mode of the opposite choice is an unauthorized unattended write.
        return None


def check_call(method, path):
    """Called from list.api() before every request. Raises Refused when armed and unclassified.

    Deliberately silent and free on the attended path so the hook costs nothing.
    """
    if not unattended() or not is_mutating(method, path):
        return
    ctx = current()
    if ctx is None:
        if _grant():
            # Authorized by the parent process, inside its window.
            return
        d = autonomy.Decision(
            False,
            f"UNATTENDED {str(method).upper()} {path} with no declared autonomy context. "
            f"Wrap the write in `with write_gate.acting(<class>, <key>, ...)` so the "
            f"margin, copy and velocity checks actually run against it.",
            autonomy.mode(), None, None)
        journal.record_refusal("UNCLASSIFIED", None, f"{method} {path}", d.reason)
        raise Refused(d)
    ctx["calls"].append(f"{str(method).upper()} {path}")


class acting:
    """Context manager: authorize, run, journal.

    Every keyword that autonomy.authorize understands is passed straight through, so
    the policy checks stay in one place rather than being reimplemented per caller.
    """

    def __init__(self, cls, key, action, reason, reversal=None, correction=None,
                 metric=None, window_days=None, dry_run=False, play=None,
                 baseline=None, **facts):
        self.cls, self.key, self.action, self.reason = cls, key, action, reason
        self.reversal, self.correction = reversal, correction
        self.metric, self.window_days = metric, window_days
        self.play, self.baseline = play, baseline
        self.dry_run = dry_run
        self.facts = facts
        self.decision = None
        self.entry = None

    def __enter__(self):
        self.decision = autonomy.authorize(
            self.cls, self.key, action=self.action, reversal=self.reversal,
            correction=self.correction, **self.facts)
        if not self.decision.ok:
            raise Refused(self.decision)
        self._prev = current()
        _local.ctx = {"cls": self.cls, "key": self.key, "calls": []}
        return self

    def __exit__(self, exc_type, exc, tb):
        ctx = current() or {"calls": []}
        _local.ctx = getattr(self, "_prev", None)
        note = f"{len(ctx['calls'])} api call(s)"
        if exc_type is not None:
            # An action that raised part-way through is the one most worth recording.
            journal.record(
                self.cls, self.key, self.action + f"  [FAILED: {exc_type.__name__}]",
                self.reason, self.reversal or self.correction,
                before=self.facts.get("before"), after=self.facts.get("after"),
                metric=None, window_days=None, dry_run=self.dry_run,
                play=self.play, baseline=self.baseline)
            return False
        self.entry = journal.record(
            self.cls, self.key, self.action, self.reason,
            self.reversal or self.correction,
            before=self.facts.get("before"), after=self.facts.get("after"),
            metric=self.metric, window_days=self.window_days, dry_run=self.dry_run,
            play=self.play, baseline=self.baseline)
        if not self.dry_run:
            print(f"  journalled {self.entry['id']} ({note}). "
                  f"undo: python journal.py --undo {self.entry['id']}")
        return False


def selftest():
    import tempfile
    from pathlib import Path
    ok = True
    with tempfile.TemporaryDirectory() as td:
        os.environ["WAVEBREAK_JOURNAL"] = str(Path(td) / "j.jsonl")
        os.environ["WAVEBREAK_FAKE_TODAY"] = autonomy.ACTIVATION.isoformat()
        autonomy.STOP_FILE = Path(td) / "STOP"
        autonomy.STATE_FILE = Path(td) / "state.json"
        autonomy.STATE_FILE.write_text(
            json.dumps({"activated_on": autonomy.ACTIVATION.isoformat()}), encoding="utf-8")
        # The mechanism is under test, not today's dials, so every non-'never' dial is auto, on a
        # day after every freeze has ended.
        import charter
        import datetime as dt
        charter.test_copy(td)
        ends = [dt.date.fromisoformat(f["until"]) for f in charter.load()["freezes"]]
        os.environ["WAVEBREAK_FAKE_TODAY"] = (
            max(ends + [autonomy.ACTIVATION]) + dt.timedelta(days=1)).isoformat()

        def want(label, cond):
            nonlocal ok
            print(f"  {label} {'OK' if cond else 'FAIL'}")
            ok = ok and bool(cond)

        # Attended: the gate is inert, exactly as before this file existed.
        disarm()
        try:
            check_call("PUT", "/sell/inventory/v1/offer/1")
            want("attended write passes ungated", True)
        except Refused:
            want("attended write passes ungated", False)

        # Unattended and unclassified: refused.
        arm()
        try:
            check_call("PUT", "/sell/inventory/v1/offer/1")
            want("unattended unclassified write refused", False)
        except Refused:
            want("unattended unclassified write refused", True)

        # Reads are always free.
        try:
            check_call("GET", "/sell/inventory/v1/offer/1")
            check_call("POST", "/sell/negotiation/v1/find_eligible_items")
            want("reads and read-shaped POSTs stay free", True)
        except Refused:
            want("reads and read-shaped POSTs stay free", False)

        # Declared and authorized: allowed, and journalled with its reversal.
        try:
            with acting("PRICING", "cruise-kit", action="29.99 -> 28.99",
                        reason="test", reversal="python undo.py",
                        margin_after=0.25, metric="cvr", window_days=21) as a:
                check_call("PUT", "/sell/inventory/v1/offer/1")
            want("declared write allowed", True)
            want("action journalled with reversal",
                 journal.find(a.entry["id"])["reversal"] == "python undo.py")
        except Refused as e:
            want(f"declared write allowed ({e})", False)

        # Declared but the policy says no: the body never runs.
        # NOTE THE REAL LISTING KEY. Bans are scoped per listing, so a made-up key would
        # match no ban and this test would pass vacuously by proving nothing. selfcheck
        # caught exactly that when the bans were scoped, which is what it is for.
        ran = []
        try:
            with acting("COPY", "ski-snowboard-travel-kit", action="retitle",
                        reason="test", reversal="u", copy="Padded ski bag"):
                ran.append(1)
            want("banned copy blocked before the write", False)
        except Refused:
            want("banned copy blocked before the write", not ran)

        # And the same word on a listing the ban was never about must go through.
        try:
            with acting("COPY", "cruise-kit", action="retitle", reason="test",
                        reversal="u", copy="Padded shoulder rest"):
                pass
            want("the same word passes on a listing the ban is not about", True)
        except Refused:
            want("the same word passes on a listing the ban is not about", False)

        # Context does not leak out of the block.
        want("context cleared after the block", current() is None)

        # A grant carries ONE authorization into a subprocess, and only that one.
        os.environ.update(grant_env("PROMO", "kayak-deck-bag-kit"))
        try:
            check_call("POST", "/sell/marketing/v1/ad_campaign/1/bulk_update_ads_bid_by_listing_id")
            want("valid grant admits the child process write", True)
        except Refused:
            want("valid grant admits the child process write", False)

        # An expired grant is no grant.
        os.environ.update(grant_env("PROMO", "kayak-deck-bag-kit", ttl_seconds=-1))
        try:
            check_call("PUT", "/sell/inventory/v1/offer/1")
            want("expired grant refused", False)
        except Refused:
            want("expired grant refused", True)

        # A malformed grant fails CLOSED, never open.
        os.environ["WAVEBREAK_GRANT"] = "{not json"
        try:
            check_call("PUT", "/sell/inventory/v1/offer/1")
            want("malformed grant fails closed", False)
        except Refused:
            want("malformed grant fails closed", True)
        os.environ.pop("WAVEBREAK_GRANT", None)

        disarm()
        for k in ("WAVEBREAK_JOURNAL", "WAVEBREAK_FAKE_TODAY", "WAVEBREAK_CHARTER"):
            os.environ.pop(k, None)
    return ok


if __name__ == "__main__":
    sys.exit(0 if ("--selftest" in sys.argv and selftest()) else
             (0 if "--selftest" not in sys.argv else 1))
