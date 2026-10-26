#!/usr/bin/env python3
"""etsy.py - the Wavebreak8 Etsy shop, read from Etsy's own API.

The API key alone (`ETSY_API_KEY:ETSY_SHARED_SECRET` in one `x-api-key` header, which is what
Etsy's own authentication page states) is enough for everything public: the shop row, its
listings, and each listing's views and favorites. Receipts (what each order actually paid) and
publishing need an OAuth token, which needs ONE authorisation by the owner:

    python etsy.py auth            # print the one-time authorisation link
    python etsy.py finish <code>   # exchange the code, save the refresh token to .env

    python etsy.py shop            # the shop row (sales, live listings, reviews)
    python etsy.py sales           # lifetime sales count only

READ-ONLY. Nothing here publishes, edits, deletes or spends. The access token lasts 1 hour and
the refresh token 90 days (Etsy's authentication page, read 2026-10-24), so a weekly read keeps
it alive; if it lapses the owner runs `auth` once more.
"""
import base64
import hashlib
import json
import os
import secrets
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
ENV_FILE = HERE / ".env"
API = "https://openapi.etsy.com"
TOKEN_URL = API + "/v3/public/oauth/token"
AUTH_URL = "https://www.etsy.com/oauth/connect"
SHOP_NAME = "Wavebreak8"
SHOP_ID = 43941801
REDIRECT_URI = "https://wavebreak8.pages.dev/etsy-callback"
SCOPES = "transactions_r listings_r listings_w listings_d"
PENDING = Path(tempfile.gettempdir()) / "wavebreak8_etsy_pending.json"


def cfg(name, default=""):
    """os.environ with .env layered on top, blank entries skipped (docs/environments.md)."""
    vals = dict(os.environ)
    try:
        from dotenv import dotenv_values
        for k, v in dotenv_values(ENV_FILE).items():
            if v and v.strip():
                vals[k] = v.strip()
    except Exception:
        pass
    return (vals.get(name) or "").strip() or default


def api(path, params=None, token=None):
    url = API + path + ("?" + urllib.parse.urlencode(params) if params else "")
    headers = {"x-api-key": f"{cfg('ETSY_API_KEY')}:{cfg('ETSY_SHARED_SECRET')}"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def shop():
    rows = api("/v3/application/shops", {"shop_name": SHOP_NAME}).get("results") or []
    if not rows:
        sys.exit(f"No Etsy shop named {SHOP_NAME}.")
    return rows[0]


def sold_count():
    return int(shop().get("transaction_sold_count") or 0)


def listing_reads(listing_id):
    """(views, favorites) for one listing. Public, so no OAuth token needed."""
    row = api(f"/v3/application/listings/{listing_id}")
    return int(row.get("views") or 0), int(row.get("num_favorers") or 0)


def auth_link():
    verifier = secrets.token_urlsafe(48)
    challenge = base64.urlsafe_b64encode(
        hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    state = secrets.token_urlsafe(16)
    PENDING.write_text(json.dumps({"verifier": verifier, "state": state, "at": time.time()}),
                       encoding="utf-8")
    return AUTH_URL + "?" + urllib.parse.urlencode({
        "response_type": "code", "client_id": cfg("ETSY_API_KEY"),
        "redirect_uri": REDIRECT_URI, "scope": SCOPES, "state": state,
        "code_challenge": challenge, "code_challenge_method": "S256"})


def _save_env(name, value):
    lines = ENV_FILE.read_text(encoding="utf-8").splitlines() if ENV_FILE.exists() else []
    out, hit = [], False
    for line in lines:
        if line.strip().startswith(name + "="):
            out.append(f"{name}={value}")
            hit = True
        else:
            out.append(line)
    if not hit:
        out.append(f"{name}={value}")
    ENV_FILE.write_text("\n".join(out) + "\n", encoding="utf-8")


def _post_token(fields):
    req = urllib.request.Request(
        TOKEN_URL, data=urllib.parse.urlencode(fields).encode(),
        headers={"Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def finish(code):
    pend = json.loads(PENDING.read_text(encoding="utf-8"))
    tok = _post_token({"grant_type": "authorization_code", "client_id": cfg("ETSY_API_KEY"),
                       "redirect_uri": REDIRECT_URI, "code": code.strip(),
                       "code_verifier": pend["verifier"]})
    refresh = (tok.get("refresh_token") or "").strip()
    if not refresh:
        sys.exit("Etsy answered without a refresh token; nothing saved.")
    _save_env("ETSY_REFRESH_TOKEN", refresh)
    PENDING.unlink(missing_ok=True)
    print(f"OAuth saved to .env: refresh token {len(refresh)} chars, not printed. "
          f"Scope granted: {tok.get('scope')}. Access token life: {tok.get('expires_in')} s.")


def access_token():
    refresh = cfg("ETSY_REFRESH_TOKEN")
    if not refresh:
        sys.exit("No ETSY_REFRESH_TOKEN in .env. Run: python etsy.py auth")
    return _post_token({"grant_type": "refresh_token", "client_id": cfg("ETSY_API_KEY"),
                        "refresh_token": refresh})["access_token"]


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "shop"
    if cmd == "shop":
        s = shop()
        print(json.dumps({k: s.get(k) for k in (
            "shop_id", "shop_name", "transaction_sold_count", "listing_active_count",
            "digital_listing_count", "review_count", "review_average", "currency_code", "url")},
            indent=1))
    elif cmd == "sales":
        print(sold_count())
    elif cmd == "auth":
        print(auth_link())
    elif cmd == "finish":
        if len(argv) < 3:
            sys.exit("Usage: python etsy.py finish <code>")
        finish(argv[2])
    else:
        sys.exit(f"Unknown command {cmd!r}. Use shop, sales, auth or finish.")


if __name__ == "__main__":
    main(sys.argv)
