"""AI video clips through the Higgsfield API (owner "Done", 2026-11-04: $10 prepaid, key saved as
HIGGSFIELD_API_KEY in the environment in key-id:key-secret form). Charter goal 7 sets what a clip
may show: scenes, mood and the mascot, or a product only by animating its own real listing photo,
checked frame by frame against its record. Every clip is billed to the prepaid balance, so each
run asks Higgsfield's free estimate first and stops above --max-usd. The key is read at run time
and never printed.

python higgsfield_video.py t2v "<prompt>" out.mp4 [--aspect 9:16] [--seconds 5] [--res 720p] [--max-usd 1.5]
python higgsfield_video.py i2v "<prompt>" out.mp4 --image photo.jpg [...]
python higgsfield_video.py estimate t2v "<prompt>"    (free, prints the price only)
"""
import argparse
import math
import os
import re
import sys

import requests

MODELS = {"t2v": "bytedance/seedance-2.5/text-to-video", "i2v": "bytedance/seedance-2.5/image-to-video"}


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
    m = re.search(r"1,000 video tokens costs \$([\d.]+) at 480p or 720p and \$([\d.]+) at 1080p", j.get("pricing_description", ""))
    if not m:
        return None
    rate = float(m.group(2) if args["resolution"] == "1080p" else m.group(1))
    a, b = (int(x) for x in aspect.split(":"))
    short = SIZES[args["resolution"]]
    w, h = (short, round(short * b / a)) if a < b else (round(short * a / b), short)
    return math.ceil(w * h * args["duration"] * 24 / 1024) * rate / 1000


def generate(kind, prompt, out, image=None, aspect="9:16", seconds=5, res="720p", max_usd=1.5, audio=False):
    _key()
    import higgsfield_client as hf

    model = MODELS[kind]
    args = {"prompt": prompt, "duration": seconds, "resolution": res, "generate_audio": audio}
    if kind == "t2v":
        args["aspect_ratio"] = aspect
    else:
        args["image_url"] = hf.upload_file(image)
    usd = estimate(model, args, aspect if kind == "t2v" else "1:1")
    print(f"price: {'$%.3f' % usd if usd is not None else 'not given'} ({model}, {seconds} s, {res})")
    if usd is None or usd > max_usd:
        sys.exit(f"stopped before paying: the price is above --max-usd {max_usd} or Higgsfield gave none")
    result = hf.subscribe(model, arguments=args)
    status = result.get("status")
    url = (result.get("video") or {}).get("url")
    if status != "completed" or not url:
        sys.exit(f"no video: status {status!r} (failed and moderated requests are refunded), request {result.get('request_id')}")
    data = requests.get(url, timeout=120).content
    with open(out, "wb") as f:
        f.write(data)
    print(f"done: {out} ({len(data)} bytes), request {result.get('request_id')}, url kept 7 days: {url}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["t2v", "i2v", "estimate"])
    ap.add_argument("rest", nargs="+")
    ap.add_argument("--image")
    ap.add_argument("--aspect", default="9:16")
    ap.add_argument("--seconds", type=int, default=5)
    ap.add_argument("--res", default="720p")
    ap.add_argument("--max-usd", type=float, default=1.5)
    ap.add_argument("--audio", action="store_true")
    a = ap.parse_args()
    if a.kind == "estimate":
        kind, prompt = a.rest[0], a.rest[1]
        args = {"prompt": prompt, "duration": a.seconds, "resolution": a.res, "generate_audio": a.audio}
        if kind == "t2v":
            args["aspect_ratio"] = a.aspect
        usd = estimate(MODELS[kind], args, a.aspect)
        print("price: not given" if usd is None else f"price: ${usd:.2f}")
        return
    generate(a.kind, a.rest[0], a.rest[1], a.image, a.aspect, a.seconds, a.res, a.max_usd, a.audio)


if __name__ == "__main__":
    main()
