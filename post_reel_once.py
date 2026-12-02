"""post_reel_once.py <brand> <film> <file> <caption or @captionfile> [--check]

Posts ONE finished Reel from a local file to a brand account with Meta's AI label, and records it in
product data/brand_posts.json. For a film the owner approved by hand that is not in brand_post.QUEUE (Up Again's
films); a Windows scheduled task can run it at a set time. Refuses to post the same film name twice."""
import sys, json, datetime
from pathlib import Path
import brand_post as b

HERE = Path(__file__).resolve().parent
brand, film, path, caption = sys.argv[1], sys.argv[2], Path(sys.argv[3]), sys.argv[4]
if caption.startswith("@"):   # a caption kept in a text file, so a scheduled task needs no quoting
    caption = Path(caption[1:]).read_text(encoding="utf-8").strip()
rec = HERE / "product data" / "brand_posts.json"
raw = rec.read_text(encoding="utf-8"); nl = "\r\n" if "\r\n" in raw else "\n"
data = json.loads(raw)
if any(p.get("film") == film for p in data.get(brand, [])):
    sys.exit(f"{film} is already recorded for {brand}: not posting it twice")
if not path.exists():
    sys.exit(f"file not found: {path}")
if "--check" in sys.argv:
    print("ok, would post", film); sys.exit(0)
mid = b.publish(brand, "REELS", path, caption=caption, ai=True)
r = b.call(brand, "GET", mid, fields="permalink,is_ai_generated,timestamp")
data.setdefault(brand, []).append({"film": film, "at": datetime.datetime.now(datetime.timezone.utc).isoformat(), "id": mid,
    "url": r["permalink"], "ai_label": bool(r.get("is_ai_generated")), "by_hand": "post_reel_once.py, approved by the owner"})
rec.write_text(json.dumps(data, indent=1).replace("\n", nl) + nl, encoding="utf-8")
print("POSTED", film, r["permalink"])
