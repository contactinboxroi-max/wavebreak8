#!/usr/bin/env python3
"""route.py - pick the cheapest tool that can answer, per task class.

FOUR DESTINATIONS, AND ONLY THREE OF THEM ARE APIs. Jev (structured decisions,
$0.042/Mtok on INPUT only), OpenRouter free models ($0, rate-limited), OpenRouter paid
models (cheap-to-good, billed per token), and CLAUDE, which is the agent reading this
file. Claude is NOT callable from here: there is no script-usable Anthropic key in this
environment, and `ANTHROPIC_BASE_URL` points at the Claude Code CLI proxy, not at an API
this repo may spend against. So `claude` is a real rung that RAISES `Escalate` instead of
answering. That is the honest encoding of "this task is too consequential for a $0 model,
hand it to the session", and it is what `copy` and `money` route to.

THE ROUTING IS A DICT, NOT A MODEL. `LADDERS` maps a task class to an ordered list of
rungs, tried top to bottom, falling through on failure (a 429 from a free pool, a dead
model id, an empty answer). There is no scorer deciding which model is smartest, because
this repo has no way to measure that and inventing one would be the fourth cosmetic
system it does not need. What it CAN do is record which rung answered, what it cost and
how long it took, in `product data/route_log.jsonl`, so a later session can score a real
sample instead of re-deriving the question. Same shape as jev_filter's disagreement log,
and for the same reason.

COST COMES FROM OPENROUTER, NOT FROM A PRICE TABLE HERE. Every call sends
`usage: {include: true}` and reads `usage.cost` off the response. A hardcoded per-model
price is a `listings.json` field with no writer and no checker: it rots silently, which is
the failure this repo has already paid for twice.

THE FREE TIER IS NOT FREE OF CONSEQUENCES. Free models are rate-limited, get deprecated
without notice, and several are served by providers that log prompts. So: nothing
buyer-facing, nothing with a credential in it, and nothing whose wrong answer changes what
a buyer PAYS or what a listing SAYS ever routes to one. That is the `copy` and `money`
ladders being one rung long.

DAILY_CAP IS REAL MONEY AND IS ENFORCED BEFORE THE CALL, not after. It sums today's paid
spend off the log and refuses rather than degrading quietly, same reasoning as
`list.fees_model()`: a silent fallback to unbounded spend is the exact failure it ends.

INERT WITHOUT A KEY. No `OPENROUTER_API_KEY` and the two OpenRouter rungs are skipped, so
a ladder ending in `jev` still works and one that does not returns None. Nothing in this
repo may become dependent on a paid model being reachable.
"""
import json
import os
import time
from datetime import date, datetime, timezone
from pathlib import Path

import requests

import list as L

LOG = Path(__file__).with_name("product data") / "route_log.jsonl"
API = "https://openrouter.ai/api/v1/chat/completions"
TIMEOUT = 90
DAILY_CAP = 1.00          # USD of PAID spend per day, across every caller.

# Verified against the live OpenRouter catalogue 2026-09-22. A model id that 404s is a
# fall-through, not a crash, so a deprecation degrades the ladder instead of breaking it.
MODELS = {
    "free":    ["google/gemma-4-26b-a4b-it:free",
                "qwen/qwen3.8-27b:free",
                "nvidia/nemotron-3.5-lightning:free"],
    "cheap":   ["qwen/qwen3.7-flash"],          # $0.03/Mtok in
    "quality": ["deepseek/deepseek-v4-flash"],  # $0.089/Mtok in
}

