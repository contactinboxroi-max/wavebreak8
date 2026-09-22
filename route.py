#!/usr/bin/env python3
"""route.py - pick the cheapest tool that can answer CORRECTLY, per task class.

FOUR DESTINATIONS, AND ONLY THREE ARE APIs. Jev (structured decisions, $0.042/Mtok on
INPUT only), OpenRouter free models ($0, rate-limited), OpenRouter paid models, and
CLAUDE, the agent reading this file. Claude is NOT callable from here: there is no
script-usable Anthropic key in this environment and `ANTHROPIC_BASE_URL` points at the
Claude Code CLI proxy, not an API this repo may spend against. So `claude` is a rung that
RAISES `Escalate`. That is the honest encoding of "too consequential for a $0 model", and
it is where `copy` and `money` route.

THE FIRST VERSION OF THIS FILE HAND-ROLLED THREE THINGS OPENROUTER DOES NATIVELY, AND DID
EACH ONE WORSE. Recorded because the reasoning generalises to the next integration:
  - It held a hardcoded list of three `:free` model ids. Free models are deprecated
    without notice, so that list was a registry field with no writer and no checker, the
    exact rot CLAUDE.md warns about. `openrouter/free` picks an available free model and
    filters for the capabilities the request needs. NOTHING TO MAINTAIN.
  - It looped over models client-side, burning a round trip per failure. The routers fall
    back internally, and `models` accepts an explicit fallback array server-side.
  - It split "cheap" and "quality" by a price column I sorted by hand. `openrouter/auto`
    classifies the prompt into one of ~30 task types and ranks by the aggregate SPEND of
    millions of OpenRouter users over a trailing 7-day window, then `cost_tier` picks the
    band. That is a measured signal that updates itself. Mine was a guess that could not.
  THAT VERSION ALSO MIS-RANKED ITS OWN TIERS by reading INPUT price only:
  `~deepseek/deepseek-v4-flash-latest` is $0.03/Mtok in and $1.00 OUT, 33x. For anything
  that generates rather than classifies, the output price dominates.

SO ALMOST NO MODEL ID IS HARDCODED HERE ANY MORE, AND THAT IS THE POINT. `model=` overrides
for the rare case where a specific model is genuinely wanted; otherwise the market picks
inside a band this file chooses. DeepSeek is not named: V4 Flash is strong on
cost-performance, and it gets selected when the market says so, which is better evidence
than this repo naming it.

THE ONE THING NO ROUTER CAN DO, AND THE ONLY PART HERE THAT OPTIMISES QUALITY: `check`.
A router knows which model is popular for a task type. It cannot know whether THIS answer
is usable, because only the caller knows the shape of a right answer. Pass `check=` and a
rung that returns a malformed or unusable answer is treated as a failure and the ladder
climbs. That turns "cheapest that responds" into "cheapest that responds CORRECTLY", which
is the difference between a price optimiser and a quality one. Without `check`, this is
still only a price optimiser, and callers should be honest about which one they are using.

COST COMES FROM OPENROUTER, NOT A PRICE TABLE HERE, for the reason listings.json already
taught: a field nothing writes back to and nothing verifies rots silently. Every call sends
`usage: {include: true}` and reads `usage.cost`. TWO ceilings, and they are different
things: `max_price` is a server-side per-request ceiling that REFUSES rather than billing
a surprise, and DAILY_CAP is this repo's aggregate limit, summed off the log and checked
before the call. Neither degrades quietly, same reasoning as `list.fees_model()`.

THE FREE TIER IS NOT FREE OF CONSEQUENCES. Free models are rate-limited and several are
served by providers that log prompts. Nothing buyer-facing, nothing carrying a credential,
and nothing whose wrong answer changes what a buyer PAYS or what a listing SAYS goes to
one. That is `copy` and `money` being one rung long.

INERT WITHOUT A KEY. No `OPENROUTER_API_KEY` and both model rungs skip, so a ladder ending
in Jev still works and one that does not returns None. Nothing here may become a hard
dependency of this repo.
"""
import json
import time
from datetime import date, datetime, timezone
from pathlib import Path

import requests

import list as L

LOG = Path(__file__).with_name("product data") / "route_log.jsonl"
API = "https://openrouter.ai/api/v1/chat/completions"
# (connect, read) seconds. THIS IS NOT A LATENCY BOUND, and reading it as one is how this
# file gets blamed for a session that appears hung: requests applies the read timeout to
# the GAP BETWEEN BYTES, so a model that thinks for minutes or dribbles a token at a time
# never trips it. Measured 2026-09-22: one free call took 153s and one `reason` call took
# 203s, both far past the old flat 90. A caller that needs a deadline must impose its own.
TIMEOUT = (10, 90)
DAILY_CAP = 1.00     # USD of PAID spend per day, across every caller.

