#!/usr/bin/env python3
"""oauth.py - do the eBay OAuth authorization-code flow with OUR keyset.

Why this exists: the Developer portal "Get a User Token" tool binds the token to
whichever keyset the tool picks, which can differ from EBAY_APP_ID/EBAY_CERT_ID in
.env -> the refresh token then fails to redeem with
  invalid_grant: "issued to another client".
Running the flow ourselves guarantees the token is issued to the exact client_id
(App ID) we later redeem with.

Two steps:
  1) python oauth.py url
        Prints a consent URL. Open it, sign in as the SANDBOX SELLER test user,
        click Agree. Browser redirects to your RuName's accept URL with ?code=...
        Copy the whole redirected URL from the address bar (or just the code).
  2) python oauth.py exchange "<pasted code OR full redirect URL>"
        Swaps the code for a refresh token and writes it into .env in place.
        Prints lengths only, never the secret.

Sandbox only unless EBAY_ENV=production. Secrets stay in .env.
"""

import os
import sys
import base64
from pathlib import Path
from urllib.parse import quote, urlparse, parse_qs, unquote

from dotenv import dotenv_values

import list as L

ENV_PATH = Path(__file__).with_name(".env")
# Same layering as list.py: process environment first, .env on top where it
# sets a non-empty value. A cloud session has no .env at all, so without the
# environment fallback the consent flow could not even read the App ID.
# NOTE: `exchange` still WRITES the new refresh token into .env. If the
# credentials came from environment variables rather than a file, that write
# is not what the next session will read, so update the environment variable
# too. It prints a reminder to that effect.
CFG = {k: v for k, v in os.environ.items()}
CFG.update({k: v for k, v in dotenv_values(ENV_PATH).items() if v not in (None, "")})
# EBAY_*_B64 support, via list.py's helper rather than a second copy. This file is the
# ROTATION tool, so it is exactly the script you reach for when a token needs replacing,
# and it could not read a _B64 token until now. Divergence here would be worse than in
# most places: oauth.py deciding a token is missing while every other script sees it is
# how you end up minting a replacement for a credential that was fine.
L._expand_b64(CFG)

AUTH_HOSTS = {
    "sandbox":    "https://auth.sandbox.ebay.com",
    "production": "https://auth.ebay.com",
}
API_HOSTS = {
    "sandbox":    "https://api.sandbox.ebay.com",
    "production": "https://api.ebay.com",
}
# sell.inventory -> create/publish listings; sell.account -> create business policies
# ALL scopes this project uses. Keep this list COMPLETE: a consent URL grants
# exactly what it asks for, so re-consenting with a short list silently
# DOWNGRADES the refresh token and breaks the scripts that need the missing
# scopes. sell.marketing and sell.analytics.readonly were granted later via
# marketing_scope_grant.py / analytics_scope_grant.py and were missing here
# until 2026-08-04; a rotation done against the old list would have killed
# promoted_apply.py, volume_pricing_apply.py and analytics_report.py at once.
# Adding a scope anywhere else in this repo means adding it here too.
SCOPES = [
    "https://api.ebay.com/oauth/api_scope/sell.inventory",
    "https://api.ebay.com/oauth/api_scope/sell.account",
    "https://api.ebay.com/oauth/api_scope/sell.marketing",
    "https://api.ebay.com/oauth/api_scope/sell.analytics.readonly",
]


def env_name():
    e = (CFG.get("EBAY_ENV") or "sandbox").strip().lower()
    if e not in AUTH_HOSTS:
        sys.exit(f"EBAY_ENV must be sandbox|production, got '{e}'")
    return e


def cfg(key, required=True):
    # Env-scoped: EBAY_PRODUCTION_<x> overrides EBAY_<x> when env=production.
    v = ""
    if key.startswith("EBAY_") and key != "EBAY_ENV":
        scoped = f"EBAY_{env_name().upper()}_{key[len('EBAY_'):]}"
        v = (CFG.get(scoped) or "").strip()
    if not v:
        v = (CFG.get(key) or "").strip()
    if not v and required:
        sys.exit(f"Missing {key} in .env")
    return v


def build_url():
    e = env_name()
    app = cfg("EBAY_APP_ID")
    runame = cfg("EBAY_RUNAME")
    scope = quote(" ".join(SCOPES))
    return (f"{AUTH_HOSTS[e]}/oauth2/authorize"
            f"?client_id={quote(app)}"
            f"&redirect_uri={quote(runame)}"
            f"&response_type=code"
            f"&scope={scope}")


def extract_code(arg):
    """Accept a bare code or a full redirect URL and return the decoded code."""
    if arg.startswith("http"):
        qs = parse_qs(urlparse(arg).query)
        code = (qs.get("code") or [None])[0]
        if not code:
            sys.exit("No ?code= found in that URL.")
        return code
    # bare code from address bar is URL-encoded; decode once
    return unquote(arg)