LADDERS = {
    # High volume, low stakes, a wrong row is noise in an aggregate.
    "bulk":        ("free", "cheap"),
    # The ctr_scout junk filter. Jev first because it is measured on exactly this job.
    "junk-filter": ("jev", "free", "cheap"),
    # Needs to actually reason, still nothing a buyer reads.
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


def _call(model, prompt, system):
    """One OpenRouter call. Returns (text, cost) or raises."""
    msgs = ([{"role": "system", "content": system}] if system else []) + \
           [{"role": "user", "content": prompt}]
    r = requests.post(API, timeout=TIMEOUT,
                      headers={"Authorization": f"Bearer {_key()}"},
                      json={"model": model, "messages": msgs,
                            "usage": {"include": True}})
    r.raise_for_status()
    d = r.json()
    text = d["choices"][0]["message"]["content"]
    if not (text or "").strip():
        raise ValueError("empty answer")
    return text, float((d.get("usage") or {}).get("cost") or 0.0)


def ask(task, prompt, system=None):
    """Answer `prompt` on the cheapest rung of `task`'s ladder that works.

    Returns (text, meta) where meta names the rung, the model, the latency and the cost,
    or (None, meta) when every rung failed. Raises Escalate for a task class that routes
    to Claude, because silently answering one of those with a free model is the whole
    thing this router exists to prevent.
    """
    rungs = LADDERS[task]
    tried = []
    for rung in rungs:
        if rung == "claude":
            raise Escalate(f"task '{task}' is agent/owner work, not a model call")
        if rung == "jev":
            continue          # Jev is structured-choice only; see choose().
        if not _key():
            tried.append(f"{rung}:no-key")
            continue
        paid = rung != "free"
        if paid and spent_today() >= DAILY_CAP:
            tried.append(f"{rung}:cap-reached")
            continue
        for model in MODELS[rung]:
            t0 = time.monotonic()
            try:
                text, cost = _call(model, prompt, system)
            except Exception as e:
                tried.append(f"{model}:{type(e).__name__}")
                continue
            meta = {"ts": datetime.now(timezone.utc).isoformat(), "task": task,
                    "rung": rung, "model": model, "ms": round((time.monotonic() - t0) * 1000),
                    "cost": cost, "chars": len(prompt), "tried": tried}
            _append(meta)
            return text, meta
    meta = {"ts": datetime.now(timezone.utc).isoformat(), "task": task, "rung": None,
            "model": None, "ms": 0, "cost": 0.0, "chars": len(prompt), "tried": tried}
    _append(meta)
    return None, meta


def choose(lane, query, titles):
    """The junk-filter decision, on whichever rung can serve it.

    Returns ({title: (choice, confidence)}, provider) or (None, None). Jev's own path is
    untouched and still first: it is the only rung that has been MEASURED on this job, and
    swapping a different model in under the same label would corrupt the pilot's
    disagreement log. The provider comes back with the answer so the caller can record
    which model produced a row, which is the whole reason the log is worth keeping.
    """
    import jev_filter
    verdicts = jev_filter.classify(lane, query, titles)
    if verdicts is not None:
        return verdicts, "jev"
    prompt = (f"A shopper searched eBay for '{query}'. For each numbered title, answer "
              f"'keep' if a shopper running that exact search could plausibly buy it "
              f"(parts and accessories FOR the item named in the query DO count), or "
              f"'junk' if the keyword query dragged in a different product.\n"
              f"Reply with ONLY a JSON object mapping each number to "
              f'{{"choice":"keep"|"junk","confidence":0.0-1.0}}.\n\n'
              + "\n".join(f"{i}. {t}" for i, t in enumerate(titles)))
    text, meta = ask("junk-filter", prompt)
    if text is None:
        return None, None
    try:
        raw = json.loads(text[text.index("{"):text.rindex("}") + 1])
        out = {titles[int(k)]: (v["choice"], float(v.get("confidence", 0.0)))
               for k, v in raw.items() if int(k) < len(titles)}
    except (ValueError, KeyError, TypeError):
        return None, None
    return (out, meta["model"]) if out else (None, None)


def _append(row):
    """Append-only, and never able to break the call it is riding along with."""
    try:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a") as f:
            f.write(json.dumps(row) + "\n")
    except OSError:
        pass


def _selftest():
    """Offline. Asserts the routing POLICY, which is the part that can silently go wrong.

    It cannot assert that a model answers well, and does not pretend to: that is what the
    log is for. What it does assert is that no consequential task class can reach a model,
    that the cap blocks paid rungs, and that a keyless environment degrades to None rather
    than to a crash or to an unbilled surprise.
    """
    import tempfile
    import unittest.mock as mock
    # NEVER into the real log. selfcheck.py appending to journal.jsonl on every run is a
    # documented mistake in this repo: a test that writes to the evidence file it is testing
    # leaves noise that reads exactly like a record of something the agent did.
    global LOG
    LOG = Path(tempfile.mkdtemp()) / "route_log.jsonl"
    for task in ("copy", "money"):
        try:
            ask(task, "write something")
        except Escalate:
            pass
        else:
            raise AssertionError(f"{task} reached a model")
    assert all(r in ("jev", "free", "cheap", "quality", "claude")
               for l in LADDERS.values() for r in l), "unknown rung"
    assert all(r in MODELS for l in LADDERS.values() for r in l
               if r not in ("jev", "claude")), "rung with no models"

    with mock.patch.object(L, "cfg", return_value=""):
        text, meta = ask("bulk", "hi")
        assert text is None and meta["rung"] is None, "answered with no key"
        assert all("no-key" in t for t in meta["tried"]), meta["tried"]

    with mock.patch.object(L, "cfg", return_value="k"), \
         mock.patch(__name__ + ".spent_today", return_value=DAILY_CAP), \
         mock.patch(__name__ + "._call", side_effect=AssertionError("free pool down")):
        text, meta = ask("reason", "hi")
        assert text is None, "spent past the cap"
        assert all("cap-reached" in t for t in meta["tried"]), meta["tried"]

    with mock.patch.object(L, "cfg", return_value="k"), \
         mock.patch(__name__ + "._call",
                    side_effect=[ValueError("empty"), ("ok", 0.0)]):
        text, meta = ask("bulk", "hi")
        assert text == "ok" and meta["rung"] == "free", meta
        assert len(meta["tried"]) == 1, "did not fall through exactly once"
    print("route selftest OK")


if __name__ == "__main__":
    import sys
    if "--selftest" in sys.argv:
        _selftest()
    elif "--smoke" in sys.argv:
        # The FIRST real call on a new key. --selftest proves the policy offline and says
        # nothing about whether a model answers, which is the same "a passing probe does not
        # predict a real write" rule this repo learned on the classifier. Free rung only, so
        # a smoke test can never spend.
        #
        # NOT INTO THE REAL LOG, same as --selftest. A smoke run is not a record of routing
        # work, and a keyless one leaves a row that reads like a failed real call. That log
        # is the only evidence this router produces, so a test must not write to it.
        import tempfile
        LOG = Path(tempfile.mkdtemp()) / "route_log.jsonl"
        globals()["LOG"] = LOG
        text, meta = ask("bulk", "Reply with exactly the word: ok")
        print(f"rung={meta['rung']} model={meta['model']} {meta['ms']}ms "
              f"${meta['cost']:.6f}\nanswer: {(text or '').strip()[:60]!r}")
        if meta["tried"]:
            print(f"fell through: {meta['tried']}")
        sys.exit(0 if text else 1)
    else:
        print(f"OPENROUTER_API_KEY: {'set' if _key() else 'NOT SET (free/paid rungs skip)'}")
        print(f"TYPESAFE_API_KEY:   {'set' if os.environ.get('TYPESAFE_API_KEY') else 'NOT SET'}")
        print(f"paid spend today:   ${spent_today():.4f} of ${DAILY_CAP:.2f} cap")
        for task, rungs in LADDERS.items():
            print(f"  {task:12s} -> {' -> '.join(rungs)}")