# A rung is a slug plus the settings that pin its cost band, NOT a list of model ids.
# max_price is USD per MILLION tokens and REFUSES the request rather than overspending.
RUNGS = {
    "free":    {"model": "openrouter/free"},
    "cheap":   {"model": "openrouter/auto", "cost_tier": "low",
                "max_price": {"prompt": 0.30, "completion": 1.00}},
    "quality": {"model": "openrouter/auto", "cost_tier": "high",
                "max_price": {"prompt": 3.00, "completion": 12.00}},
}

LADDERS = {
    # High volume, low stakes, a wrong row is noise in an aggregate.
    "bulk":        ("free", "cheap"),
    # The ctr_scout junk filter. Jev first: the only rung MEASURED on this exact job.
    # FREE WAS DROPPED HERE 2026-09-22, ON MEASUREMENT. Do not re-add it without new
    # evidence. Across 5 free attempts it passed the validator ONCE, and the 4 failures
    # burned 215s of wall clock before the paid rung ran anyway. The same 5 calls cost
    # $0.0146 paid, against a $1/day cap that needs about 340 calls to reach, so the free
    # rung was buying a one-cent saving with minutes of waiting. Rows: route_log.jsonl.
    "junk-filter": ("jev", "cheap"),
    # Needs to actually reason. Still nothing a buyer reads.
    "reason":      ("cheap", "quality"),
    # Buyer-facing words. The honesty bar in CLAUDE.md is not enforceable by a $0 model.
    "copy":        ("claude",),
    # Anything touching price, margin, fees or a purchase.
    "money":       ("claude",),
}


class Escalate(Exception):
    """This task class is owner/agent work. No model may answer it."""


def _key():
    return L.cfg("OPENROUTER_API_KEY")


def spent_today():
    """USD billed through this router today, read off the log."""
    if not LOG.exists():
        return 0.0
    today, total = date.today().isoformat(), 0.0
    try:
        for ln in LOG.read_text().splitlines():
            r = json.loads(ln)
            if r.get("ts", "").startswith(today):
                total += r.get("cost") or 0.0
    except (OSError, ValueError):
        pass
    return total


def _call(rung, prompt, system, model=None, json_mode=False):
    """One OpenRouter call on `rung`'s band. Returns (text, cost, model_that_served)."""
    spec = RUNGS[rung]
    body = {"model": model or spec["model"],
            "messages": ([{"role": "system", "content": system}] if system else [])
                        + [{"role": "user", "content": prompt}],
            "usage": {"include": True}}
    if spec.get("max_price"):
        body["provider"] = {"max_price": spec["max_price"]}
    if spec.get("cost_tier"):
        body["plugins"] = [{"id": "auto-router", "cost_tier": spec["cost_tier"]}]
    if json_mode:
        body["response_format"] = {"type": "json_object"}
    r = requests.post(API, timeout=TIMEOUT,
                      headers={"Authorization": f"Bearer {_key()}"}, json=body)
    r.raise_for_status()
    d = r.json()
    text = d["choices"][0]["message"]["content"]
    if not (text or "").strip():
        raise ValueError("empty answer")
    # `model` on the response is what the router actually served, which is the whole
    # reason the log is worth keeping now that this file names almost no models.
    return text, float((d.get("usage") or {}).get("cost") or 0.0), d.get("model")


def ask(task, prompt, system=None, check=None, model=None, json_mode=False):
    """Answer `prompt` on the cheapest rung of `task`'s ladder that works.

    `check` is a callable taking the answer text and returning falsey to REJECT it. A
    rejected answer climbs the ladder exactly like a failed call, which is what makes this
    a quality decision rather than an availability one. It costs a wasted cheap call to
    save a wrong cheap answer, which is the right trade whenever the caller can state what
    correct looks like.

    Returns (text, meta). meta names the rung, the model the router actually served, the
    latency, the cost and what it fell through. Raises Escalate for a Claude-routed class,
    because silently answering one of those with a free model is what this file prevents.
    """
    tried = []
    for rung in LADDERS[task]:
        if rung == "claude":
            raise Escalate(f"task '{task}' is agent/owner work, not a model call")
        if rung == "jev":
            continue                      # structured-choice only; see choose().
        if not _key():
            tried.append(f"{rung}:no-key")
            continue
        if rung != "free" and spent_today() >= DAILY_CAP:
            tried.append(f"{rung}:cap-reached")
            continue
        t0 = time.monotonic()
        try:
            text, cost, served = _call(rung, prompt, system, model, json_mode)
        except Exception as e:
            tried.append(f"{rung}:{type(e).__name__}")
            continue
        ms = round((time.monotonic() - t0) * 1000)
        if check is not None and not check(text):
            # Logged, because a rung that answers confidently and WRONG is the most
            # valuable row in this file. It is the only evidence that a band is too cheap.
            _append({"ts": _now(), "task": task, "rung": rung, "model": served, "ms": ms,
                     "cost": cost, "chars": len(prompt), "rejected": True, "tried": tried})
            tried.append(f"{rung}:check-failed")
            continue
        meta = {"ts": _now(), "task": task, "rung": rung, "model": served, "ms": ms,
                "cost": cost, "chars": len(prompt), "rejected": False, "tried": tried}
        _append(meta)
        return text, meta
    meta = {"ts": _now(), "task": task, "rung": None, "model": None, "ms": 0, "cost": 0.0,
            "chars": len(prompt), "rejected": False, "tried": tried}
    _append(meta)
    return None, meta


