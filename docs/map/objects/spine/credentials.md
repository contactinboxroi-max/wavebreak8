---
type: object
cluster: spine
universe: live
status: verified
verified: 2026-08-16
entity: list.py:58 _expand_b64
---

# Credentials and config

eBay production credentials, supplied as environment variables in a cloud session or as `.env` on a
desktop. `cfg` starts from `os.environ` and layers `.env` on top (`list.py:120`).

## Why this shape

**An eBay refresh token contains six `#` characters** (`v^1.1#i^1#p^3#...`). The cloud env var box
parses its input as `.env` format, where an unquoted `#` starts a comment and the rest of the line
is DROPPED, so a raw token is stored as `v^1.1`, 5 characters of 96, and eBay answers
`invalid_grant`. That error reads like an expired token and sends you hunting in the wrong place.
No other key in this project contains a `#`.

Quoting is the textbook fix and it **failed twice**. The second failure is the instructive one: the
box already held the truncated value, so adding quotes preserved 5 characters perfectly. The tell
was a stored value of 5 chars with no leading quote; a full value eaten by the parser would have
been 6. **Whenever you re-quote a value, replace it from source first.**

So the fallback is base64 (`list.py:58`). Its alphabet contains no `#`, no quote and no whitespace,
leaving nothing for any `.env`-style parser to mangle.

Three details that are not tidiness:

- **The `EBAY_` prefix is load-bearing.** `cfg` starts as the whole process environment, so an
  unscoped version would hard-exit every script over some unrelated program's `FOO_B64`.
- **A raw non-empty value always wins**, so `_B64` is a fallback, never an override.
- **A malformed `_B64` hard-exits** rather than being skipped, because a silently ignored credential
  looks identical to a wrong one.

`oauth.py` calls the same helper rather than keeping a copy (it builds its own CFG and was blind to
`_B64` until 2026-08-05; it is the rotation tool, so a token it thinks is missing is how you mint a
replacement for a credential that was fine).

Citations: `list.py:58`, `list.py:101`, `list.py:120`, `oauth.py:41`, `oauth.py:119`.

## Connected to

- **owns:** how every script authenticates.
- **joins:** `processes/auth.md`.
- **looks-like-but-is-not:** encryption. Base64 is encoding. The env var box warns that its
  contents are visible, and that warning is correct.

## If you change this

- **Hits:** every script, immediately and identically.
- **Does not hit:** the desktop `.env` path, which is untouched by the `_B64` fallback.

Env vars are copied once at session start, so a running session keeps the values it started with.
Test the parser you are actually using: sourcing the file in bash is a DIFFERENT parser, where a
mid-value `#` is not a comment, and it looked fine while the real path still failed.

## Surfaces

| Surface | Role |
|---|---|
| every script | read |
| `oauth.py` | rotate |
| `.claude/hooks/session-start.sh` | rebuilds the toolchain, deliberately does NOT provision secrets |

## See

- Source: `list.py:58`, `oauth.py`
- Never commit these values, even base64.
