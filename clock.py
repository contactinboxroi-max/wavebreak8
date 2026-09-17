#!/usr/bin/env python3
"""clock.py - the date, from outside this container.

WHY THIS EXISTS. CLAUDE.md records that the container clock jumped twice inside one
session (2026-08-05 -> 2026-08-12 -> 2026-08-16) and that git recorded commits under
the wrong dates. `date`, `datetime.now()` and the harness all agreed with each other
while all being wrong, so cross-checking them proves nothing. The cheap external
authority is an HTTP `Date` header.

That was a documentation rule, enforced by remembering to run a curl. An unattended
agent does not remember. Every dated decision in this repo now goes through here.

IT IS NOT COSMETIC FOR AUTOPILOT. Three things break under a wrong date:
  1. The 2026-09-19 activation gate could open early or stay shut.
  2. Velocity budgets are per calendar day, so a jumped clock hands the agent a
     second full day of write allowance it has not earned.
  3. learn.py matures an outcome window by date. A clock 4 days fast reads a title
     change's traffic before the re-index dip has recovered and books a real win as
     a loss.

FAILURE POSTURE. `today()` returns a date and a source, never a bare date, and the
source is recorded in the journal alongside every action. When the network is gone
it falls back to the container clock and says so, because refusing to act because
example.com is unreachable is its own kind of outage. What it will NOT do is let a
FALLBACK date open the activation gate: autonomy.py requires an EXTERNAL reading to
cross that boundary exactly once, then caches the crossing.
"""
import datetime as _dt
import email.utils
import json
import os
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
CACHE = HERE / "product data" / "autonomy" / "clock_cache.json"

# Ordered by trust. eBay first: we already depend on that host, so a failure here is
# information (the API is unreachable) rather than noise about some unrelated site.
SOURCES = ("https://api.ebay.com", "https://example.com")

EXTERNAL = "external"
FALLBACK = "fallback"
CACHED = "cached"


def _http_date(url, timeout=8):
    """Return a date from a HEAD request's Date header, or None.

    Uses curl rather than requests because this must work before any dependency is
    importable, including inside the session-start hook.
    """
    try:
        out = subprocess.run(
            ["curl", "-sSI", "--max-time", str(timeout), url],
            capture_output=True, text=True, timeout=timeout + 4).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    for line in out.splitlines():
        if line.lower().startswith("date:"):
            try:
                return email.utils.parsedate_to_datetime(line.split(":", 1)[1].strip()).date()
            except (TypeError, ValueError):
                return None
    return None


def _read_cache():
    try:
        d = json.loads(CACHE.read_text(encoding="utf-8"))
        return _dt.date.fromisoformat(d["last_external"]), d
    except (OSError, ValueError, KeyError, TypeError):
        return None, {}


def _write_cache(day, drift):
    try:
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(json.dumps({
            "last_external": day.isoformat(),
            "container_said": _dt.date.today().isoformat(),
            "drift_days": drift,
        }, indent=1), encoding="utf-8")
    except OSError:
        pass


def today(allow_fallback=True):
    """Return (date, source). Source is one of external / cached / fallback.

    Never raises. A caller that must have an external reading checks the source,
    which is why this returns a pair and not a date.
    """
    if os.environ.get("WAVEBREAK_FAKE_TODAY"):
        # Test hook only. Selftests need to stand at a date to prove the activation
        # gate and the outcome windows behave, and faking the system clock is worse.
        try:
            return _dt.date.fromisoformat(os.environ["WAVEBREAK_FAKE_TODAY"]), FALLBACK
        except ValueError:
            pass

    container = _dt.date.today()
    for url in SOURCES:
        got = _http_date(url)
        if got:
            drift = (container - got).days
            _write_cache(got, drift)
            return got, EXTERNAL

    cached, _ = _read_cache()
    if cached and cached > container:
        # The container clock reads EARLIER than a date we already externally
        # confirmed. Time does not run backwards, so the container is wrong and the
        # cached reading is the better floor.
        return cached, CACHED
    if allow_fallback:
        return container, FALLBACK
    return None, FALLBACK


def today_str(allow_fallback=True):
    d, src = today(allow_fallback=allow_fallback)
    return (d.isoformat() if d else None), src


def drift_note():
    """One line on whether the container clock can be trusted right now."""
    ext, src = today()
    container = _dt.date.today()
    if src != EXTERNAL:
        return f"clock {src.upper()}: no external reading, using {container.isoformat()}"
    d = (container - ext).days
    if d == 0:
        return f"clock OK: container agrees with external ({ext.isoformat()})"
    return (f"clock DRIFT {d:+d}d: container says {container.isoformat()}, "
            f"external says {ext.isoformat()}. Trust external.")


def selftest():
    ok = True
    ext, src = today()
    print(f"  today() -> {ext} via {src}")
    if src == EXTERNAL and not (_dt.date(2025, 1, 1) < ext < _dt.date(2035, 1, 1)):
        print("  FAIL: external date is implausible")
        ok = False
    print(f"  {drift_note()}")

    os.environ["WAVEBREAK_FAKE_TODAY"] = "2026-09-19"
    faked, _ = today()
    del os.environ["WAVEBREAK_FAKE_TODAY"]
    if faked != _dt.date(2026, 9, 19):
        print("  FAIL: WAVEBREAK_FAKE_TODAY hook did not take")
        ok = False
    else:
        print("  fake-date hook OK")
    return ok


if __name__ == "__main__":
    import sys
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    d, s = today()
    print(f"{d}  ({s})")
    print(drift_note())
