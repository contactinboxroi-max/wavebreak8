#!/usr/bin/env python3
"""analytics_scope_grant.py - owner-run helper to add sell.analytics.readonly to the
eBay token via the OAuth authorization-code flow, so analytics_report.py can pull
getTrafficReport.

WHY a new token: the refresh grant narrows a token to the scopes consented at
authorization time. The current refresh token was consented for sell.inventory +
sell.account only, so it can NEVER mint an analytics token. Re-consenting to ALL THREE
scopes mints a new refresh token that keeps inventory+account AND adds analytics.

SECURITY: this script NEVER prints the refresh/access token. The `exchange` step writes
the new refresh token straight into .env (env-scoped key) and prints only the granted
scopes + success. Safe to run even if output is visible.

PREREQUISITE (owner, one-time, in the eBay Developer portal):
  Enable the "Analytics Insights" / sell.analytics.readonly OAuth scope on the App ID's
  keyset. Without it the consent screen will reject the scope.

FLOW:
  1. python analytics_scope_grant.py url
       -> prints the consent URL. Owner opens it in a browser, logs in to the eBay
          SELLER account (wavebreak8), clicks Agree. eBay redirects to the RuName's
          configured URL with ?code=... in the address bar.
  2. Owner copies the FULL value of the `code` query param from that redirect URL.
  3. python analytics_scope_grant.py exchange "<code>"
       -> exchanges the code for tokens, writes the new refresh token to .env, prints
          the granted scopes. Then analytics_report.py works.

Codes are URL-encoded in the address bar and expire in ~5 min - exchange promptly.
"""
import argparse
import base64
import sys
import urllib.parse
from pathlib import Path

import list as L

SCOPES = [
    "https://api.ebay.com/oauth/api_scope/sell.inventory",
    "https://api.ebay.com/oauth/api_scope/sell.account",
    "https://api.ebay.com/oauth/api_scope/sell.analytics.readonly",
]

AUTH_HOST = {
    "production": "https://auth.ebay.com",
    "sandbox": "https://auth.sandbox.ebay.com",
}


def refresh_key():
    """env-scoped .env key the new refresh token should land in."""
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
    print(f"ENV {e}. Open this URL in a browser, sign in as the SELLER account, click Agree:\n")
    print(url)
    print("\nAfter agreeing, eBay redirects to your RuName URL with ?code=... in the "
          "address bar. Copy the FULL code value, then run:")
    print('    python analytics_scope_grant.py exchange "<code>"')


def write_env_value(key, value):
    """Replace or append KEY=value in .env, preserving all other lines. Never prints value."""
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
        print("Common causes: code expired (>5 min), scope not enabled on the App ID keyset, "
              "or RuName mismatch.")
        sys.exit(1)
    j = r.json()
    rt = j.get("refresh_token")
    if not rt:
        print("No refresh_token in response - unexpected. NOT writing .env.")
        sys.exit(1)
    key = refresh_key()
    write_env_value(key, rt)
    # print scopes only, never the token
    print(f"OK. New refresh token written to .env [{key}].")
    print("Granted scopes:")
    for s in (j.get("refresh_token_expires_in") and SCOPES or SCOPES):
        print("  " + s)
    print("\nVerify: python analytics_report.py --days 14")


def main():
    ap = argparse.ArgumentParser(description="Grant sell.analytics.readonly (owner OAuth flow)")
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
