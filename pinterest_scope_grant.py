#!/usr/bin/env python3
"""pinterest_scope_grant.py - owner-run helper to get a Pinterest token that can WRITE.

WHY THIS EXISTS. The token in .env authenticates and READS fine, and it CANNOT WRITE. Measured
2026-09-17 on app 1594926 ("Wavebreak8 Marketing1"): the "Generate Access Tokens" button on the
app page mints a TRIAL token carrying pins:read, boards:read, user_accounts:read, ads:read and
catalogs:read. There is NO pins:write in it. A POST to /v5/pins answers **401**, not 403, with
body `Missing: ['boards:write', 'pins:write']`. READ THE BODY, NOT THE STATUS CODE: 401 normally
means a bad credential, and here it means an insufficient scope. Re-pasting the token cannot fix
a 401 that is really a scope refusal.

WHAT THIS SCRIPT CAN AND CANNOT DO, STATED PLAINLY BECAUSE IT IS THE WHOLE POINT:
  - It CAN run the OAuth authorization-code flow and mint a token that carries whatever scopes
    the app is ENTITLED to.
  - It CANNOT grant an entitlement. Scopes come from Pinterest app review, not from the client.
    If trial tier excludes pins:write, an OAuth token from the same app will exclude it too.
  - So this is a CHEAP TEST of one open question: does an OAuth token from this app carry
    pins:write where the generated token did not? Nobody here knows, and one run answers it.
  - If it fails, the fix is "Upgrade access" on app 1594926 in the Pinterest developer portal.
    (The Playwright UI fallback is PARKED as of 2026-09-26: Pinterest's developer guidelines
    prohibit automated browsing outside the API. See docs/marketing/growth_sop.md.)

PREREQUISITE (owner, one-time, Pinterest developer portal):
  1. App 1594926 must have a redirect URI configured. Pinterest requires an EXACT match.
     A localhost URI is accepted for testing, e.g. http://localhost:8080/callback
  2. Put the app id and secret in .env as PINTEREST_APP_ID and PINTEREST_APP_SECRET.
     NEVER paste either in chat.

FLOW:
  1. python pinterest_scope_grant.py url
       -> prints the consent URL. Owner opens it, signs in as the wavebreak8 business account,
          clicks Give access. Pinterest redirects to the redirect URI with ?code=...
  2. Owner copies the FULL `code` query param from that redirect URL.
  3. python pinterest_scope_grant.py exchange "<code>"
       -> exchanges the code for a token, writes it to .env, prints the GRANTED SCOPES.
          The granted-scope line is the answer to the whole question: if pins:write is absent,
          the app is not entitled and no amount of re-running changes that.

  OPTIONAL, and it is the Playwright half: --auto drives the consent page in a browser and
  captures the code without the owner copying anything. It still needs the owner to sign in
  and click Give access, because that is a human consent step and must stay one.
      python pinterest_scope_grant.py url --auto

Codes expire in about 5 minutes. Exchange promptly.
  SANDBOX (trial-tier testing, added 2026-09-26): add --sandbox to url or exchange. The consent
  page is the same; the code is exchanged against the SANDBOX token endpoint and the token is
  stored as PINTEREST_SANDBOX_ACCESS_TOKEN. Production and Sandbox tokens are NOT
  interchangeable: a production token answers 401 on api-sandbox.pinterest.com and vice versa.
      python pinterest_scope_grant.py url --serve --sandbox
NO em dashes anywhere (project rule).
"""
import argparse
import base64
import sys
import time
import urllib.parse
from pathlib import Path

import list as L

# The scopes we need. pins:write creates pins; boards:write creates the two missing boards.
SCOPES = ["pins:write", "boards:write", "pins:read", "boards:read", "user_accounts:read"]

AUTH_URL = "https://www.pinterest.com/oauth/"
TOKEN_URL = "https://api.pinterest.com/v5/oauth/token"
SANDBOX_TOKEN_URL = "https://api-sandbox.pinterest.com/v5/oauth/token"

# Persistent browser profile so the Pinterest login survives between runs. Gitignored with the
# rest of product data. Deleting it just means signing in again.
PROFILE = Path(__file__).with_name("product data") / "pinterest_profile"


