#!/usr/bin/env python3
"""preflight.py - one command that answers "can this machine fulfill orders?"

Built for the travel setup: a fresh clone on a borrowed Mac, and you need to
know BEFORE an order lands whether the whole chain works. Checks the fulfillment
path end to end, in dependency order, and stops being useful the moment it can
tell you something is wrong.

READ-ONLY. Mints a token and makes one GetOrders call (the same call order_prep
makes). Writes nothing, orders nothing, publishes nothing.

    python3 preflight.py

Never prints a secret. Credential checks report SET or MISSING and nothing else.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
OK, BAD, WARN = "PASS", "FAIL", "WARN"
results = []


def step(label, state, detail=""):
    results.append((label, state, detail))
    mark = {OK: "  ok  ", BAD: " FAIL ", WARN: " warn "}[state]
    print(f"[{mark}] {label}" + (f"\n         {detail}" if detail else ""))
    return state == OK


def main():
    print("wavebreak8 preflight: can this machine fulfill orders?\n")

    # 1. Python version. Nothing here needs anything exotic, but 3.8+ is assumed
    #    by the f-strings and pathlib usage throughout.
    v = sys.version_info
    step(f"python {v.major}.{v.minor}.{v.micro}",
         OK if (v.major, v.minor) >= (3, 8) else BAD,
         "" if (v.major, v.minor) >= (3, 8) else "need python 3.8 or newer")

    # 2. Dependencies. The fulfillment path needs exactly two third-party packages.
    missing = []
    for mod, pkg in (("requests", "requests"), ("dotenv", "python-dotenv")):
        try:
            __import__(mod)
        except ImportError:
            missing.append(pkg)
    if not step("dependencies (requests, python-dotenv)",
                OK if not missing else BAD,
                "" if not missing else
                f"missing: {', '.join(missing)}\n         fix: python3 -m pip install -r requirements.txt"):
        return finish()

    # 3. The .env file itself. It is gitignored and NEVER in the repo, so on a
    #    fresh clone this is the step that fails.
    envfile = HERE / ".env"
    if not step(".env present", OK if envfile.exists() else BAD,
                "" if envfile.exists() else
                f"no .env at {envfile}\n"
                "         It is gitignored on purpose, so cloning never brings it.\n"
                "         Copy it from the machine that has it. See docs/macos-setup.md."):
        return finish()

    # 4. The four keys the fulfillment path actually reads. Trading GetOrders
    #    authenticates with the OAuth token alone, so DEV_ID is not needed here.
    import list as L
    env = L.env_name()
    step(f"EBAY_ENV = {env}", OK if env == "production" else WARN,
         "" if env == "production" else
         "not production. Real orders live in production; sandbox will look empty.")

    needed = ["EBAY_APP_ID", "EBAY_CERT_ID", "EBAY_REFRESH_TOKEN"]
    absent = [k for k in needed if not L.cfg(k)]
    if not step("credentials present", OK if not absent else BAD,
                "all set (values not shown)" if not absent else
                f"MISSING: {', '.join(absent)}\n"
                f"         In production these resolve to EBAY_PRODUCTION_<KEY> first,\n"
                f"         then fall back to the plain name."):
        return finish()

    # 5. Registry files, and the join between them. A resolved order is worthless
    #    without a fulfillment map, so counting files is not enough: check that
    #    every TRACKED listing can actually be sourced. A listing present in
    #    listings.json but absent from fulfillment.json resolves at order time to
    #    "no fulfillment map", which is a discovery you do not want to make while
    #    holding a paid order in a hotel room.
    reg = {}
    for name, key in (("fulfillment.json", "products"), ("listings.json", "listings")):
        try:
            data = json.loads((HERE / name).read_text(encoding="utf-8"))
            rows = data.get(key, []) if isinstance(data, dict) else data
            reg[name] = rows
            step(f"{name} loads", OK, f"{len(rows)} {key}")
        except Exception as e:
            step(f"{name} loads", BAD, f"{type(e).__name__}: {e}")

    if len(reg) == 2:
        sourceable = {p.get("itemId") for p in reg["fulfillment.json"] if p.get("itemId")}
        gaps = [(l.get("key"), l.get("itemId")) for l in reg["listings.json"]
                if l.get("itemId") not in sourceable]
        step("every tracked listing has a fulfillment map",
             OK if not gaps else WARN,
             f"{len(sourceable)}/{len(reg['listings.json'])} covered" if not gaps else
             "NO SUPPLIER MAP for:\n         " +
             "\n         ".join(f"{k} ({i})" for k, i in gaps) +
             "\n         An order for these cannot be sourced from the registry.")

    # 6. Network + auth. This is the step that fails on a locked-down network:
    #    mint_access_token sys.exits on a bad response, so catch that too.
    try:
        token = L.mint_access_token()
        got = bool(token)
    except SystemExit as e:
        return finish(step("mint access token", BAD, str(e)))
    except Exception as e:
        return finish(step("mint access token", BAD,
                           f"{type(e).__name__}: {e}\n"
                           "         If this is a connection error, the network is blocking\n"
                           "         api.ebay.com. Try another network before touching credentials."))
    if not step("mint access token", OK if got else BAD,
                "refresh token accepted" if got else "empty token returned"):
        return finish()

    # 7. The real call. Same one order_prep makes, so a pass here means
    #    order_prep will work.
    try:
        import active_listings as A
        xml = A.trading("GetOrders", token,
                        "<NumberOfDays>30</NumberOfDays><OrderStatus>All</OrderStatus>")
    except Exception as e:
        return finish(step("GetOrders (read-only)", BAD, f"{type(e).__name__}: {e}"))

    ack = A.tag(xml, "Ack") or "(none)"
    if ack.lower() in ("success", "warning"):
        n = xml.count("<Order>")
        step("GetOrders (read-only)", OK, f"Ack={ack}, {n} orders in last 30 days")
    else:
        short = A.tag(xml, "ShortMessage") or xml[:200]
        step("GetOrders (read-only)", BAD, f"Ack={ack}: {short}")

    finish()


def finish(_=None):
    print()
    fails = [r for r in results if r[1] == BAD]
    warns = [r for r in results if r[1] == WARN]
    if fails:
        print(f"NOT READY. {len(fails)} check(s) failed:")
        for label, _s, _d in fails:
            print(f"  - {label}")
        print("\nFix the FIRST failure listed and re-run. They cascade.")
        sys.exit(1)
    print("READY. This machine can resolve and fulfill orders.")
    if warns:
        print(f"({len(warns)} warning(s) above, read them.)")
    print("\nNext: python3 order_prep.py <buyer-name-or-username>")
    sys.exit(0)


if __name__ == "__main__":
    main()
