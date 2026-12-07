#!/usr/bin/env python3
"""gsc.py - read-only Google Search Console numbers for wavebreak8.pages.dev (the gift page, goal 10).

Owner, 2026-11-01: a service account in the owner's Google Cloud project `wavebreak8-search`, added to
the Search Console property as a Restricted (view only) user. Its JSON key lives in the cloud
environment as GSC_SERVICE_ACCOUNT_B64 (base64, because the settings box breaks multi-line text; see
list._expand_b64), or as GSC_SERVICE_ACCOUNT_JSON in a local .env. Never in chat, never in git.

It reads, never writes: Google searches that showed the site (impressions), clicks and average position
by page and by query, and the sitemap's status. The token asks only for the read-only scope, and the
account's Restricted permission could not change anything even if asked.

    python gsc.py              # last 28 days by page, the top queries, the sitemap
    python gsc.py --days 7
    python gsc.py --selftest
    python gsc.py --brand      # the same for https://oldmanwinterco.pages.dev/ (the mask page)
    python gsc.py --up-again   # the same for upagaindogs.com, a Domain property (sc-domain:, added 2026-12-07)
    python gsc.py --up-again-old  # the old address https://upagaindogs.pages.dev/ (2026-12-06 to 2026-12-07)

Exit codes as goals.py: 0 read, 1 could not read.
"""
import base64
import datetime as dt
import json
import os
import sys
import time
import urllib.parse

import requests

SITE = "https://wavebreak8.pages.dev/"
if "--brand" in sys.argv:          # the mask page's own address (property added by the owner, 2026-11-29)
    SITE = "https://oldmanwinterco.pages.dev/"
elif "--up-again-old" in sys.argv:  # the Up Again page's first address (calendar up-again-search-console-owner, 2026-12-06)
    SITE = "https://upagaindogs.pages.dev/"
elif "--up-again" in sys.argv:     # the page's own domain since 2026-12-07 (calendar up-again-search-console-domain): a Domain
    SITE = "sc-domain:upagaindogs.com"  # property covers upagaindogs.com, www and any subdomain
SCOPE = "https://www.googleapis.com/auth/webmasters.readonly"
API = "https://www.googleapis.com/webmasters/v3/sites/" + urllib.parse.quote(SITE, safe="")


def key():
    """The service account key as a dict, from the environment or .env. Raises if absent."""
    env = dict(os.environ)
    try:
        from dotenv import dotenv_values
        env.update({k: v for k, v in dotenv_values(os.path.join(os.path.dirname(__file__), ".env")).items() if v})
    except ImportError:
        pass
    if env.get("GSC_SERVICE_ACCOUNT_JSON"):
        return json.loads(env["GSC_SERVICE_ACCOUNT_JSON"])
    if env.get("GSC_SERVICE_ACCOUNT_B64"):
        return json.loads(base64.b64decode(env["GSC_SERVICE_ACCOUNT_B64"].strip()))
    raise SystemExit("no GSC_SERVICE_ACCOUNT_B64 in the environment (owner sets it in the cloud environment's settings)")


def _b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def assertion(k, now):
    """A signed JWT asking Google for a read-only token (RS256, the service account's own key)."""
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import padding
    head = _b64(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
    body = _b64(json.dumps({"iss": k["client_email"], "scope": SCOPE, "aud": k["token_uri"],
                            "iat": now, "exp": now + 3600}).encode())
    pk = serialization.load_pem_private_key(k["private_key"].encode(), password=None)
    sig = pk.sign(f"{head}.{body}".encode(), padding.PKCS1v15(), hashes.SHA256())
    return f"{head}.{body}.{_b64(sig)}"


def token():
    k = key()
    r = requests.post(k["token_uri"], timeout=30, data={
        "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer", "assertion": assertion(k, int(time.time()))})
    r.raise_for_status()
    return r.json()["access_token"]


def query(tok, start, end, dims, limit=10):
    r = requests.post(f"{API}/searchAnalytics/query", headers={"Authorization": f"Bearer {tok}"}, timeout=30,
                      json={"startDate": str(start), "endDate": str(end), "dimensions": dims, "rowLimit": limit})
    r.raise_for_status()
    return r.json().get("rows", [])


def sitemaps(tok):
    r = requests.get(f"{API}/sitemaps", headers={"Authorization": f"Bearer {tok}"}, timeout=30)
    r.raise_for_status()
    return r.json().get("sitemap", [])


def line(row):
    return (f"{row['impressions']:>5} shown, {row['clicks']:>3} clicks, "
            f"average position {row['position']:.1f}  {' / '.join(row['keys'])}")


def main():
    if "--selftest" in sys.argv[1:]:
        return selftest()
    days = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 28
    end = dt.date.today()
    start = end - dt.timedelta(days=days)
    try:
        tok = token()
        pages, queries, maps = query(tok, start, end, ["page"]), query(tok, start, end, ["query"]), sitemaps(tok)
    except (Exception, SystemExit) as e:
        print(f"GOOGLE SEARCH  could not read ({type(e).__name__}: {str(e)[:120]})")
        return 1
    print(f"GOOGLE SEARCH  {SITE}, {start} to {end} (Google's numbers run about 2 days behind)")
    print("  By page:" if pages else "  No searches showed the site in this window yet.")
    for r in pages:
        print("   ", line(r))
    if queries:
        print("  Top searches:")
        for r in queries:
            print("   ", line(r))
    for m in maps:
        print(f"  Sitemap {m['path']}: last read {m.get('lastDownloaded', 'not yet')}, "
              f"{m.get('errors', 0)} errors, {m.get('warnings', 0)} warnings")
    return 0


def selftest():
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import rsa, padding
    from cryptography.hazmat.primitives import hashes
    pk = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = pk.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                           serialization.NoEncryption()).decode()
    k = {"client_email": "r@x.iam.gserviceaccount.com", "private_key": pem, "token_uri": "https://oauth2.googleapis.com/token"}
    jwt = assertion(k, 1_800_000_000)
    head, body, sig = jwt.split(".")
    pad = lambda s: s + "=" * (-len(s) % 4)
    claims = json.loads(base64.urlsafe_b64decode(pad(body)))
    ok = claims["scope"] == SCOPE and claims["exp"] - claims["iat"] == 3600
    try:
        pk.public_key().verify(base64.urlsafe_b64decode(pad(sig)), f"{head}.{body}".encode(),
                               padding.PKCS1v15(), hashes.SHA256())
    except Exception:
        ok = False
    print(f"  the token request is signed and asks only for read access {'OK' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