def app_creds():
    app_id = L.cfg("PINTEREST_APP_ID")
    secret = L.cfg("PINTEREST_APP_SECRET")
    if not app_id or not secret:
        sys.exit(
            "Missing PINTEREST_APP_ID and/or PINTEREST_APP_SECRET in .env.\n"
            "Get both from the app page (My apps > app 1594926 > Configure) and add them to\n"
            ".env. NEVER paste them in chat. Then re-run."
        )
    return app_id, secret


def redirect_uri():
    uri = L.cfg("PINTEREST_REDIRECT_URI")
    if not uri:
        sys.exit(
            "Missing PINTEREST_REDIRECT_URI in .env.\n"
            "It must EXACTLY match a redirect URI configured on the app, e.g.\n"
            "  PINTEREST_REDIRECT_URI=http://localhost:8080/callback\n"
            "Pinterest rejects a mismatch with no useful detail, so copy it from the app page."
        )
    return uri


def consent_url():
    app_id, _ = app_creds()
    params = {
        "response_type": "code",
        "client_id": app_id,
        "redirect_uri": redirect_uri(),
        "scope": ",".join(SCOPES),
        "state": "wavebreak8",
    }
    return AUTH_URL + "?" + urllib.parse.urlencode(params)


def cmd_url(auto, serve, sandbox=False):
    url = consent_url()
    if serve:
        serve_and_capture(url, sandbox)
        return
    print("Open this URL, sign in as the wavebreak8 BUSINESS account, click Give access:\n")
    print(url)
    print("\nRequested scopes: " + ", ".join(SCOPES))
    if auto:
        code = auto_consent(url)
        if code:
            print(f"\nCaptured code automatically. Exchanging now.")
            cmd_exchange(code, sandbox)
            return
        print("\nAutomatic capture did not get a code. Falling back to manual.")
    # WARN LOUDLY, because this is the exact trap that was hit on 2026-09-19: running plain
    # `url` prints a consent link whose redirect points at localhost, but NOTHING is listening
    # on that port, so the browser lands on ERR_CONNECTION_REFUSED and it reads like the
    # authorization failed. It did not fail. The code IS in the address bar of that error page,
    # and the redirect_uri on the app is fine. Adding --serve avoids the whole thing, so say so
    # rather than letting the owner discover it from an error page.
    print("\nNOTE: with no --serve flag nothing is listening on the redirect port, so the")
    print("browser will land on a 'cannot reach this site' error. That is NOT a failure:")
    print("the ?code= value is still in the address bar of that page. Either copy it from")
    print("there, or re-run with --serve to have the code captured automatically:")
    print("    python pinterest_scope_grant.py url --serve")
    print("\nAfter giving access, Pinterest redirects to your redirect URI with ?code=... in the")
    print("address bar. Copy the FULL code value, then run:")
    print('    python pinterest_scope_grant.py exchange "<code>"')