def refresh_key():
    # Prod writes to EBAY_PRODUCTION_REFRESH_TOKEN; sandbox keeps plain key.
    return ("EBAY_PRODUCTION_REFRESH_TOKEN" if env_name() == "production"
            else "EBAY_REFRESH_TOKEN")


def write_refresh_token(token):
    """Replace the env-appropriate refresh-token line in .env, preserving the rest.

    Returns True if it wrote a file. In a cloud session there is no .env (it is
    gitignored and the container is a fresh clone), so there is nothing to
    write and the caller must tell the owner to update the environment
    variable instead. Crashing here would strand a freshly minted token.
    """
    key = refresh_key()
    if not ENV_PATH.exists():
        return False
    lines = ENV_PATH.read_text(encoding="utf-8").splitlines()
    out, done = [], False
    for ln in lines:
        if ln.startswith(key + "="):
            out.append(f"{key}={token}")
            done = True
        else:
            out.append(ln)
    if not done:
        out.append(f"{key}={token}")
    ENV_PATH.write_text("\n".join(out) + "\n", encoding="utf-8")
    return True


def exchange(code):
    import requests
    e = env_name()
    app = cfg("EBAY_APP_ID")
    cert = cfg("EBAY_CERT_ID")
    runame = cfg("EBAY_RUNAME")
    basic = base64.b64encode(f"{app}:{cert}".encode()).decode()
    r = requests.post(
        f"{API_HOSTS[e]}/identity/v1/oauth2/token",
        headers={"Authorization": f"Basic {basic}",
                 "Content-Type": "application/x-www-form-urlencoded"},
        data={"grant_type": "authorization_code",
              "code": code,
              "redirect_uri": runame},
        timeout=30,
    )
    if r.status_code != 200:
        sys.exit(f"Exchange failed {r.status_code}: {r.text}")
    body = r.json()
    refresh = body.get("refresh_token")
    access = body.get("access_token")
    if not refresh:
        sys.exit(f"No refresh_token in response: {list(body)}")
    wrote = write_refresh_token(refresh)
    if wrote:
        print(f"OK. refresh_token len={len(refresh)} written to .env")
        print(f"    If this machine ALSO gets credentials from environment")
        print(f"    variables, update {refresh_key()} there too, or the next")
        print(f"    session will keep redeeming the old token.")
    else:
        # No .env to write. Printing the token would put it in the session
        # transcript, which is exactly what a rotation is meant to get away
        # from, so write it somewhere only the owner reads.
        out = Path(__file__).with_name(".refresh_token.new")
        out.write_text(refresh + "\n", encoding="utf-8")
        try:
            out.chmod(0o600)
        except OSError:
            pass
        print(f"OK. refresh_token len={len(refresh)} (no .env on this machine)")
        print(f"    Written to {out.name} (gitignored, mode 600), NOT printed here.")
        print(f"    Copy it into the {refresh_key()} environment variable,")
        print(f"    then delete that file. It is NOT read automatically.")
    print(f"    access_token len={len(access or '')} (valid ~{body.get('expires_in')}s)")
    print(f"    refresh valid ~{body.get('refresh_token_expires_in')}s")

    # RECORD THE MINT DATE. This is the ONLY moment it can be captured: a later refresh
    # grant does NOT return refresh_token_expires_in (measured against production
    # 2026-08-20), so a token's remaining life is unrecoverable once this call is over.
    # Without this write, cred_health.py can only ever report UNKNOWN, and the system's
    # single total-stop failure stays invisible until the day it happens.
    # This is CLAUDE.md's own rule applied to a credential: name the writer and the
    # checker. oauth.py writes. cred_health.py checks. autonomy.preflight surfaces it.
    try:
        import cred_health
        rec = cred_health.record_mint(
            note=f"Minted by oauth.py. eBay reported refresh_token_expires_in="
                 f"{body.get('refresh_token_expires_in')}s at mint time.")
        print(f"    mint date recorded: expires {rec['expires_on']} "
              f"(cred_health.py watches it)")
    except Exception as e:
        print(f"    WARN could not record the mint date ({type(e).__name__}: {e}). "
              f"Run `python cred_health.py --record {__import__('datetime').date.today()}` "
              f"by hand, or expiry monitoring stays blind.")


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("url", "exchange"):
        sys.exit("Usage: python oauth.py url  |  python oauth.py exchange \"<code or redirect URL>\"")
    if sys.argv[1] == "url":
        who = "your REAL eBay seller account" if env_name() == "production" else "the SANDBOX SELLER test user"
        print(f"ENV {env_name()}")
        print(f"Open this, sign in as {who}, click Agree:\n")
        print(build_url())
        print("\nThen copy the redirected address-bar URL and run:")
        print('  python oauth.py exchange "<paste that URL>"')
    else:
        if len(sys.argv) < 3:
            sys.exit('Pass the code: python oauth.py exchange "<code or redirect URL>"')
        exchange(extract_code(sys.argv[2]))


if __name__ == "__main__":
    main()
