#!/usr/bin/env python3
"""meta_ad.py - the store's Meta ads through the Marketing API (v23.0, META_ADS_TOKEN, act_ from META_AD_ACCOUNT_ID).
Charter dial META_AD: Claude builds ads PAUSED, reads them and pauses at the stop rule; only the owner switches on,
pays or raises a budget. Nothing here sets a status to ACTIVE. The account bills in Israeli shekels.

    python meta_ad.py read <campaign_id>          spend, impressions, link clicks, cost per click per ad, then by
                                                  age and gender and by placement (read-only)
    python meta_ad.py status <id> [<id> ...]      status and effective status of campaigns, ad sets or ads
    python meta_ad.py pause <id>                  pause one campaign, ad set or ad (the stop rule; owner's word)
    python meta_ad.py build <spec.json>           one campaign, then per ad: its own ad set, video, thumbnail,
                                                  creative and ad, all PAUSED, read back (spec: see build())
    python meta_ad.py revideo <spec.json>         after a re-render: new video and creative into the same ads
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import requests

V = "https://graph.facebook.com/v23.0/"


def _tok():
    return os.environ["META_ADS_TOKEN"]


def act():
    a = os.environ["META_AD_ACCOUNT_ID"]
    return a if a.startswith("act_") else "act_" + a


def get(path, **p):
    r = requests.get(V + path, params={**p, "access_token": _tok()}, timeout=120)
    if not r.ok:
        sys.exit(f"Meta refused GET {path}: {r.status_code} {r.text[:400]}")
    return r.json()


def post(path, files=None, **p):
    data = {k: (json.dumps(v) if isinstance(v, (dict, list)) else v) for k, v in p.items()}
    r = requests.post(V + path, data={**data, "access_token": _tok()}, files=files, timeout=600)
    if not r.ok:
        sys.exit(f"Meta refused POST {path}: {r.status_code} {r.text[:600]}")
    return r.json()


def status(*ids):
    for i in ids:
        print(i, json.dumps(get(i, fields="name,status,effective_status")))


def pause(i):
    print(post(i, status="PAUSED"), get(i, fields="name,status,effective_status"))


def read(campaign):
    base = dict(level="ad", date_preset="maximum", limit=500,
                fields="ad_name,spend,impressions,inline_link_clicks,cost_per_inline_link_click,account_currency")
    print("PER AD (shekels)")
    for r in get(f"{campaign}/insights", **base).get("data", []):
        print(f"  {r['ad_name']}: spend {r['spend']}, impressions {r['impressions']}, link clicks "
              f"{r.get('inline_link_clicks', '0')}, per click {r.get('cost_per_inline_link_click', '-')}")
    for bd in ("age,gender", "publisher_platform,platform_position"):
        print(f"BY {bd.upper()}")
        for r in get(f"{campaign}/insights", breakdowns=bd, **base).get("data", []):
            k = "/".join(r[x] for x in bd.split(","))
            print(f"  {r['ad_name'][:24]:24} {k:32} spend {float(r['spend']):6.2f} impr {r['impressions']:>5} "
                  f"clicks {r.get('inline_link_clicks', '0')}")


def frame(video, second, out):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(second), "-i", str(video), "-frames:v", "1",
                    "-q:v", "2", str(out)], check=True)


def upload_video(path, name):
    with open(path, "rb") as f:
        vid = post(f"{act()}/advideos", files={"source": (Path(path).name, f, "video/mp4")}, name=name)["id"]
    for _ in range(90):
        st = get(vid, fields="status").get("status", {})
        if st.get("video_status") == "ready":
            return vid
        if st.get("video_status") == "error":
            sys.exit(f"Meta could not process video {vid}: {st}")
        time.sleep(10)
    sys.exit(f"video {vid} not ready after 15 minutes: {st}")


def upload_image(path):
    with open(path, "rb") as f:
        res = post(f"{act()}/adimages", files={"filename": (Path(path).name, f, "image/jpeg")})
    return next(iter(res["images"].values()))["hash"]


def build(spec_path):
    """spec: {"campaign": name, "link": url, "page_id", "instagram_user_id", "message", "title",
    "daily_budget": agorot, "start_time", "end_time", "targeting": {...},
    "opt_out_from_creative": an existing creative id whose degrees_of_freedom_spec is copied (every feature OPT_OUT),
    "ads": [{"name", "video", "thumb_second"}]}. Writes the ids back into the spec as it goes."""
    s = json.loads(Path(spec_path).read_text())
    dof = get(s["opt_out_from_creative"], fields="degrees_of_freedom_spec")["degrees_of_freedom_spec"]
    if not s.get("campaign_id"):
        s["campaign_id"] = post(f"{act()}/campaigns", name=s["campaign"], objective="OUTCOME_TRAFFIC", status="PAUSED",
                                special_ad_categories=[], buying_type="AUCTION",
                                is_adset_budget_sharing_enabled="false")["id"]
        Path(spec_path).write_text(json.dumps(s, indent=1) + "\n")
    for a in s["ads"]:
        if a.get("ad_id") and a.get("creative_id"):
            continue
        if not a.get("adset_id"):
            a["adset_id"] = post(f"{act()}/adsets", name=a["name"], campaign_id=s["campaign_id"],
                                 daily_budget=s["daily_budget"], billing_event="IMPRESSIONS",
                                 optimization_goal="LINK_CLICKS", bid_strategy="LOWEST_COST_WITHOUT_CAP",
                                 destination_type="WEBSITE", targeting=s["targeting"], start_time=s["start_time"],
                                 end_time=s["end_time"], status="PAUSED")["id"]
        if not a.get("video_id"):
            a["video_id"] = upload_video(a["video"], a["name"])
        if not a.get("image_hash"):
            thumb = Path(a["video"]).with_suffix(".thumb.jpg")
            frame(a["video"], a.get("thumb_second", 0.6), thumb)
            a["image_hash"] = upload_image(thumb)
        Path(spec_path).write_text(json.dumps(s, indent=1) + "\n")
        if not a.get("creative_id"):
            story = {"page_id": s["page_id"], "instagram_user_id": s["instagram_user_id"],
                     "video_data": {"video_id": a["video_id"], "image_hash": a["image_hash"], "title": s["title"],
                                    "message": s["message"],
                                    "call_to_action": {"type": "SHOP_NOW", "value": {"link": s["link"]}}}}
            a["creative_id"] = post(f"{act()}/adcreatives", name=a["name"], object_story_spec=story,
                                    degrees_of_freedom_spec=dof)["id"]
        if a.get("ad_id"):   # a new video for an existing ad: swap its creative, status untouched
            post(a["ad_id"], creative={"creative_id": a["creative_id"]})
        else:
            a["ad_id"] = post(f"{act()}/ads", name=a["name"], adset_id=a["adset_id"],
                              creative={"creative_id": a["creative_id"]}, status="PAUSED")["id"]
        Path(spec_path).write_text(json.dumps(s, indent=1) + "\n")
    status(s["campaign_id"], *[a["adset_id"] for a in s["ads"]], *[a["ad_id"] for a in s["ads"]])


def revideo(spec_path):
    """Re-upload every ad's video (after a re-render) and swap it into the same ad, keeping ad sets and ads. The
    replaced ids are kept in the spec under "replaced"."""
    s = json.loads(Path(spec_path).read_text())
    for a in s["ads"]:
        a.setdefault("replaced", []).append({k: a.pop(k) for k in ("video_id", "image_hash", "creative_id") if k in a})
    Path(spec_path).write_text(json.dumps(s, indent=1) + "\n")
    build(spec_path)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    {"read": lambda: read(a[1]), "status": lambda: status(*a[1:]), "pause": lambda: pause(a[1]),
     "build": lambda: build(a[1]), "revideo": lambda: revideo(a[1])}[a[0]]()
