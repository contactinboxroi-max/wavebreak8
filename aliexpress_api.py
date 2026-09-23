#!/usr/bin/env python3
"""aliexpress_api.py - read AliExpress product data through the official Open Platform API.

WHY (2026-09-23). The US-stock shortlist in docs/lanes.md needs, per product: each variant's
price, whether that variant ships from the US, stock, and a delivery estimate to the US. Product
PAGES answer that only signed in and only from the desktop, because a cloud IP gets the CAPTCHA
(5 of 5 on 2026-09-22). This API has no CAPTCHA and no website login, and the app's IP whitelist
was left blank on purpose so a cloud session can call it (docs/aliexpress-api.md).

READ-ONLY. It places no order, touches no cart and writes nothing to AliExpress or eBay. Purchases
still STOP at cart and the owner pays (CLAUDE.md guardrail 2). An API price is a CANDIDATE cost,
never the landed cost: the cart stays authority.

WRITTEN BEFORE ANY REAL CALL, AND IT SAYS SO. The session that wrote this could not see the keys
(environment variables load only at session start). The signing follows AliExpress's published
IOP scheme (HMAC-SHA256 over the sorted key+value string, with the API path prefixed for /rest
calls), and the response parsing is defensive and saves the RAW reply, because the field names
below are expected rather than observed. First real run: read the raw file before trusting a
parsed column. docs/aliexpress-api.md has the run order.

SECRETS. Never printed. The token reply is written to .aliexpress_token.json, which is gitignored.
Future sessions read ALIEXPRESS_ACCESS_TOKEN from the environment first.

    python aliexpress_api.py --check                  # which settings are present, no network
    python aliexpress_api.py --auth-url               # the link the owner opens to approve the app
    python aliexpress_api.py --exchange               # ALIEXPRESS_AUTH_CODE -> token file
    python aliexpress_api.py --product 3256807973542906
    python aliexpress_api.py --shortlist              # the 9 US-stock candidates of 2026-09-22
"""
import hashlib
import hmac
import json
import sys
import time
from pathlib import Path

import requests

import list as L

HERE = Path(__file__).parent
BASE = "https://api-sg.aliexpress.com"
CALLBACK = "https://contactinboxroi-max.github.io/wavebreak8/callback"   # 404s on purpose
TOKEN_FILE = HERE / ".aliexpress_token.json"                             # gitignored
RAW_DIR = HERE / "product data" / "ae_api"

# docs/lanes.md, "US-STOCK SUPPLIER SEARCH, FIRST PASS" (2026-09-22).
SHORTLIST = {
    "3256807973542906": "dry-bag-single",
    "3256812679592472": "trekking-poles",
    "3256812168091417": "trekking-poles",
    "3256812713054149": "camping-hammock",
    "3256812679604406": "water-shoes",
    "3256811807683616": "water-shoes",
    "3256811912214100": "packing-cubes",
    "3256812050059317": "pool-float",
    "3256812781549956": "headlamp",
}


PACE = 0.6  # seconds between calls; the app is rate-limited (see call())


def keys():
    k, s = L.cfg("ALIEXPRESS_APP_KEY"), L.cfg("ALIEXPRESS_APP_SECRET")
    if not k or not s:
        sys.exit("ALIEXPRESS_APP_KEY / ALIEXPRESS_APP_SECRET not visible. Environment variables load "
                 "at session START, so a session opened before they were saved cannot see them.")
    return k.strip(), s.strip()


def sign(secret, api, params):
    """IOP signature. /rest APIs prefix their path; /sync methods do not."""
    s = (api if api.startswith("/") else "") + "".join(f"{k}{params[k]}" for k in sorted(params))
    return hmac.new(secret.encode(), s.encode(), hashlib.sha256).hexdigest().upper()


