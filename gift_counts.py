"""Page counts, per day, split by where the visit came from. Read-only; the totals live in Cloudflare KV.
The gift and mask pages (the drop-off test, docs/shop.md): visits and taps; counter cloudflare/pages/functions/count.js.
Up Again (--up-again, since 2026-12-03, for the price test in docs/testing.md): visits, "buy N" (a PayPal order opened
for N sets), "notus" (refused, not a US address, nothing charged) and "paid N"; counter cloudflare/upagain/functions/count.js.
Rows "from test" are our own checks; the total line leaves them out. Up Again drops robots and test browsers (2026-12-08).

python gift_counts.py                         every day on record
python gift_counts.py 2026-11-12              from that day on
python gift_counts.py --up-again [2026-12-03] Up Again's counts
python gift_counts.py [--up-again] --json     one JSON object: namespace, since, and every KV row
                                              (test rows kept, src "test"), sorted by day, event, pack, src
"""
import json
import os
import sys
from collections import defaultdict

import requests

NAMESPACE = "7f4b570e7a3d4dae8679252da058839b"  # wb8-gift-counts, bound as COUNTS (2026-11-04)
UP_AGAIN = "94560cb698a2431bb6bdb3d886c5c518"  # upagain-counts, bound as COUNTS on upagaindogs (2026-12-03)


def counts(since="", namespace=NAMESPACE):
    a, t = os.environ["CLOUDFLARE_ACCOUNT_ID"], os.environ["CLOUDFLARE_API_TOKEN"]
    base = f"https://api.cloudflare.com/client/v4/accounts/{a}/storage/kv/namespaces/{namespace}"
    h = {"Authorization": f"Bearer {t}"}
    out, cursor = {}, None
    while True:
        r = requests.get(base + "/keys", headers=h, params={"limit": 1000, **({"cursor": cursor} if cursor else {})}, timeout=30).json()
        if not r.get("success"):
            raise SystemExit(f"Cloudflare refused the read: {r.get('errors')}")
        for k in r["result"]:
            if k["name"][:4].isdigit() and k["name"][:10] >= since:     # day keys only: leaves out a Threads code and film codes (code|<media id>)
                out[k["name"]] = int(requests.get(base + "/values/" + k["name"], headers=h, timeout=30).text or 0)
        cursor = r.get("result_info", {}).get("cursor")
        if not cursor:
            return out


def as_json(found, since, namespace):
    """One JSON object; since is the date given on the command line, else the earliest day in the rows."""
    rows = []
    for key, n in sorted(found.items(), key=lambda kv: tuple(kv[0].split("|"))):
        day, event, pack, src = key.split("|")
        rows.append({"day": day, "event": event, "pack": pack, "src": src, "n": n})
    since = since or (rows[0]["day"] if rows else "")
    return json.dumps({"namespace": namespace, "since": since, "rows": rows})


def main():
    args = [a for a in sys.argv[1:] if a not in ("--up-again", "--json")]
    namespace = UP_AGAIN if "--up-again" in sys.argv else NAMESPACE
    since = args[0] if args else ""
    found = counts(since, namespace)
    if "--json" in sys.argv:
        print(as_json(found, since, namespace))
        return
    rows, total = defaultdict(lambda: defaultdict(int)), defaultdict(int)
    for key, n in found.items():
        day, event, gift, src = key.split("|")
        what = event if event == "visit" else f"{event} {gift}".strip()
        rows[(day, src or "other")][what] += n
        if src != "test":
            total[what] += n
    if not rows:
        print("No visits counted yet.")
        return
    line = lambda c: ", ".join(f"{k}: {v}" for k, v in sorted(c.items()) if k != "visit") or "no taps"
    for (day, src), c in sorted(rows.items()):
        print(f"{day}  from {src:5}  visits {c.get('visit', 0):3}  {line(c)}")
    print(f"Total, our checks left out: visits {total.get('visit', 0)}  {line(total)}")


if __name__ == "__main__":
    main()