def choose(lane, query, titles):
    """The junk-filter decision, on whichever rung can serve it.

    Returns ({title: (choice, confidence)}, provider) or (None, None). Jev's own path is
    untouched and still first: it is the only rung MEASURED on this job, and swapping
    another model in under the same label would corrupt the pilot's disagreement log.

    The validator is the worked example of `check`: a verdict for EVERY title, parseable,
    with valid choices. A model that returns nine of ten rows has not done this job, and
    without the check that silently shrinks the lane reading, which is a number this repo
    reads for its own sake.
    """
    import jev_filter
    t0 = time.monotonic()
    verdicts = jev_filter.classify(lane, query, titles)
    if verdicts is not None:
        # LOGGED HERE because ask() cannot: it skips the jev rung by design, and this
        # returns before reaching it. So the rung that WINS every junk-filter call was
        # the one rung absent from the log, and this file says that log is the only
        # thing that can score a rung. 18 lanes of Jev calls on 2026-09-22 left it at
        # 9 rows and the router looked unused.
        # cost is None, not 0.0: Jev bills per input token and nothing here meters it,
        # and a 0.0 would quietly understate spend rather than admit it is unknown.
        # spent_today() already coalesces None, so the cap is unaffected.
        _append({"ts": _now(), "task": "junk-filter", "rung": "jev", "model": "jev-latest",
                 "ms": round((time.monotonic() - t0) * 1000), "cost": None,
                 "chars": sum(len(t) for t in titles), "rejected": False,
                 "tried": [], "metered": False})
        return verdicts, "jev"
    prompt = (f"A shopper searched eBay for '{query}'. For each numbered title, answer "
              f"'keep' if a shopper running that exact search could plausibly buy it "
              f"(parts and accessories FOR the item named in the query DO count), or "
              f"'junk' if the keyword query dragged in a different product.\n"
              f"Reply with ONLY a JSON object mapping every number to "
              f'{{"choice":"keep"|"junk","confidence":0.0-1.0}}.\n\n'
              + "\n".join(f"{i}. {t}" for i, t in enumerate(titles)))
    text, meta = ask("junk-filter", prompt, check=lambda t: _parse(t, titles) is not None,
                     json_mode=True)
    if text is None:
        return None, None
    return _parse(text, titles), meta["model"]


def _parse(text, titles):
    """Verdicts for EVERY title, or None. None is what makes `check` reject a rung.

    The index guard is `0 <= i < len(titles)`, not `i < len(titles)`. A NEGATIVE key is
    valid Python indexing, so the one-sided version read `-1` as the LAST title and let
    `-5` raise IndexError straight out of `ask()`. A check that crashes the ladder is the
    opposite of a check that rejects a rung, which is the entire job of this function.
    """
    try:
        raw = json.loads(text[text.index("{"):text.rindex("}") + 1])
        out = {titles[int(k)]: (v["choice"], float(v.get("confidence", 0.0)))
               for k, v in raw.items() if 0 <= int(k) < len(titles)}
    except (ValueError, KeyError, TypeError, AttributeError):
        return None
    if len(out) != len(set(titles)):
        return None
    return out if all(c in ("keep", "junk") for c, _ in out.values()) else None


def _now():
    return datetime.now(timezone.utc).isoformat()


def _append(row):
    """Append-only, and never able to break the call it is riding along with."""
    try:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a") as f:
            f.write(json.dumps(row) + "\n")
    except OSError:
        pass


