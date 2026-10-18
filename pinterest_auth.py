#!/usr/bin/env python3
"""pinterest_auth.py - one place that hands out a VALID Pinterest access token.

WHY THIS EXISTS: an OAuth access token expires after 30 days (`expires_in` 2592000). A channel
that silently dies in 30 days is worse than one that never started, because it looks fine until
it stops. This module refreshes from the CONTINUOUS refresh token (60 day, refreshable
indefinitely) BEFORE the access token expires, and writes the new pair back to .env.

THE REFRESH TOKEN ROLLS. Each refresh returns a NEW refresh token, good 60 days from that refresh
(observed 2026-10-18: `refresh_token_expires_in` 5184000). The old one kept working too, but only
until its own 60 days run out, so dropping the new one fails late and silently.

THE VAULT (owner "yes 2", 2026-10-18). A cloud session has no .env, so it used to drop every new
pair and keep refreshing from the one in the environment settings, which expires about 60 days
after the owner set it. Now each new pair is ENCRYPTED with a key derived from
PINTEREST_APP_SECRET and pushed alone to VAULT["branch"], the same way aliexpress_api.py keeps the
AliExpress token, and every run takes the vault's pair when it is newer than its own.

USED BY marketing_pins_post.py, so the token handling lives in one place rather than being
re-implemented per script.

NO em dashes anywhere (project rule).
"""
import base64
import sys
import time
from pathlib import Path

import aliexpress_api as AE
import list as L

TOKEN_URL = "https://api.pinterest.com/v5/oauth/token"
ENV_PATH = Path(__file__).with_name(".env")

# Refresh this long BEFORE expiry, so a run never lands on a token that dies mid-request.
REFRESH_MARGIN = 2 * 24 * 3600

VAULT = {"branch": "claude/pinterest-token-vault", "name": "pinterest_token.enc", "tag": "pinterest"}
PAIR = ("PINTEREST_ACCESS_TOKEN", "PINTEREST_REFRESH_TOKEN", "PINTEREST_TOKEN_EXPIRES_AT")
_VAULT_READ = []    # non-empty once this process has looked: one git fetch per run, not per call


def write_env_value(key, value):
    """Replace or append KEY=value in .env, preserving other lines. Never prints the value.

    Always updates this process's config too, so the rest of the run uses the new value. A cloud
    session has no .env (credentials are environment variables), so there the new value lives
    for this run only: crashing here threw away a token Pinterest had already issued (2026-10-17).
    The stored refresh token still refreshed on a second run that day, so nothing is lost.
    """
    L.CFG[key] = value
    if not ENV_PATH.exists():
        return
    lines = ENV_PATH.read_text(encoding="utf-8").splitlines()
    out, found = [], False
    for ln in lines:
        if ln.strip().startswith(f"{key}=") or ln.strip().startswith(f"{key} ="):
            out.append(f"{key}={value}")
            found = True
        else:
            out.append(ln)
    if not found:
        out.append(f"{key}={value}")
    ENV_PATH.write_text("\n".join(out) + "\n", encoding="utf-8")


def grant_expiry(expires_in):
    """Write the absolute expiry time, so a later run can tell whether the token is stale."""
    write_env_value("PINTEREST_TOKEN_EXPIRES_AT", str(int(time.time() + int(expires_in))))


def _expires_at():
    raw = L.cfg("PINTEREST_TOKEN_EXPIRES_AT")
    try:
        return float(raw) if raw else 0.0
    except (TypeError, ValueError):
        return 0.0


def _load_vault():
    """Take the vault's pair when it expires later than the one this process holds."""
    if _VAULT_READ or not L.cfg("PINTEREST_APP_SECRET"):
        return
    _VAULT_READ.append(1)
    try:
        v = AE.vault_read(VAULT["branch"], VAULT["name"], secret=L.cfg("PINTEREST_APP_SECRET"),
                          tag=VAULT["tag"])
    except ValueError as e:
        print(f"Pinterest vault unreadable ({e}); using the stored token.")
        return
    if v and float(v.get("PINTEREST_TOKEN_EXPIRES_AT") or 0) > _expires_at():
        for k in PAIR:
            L.CFG[k] = str(v[k])


def vault_save(note):
    """Push the pair this process holds to the vault. A failed push only costs the new pair: the
    one already in the vault or the environment still refreshes until its own 60 days end."""
    if not L.cfg("PINTEREST_APP_SECRET"):
        return
    err = AE.vault_write({k: L.cfg(k) for k in PAIR}, note, VAULT["branch"], VAULT["name"],
                         "Pinterest token vault", secret=L.cfg("PINTEREST_APP_SECRET"),
                         tag=VAULT["tag"])
    print(f"Pinterest vault NOT updated ({err}); the new token lives for this run only."
          if err else f"New Pinterest token pair saved to the vault ({VAULT['branch']}).")


def _creds():
    return (L.cfg("PINTEREST_APP_ID"), L.cfg("PINTEREST_APP_SECRET"),
            L.cfg("PINTEREST_REFRESH_TOKEN"))


def _refresh():
    """Exchange the refresh token for a new access token. Returns the new token or None.

    Returns None rather than exiting, so a caller holding a still-usable access token can carry
    on. Never prints a token.
    """
    import requests
    app_id, secret, rt = _creds()
    if not (app_id and secret and rt):
        return None
    basic = base64.b64encode(f"{app_id}:{secret}".encode()).decode()
    r = requests.post(
        TOKEN_URL,
        headers={"Authorization": f"Basic {basic}",
                 "Content-Type": "application/x-www-form-urlencoded"},
        data={"grant_type": "refresh_token", "refresh_token": rt},
        timeout=30,
    )
    if r.status_code != 200:
        print(f"Pinterest refresh failed {r.status_code}: {r.text[:300]}")
        return None
    j = r.json()
    tok = j.get("access_token")
    if not tok:
        print("Refresh returned no access_token. Keeping the stored token.")
        return None
    write_env_value("PINTEREST_ACCESS_TOKEN", tok)
    if j.get("refresh_token"):
        # ROLLING: the old refresh token is now dead, so storing the new one is mandatory.
        write_env_value("PINTEREST_REFRESH_TOKEN", j["refresh_token"])
    if j.get("expires_in"):
        grant_expiry(j["expires_in"])
    print(f"Refreshed Pinterest token (scopes: {j.get('scope', 'unchanged')}).")
    vault_save("refreshed")
    return tok


def access_token(force_refresh=False):
    """Return a usable access token, refreshing first if it is expired or nearly so."""
    _load_vault()
    tok = L.cfg("PINTEREST_ACCESS_TOKEN")
    fresh_enough = tok and _expires_at() > time.time() + REFRESH_MARGIN
    if fresh_enough and not force_refresh:
        return tok
    new = _refresh()
    if new:
        return new
    if tok:
        print("Could not refresh; trying the stored token as-is.")
        return tok
    sys.exit(
        "No usable PINTEREST_ACCESS_TOKEN and refresh failed.\n"
        "Re-authorize once with:\n"
        "    python pinterest_scope_grant.py url --serve"
    )


if __name__ == "__main__":
    t = access_token(force_refresh="--force" in sys.argv)
    print(f"Token OK (len {len(t)}, prefix {t[:12]}).")
