#!/usr/bin/env python3
"""footage.py - a library of every real video and buyer photo of each live product (owner, 2026-11-02:
"every single real footage of every single product we list ... stored and used in the videos").

Sources, all read the way the store already reads AliExpress (its API and the public review feed):
  supplier  the video on our own supplier's product (AliExpress API, product.get: ae_video_dtos)
  twin      the video on another AliExpress product whose photos are the SAME files as our part's
            (product data/backup_search.json, photos "same"): the same item, another seller
  review    buyer photos and videos in our supplier's reviews (feedback.aliexpress.com), each kept
            with its review id, country, date and stars; reviews marked AI-made (aigc) are skipped
  youtube   (links only) YouTube's official search API (YouTube Data API v3, key YOUTUBE_API_KEY from
            the owner's Google Cloud project; free quota 10,000 units a day, 100 a search): each
            result's link, channel and thumbnail into product data/footage_links.json, thumbnails
            tiled per product into footage/<key>/youtube.jpg to check against what ships. Videos
            are never downloaded (YouTube's terms); using one needs its creator's permission.
Not read: TikTok (no public search API), Instagram (its hashtag search needs Meta's "Public Content
Access" review), Reddit (its API needs an app and charges for business use).

Files go to footage/<product key>/ (not in git: a few hundred MB; any file can be fetched again from
its url). The record of what exists is product data/footage.json (in git). A video gets a contact
sheet beside it (one frame a second) so it can be watched before use; `watched` stays null until a
person or Claude has looked and written what it shows and whether it shows what ships.

Who owns what: a supplier's video is its advertising for the item we resell; a buyer's photo or
video belongs to that buyer, so on screen it is labelled "a buyer of this same item at our supplier"
(FTC 16 CFR 465.2, docs/marketing/meta.md item 8). Using buyer media in an ad is the owner's call.

    python footage.py                 # every live product
    python footage.py <key> [<key>]   # just these
    python footage.py summary         # what the library holds, per product
    python footage.py youtube [<key> ...]   # YouTube search for these (default: not yet searched)
    python footage.py sort [<key> ...]      # Jev sorts buyer photos: our item or not, a face or not
    python footage.py sort --route [<key>]  # the same through route.py (the free and cheap models)
    python footage.py thumbs [<key> ...]    # Jev checks each saved web video's thumbnail against our photo

SORTING GOES THROUGH JEV since 2026-11-02 (owner "yes switch to Jev", then "Build all": jev_photos.py,
4 of 4 on its first test, about a second a photo against route.py's 19). route.py stays as --route.
It was first sent through route.py (owner, 2026-11-02: "Consider using routes.py"): many items, low
stakes, and a right answer has a fixed shape, so check= rejects anything else and the ladder climbs
("bulk": free, then cheap; DAILY_CAP bounds the spend). It is a first filter only: a photo marked
"same" is still looked at before it goes in a video. Tried 2026-11-02 on 3 balaclava photos: it
called the two moustache-face photos "different" (right: that is the option we do not sell) and a
close-up of the eye panel "same" (should have been "unclear").
"""
import io
import json
import re
import sys
import time
from pathlib import Path

import requests

HERE = Path(__file__).parent
PRODUCTS = HERE / "product data" / "products"
MANIFEST = HERE / "product data" / "footage.json"
LIB = HERE / "footage"
RAW = HERE / "product data" / "ae_api"
UA = {"User-Agent": "Mozilla/5.0", "Referer": "https://www.aliexpress.com/"}
MP4 = re.compile(r"https?://[^\"'\s]+?\.mp4")


def ae_id(url):
    m = re.search(r"/item/(\d+)", url or "")
    return m.group(1) if m else None