def _selftest():
    """Offline. Asserts the POLICY, which is the part that can silently go wrong.

    It cannot assert that a model answers well and does not pretend to. What it does
    assert: no consequential class reaches a model, the cap blocks paid rungs, a keyless
    environment degrades to None, a failed `check` climbs instead of returning, and the
    junk-filter validator rejects a short answer rather than shrinking the lane.
    """
    import tempfile
    import unittest.mock as mock
    # NEVER into the real log. selfcheck.py appending to journal.jsonl on every run is a
    # documented mistake here: a test that writes to the evidence file it tests leaves
    # noise that reads exactly like a record of something the agent did.
    globals()["LOG"] = Path(tempfile.mkdtemp()) / "route_log.jsonl"

    for task in ("copy", "money"):
        try:
            ask(task, "write something")
        except Escalate:
            pass
        else:
            raise AssertionError(f"{task} reached a model")
    assert all(r in RUNGS or r in ("jev", "claude")
               for l in LADDERS.values() for r in l), "unknown rung"

    with mock.patch.object(L, "cfg", return_value=""):
        text, meta = ask("bulk", "hi")
        assert text is None and meta["rung"] is None, "answered with no key"
        assert all("no-key" in t for t in meta["tried"]), meta["tried"]

    with mock.patch.object(L, "cfg", return_value="k"), \
         mock.patch(__name__ + ".spent_today", return_value=DAILY_CAP), \
         mock.patch(__name__ + "._call", side_effect=AssertionError("must not call")):
        text, meta = ask("reason", "hi")
        assert text is None and all("cap-reached" in t for t in meta["tried"]), meta

    with mock.patch.object(L, "cfg", return_value="k"), \
         mock.patch(__name__ + "._call",
                    side_effect=[ValueError("empty"), ("ok", 0.01, "some/model")]):
        text, meta = ask("bulk", "hi")
        assert text == "ok" and meta["rung"] == "cheap", meta
        assert meta["tried"] == ["free:ValueError"], meta["tried"]

    # The quality half: a rung that ANSWERS but fails the caller's check must climb.
    with mock.patch.object(L, "cfg", return_value="k"), \
         mock.patch(__name__ + "._call",
                    side_effect=[("junk", 0.0, "free/m"), ("good", 0.02, "paid/m")]):
        text, meta = ask("bulk", "hi", check=lambda t: t == "good")
        assert text == "good" and meta["rung"] == "cheap", meta
        assert "free:check-failed" in meta["tried"], meta["tried"]

    titles = ["Snorkel Mask", "Beach Belt"]
    assert _parse('{"0":{"choice":"keep","confidence":0.9},'
                  '"1":{"choice":"junk","confidence":0.8}}', titles) is not None
    assert _parse('{"0":{"choice":"keep","confidence":0.9}}', titles) is None, \
        "a partial answer must be rejected, not silently shrink the lane"
    assert _parse('{"-5":{"choice":"keep"},"0":{"choice":"junk"}}', titles) is None, \
        "an out-of-range key must be rejected, not crash the ladder"
    assert _parse('{"0":{"choice":"maybe"},"1":{"choice":"junk"}}', titles) is None
    assert _parse("not json", titles) is None
    print("route selftest OK")


if __name__ == "__main__":
    import sys
    if "--selftest" in sys.argv:
        _selftest()
    elif "--smoke" in sys.argv:
        # The FIRST real call on a new key. --selftest proves the policy offline and says
        # nothing about whether a model answers, the same "a passing probe does not
        # predict a real write" rule this repo learned on the classifier and on 25709.
        # Free rung only, so a smoke test can never spend. NOT into the real log.
        import tempfile
        globals()["LOG"] = Path(tempfile.mkdtemp()) / "route_log.jsonl"
        text, meta = ask("bulk", "Reply with exactly the word: ok")
        print(f"rung={meta['rung']} served={meta['model']} {meta['ms']}ms "
              f"${meta['cost']:.6f}\nanswer: {(text or '').strip()[:60]!r}")
        if meta["tried"]:
            print(f"fell through: {meta['tried']}")
        sys.exit(0 if text else 1)
    else:
        import os
        print(f"OPENROUTER_API_KEY: {'set' if _key() else 'NOT SET (model rungs skip)'}")
        print(f"TYPESAFE_API_KEY:   {'set' if os.environ.get('TYPESAFE_API_KEY') else 'NOT SET'}")
        print(f"paid spend today:   ${spent_today():.4f} of ${DAILY_CAP:.2f} cap")
        for task, rungs in LADDERS.items():
            print(f"  {task:12s} -> {' -> '.join(rungs)}")
        print("\nrungs (the market picks the model inside the band):")
        for name, spec in RUNGS.items():
            mp = spec.get("max_price")
            print(f"  {name:8s} {spec['model']:18s} tier={spec.get('cost_tier','-'):7s}"
                  f" max ${mp['prompt']}/${mp['completion']} per Mtok" if mp else
                  f"  {name:8s} {spec['model']:18s} tier={spec.get('cost_tier','-')}")