def serve_and_capture(url, sandbox=False):
    """Open the consent URL in the OWNER'S OWN browser and catch the redirect locally.

    WHY THIS IS THE PREFERRED PATH, after the Playwright version failed:
      - Playwright runs a SEPARATE browser profile, so it is signed out of Pinterest. The owner
        then has to sign in inside a fresh window, which is where the login wall and the
        "not secure" confusion happened.
      - The owner's own browser is ALREADY signed in, so there is no sign-in step at all.
      - A local server makes the callback page actually LOAD, so the owner sees a clear "done"
        page instead of a "can't reach this site" error, which is what looked like a failure.

    THE "NOT SECURE" WARNING IS EXPECTED AND HARMLESS. The callback is plain http on localhost,
    so the browser labels it not secure. Nothing sensitive travels over it: the code in the URL
    is short-lived, single-use, and is exchanged with the app secret over HTTPS.
    """
    import http.server
    import threading
    import urllib.parse
    import webbrowser

    redir = redirect_uri()
    parsed = urllib.parse.urlparse(redir)
    port = parsed.port or 8080
    path = parsed.path or "/callback"
    result = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.urlparse(self.path).query
            params = urllib.parse.parse_qs(q)
            code = params.get("code", [None])[0]
            err = params.get("error", [None])[0]
            if code:
                result["code"] = code
                body = (b"<h2>Authorized.</h2><p>You can close this tab and go back to the "
                        b"terminal.</p>")
            else:
                result["error"] = err or "no code returned"
                body = (f"<h2>No code returned.</h2><p>{err or 'unknown'}</p>").encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):  # keep the terminal quiet
            pass

    try:
        srv = http.server.HTTPServer(("127.0.0.1", port), Handler)
    except OSError as e:
        sys.exit(f"Port {port} is in use ({e}). Close whatever holds it, or change "
                 f"PINTEREST_REDIRECT_URI and the app's redirect URI to a free port.")

    t = threading.Thread(target=srv.handle_request, daemon=True)
    t.start()
    print("Opening your browser to the consent page. Click Give access.\n")
    print(f"(waiting for the redirect to {redir} on port {port})")
    print("The page that loads will say the connection is NOT SECURE. That is expected:")
    print("it is a local http page, nothing sensitive travels over it, and you can close it.\n")
    webbrowser.open(url)
    t.join(timeout=300)
    srv.server_close()

    if "code" in result:
        print("Got the authorization code. Exchanging it now.\n")
        cmd_exchange(result["code"], sandbox)
    else:
        print(f"No code captured ({result.get('error', 'timed out')}).")
        print("If the browser showed an error about redirect_uri, then the URI configured on the")
        print("app does not match PINTEREST_REDIRECT_URI exactly. Fix it on the app's Configure")
        print("tab, then re-run. Otherwise run the script with no flags for the manual flow.")