def live_products(only=None):
    for f in sorted(PRODUCTS.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        if d.get("status") == "live" and (not only or d.get("key") in only):
            yield d


def twins():
    """Our part's AliExpress id -> ids whose photos are the same files (backups.py find)."""
    p = HERE / "product data" / "backup_search.json"
    out = {}
    if p.exists():
        for pid, part in (json.loads(p.read_text(encoding="utf-8")).get("parts") or {}).items():
            out[pid] = [c["id"] for c in part.get("candidates", []) if c.get("photos") == "same"]
    return out


def product_videos(pid, tok):
    """Video urls on one AliExpress product: the saved API reply if there is one, else a live read."""
    raw = RAW / f"{pid}.product.json"
    if not raw.exists() and tok:
        import aliexpress_api as A
        time.sleep(0.6)   # the app is rate-limited
        try:
            A.product(pid, tok)
        except Exception as e:
            print(f"  {pid}: supplier read failed ({type(e).__name__})")
    return sorted(set(MP4.findall(raw.read_text()))) if raw.exists() else []


def reviews(pid, pages=3):
    """Buyer media in one product's reviews: photos and any video links, newest reviews first."""
    out = []
    for page in range(1, pages + 1):
        data = {}
        for attempt in range(3):   # the feed sometimes answers empty or not JSON; a retry usually reads it
            try:
                r = requests.get("https://feedback.aliexpress.com/pc/searchEvaluation.do", headers=UA, timeout=40,
                                 params={"productId": pid, "lang": "en_US", "country": "US", "page": page,
                                         "pageSize": 50, "filter": "image", "sort": "complex_default"})
                data = r.json().get("data") or {}
            except Exception:
                data = {}
            if data.get("evaViewList") is not None:
                break
            time.sleep(4 * (attempt + 1))
        if data.get("evaViewList") is None:
            print(f"  {pid}: review feed did not answer (page {page})")
            break
        for e in data.get("evaViewList") or []:
            if e.get("aigc"):
                continue
            vids = MP4.findall(json.dumps(e))
            if not (e.get("images") or vids):
                continue
            out.append({"review": e.get("evaluationIdStr") or str(e.get("evaluationId")),
                        "country": e.get("buyerCountry"), "date": e.get("evalDate"),
                        "stars": (e.get("buyerEval") or 0) // 20, "option": e.get("skuInfo"),
                        "text": (e.get("buyerTranslationFeedback") or e.get("buyerFeedback") or "")[:300],
                        "photos": e.get("images") or [], "videos": vids})
        if page >= (data.get("totalPage") or 0):
            break
        time.sleep(1)
    return out


def fetch(url, path):
    if path.exists() and path.stat().st_size:
        return True
    try:
        r = requests.get(url, headers=UA, timeout=120)
    except Exception:
        return False
    if r.status_code != 200 or len(r.content) < 1000:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(r.content)
    return True


def sheet(video):
    """One frame a second in a grid beside the video, to watch it before use. Returns seconds."""
    import imageio.v2 as imageio
    from PIL import Image
    try:
        rd = imageio.get_reader(str(video))
        meta = rd.get_meta_data()
        fps, secs = meta.get("fps") or 25, meta.get("duration") or 0
        frames = []
        for s in range(int(secs) + 1):
            try:
                im = Image.fromarray(rd.get_data(int(s * fps))).convert("RGB")
            except Exception:
                break
            im.thumbnail((240, 240))
            frames.append(im)
        rd.close()
    except Exception:
        return None
    if frames:
        cols = 6
        w, h = 240, max(f.height for f in frames)
        g = Image.new("RGB", (w * cols, h * ((len(frames) + cols - 1) // cols)), "white")
        for i, f in enumerate(frames):
            g.paste(f, ((i % cols) * w, (i // cols) * h))
        g.save(video.with_suffix(".sheet.jpg"), quality=80)
    return round(secs, 1)


def gather(prod, tok, tw, old):
    key = prod["key"]
    known = {c["url"]: c for c in old.get("clips", [])}
    clips = []
    sv = prod.get("supplierVideo") or {}
    first = ae_id((prod.get("parts") or [{}])[0].get("supplierUrl"))
    for url in sv.get("urls") or []:   # clips read off the supplier's page by hand, already in the product file
        # A clip from another seller says so in the product file (source, aeId); it is never labelled our supplier's.
        clips.append(dict(known.get(url, {}), url=url, source=sv.get("source", "supplier"), aeId=sv.get("aeId", first), part="(product file)",
                          watched=known.get(url, {}).get("watched") or (sv.get("note") if sv.get("showsWhatShips") is not None else None),
                          showsWhatShips=sv.get("showsWhatShips")))
    for part in prod.get("parts") or []:
        pid = ae_id(part.get("supplierUrl"))
        if not pid:
            continue
        for kind, ids in (("supplier", [pid]), ("twin", tw.get(pid, []))):
            for i in ids:
                for url in product_videos(i, tok):
                    clips.append(dict(known.get(url, {}), url=url, source=kind, aeId=i, part=part.get("name")))
        # Buyers of the same item at a same-photo twin count too (owner "Route 2", 2026-11-08): aeId says which
        # seller, so the on-screen label can name it ("a buyer of this same item at another seller").
        for i in [pid] + [t for t in tw.get(pid, []) if t != pid]:
            for rv in reviews(i):
                for n, url in enumerate(rv["photos"]):
                    clips.append(dict(known.get(url, {}), url=url, source="review-photo", aeId=i, part=part.get("name"),
                                      review=rv["review"], country=rv["country"], date=rv["date"], stars=rv["stars"],
                                      option=rv["option"], text=rv["text"]))
                for url in rv["videos"]:
                    clips.append(dict(known.get(url, {}), url=url, source="review-video", aeId=i, part=part.get("name"),
                                      review=rv["review"], country=rv["country"], date=rv["date"], stars=rv["stars"],
                                      option=rv["option"], text=rv["text"]))
    seen, out = set(), []
    for c in clips:
        if c["url"] in seen:
            continue
        seen.add(c["url"])
        out.append(c)
        ext = ".mp4" if c["url"].endswith(".mp4") else ".jpg"
        name = re.sub(r"[^A-Za-z0-9]+", "_", c["url"].split("/")[-1].split("?")[0])[-60:]
        path = LIB / key / f"{c['source']}_{c['aeId']}_{name}"
        path = path if path.suffix else path.with_suffix(ext)
        c["file"] = str(path.relative_to(HERE))
        c["fetched"] = fetch(c["url"], path)
        if c["fetched"] and ext == ".mp4" and "seconds" not in c:
            c["seconds"] = sheet(path)
        c.setdefault("watched", None)
    return {"key": key, "itemId": (prod.get("ebay") or {}).get("itemId"), "clips": out}


def youtube(only=None, per=10):
    """YouTube Data API search per product title; links and thumbnails, never the videos."""
    import os
    from PIL import Image, ImageDraw
    keyv = os.environ.get("YOUTUBE_API_KEY")
    if not keyv:
        try:
            from dotenv import dotenv_values
            keyv = dotenv_values(HERE / ".env").get("YOUTUBE_API_KEY")
        except ImportError:
            pass
    if not keyv:
        raise SystemExit("no YOUTUBE_API_KEY (owner: Google Cloud project wavebreak8-search, enable YouTube "
                         "Data API v3, create an API key, add it to the cloud environment's settings)")
    lp = HERE / "product data" / "footage_links.json"
    links = json.loads(lp.read_text(encoding="utf-8"))
    done = links.setdefault("youtube_searched", {})
    for prod in live_products(only):
        key = prod["key"]
        if not only and key in done:
            continue
        title = (prod.get("listing") or {}).get("title") or key.replace("-", " ")
        q = " ".join(title.split()[:8])
        r = requests.get("https://www.googleapis.com/youtube/v3/search", timeout=40, params={
            "key": keyv, "part": "snippet", "type": "video", "q": q, "maxResults": per, "regionCode": "US"})
        if r.status_code != 200:
            print(f"{key}: YouTube answered {r.status_code} {r.text[:160]}")
            break
        rows, thumbs = [], []
        for it in r.json().get("items", []):
            vid, sn = it["id"]["videoId"], it["snippet"]
            rows.append({"url": f"https://www.youtube.com/watch?v={vid}", "title": sn["title"],
                         "channel": sn["channelTitle"], "published": sn["publishedAt"][:10],
                         "kind": "YouTube video", "match": "not checked yet"})
            t = requests.get(sn["thumbnails"]["high"]["url"], timeout=30)
            if t.status_code == 200:
                thumbs.append((vid, Image.open(io.BytesIO(t.content)).convert("RGB")))
        have = {x["url"] for x in links["products"].setdefault(key, [])}
        links["products"][key] += [x for x in rows if x["url"] not in have]
        done[key] = {"query": q, "date": time.strftime("%Y-%m-%d"), "results": len(rows)}
        if thumbs:
            W = 320
            g = Image.new("RGB", (W * 5, 240 * ((len(thumbs) + 4) // 5)), "white")
            d = ImageDraw.Draw(g)
            for i, (vid, im) in enumerate(thumbs):
                im.thumbnail((W, 240))
                g.paste(im, ((i % 5) * W, (i // 5) * 240))
                d.text(((i % 5) * W + 4, (i // 5) * 240 + 4), vid, fill="red")
            (LIB / key).mkdir(parents=True, exist_ok=True)
            g.save(LIB / key / "youtube.jpg", quality=80)
        print(f"{key}: {len(rows)} YouTube result(s) for '{q}'", flush=True)
        lp.write_text(json.dumps(links, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


SHOWS = {"product alone", "product worn or used", "packaging", "other"}
MATCH = {"same", "similar", "different", "unclear"}


def _ours(item_id):
    """The listing's first photo at full size, the reference every buyer photo is compared with."""
    import xml.etree.ElementTree as ET
    import active_listings as A
    import list as L
    root = ET.fromstring(A.trading("GetItem", L.mint_access_token(),
                                   f"<ItemID>{item_id}</ItemID><DetailLevel>ReturnAll</DetailLevel>"))
    u = next(root.iter("{urn:ebay:apis:eBLBaseComponents}PictureURL")).text
    return re.sub(r"\$_\d+\.\w+(\?.*)?$", "$_57.JPG", u)


def _answer(text):
    try:
        d = json.loads(text[text.find("{"):text.rfind("}") + 1])
    except ValueError:
        return None
    ok = d.get("match") in MATCH and d.get("shows") in SHOWS and isinstance(d.get("face"), bool)
    return d if ok else None


def sort(only=None):
    import route
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for key, p in sorted(man["products"].items()):
        if only and key not in only:
            continue
        todo = [c for c in p["clips"] if c["source"] == "review-photo" and c.get("fetched") and "ai" not in c]
        if not todo:
            continue
        prod = json.loads((PRODUCTS / f"{key}.json").read_text(encoding="utf-8"))
        what = (prod.get("listing") or {}).get("title") or key.replace("-", " ")
        ours = _ours(p["itemId"])
        n = 0
        for c in todo:
            prompt = [{"type": "text", "text":
                       f"Image 1 is our listing photo of: {what}. Image 2 is a buyer's review photo. Answer only "
                       'JSON: {"match": "same"|"similar"|"different"|"unclear" (is image 2 the same item, same '
                       'design and colour, as image 1?), "face": true|false (is a real person\'s face visible?), '
                       '"shows": "product alone"|"product worn or used"|"packaging"|"other"}'},
                      {"type": "image_url", "image_url": {"url": ours}},
                      {"type": "image_url", "image_url": {"url": c["url"]}}]
            text, meta = route.ask("bulk", prompt, check=lambda t: _answer(t) is not None)
            if text is None:
                print(f"{key}: no rung answered ({meta['tried']}); stopping here")
                break
            c["ai"] = dict(_answer(text), model=meta["model"], rung=meta["rung"])
            n += 1
            if n % 20 == 0:     # a stopped run loses at most 19 answers
                MANIFEST.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        MANIFEST.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        same = sum(1 for c in p["clips"] if (c.get("ai") or {}).get("match") == "same")
        print(f"{key}: sorted {n}, {same} marked same item", flush=True)


def summary(man):
    rows = []
    for key, p in sorted(man.get("products", {}).items()):
        c = p["clips"]
        n = lambda s: sum(1 for x in c if x["source"] == s and x.get("fetched"))
        rows.append((key, n("supplier"), n("twin") + n("other-seller"), n("review-video"), n("review-photo")))
    print(f"{'product':44} supplier  twin  buyer-video  buyer-photo")
    for r in rows:
        print(f"{r[0][:44]:44} {r[1]:8} {r[2]:5} {r[3]:12} {r[4]:12}")
    t = [sum(r[i] for r in rows) for i in range(1, 5)]
    print(f"{'TOTAL (' + str(len(rows)) + ' products)':44} {t[0]:8} {t[1]:5} {t[2]:12} {t[3]:12}")
    print(f"products with at least one video: {sum(1 for r in rows if r[1] + r[2] + r[3])} of {len(rows)}")


YT = re.compile(r"(?:youtube\.com/(?:shorts/|watch\?v=)|youtu\.be/)([\w-]{11})")


def thumbs(only=None):
    """Jev looks at each saved YouTube link's thumbnail beside our listing photo (owner "Build all",
    2026-11-02) and writes its verdict into the link's `jev` field. The person's own `match` note is
    kept: a thumbnail cannot show scale, so 'same' means worth watching, never usable as it stands."""
    import jev_photos
    import typesafe_sdk as t
    c = t.TypeSafeClient()
    lp = HERE / "product data" / "footage_links.json"
    links = json.loads(lp.read_text(encoding="utf-8"))
    n = 0
    for key, rows in links.get("products", {}).items():
        if only and key not in only:
            continue
        todo = [x for x in rows if YT.search(x.get("url", "")) and "jev" not in x]
        if not todo:
            continue
        f = PRODUCTS / f"{key}.json"
        if not f.exists():
            continue
        ours = LIB / key / "_ours.jpg"
        if not ours.exists():
            ours.parent.mkdir(parents=True, exist_ok=True)
            rec = json.loads(f.read_text(encoding="utf-8"))
            iid = (rec.get("ebay") or {}).get("itemId") or (rec.get("registry", {}).get("listing") or {}).get("itemId")
            if not iid:   # an older kit file keeps its item id only in the registry block, or nowhere
                print(f"  {key}: no eBay item id on file, skipped")
                continue
            ours.write_bytes(requests.get(_ours(iid), timeout=60).content)
        for x in todo:
            vid = YT.search(x["url"]).group(1)
            try:
                a = jev_photos.compare(c, ours, f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
                                       "Image ours is our listing photo of a product. Image theirs is the thumbnail of "
                                       "a video found on the web.").answers["match"]
                x["jev"] = {"choice": a.choice, "confidence": round(a.confidence, 2), "date": time.strftime("%Y-%m-%d")}
                n += 1
            except Exception as e:   # a thumbnail that will not load stays unchecked
                print(f"  {key} {vid}: {type(e).__name__}")
        print(f"{key}: " + ", ".join(f"{YT.search(x['url']).group(1)} {x.get('jev', {}).get('choice', '?')}" for x in todo))
        lp.write_text(json.dumps(links, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{n} thumbnail(s) checked by Jev")


def main():
    a = sys.argv[1:]
    man = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {"products": {}}
    if a[:1] == ["summary"]:
        return summary(man)
    if a[:1] == ["sort"]:
        if "--route" in a:
            return sort(set(a[1:]) - {"--route"} or None)
        import jev_photos
        return jev_photos.sort(set(a[1:]) or None)
    if a[:1] == ["thumbs"]:
        return thumbs(set(a[1:]) or None)
    if a[:1] == ["youtube"]:
        return youtube(set(a[1:]) or None)
    try:
        import aliexpress_api as A
        tok = A.token()
    except Exception as e:
        print(f"No AliExpress token ({type(e).__name__}): saved supplier reads only.")
        tok = None
    tw = twins()
    for prod in live_products(set(a) or None):
        res = gather(prod, tok, tw, man["products"].get(prod["key"], {}))
        man["products"][prod["key"]] = res
        v = sum(1 for c in res["clips"] if c["url"].endswith(".mp4") and c.get("fetched"))
        ph = sum(1 for c in res["clips"] if c["source"] == "review-photo" and c.get("fetched"))
        print(f"{prod['key']}: {v} video(s), {ph} buyer photo(s)", flush=True)
        MANIFEST.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    summary(man)


if __name__ == "__main__":
    main()
