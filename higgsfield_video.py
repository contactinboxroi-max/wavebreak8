"""AI video clips through the Higgsfield API (owner "Done", 2026-11-04: $10 prepaid, key saved as
HIGGSFIELD_API_KEY in the environment in key-id:key-secret form). Charter goal 7 sets what a clip
may show: scenes, mood and the mascot, or a product only by animating its own real listing photo,
checked frame by frame against its record. Every clip is billed to the prepaid balance, so each
run asks Higgsfield's free estimate first and stops above --max-usd. The key is read at run time
and never printed.

python higgsfield_video.py estimate <model> '<json args>'            (free, prints the price only)
python higgsfield_video.py run <model> '<json args>' out [--image photo.jpg] [--max-usd 1.0]
Prices read 2026-11-04 (docs/shop.md): kling-video/v3.0/pro/image-to-video $0.56 for 5 s with
"sound": "off"; higgsfield-ai/soul/standard about $0.09 a picture; Seedance 2.5 $2.31 at 720p.
"""
import argparse
import json
import math
import os
import re
import sys

import requests



def _key():
    key = os.environ.get("HIGGSFIELD_API_KEY") or os.environ.get("HF_KEY")
    if not key or ":" not in key:
        sys.exit("HIGGSFIELD_API_KEY is missing or not in key-id:key-secret form (owner sets it in the environment).")
    os.environ["HF_KEY"] = key  # the official client reads HF_KEY
    return key


SIZES = {"480p": 480, "720p": 720, "1080p": 1080}  # the short side; the long side follows the aspect


def estimate(model, args, aspect="9:16"):
    """The price of exactly this request in US dollars, from Higgsfield's free estimate, or None.
    For Seedance it answers in words (read 2026-11-04): "Each 1,000 video tokens costs $0.0214 at
    480p or 720p and $0.0234 at 1080p. Billable video tokens = ceil(height x width x seconds x 24 /
    1024)", so the price is worked out from that rate."""
    r = requests.post(f"https://api.higgsfield.ai/estimate/{model}", json=args,
                      headers={"Authorization": f"Key {_key()}"}, timeout=30)
    if r.status_code != 200:
        print(f"estimate refused: HTTP {r.status_code} {r.text[:200]}")
        return None
    j = r.json()
    if j.get("usd") is not None:
        return float(j["usd"])
    desc = j.get("pricing_description", "")
    # Read 2026-11-11: the Kling and Wan video models answer in words, "rates in USD per video second: 720p:
    # $0.1257; 1080p: $0.1879. Total price = selected rate x output duration in seconds." The price is the rate for
    # the size asked times the seconds; with one rate listed, that one. A size that is not listed gives no price.
    if "per video second" in desc and args.get("duration"):
        rates = {k: float(v) for k, v in re.findall(r"(\d+p): \$(\d+(?:\.\d+)?)", desc)}
        rate = rates.get(args.get("resolution")) or (next(iter(rates.values())) if len(rates) == 1 else None)
        return None if rate is None else rate * args["duration"]
    m = re.search(r"1,000 video tokens costs \$([\d.]+) at 480p or 720p and \$([\d.]+) at 1080p", j.get("pricing_description", ""))
    if not m:
        return None
    rate = float(m.group(2) if args["resolution"] == "1080p" else m.group(1))
    a, b = (int(x) for x in aspect.split(":"))
    short = SIZES[args["resolution"]]
    w, h = (short, round(short * b / a)) if a < b else (round(short * a / b), short)
    return math.ceil(w * h * args["duration"] * 24 / 1024) * rate / 1000


def run(model, args, out, image=None, max_usd=1.0, aspect="9:16"):
    """One paid request: upload `image` as image_url if given, price it, stop above max_usd, wait,
    then save the picture or video to `out`. Failed and moderated requests are refunded."""
    _key()
    import higgsfield_client as hf

    args = dict(args)
    if image:
        args["image_url"] = hf.upload_file(image)
    usd = estimate(model, args, aspect)
    print(f"price: {'$%.3f' % usd if usd is not None else 'not given'} ({model})")
    if usd is None or usd > max_usd:
        sys.exit(f"stopped before paying: the price is above --max-usd {max_usd} or Higgsfield gave none")
    result = hf.subscribe(model, arguments=args)
    status = result.get("status")
    url = (result.get("video") or {}).get("url") or ((result.get("images") or [{}])[0]).get("url")
    if status != "completed" or not url:
        sys.exit(f"nothing made: status {status!r} (failed and moderated requests are refunded), request {result.get('request_id')}")
    data = requests.get(url, timeout=120).content
    with open(out, "wb") as f:
        f.write(data)
    print(f"done: {out} ({len(data)} bytes), request {result.get('request_id')}, url kept 7 days: {url}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["run", "estimate"])
    ap.add_argument("model", help="e.g. kling-video/v3.0/pro/image-to-video, higgsfield-ai/soul/standard")
    ap.add_argument("args", help='the request as JSON, e.g. \'{"prompt": "...", "duration": 5, "sound": "off"}\'')
    ap.add_argument("out", nargs="?")
    ap.add_argument("--image", help="a local picture, uploaded and sent as image_url")
    ap.add_argument("--aspect", default="9:16", help="only used to work out a per-token price")
    ap.add_argument("--max-usd", type=float, default=1.0)
    a = ap.parse_args()
    args = json.loads(a.args)
    if a.action == "estimate":
        usd = estimate(a.model, args, a.aspect)
        print("price: not given" if usd is None else f"price: ${usd:.3f}")
        return
    run(a.model, args, a.out, a.image, a.max_usd, a.aspect)


if __name__ == "__main__":
    main()
