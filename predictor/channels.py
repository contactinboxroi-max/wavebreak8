"""Gate question of the opening study (docs/opening-study-2026-11.md): do the same films win on Facebook as on
Instagram? Reads each film's Facebook Reel plays (video_insights, fb_reels_total_plays) for every Instagram Reel
that also went to Facebook, and compares the two rankings. Read-only; about one Meta read per film, paced.

    python channels.py
"""
import json
import os
import statistics as st
import time
from pathlib import Path

import requests

REPO = Path(__file__).resolve().parents[1]
GRAPH = "https://graph.facebook.com/v21.0/"
PAGE = "1506129595908671"


def env():
    for line in open(REPO / ".env", encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"'))


def rank(a):
    s = sorted(range(len(a)), key=lambda i: a[i])
    r = [0.0] * len(a)
    i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and a[s[j + 1]] == a[s[i]]:
            j += 1
        for k in range(i, j + 1):
            r[s[k]] = (i + j) / 2
        i = j + 1
    return r


def main():
    env()
    pages = requests.get(GRAPH + "me/accounts", params={"fields": "id,access_token", "limit": 100,
                                                         "access_token": os.environ["META_ADS_TOKEN"]}, timeout=30).json()
    tok = next(p["access_token"] for p in pages["data"] if p["id"] == PAGE)
    posts = json.loads((REPO / "product data" / "brand_posts.json").read_text(encoding="utf-8"))["old-man-winter"]
    rows = []
    for p in posts:
        if not p.get("fb") or not isinstance(p.get("views"), int) or p.get("kind") == "still":
            continue
        r = requests.get(GRAPH + f"{p['fb']}/video_insights", params={"access_token": tok}, timeout=30).json()
        if "error" in r:
            print(p["film"], "facebook refused:", r["error"].get("message", "")[:100])
            if "limit" in r["error"].get("message", "").lower():
                break
            continue
        plays = {x["name"]: x["values"][0]["value"] for x in r.get("data", [])}.get("fb_reels_total_plays")
        if isinstance(plays, int):
            rows.append((p["film"], p["views"], plays, p["at"][:10]))
        time.sleep(1.5)
    out = REPO / "footage" / "predictor" / "channels_fb.json"
    out.write_text(json.dumps(rows, indent=1), encoding="utf-8")
    ig, fb = [r[1] for r in rows], [r[2] for r in rows]
    rho = st.correlation(rank(ig), rank(fb)) if len(rows) > 2 else float("nan")
    print(f"{len(rows)} films on both; rank agreement Instagram vs Facebook: {rho:.2f} (gate: 0.5 over 20+ films)")
    for f, a, b, d in sorted(rows, key=lambda r: -r[1])[:12]:
        print(f"  {d} {f:16} instagram {a:5}  facebook {b:5}")


if __name__ == "__main__":
    main()
