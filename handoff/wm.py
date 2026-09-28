#!/usr/bin/env python3
"""Run winner_match one candidate at a time, with retries on connection resets.
Usage: wm.py <candidates.json> [key ...]. Appends every result to <candidates>.all.json."""
import json, sys, time, pathlib
sys.path.insert(0, "/home/user/wavebreak8")
import requests

_orig = requests.Session.request
def _retry(self, *a, **k):
    for i in range(5):
        try:
            return _orig(self, *a, **k)
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as e:
            print(f"   [retry {i+1}: {type(e).__name__}]", flush=True)
            time.sleep(2 * 2 ** i)
    return _orig(self, *a, **k)
requests.Session.request = _retry

import winner_match as W
import competitor_scout as CS
import list as L
_tok = {}
def _cached_token():
    if "t" not in _tok:
        for i in range(5):
            try:
                _tok["t"] = L.app_token(); break
            except SystemExit as e:
                print(f"   [token retry {i+1}: {e}]", flush=True); time.sleep(3 * (i + 1))
    return _tok["t"]
CS.token = _cached_token
W.CS.token = _cached_token
SP = pathlib.Path(__file__).parent
src = pathlib.Path(sys.argv[1])
only = set(sys.argv[2:])
allp = src.with_suffix(".all.json")
done = json.loads(allp.read_text()) if allp.exists() else []
have = {d["cand"]["key"] for d in done}
for c in json.loads(src.read_text()):
    if (only and c["key"] not in only) or c["key"] in have:
        continue
    one = SP / "winner_candidates_one.json"
    one.write_text(json.dumps([c]))
    sys.argv = ["winner_match.py", str(one)]
    try:
        W.main()
    except Exception as e:
        print(f"   FAILED {c['key']}: {type(e).__name__} {e}")
        continue
    done += json.loads((SP / "winner_matches_one.json").read_text())
    allp.write_text(json.dumps(done, indent=1))
