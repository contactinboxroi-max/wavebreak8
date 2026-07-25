#!/usr/bin/env python3
"""marketing_scope_grant.py - owner-run helper to add sell.marketing to the eBay token
via the OAuth authorization-code flow, so the Marketing API works (volume pricing +
Promoted Listings management, which are otherwise 403 from this env).

WHY a new token: the refresh grant is frozen to the scopes consented at authorization
time. The current refresh token was consented for inventory + account + analytics only,
so it can NEVER mint a marketing token. Re-consenting to ALL FOUR scopes mints a new
refresh token that keeps the old three AND adds marketing (superset, nothing lost).

SECURITY: never prints the refresh/access token. The exchange step writes the new
refresh token straight into .env (env-scoped key) and prints only the granted scopes.

PREREQUISITE (owner, one-time, eBay Developer portal):
  Ensure the sell.marketing OAuth scope is enabled/entitled on the App ID keyset.
  Without it the consent screen rejects the scope. (Same gate analytics had.)

FLOW:
  1. python marketing_scope_grant.py url
       -> prints consent URL. Owner opens it, signs in as the SELLER account
          (wavebreak8), clicks Agree. eBay redirects to the RuName URL with ?code=...
  2. Owner copies the FULL `code` query param from that redirect URL.
  3. python marketing_scope_grant.py exchange "<code>"
       -> exchanges code for tokens, writes new refresh token to .env, prints scopes.

Codes are URL-encoded in the address bar and expire in ~5 min - exchange promptly.
"""
import argparse
import base64
import sys
import urllib.parse
from pathlib import Path

import list as L

# superset: keep the existing three, add sell.marketing.
SCOPES = [
    "https://api.ebay.com/oauth/api_scope/sell.inventory",
    "https://api.ebay.com/oauth/api_scope/sell.account",
    "https://api.ebay.com/oauth/api_scope/sell.analytics.readonly",
    "https://api.ebay.com/oauth/api_scope/sell.marketing",
]

AUTH_HOST = {
    "production": "https://auth.ebay.com",
    "sandbox": "https://auth.sandbox.ebay.com",
}


def refresh_key():
    return ("EBAY_PRODUCTION_REFRESH_TOKEN" if L.env_name() == "production"
            else "EBAY_REFRESH_TOKEN")


def cmd_url():
    app = L.cfg("EBAY_APP_ID", required=True)
    runame = L.cfg("EBAY_RUNAME", required=True)
    e = L.env_name()
    if e not in AUTH_HOST:
        sys.exit(f"EBAY_ENV must be production|sandbox, got {e}.")
    params = {
        "client_id": app,
        "response_type": "code",
        "redirect_uri": runame,   # eBay uses the RuName as redirect_uri in this flow
        "scope": " ".join(SCOPES),
        "prompt": "login",
    }
    url = f"{AUTH_HOST[e]}/oauth2/authorize?" + urllib.parse.urlencode(params)
    print(f"ENV {e}. Open this URL, sign in as the SELLER account (wavebreak8), click Agree:\n")
    print(url)
    print("\nAfter agreeing, eBay redirects to your RuName URL with ?code=... in the "
          "address bar. Copy the FULL code value, then run:")
    print('    python marketing_scope_grant.py exchange "<code>"')


def write_env_value(key, value):
    """Replace or append KEY=value in .env, preserving other lines. Never prints value."""
    p = Path(__file__).with_name(".env")
    lines = p.read_text(encoding="utf-8").splitlines()
    out, found = [], False
    for ln in lines:
        if ln.strip().startswith(f"{key}=") or ln.strip().startswith(f"{key} ="):
            out.append(f"{key}={value}")
            found = True
        else:
            out.append(ln)
    if not found:
        out.append(f"{key}={value}")
    p.write_text("\n".join(out) + "\n", encoding="utf-8")


def cmd_exchange(code):
    import requests
    app = L.cfg("EBAY_APP_ID", required=True)
    cert = L.cfg("EBAY_CERT_ID", required=True)
    runame = L.cfg("EBAY_RUNAME", required=True)
    code = urllib.parse.unquote(code)  # address-bar code is URL-encoded
    basic = base64.b64encode(f"{app}:{cert}".encode()).decode()
    r = requests.post(
        f"{L.base_url()}/identity/v1/oauth2/token",
        headers={"Authorization": f"Basic {basic}",
                 "Content-Type": "application/x-www-form-urlencoded"},
        data={"grant_type": "authorization_code", "code": code, "redirect_uri": runame},
        timeout=30,
    )
    if r.status_code != 200:
        # error bodies don't contain tokens; safe to show
        print(f"Exchange failed {r.status_code}: {r.text[:400]}")
        print("Common causes: code expired (>5 min), sell.marketing not enabled on the "
              "App ID keyset, or RuName mismatch.")
        sys.exit(1)
    j = r.json()
    rt = j.get("refresh_token")
    if not rt:
        print("No refresh_token in response - unexpected. NOT writing .env.")
        sys.exit(1)
    key = refresh_key()
    write_env_value(key, rt)
    print(f"OK. New refresh token written to .env [{key}].")
    print("Granted scopes:")
    for s in SCOPES:
        print("  " + s)
    print("\nVerify: python volume_pricing_apply.py   (dry-run should no longer 403)")


def main():
    ap = argparse.ArgumentParser(description="Grant sell.marketing (owner OAuth flow)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("url", help="print the consent URL")
    ex = sub.add_parser("exchange", help="exchange the returned code for a new refresh token")
    ex.add_argument("code", help="the code query param from the redirect URL")
    args = ap.parse_args()

    if args.cmd == "url":
        cmd_url()
    elif args.cmd == "exchange":
        cmd_exchange(args.code)


if __name__ == "__main__":
    main()
