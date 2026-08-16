---
type: process
universe: live
status: verified
verified: 2026-08-16
consumes: ["../objects/spine/credentials.md"]
produces: ["../objects/spine/list-py.md"]
---

# auth

Turn a stored refresh token into a bearer token for the next call.

## Input → Movement → Output

Config arrives from `os.environ` with `.env` layered on top. `mint_access_token` exchanges the
refresh token for an access token. Every API call carries it.

## Why this shape

The token mint is inside the shared library rather than per-script so no script can invent its own
auth path. Rotation is a separate tool (`oauth.py`) because minting a replacement for a credential
that was actually fine is a real and expensive mistake.

## Steps

1. `cfg` builds config from the environment, then `.env` (`list.py:120`). Blank `.env` entries are
   skipped rather than blanking a real environment variable.
2. `_expand_b64` decodes any `EBAY_*_B64` (`list.py:58`). See `credentials.md`.
3. `mint_access_token` exchanges the refresh token (`list.py:232`).
4. `api()` attaches it (`list.py:254`).

Rotation, separately: `oauth.py:95` builds the consent URL, `:150` exchanges the code, `:125`
writes the new refresh token.

## If you change this

- **Hits:** every script at once.
- **Does not hit:** scope. Scope is granted on the token, and several capabilities turned out to be
  already authorized on the current token without any new grant (the Negotiation send, the
  Finances read).

## Surfaces

| Surface | Role |
|---|---|
| every eBay script | consumes |
| `oauth.py` | rotates |

## See

- Objects: `../objects/spine/credentials.md`, `../objects/spine/list-py.md`
- Source: `list.py:232`, `oauth.py`