def call(api, params=None, session=None):
    """One signed call. api is a /rest path ("/auth/token/create") or a /sync method name."""
    key, secret = keys()
    sysp = {"app_key": key, "timestamp": str(int(time.time() * 1000)), "sign_method": "sha256"}
    if session:
        sysp["session"] = session
    url = f"{BASE}/rest{api}" if api.startswith("/") else f"{BASE}/sync"
    if not api.startswith("/"):
        sysp["method"] = api
    app = {k: v for k, v in (params or {}).items() if v is not None}
    for attempt in (1, 2):
        time.sleep(PACE)
        sysp["timestamp"] = str(int(time.time() * 1000))
        sysp["sign"] = sign(secret, api, {k: v for k, v in {**sysp, **app}.items() if k != "sign"})
        r = requests.post(url, params=sysp, data=app, timeout=40)
        try:
            reply = r.json()
        except ValueError:
            return {"_http": r.status_code, "_text": r.text[:500]}
        # Observed 2026-09-23: back-to-back freight calls drew "ApiCallLimit ... this ban will
        # last 1 seconds". One paced retry, then report it as the error it is.
        if attempt == 1 and "ApiCallLimit" in json.dumps(reply)[:400]:
            time.sleep(1.5)
            continue
        return reply


def token():
    t = L.cfg("ALIEXPRESS_ACCESS_TOKEN")
    if t:
        return t.strip()
    if TOKEN_FILE.exists():
        return json.loads(TOKEN_FILE.read_text())["access_token"]
    sys.exit("No access token. Run --exchange first (see docs/aliexpress-api.md).")


def error_of(reply):
    """The API's own error, or None. Every reply is checked, never assumed good."""
    if "error_response" in reply:
        e = reply["error_response"]
        return f"{e.get('code')}: {e.get('msg')}"
    if str(reply.get("code", "0")) not in ("0", "") and "access_token" not in reply:
        return f"{reply.get('code')}: {reply.get('message') or reply.get('msg')}"
    # Observed 2026-09-23: DS replies fail INSIDE the wrapper, e.g. freight.query returned
    # result {success: false, code: 506, msg: DELIVERY_SERVICE_EXCEPTION} beside a clean
    # top level, and product.get carries rsp_code/rsp_msg there.
    body = next(iter(reply.values()), None) if len(reply) == 1 else None
    if isinstance(body, dict):
        res = body.get("result")
        if isinstance(res, dict) and res.get("success") is False:
            return f"{res.get('code')}: {res.get('msg')}"
        if "rsp_code" in body and str(body["rsp_code"]) != "200":
            return f"{body['rsp_code']}: {body.get('rsp_msg')}"
    return None


def find(obj, key):
    """First value under `key` anywhere in a nested reply. The DS replies wrap lists in
    single-key dicts (ae_item_sku_info_d_t_o and friends), so a fixed path is brittle."""
    if isinstance(obj, dict):
        if key in obj:
            return obj[key]
        for v in obj.values():
            got = find(v, key)
            if got is not None:
                return got
    elif isinstance(obj, list):
        for v in obj:
            got = find(v, key)
            if got is not None:
                return got
    return None


def as_list(x):
    if isinstance(x, dict) and len(x) == 1:
        x = next(iter(x.values()))
    return x if isinstance(x, list) else ([x] if x else [])


def product(pid, tok):
    reply = call("aliexpress.ds.product.get", {"product_id": pid, "ship_to_country": "US",
                                              "target_currency": "USD", "target_language": "en"},
                 session=tok)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    (RAW_DIR / f"{pid}.product.json").write_text(json.dumps(reply, indent=1) + "\n")
    err = error_of(reply)
    if err:
        return None, err
    skus = []
    for s in as_list(find(reply, "ae_item_sku_info_dtos")):
        props = {p.get("sku_property_name"): (p.get("property_value_definition_name")
                                              or p.get("sku_property_value"))
                 for p in as_list(s.get("ae_sku_property_dtos"))}
        ships = next((v for k, v in props.items() if k and "ship" in k.lower()), None)
        skus.append({"sku_id": s.get("sku_id"), "price": s.get("offer_sale_price") or s.get("sku_price"),
                     "list_price": s.get("sku_price"), "stock": s.get("sku_available_stock"),
                     "ships_from": ships, "props": props})
    title = find(reply, "subject")
    return {"id": pid, "title": title, "skus": skus}, None


