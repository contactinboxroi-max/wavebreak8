"""Gift page counts for the drop-off test (docs/shop.md): visits and taps on the eBay buttons, per
day, split by where the visit came from ("meta" = the ad's link carries ?src=meta). Read-only.
The counter is cloudflare/pages/functions/count.js; the totals live in Cloudflare KV.

python gift_counts.py            every day on record
python gift_counts.py 2026-11-12 from that day on
"""
import os
import sys
from collections import defaultdict

import requests

NAMESPACE = "7f4b570e7a3d4dae8679252da058839b"  # wb8-gift-counts, bound as COUNTS (2026-11-04)


def counts(since=""):
    a, t = os.environ["CLOUDFLARE_ACCOUNT_ID"], os.environ["CLOUDFLARE_API_TOKEN"]
    base = f"https://api.cloudflare.com/client/v4/accounts/{a}/storage/kv/namespaces/{NAMESPACE}"
    h = {"Authorization": f"Bearer {t}"}
    out, cursor = {}, None
    while True:
        r = requests.get(base + "/keys", headers=h, params={"limit": 1000, **({"cursor": cursor} if cursor else {})}, timeout=30).json()
        if not r.get("success"):
            raise SystemExit(f"Cloudflare refused the read: {r.get('errors')}")
        for k in r["result"]:
            if k["name"][:4].isdigit() and k["name"][:10] >= since:     # day keys only (a Threads code may sit here an hour)
                out[k["name"]] = int(requests.get(base + "/values/" + k["name"], headers=h, timeout=30).text or 0)
        cursor = r.get("result_info", {}).get("cursor")
        if not cursor:
            return out


def main():
    rows = defaultdict(lambda: defaultdict(int))
    for key, n in counts(sys.argv[1] if len(sys.argv) > 1 else "").items():
        day, event, gift, src = key.split("|")
        rows[(day, src or "other")][event if event == "visit" else f"{event} {gift}"] += n
    if not rows:
        print("No visits counted yet.")
        return
    for (day, src), c in sorted(rows.items()):
        taps = ", ".join(f"{k}: {v}" for k, v in sorted(c.items()) if k != "visit") or "no taps"
        print(f"{day}  from {src:5}  visits {c.get('visit', 0):3}  {taps}")


if __name__ == "__main__":
    main()
