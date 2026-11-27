"""Numbers for the predictor test (owner, 2026-11-27: "test many reels from my feed on blind and adjust the
predicter"). For each creator handle, Meta's business discovery gives the account's followers and its last 50 posts
with exact view counts. Read-only. The numbers file is never shown to the blind predictors.

    python numbers.py <handles.txt> <numbers.json>      handles one per line; already-read handles are skipped
"""
import json
import os
import sys
import time
from pathlib import Path

import requests

REPO = Path(__file__).resolve().parents[1]
GRAPH = "https://graph.facebook.com/v21.0/"
IG, PAGE = "17841460421299786", "1506129595908671"
FIELDS = "id,media_product_type,media_type,view_count,like_count,comments_count,timestamp,permalink,media_url,caption"


def env():
    for line in open(REPO / ".env", encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"'))


def page_token():
    r = requests.get(GRAPH + "me/accounts", params={"fields": "id,access_token", "limit": 100,
                                                     "access_token": os.environ["META_ADS_TOKEN"]}, timeout=30).json()
    return next(p["access_token"] for p in r["data"] if p["id"] == PAGE)


def read(handle, tok):
    q = (f"business_discovery.username({handle}){{username,name,followers_count,media_count,"
         f"media.limit(50){{{FIELDS}}}}}")
    r = requests.get(GRAPH + IG, params={"fields": q, "access_token": tok}, timeout=60).json()
    if "error" in r:
        return {"handle": handle, "error": r["error"].get("message", "")[:200]}
    bd = r["business_discovery"]
    return {"handle": handle, "name": bd.get("name"), "followers": bd.get("followers_count"),
            "media_count": bd.get("media_count"), "read_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "media": bd.get("media", {}).get("data", [])}


def main():
    env()
    handles = [h.strip().lstrip("@") for h in open(sys.argv[1], encoding="utf-8") if h.strip()]
    out = Path(sys.argv[2])
    data = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    tok = page_token()
    for h in handles:
        if h in data:
            continue
        data[h] = read(h, tok)
        out.write_text(json.dumps(data, indent=1), encoding="utf-8")
        d = data[h]
        reels = [m for m in d.get("media", []) if m.get("media_product_type") == "REELS"]
        print(h, d.get("error") or f"followers {d.get('followers')}, {len(reels)} reels, "
              f"{sum(1 for m in reels if m.get('media_url'))} with video", flush=True)
        time.sleep(1.2)


if __name__ == "__main__":
    main()
