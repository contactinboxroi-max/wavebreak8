#!/usr/bin/env python3
"""mod_status.py - one JSON reading for the wb8 Claude mod (store pane, cards band, order alert).

READ-ONLY. Each part is read on its own; a part that cannot be read carries {"error": ...} and is
never shown as fine (the same rule as inbox.py exit 1).

    python mod_status.py            # quick: Browse reads left, scheduled jobs, open cards, orders
    python mod_status.py --goals    # also each goal's state (slower: reads eBay, Meta, Pinterest)
    python mod_status.py --guard < command.txt   # the mod's rule guard: {"deny": why or null}

THE GUARD. A shell command that runs a live writer with --commit needs what the charter says:
a dial of auto runs, never is refused, ask or batch needs an approved card of that kind whose
key the command names (several of these writers do not check a card themselves). reprice_apply.py
--commit is refused outright: it is the 2026-07-17 one-off and would reprice pro-dive-kit.

The jobs part fetches origin/master first: the scheduled jobs commit there, so a session's own
checkout reads them stale (jobs_watch.py reads HEAD).
"""
import json
import subprocess
import sys
import time


def part(fn):
    try:
        return fn()
    except Exception as e:   # one unreadable part never hides the others
        return {"error": f"{type(e).__name__}: {str(e)[:160]}"}


def browse():
    import requests
    import list as L
    import scout
    r = requests.get(f"{L.base_url()}/developer/analytics/v1_beta/rate_limit/",
                     headers={"Authorization": f"Bearer {scout.ebay_tok()}"},
                     params={"api_name": "browse"}, timeout=40)
    for res in scout.A.find(r.json(), "resources") or []:
        if res.get("name") == "buy.browse":
            x = res["rates"][0]
            return {"limit": x["limit"], "used": x["count"], "left": x["remaining"], "reset": x["reset"]}
    raise RuntimeError("eBay's rate-limit read named no buy.browse")


def jobs():
    import jobs_watch
    subprocess.run(["git", "fetch", "-q", "origin", "master"], capture_output=True, timeout=60)
    now, out = time.time(), []
    for job, path, hours in jobs_watch.JOBS:
        t = subprocess.run(["git", "log", "-1", "--format=%ct", "origin/master", "--", path],
                           capture_output=True, text=True, check=True).stdout.strip()
        age = None if not t else round((now - int(t)) / 3600, 1)
        out.append({"job": job, "hours": age, "allowed": hours, "overdue": age is None or age > hours})
    return out


def cards():
    import tickets
    return [{"id": c["id"], "kind": c["kind"], "key": c["key"], "state": c["state"],
             "summary": c.get("summary") or "", "expires": c.get("expires")}
            for c in tickets.cards() if c["state"] in ("proposed", "approved")]


def orders():
    import new_orders
    import order_prep as OP
    out = []
    for o in OP.get_orders(days=30, status="All"):
        p = OP.parse_order(o)
        lines = [ln for ln in p["lines"] if not ln["shipped"]]
        if lines:
            out.append({"orderId": p["orderId"], "buyer": p["buyer"],
                        "age": new_orders.order_age_days(o),
                        "items": [f"x{ln['qty']} {ln['title'][:50]}" for ln in lines]})
    return out


def goals():
    import clock
    import goals as G
    today, _ = clock.today()
    return [{"rank": g.get("rank"), "name": g["name"], "state": state, "text": str(text)[:240]}
            for g, state, text in G.read(today)]


# live writer -> the charter dial its --commit falls under
WRITERS = {"title_apply.py": "COPY", "aspects_apply.py": "COPY", "cross_links_apply.py": "COPY",
           "volume_pricing_apply.py": "PRICING", "promoted_apply.py": "PROMO",
           "watchers_send.py": "GROWTH", "end_listing.py": "LISTING", "products.py": "NEW_LISTING",
           "reskin_apply.py": "MEDIA", "video_attach.py": "MEDIA"}


def guard(cmd):
    import re
    import charter
    import tickets
    if "--commit" not in cmd:
        return None
    if re.search(r"\breprice_apply\.py\b", cmd):
        return ("reprice_apply.py --commit is never run: it is the 2026-07-17 one-off and would "
                "reprice pro-dive-kit (calendar t3-first-fixes). Change one price with its own card.")
    for script, kind in WRITERS.items():
        if not re.search(rf"\b{re.escape(script)}\b", cmd):
            continue
        if script == "end_listing.py" and "--dead-supplier" in cmd:
            kind = "LISTING_END_DEAD_SUPPLIER"
        dial = charter.dial(kind)[0]
        if dial == "auto":
            return None
        if dial == "never":
            return f"{kind} is owner-only (charter dial never): {script} --commit is not run."
        ok = [c for c in tickets.cards() if c["kind"] == kind and c["state"] == "approved"
              and re.search(rf"(?<![\w-]){re.escape(c['key'])}(?![\w-])", cmd)]
        if not ok:
            return (f"{script} --commit is a {kind} change and the charter dial reads {dial}: it needs "
                    f"an approved {kind} card naming this listing. Show the owner the specifics, "
                    f"propose it (python tickets.py propose {kind} <key> ...) and record their yes.")
    return None


def main():
    if "--guard" in sys.argv[1:]:
        try:
            why = guard(sys.stdin.read())
        except Exception as e:   # a guard that cannot judge refuses, never waves through
            why = f"the wb8 guard could not judge this command ({type(e).__name__}: {str(e)[:120]})"
        print(json.dumps({"deny": why}))
        return 0
    out = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "browse": part(browse), "jobs": part(jobs), "cards": part(cards), "orders": part(orders)}
    if "--goals" in sys.argv[1:]:
        out["goals"] = part(goals)
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