def auto_consent(url):
    """Drive the consent page with Playwright and capture the code from the redirect.

    WHAT THIS DOES NOT DO: it does not grant anything. It clicks through a page the owner would
    otherwise click through by hand. The sign-in and the Give access click are still the owner's,
    because consent is a human step.

    Uses a PERSISTENT profile so the Pinterest login survives between runs. Without it every run
    starts signed out, and Pinterest's sign-in wall plus a possible captcha makes the 2 minute
    window tight. With it, run 1 signs in and later runs go straight to consent.

    Returns the code, or None if it could not be captured (the caller falls back to manual).
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright not installed, so --auto is unavailable. Use the manual flow.")
        return None
    redir = redirect_uri()
    PROFILE.mkdir(parents=True, exist_ok=True)
    print(f"\nOpening a browser. Sign in to Pinterest if prompted, then click Give access.")
    print(f"(login is remembered in {PROFILE}, so this is only needed once)")
    try:
        with sync_playwright() as p:
            ctx = p.chromium.launch_persistent_context(str(PROFILE), headless=False)
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.goto(url, wait_until="domcontentloaded")
            # The redirect carries ?code=...; wait for the URL to leave the consent page.
            # 300s, because a first-time sign-in plus a captcha can easily exceed 2 minutes.
            for _ in range(300):
                page.wait_for_timeout(1000)
                cur = page.url
                if cur.startswith(redir) or "code=" in cur:
                    q = urllib.parse.urlparse(cur).query
                    code = urllib.parse.parse_qs(q).get("code", [None])[0]
                    ctx.close()
                    return code
            ctx.close()
    except Exception as e:  # noqa: BLE001 - any browser failure falls back to manual
        print(f"Browser automation failed ({type(e).__name__}: {e}). Use the manual flow.")
        return None
    return None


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


def cmd_exchange(code, sandbox=False):
    import requests
    app_id, secret = app_creds()
    code = urllib.parse.unquote(code)  # address-bar code is URL-encoded
    basic = base64.b64encode(f"{app_id}:{secret}".encode()).decode()
    r = requests.post(
        SANDBOX_TOKEN_URL if sandbox else TOKEN_URL,
        headers={"Authorization": f"Basic {basic}",
                 "Content-Type": "application/x-www-form-urlencoded"},
        data={"grant_type": "authorization_code", "code": code,
              "redirect_uri": redirect_uri()},
        timeout=30,
    )
    if r.status_code != 200:
        # error bodies do not contain tokens; safe to show
        print(f"Exchange failed {r.status_code}: {r.text[:400]}")
        print("Common causes: code expired (>5 min), redirect_uri mismatch, or the app is not\n"
              "entitled to the requested scopes. A scope refusal here means the app needs\n"
              "'Upgrade access' in the Pinterest developer portal.")
        sys.exit(1)
    j = r.json()
    tok = j.get("access_token")
    if not tok:
        print("No access_token in response - unexpected. NOT writing .env.")
        sys.exit(1)
    if sandbox:
        write_env_value("PINTEREST_SANDBOX_ACCESS_TOKEN", tok)
        if j.get("refresh_token"):
            write_env_value("PINTEREST_SANDBOX_REFRESH_TOKEN", j["refresh_token"])
        if j.get("expires_in"):
            write_env_value("PINTEREST_SANDBOX_TOKEN_EXPIRES_AT",
                            str(int(time.time() + int(j["expires_in"]))))
    else:
        write_env_value("PINTEREST_ACCESS_TOKEN", tok)
        if j.get("refresh_token"):
            write_env_value("PINTEREST_REFRESH_TOKEN", j["refresh_token"])
        if j.get("expires_in"):
            # Record the absolute expiry so pinterest_auth can refresh BEFORE it lapses. Without
            # this the channel would die silently 30 days later, which is the whole reason
            # pinterest_auth exists.
            write_env_value("PINTEREST_TOKEN_EXPIRES_AT",
                            str(int(time.time() + int(j["expires_in"]))))
    granted = j.get("scope", "")
    print("OK. New SANDBOX access token written to .env [PINTEREST_SANDBOX_ACCESS_TOKEN]."
          if sandbox else
          "OK. New access token written to .env [PINTEREST_ACCESS_TOKEN].")
    print(f"GRANTED SCOPES: {granted}")
    missing = [s for s in ("pins:write", "boards:write") if s not in granted]
    if missing:
        print(f"\nNOT GRANTED: {', '.join(missing)}")
        print("So this app is not entitled to write. The fix is 'Upgrade access' on the app.")
        print("(The Playwright UI fallback is PARKED: Pinterest's developer guidelines prohibit")
        print("automated browsing outside the API. See docs/marketing/growth_sop.md.)")
    elif sandbox:
        print("\nSandbox write scopes are GRANTED. Sandbox Pins are visible only to you.")
        print("Test the design posting with:")
        print("    python marketing_pins_post.py --designs --sandbox --commit --max 1")
    else:
        print("\nWrite scopes are GRANTED. **THIS IS NOT THE SAME AS BEING ABLE TO PUBLISH.**")
        print("Measured 2026-09-18: with both write scopes present, a live pin POST still")
        print("answers 403 code 29, because an app on TRIAL access may only create Sandbox")
        print("pins, visible to the creator alone. Publishing needs STANDARD access.")
        print("Until it is granted, public pins go out by hand. After the upgrade:")
        print("    python marketing_pins_post.py --commit")
    print("\nNOTE: env vars are read once at session start, so a cloud session needs a NEW")
    print("session to see the new token. The .env path takes effect immediately.")


def main():
    ap = argparse.ArgumentParser(description="Get a Pinterest token that can write (owner OAuth)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    u = sub.add_parser("url", help="print the consent URL")
    u.add_argument("--auto", action="store_true",
                   help="drive the consent page with Playwright and capture the code")
    u.add_argument("--serve", action="store_true",
                   help="PREFERRED: open the consent page in YOUR browser and catch the redirect "
                        "locally, so no sign-in inside a separate browser is needed")
    u.add_argument("--sandbox", action="store_true",
                   help="exchange against the SANDBOX token endpoint (trial-tier testing)")
    ex = sub.add_parser("exchange", help="exchange the returned code for a token")
    ex.add_argument("code", help="the code query param from the redirect URL")
    ex.add_argument("--sandbox", action="store_true",
                    help="exchange against the SANDBOX token endpoint (trial-tier testing)")
    args = ap.parse_args()

    if args.cmd == "url":
        cmd_url(args.auto, args.serve, args.sandbox)
    elif args.cmd == "exchange":
        cmd_exchange(args.code, args.sandbox)


if __name__ == "__main__":
    main()