def freight(pid, sku_id, tok):
    req = {"quantity": 1, "shipToCountry": "US", "productId": pid, "selectedSkuId": sku_id,
           "language": "en_US", "currency": "USD", "locale": "en_US"}
    reply = call("aliexpress.ds.freight.query", {"queryDeliveryReq": json.dumps(req)}, session=tok)
    (RAW_DIR / f"{pid}.{sku_id}.freight.json").write_text(json.dumps(reply, indent=1) + "\n")
    err = error_of(reply)
    if err:
        return None, err
    opts = []
    # shipping_fee_cent is DOLLARS despite the name: "3.59" beside shipping_fee_format "$3.59".
    for o in as_list(find(reply, "delivery_options")):
        opts.append({k: o.get(k) for k in ("code", "ship_from_country", "free_shipping",
                                            "shipping_fee_cent", "min_delivery_days",
                                            "max_delivery_days", "delivery_date_desc")})
    return opts, None


def read(pids):
    tok = token()
    out = []
    for pid in pids:
        p, err = product(pid, tok)
        if err:
            print(f"\n{pid}  PRODUCT FAILED  {err}   (raw: product data/ae_api/{pid}.product.json)")
            out.append({"id": pid, "error": err})
            continue
        us = [s for s in p["skus"] if s["ships_from"] and "united states" in str(s["ships_from"]).lower()]
        print(f"\n{pid}  {SHORTLIST.get(pid, '')}  {(p['title'] or '')[:70]}")
        print(f"  {len(p['skus'])} variants, {len(us)} ship from the United States")
        for s in (us or p["skus"])[:8]:
            opts, ferr = freight(pid, s["sku_id"], tok)
            best = ferr or "; ".join(
                f"{o.get('ship_from_country')} {o.get('min_delivery_days')}-{o.get('max_delivery_days')}d "
                f"{'free' if o.get('free_shipping') else o.get('shipping_fee_cent')}"
                for o in (opts or [])[:3])
            print(f"   ${s['price']} (list {s['list_price']}) stock {s['stock']} "
                  f"from {s['ships_from']}  {s['props']}")
            print(f"      delivery: {best}")
            s["freight"] = opts if not ferr else {"error": ferr}
        out.append(p)
    path = HERE / "product data" / "us_stock_reads.json"
    path.write_text(json.dumps({"read": time.strftime("%Y-%m-%d"), "products": out}, indent=1) + "\n")
    print(f"\nwrote {path.relative_to(HERE)}. Raw replies in product data/ae_api/. "
          "An API price is a candidate cost; the cart is still authority.")


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
    elif a[0] == "--check":
        for k in ("ALIEXPRESS_APP_KEY", "ALIEXPRESS_APP_SECRET", "ALIEXPRESS_AUTH_CODE",
                  "ALIEXPRESS_ACCESS_TOKEN"):
            v = L.cfg(k)
            print(f"  {k:26} {'set, ' + str(len(v.strip())) + ' characters' if v else 'not set'}")
        print(f"  token file {'present' if TOKEN_FILE.exists() else 'absent'}")
    elif a[0] == "--auth-url":
        key, _ = keys()
        print(f"{BASE}/oauth/authorize?response_type=code&force_auth=true"
              f"&redirect_uri={CALLBACK}&client_id={key}")
    elif a[0] == "--exchange":
        code = (L.cfg("ALIEXPRESS_AUTH_CODE") or "").strip()
        if not code:
            sys.exit("ALIEXPRESS_AUTH_CODE not set.")
        reply = call("/auth/token/create", {"code": code})
        err = error_of(reply)
        if err or "access_token" not in reply:
            sys.exit(f"Token exchange FAILED: {err or 'no access_token in reply'}. "
                     "An expired or already-used code looks like this; approve again for a new one.")
        TOKEN_FILE.write_text(json.dumps(reply, indent=1) + "\n")
        print(f"Token saved to {TOKEN_FILE.name} (gitignored). Account: {reply.get('user_nick') or reply.get('account')}")
        for k in ("expire_time", "expires_in", "refresh_token_valid_time", "refresh_expires_in"):
            if k in reply:
                print(f"  {k}: {reply[k]}")
    elif a[0] == "--product":
        read(a[1:])
    elif a[0] == "--shortlist":
        read(list(SHORTLIST))
    else:
        sys.exit(f"Unknown option {a[0]}. Run with --help.")


if __name__ == "__main__":
    main()
