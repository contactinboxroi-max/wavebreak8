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

SECRETS. Never printed, and never written to disk in plaintext. The token reply lives only
ENCRYPTED on the vault branch (see VAULT_BRANCH), so a session needs only the App Secret.
Order of lookup: ALIEXPRESS_ACCESS_TOKEN, the vault, a legacy .aliexpress_token.json.

    python aliexpress_api.py --check                  # which settings are present, no network
    python aliexpress_api.py --auth-url               # the link the owner opens to approve the app
    python aliexpress_api.py --exchange               # ALIEXPRESS_AUTH_CODE -> token file + vault
    python aliexpress_api.py --renew [--force]        # refresh if under 10 days left; the routine runs this
    python aliexpress_api.py --product 3256807973542906
    python aliexpress_api.py --shortlist              # the 9 US-stock candidates of 2026-09-22
    python aliexpress_api.py --selftest               # offline: the one-per-buyer price mark
"""
import base64
import hashlib
import hmac
import json
import os
import subprocess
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
# THE VAULT (owner go 2026-09-23): the token reply, ENCRYPTED with a key derived from
# ALIEXPRESS_APP_SECRET, lives alone on its own branch so any session on any branch can reach it
# and a merge can never touch it. Ciphertext only; the repo never holds a readable token.
VAULT_BRANCH = "claude/aliexpress-token-vault"
VAULT_NAME = "ae_token.enc"
RENEW_DAYS = 10    # --renew refreshes when the access token has fewer days left than this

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


def _keys_for_vault(secret=None, tag="ae"):
    """Encryption and tag keys from an app secret (AliExpress's unless given). Each vault has its
    own tag, so the Pinterest vault (pinterest_auth.py) never shares keys with this one."""
    secret = secret or keys()[1]
    return tuple(hashlib.sha256(f"wavebreak8-{tag}-vault-{use}|{secret}".encode()).digest()
                 for use in ("enc", "mac"))


def _stream(key, nonce, n):
    out = b"".join(hmac.new(key, nonce + i.to_bytes(8, "big"), hashlib.sha256).digest()
                   for i in range((n + 31) // 32))
    return out[:n]


def seal(plain, **vk):
    """Stdlib authenticated encryption: HMAC-SHA256 in counter mode as the keystream, then
    HMAC-SHA256 over nonce+ciphertext as the tag. The distro's `cryptography` is broken in this
    container (missing _cffi_backend) and pip cannot replace a Debian-owned copy, so no dependency."""
    ek, mk = _keys_for_vault(**vk)
    nonce = os.urandom(16)
    ct = bytes(a ^ b for a, b in zip(plain, _stream(ek, nonce, len(plain))))
    return base64.b64encode(b"v1" + nonce + ct + hmac.new(mk, nonce + ct, hashlib.sha256).digest()).decode()


def unseal(text, **vk):
    ek, mk = _keys_for_vault(**vk)
    raw = base64.b64decode(text)
    if raw[:2] != b"v1":
        raise ValueError("unknown vault format")
    nonce, ct, tag = raw[2:18], raw[18:-32], raw[-32:]
    if not hmac.compare_digest(tag, hmac.new(mk, nonce + ct, hashlib.sha256).digest()):
        raise ValueError("vault tag mismatch: wrong app secret, or the file was altered")
    return bytes(a ^ b for a, b in zip(ct, _stream(ek, nonce, len(ct))))


def _git(*args, check=True):
    return subprocess.run(["git", *args], cwd=HERE, capture_output=True, text=True, check=check)


def _vault_fetch(branch):
    """The vault branch's tip as a ref of its own, or None. Not FETCH_HEAD: a second vault's fetch
    in the same checkout would overwrite that."""
    ref = f"refs/remotes/origin/{branch}"
    return None if _git("fetch", "-q", "origin", f"+refs/heads/{branch}:{ref}",
                        check=False).returncode else ref


def vault_read(branch=VAULT_BRANCH, name=VAULT_NAME, **vk):
    """The token reply from a vault branch, or None. Fetches it fresh every time."""
    ref = _vault_fetch(branch)
    blob = ref and _git("show", f"{ref}:{name}", check=False)
    if not blob or blob.returncode:
        return None
    return json.loads(unseal(blob.stdout.strip(), **vk))


def vault_write(reply, note, branch=VAULT_BRANCH, name=VAULT_NAME, title="AliExpress token vault",
                **vk):
    """Commit the encrypted reply as the vault branch's only file and push it. Plumbing, so the
    working tree and the current branch are never touched. Returns None, or why the push failed."""
    enc = seal(json.dumps(reply).encode(), **vk) + "\n"
    blob = subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=HERE, input=enc,
                          capture_output=True, text=True, check=True).stdout.strip()
    tree = subprocess.run(["git", "mktree"], cwd=HERE, input=f"100644 blob {blob}\t{name}\n",
                          capture_output=True, text=True, check=True).stdout.strip()
    ref = _vault_fetch(branch)
    commit = _git("commit-tree", tree, *(["-p", ref] if ref else []), "-m",
                  f"{title}: {note}\n\nCiphertext only, keyed from the app's secret. "
                  "See docs/environments.md.").stdout.strip()
    push = _git("push", "-q", "origin", f"{commit}:refs/heads/{branch}", check=False)
    return push.stderr.strip()[-300:] if push.returncode else None


def save(reply, note):
    # The vault is the only store. No plaintext copy is written: a routine session on a branch
    # whose .gitignore lacks .aliexpress_token.json found one sitting committable (2026-09-23).
    err = vault_write(reply, note)
    if err:
        sys.exit(f"Vault push FAILED: {err}")
    days = (int(reply.get("expire_time", 0)) / 1000 - time.time()) / 86400
    print(f"Token saved and vaulted on {VAULT_BRANCH}. Access token valid {days:.1f} more days.")


def stored():
    """The vault first (always current); a legacy plaintext file only if the vault is unreachable."""
    reply = vault_read()
    if reply is None and TOKEN_FILE.exists():
        reply = json.loads(TOKEN_FILE.read_text())
    return reply


def refresh(reply, note):
    new = call("/auth/token/refresh", {"refresh_token": reply["refresh_token"]})
    err = error_of(new)
    if err or "access_token" not in new:
        sys.exit(f"Token refresh FAILED: {err or 'no access_token in reply'}. "
                 "If the refresh token expired, the owner approves again (docs/aliexpress-api.md).")
    save(new, note)
    return new


def token():
    t = L.cfg("ALIEXPRESS_ACCESS_TOKEN")
    if t:
        return t.strip()
    reply = stored()
    if not reply:
        sys.exit("No access token and no vault. Run --exchange first (see docs/aliexpress-api.md).")
    if int(reply.get("expire_time", 0)) / 1000 < time.time() + 86400:
        reply = refresh(reply, "auto-refresh on use")
    return reply["access_token"]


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


# A variant whose promo_limit is under this is a one-per-buyer price: repeat orders at it fail.
# Observed 2026-09-24 on the neck pillow 3256812778719351: offer_sale_price 5.94 against
# sku_price 66.09, buy_amount_limit_set_by_promotion "1", limit_strategy "create_order_fail".
# Organic prices read "999" or carry no field. docs/aliexpress-api.md has the record.
REPEAT_QTY = 5


def one_per_buyer(sku):
    """True when this variant's price cannot be bought again at that price."""
    return sku.get("promo_limit") is not None and sku["promo_limit"] < REPEAT_QTY


# ONE SUPPLIER READ A DAY, SHARED (owner, 2026-10-01: "do all 4", item 4). Every live read is
# stamped in read_dates.json; a later product() call reuses a read younger than FRESH_HOURS
# instead of asking AliExpress again. The daily supplier check (suppliers.py --live, which reads
# live) commits its reads and the stamps, so every session that day reads the same answer. Two
# callers always read live: suppliers.py (that is its job) and order_prep.py (money at order
# time), by passing max_age_hours=0. A transient failure (no 3-digit AliExpress code) is never
# stamped, so it is never reused.
READ_DATES = RAW_DIR / "read_dates.json"
FRESH_HOURS = 20
_DATES_LOCK = __import__("threading").Lock()


def _read_dates():
    try:
        return json.loads(READ_DATES.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def read_age_hours(pid):
    """Hours since this product was last read live, or None."""
    import datetime as _dt
    at = _read_dates().get(str(pid))
    if not at:
        return None
    return (_dt.datetime.now(_dt.timezone.utc) - _dt.datetime.fromisoformat(at)).total_seconds() / 3600


def product(pid, tok, max_age_hours=FRESH_HOURS):
    raw = RAW_DIR / f"{pid}.product.json"
    age = read_age_hours(pid)
    if max_age_hours and raw.exists() and age is not None and age < max_age_hours:
        try:
            return parse_product(pid, json.loads(raw.read_text()))
        except ValueError:
            pass   # an unreadable saved reply: read live instead
    reply = call("aliexpress.ds.product.get", {"product_id": pid, "ship_to_country": "US",
                                              "target_currency": "USD", "target_language": "en"},
                 session=tok)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    raw.write_text(json.dumps(reply, indent=1) + "\n")
    if "_http" in reply:   # not JSON from AliExpress at all: a failed read, never "no options"
        return None, f"HTTP {reply['_http']}: {str(reply.get('_text', ''))[:80]}"
    parsed = parse_product(pid, reply)
    # AliExpress's own answer (a product, or a business code such as 482) is stamped; a gateway
    # or network failure ("_http", "error_response") is not, so it is read again next time.
    if parsed[1] is None or ("_http" not in reply and "error_response" not in reply):
        import datetime as _dt
        with _DATES_LOCK:
            d = _read_dates()
            d[str(pid)] = _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")
            tmp = READ_DATES.with_suffix(".tmp")
            tmp.write_text(json.dumps(d, indent=1, sort_keys=True) + "\n", encoding="utf-8")
            tmp.replace(READ_DATES)
    return parsed


def parse_product(pid, reply):
    """(product dict, None) or (None, error) from one raw product.get reply."""
    err = error_of(reply)
    if err:
        return None, err
    skus = []
    for s in as_list(find(reply, "ae_item_sku_info_dtos")):
        props = {p.get("sku_property_name"): (p.get("property_value_definition_name")
                                              or p.get("sku_property_value"))
                 for p in as_list(s.get("ae_sku_property_dtos"))}
        ships = next((v for k, v in props.items() if k and "ship" in k.lower()), None)
        limit = str(s.get("buy_amount_limit_set_by_promotion") or "")
        # The option's OWN photo (scout.py, 2026-09-28): the cheap option was a different item
        # 3 times that day, and only its own photo shows it.
        image = next((p.get("sku_image") for p in as_list(s.get("ae_sku_property_dtos"))
                      if p.get("sku_image")), None)
        skus.append({"sku_id": s.get("sku_id"), "attr": s.get("sku_attr"),
                     "price": s.get("offer_sale_price") or s.get("sku_price"),
                     "list_price": s.get("sku_price"), "stock": s.get("sku_available_stock"),
                     "ships_from": ships, "props": props, "image": image,
                     "promo_limit": int(limit) if limit.isdigit() else None,
                     "limit_strategy": s.get("limit_strategy")})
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
            mark = (f" ONE-PER-BUYER PROMO (limit {s['promo_limit']}), not the standing price"
                    if one_per_buyer(s) else "")
            print(f"   ${s['price']}{mark} (list {s['list_price']}) stock {s['stock']} "
                  f"from {s['ships_from']}  {s['props']}")
            print(f"      delivery: {best}")
            s["freight"] = opts if not ferr else {"error": ferr}
        out.append(p)
    if set(pids) != set(SHORTLIST):   # a one-off --product read must not clobber the shortlist
        print("\nRaw replies in product data/ae_api/. An API price is a candidate cost; the cart is still authority.")
        return
    path = HERE / "product data" / "us_stock_reads.json"
    path.write_text(json.dumps({"read": time.strftime("%Y-%m-%d"), "products": out}, indent=1) + "\n")
    print(f"\nwrote {path.relative_to(HERE)}. Raw replies in product data/ae_api/. "
          "An API price is a candidate cost; the cart is still authority.")


def _code_sha(code):
    return hashlib.sha256(code.strip().encode()).hexdigest()[:16]


def exchange():
    """ALIEXPRESS_AUTH_CODE -> token, vaulted. Returns the reply, or None on failure."""
    code = (L.cfg("ALIEXPRESS_AUTH_CODE") or "").strip()
    if not code:
        return None
    reply = call("/auth/token/create", {"code": code})
    err = error_of(reply)
    if err or "access_token" not in reply:
        print(f"Token exchange failed: {err or 'no access_token in reply'}")
        return None
    reply["_code_sha"] = _code_sha(code)     # so a spent code in the environment is never retried
    save(reply, "exchange")
    print(f"Account: {reply.get('user_nick') or reply.get('account')}")
    return reply


def renew(force=False):
    """The routine's job. Observed 2026-09-23: a refresh returns a NEW 30-day access token AND a
    new refresh token, but refresh_token_valid_time does NOT move. Each owner approval therefore
    lasts at most 60 days, and only a fresh approval extends it. So: (1) consume a new
    ALIEXPRESS_AUTH_CODE if the owner saved one, (2) refresh when the access token runs low,
    (3) say plainly when the approval itself is about to end."""
    reply = stored()
    code = (L.cfg("ALIEXPRESS_AUTH_CODE") or "").strip()
    if code and (not reply or reply.get("_code_sha") != _code_sha(code)):
        print("New approval code found in the environment; exchanging it.")
        reply = exchange() or reply
    if not reply:
        sys.exit("OWNER ACTION: no AliExpress approval on file. Approve the app again and save the "
                 "code as ALIEXPRESS_AUTH_CODE (docs/aliexpress-api.md).")
    now = time.time()
    days = (int(reply.get("expire_time", 0)) / 1000 - now) / 86400
    approval = (int(reply.get("refresh_token_valid_time", 0)) / 1000 - now) / 86400
    if approval <= 0 and days <= 0:
        sys.exit("OWNER ACTION: the AliExpress approval has EXPIRED. Approve again and save the code "
                 "as ALIEXPRESS_AUTH_CODE (docs/aliexpress-api.md).")
    if (force or days < RENEW_DAYS) and approval > 0:
        reply = refresh(reply, "scheduled renew")
        days = (int(reply.get("expire_time", 0)) / 1000 - now) / 86400
    else:
        print(f"Access token valid {days:.1f} more days; no refresh needed (threshold {RENEW_DAYS}).")
    end = time.strftime("%Y-%m-%d", time.gmtime(int(reply.get("refresh_token_valid_time", 0)) / 1000))
    if approval < 14:
        print(f"OWNER ACTION: the AliExpress approval ends {end} ({approval:.0f} days). Approve the "
              "app again and save the new code as ALIEXPRESS_AUTH_CODE; the next run picks it up.")
    else:
        print(f"Approval good until {end} ({approval:.0f} days).")


def selftest():
    """Offline. The fixture is inline, not a saved raw reply, because a live read overwrites those."""
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    def sku(sid, price, limit=None):
        s = {"sku_id": sid, "offer_sale_price": price, "sku_price": "66.09", "sku_available_stock": 100,
             "ae_sku_property_dtos": {"ae_sku_property_d_t_o": [
                 {"sku_property_name": "Ships From", "sku_property_value": "United States"}]}}
        if limit is not None:
            s.update(buy_amount_limit_set_by_promotion=limit, limit_strategy="create_order_fail")
        return s

    reply = {"aliexpress_ds_product_get_response": {"rsp_code": 200, "result": {
        "ae_item_base_info_dto": {"subject": "fixture"},
        "ae_item_sku_info_dtos": {"ae_item_sku_info_d_t_o": [
            sku("promo", "5.94", "1"), sku("organic", "7.10", "999"), sku("plain", "7.20")]}}}}
    p, err = parse_product("fixture", reply)
    by = {s["sku_id"]: s for s in (p or {}).get("skus", [])}
    want("a clean reply parses", err is None and len(by) == 3)
    want("limit 1 reads as one-per-buyer", by.get("promo") and one_per_buyer(by["promo"]))
    want("its strategy is kept", by.get("promo", {}).get("limit_strategy") == "create_order_fail")
    want("limit 999 is a standing price", by.get("organic") and not one_per_buyer(by["organic"]))
    want("no limit field is a standing price", by.get("plain") and not one_per_buyer(by["plain"]))
    return ok


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
    elif a[0] == "--selftest":
        sys.exit(0 if selftest() else 1)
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
        if not exchange():
            sys.exit("Token exchange FAILED. An expired or already-used code looks like this; "
                     "approve again for a new one (--auth-url).")
    elif a[0] == "--vault":        # first-time seal: push the token this session already holds
        if not TOKEN_FILE.exists():
            sys.exit("No token file in this session to vault.")
        save(json.loads(TOKEN_FILE.read_text()), "sealed")
    elif a[0] == "--renew":        # what the scheduled routine runs
        renew("--force" in a)
    elif a[0] == "--product":
        read(a[1:])
    elif a[0] == "--shortlist":
        read(list(SHORTLIST))
    else:
        sys.exit(f"Unknown option {a[0]}. Run with --help.")


if __name__ == "__main__":
    main()
