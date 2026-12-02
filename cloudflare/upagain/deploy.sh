#!/usr/bin/env bash
# Publish Up Again (public/ and functions/) to the Cloudflare Pages project "upagain" (address upagain-al6.pages.dev,
# made 2026-12-01; the plain name was taken).
#     bash cloudflare/upagain/deploy.sh draft    a preview address (draft.upagain-al6.pages.dev), not the main one
#     bash cloudflare/upagain/deploy.sh main     the live address: only on the owner's yes to publish
# Reads the Cloudflare keys from the repo's .env (the main checkout's when run from a worktree); prints nothing of them.
set -e
cd "$(dirname "$0")"
BRANCH="${1:?which branch: draft or main}"
ENVF=../../.env
[ -f "$ENVF" ] || ENVF="$(git rev-parse --path-format=absolute --git-common-dir)/../.env"
export CLOUDFLARE_API_TOKEN="$(grep '^CLOUDFLARE_API_TOKEN=' "$ENVF" | cut -d= -f2- | tr -d '\r"')"
export CLOUDFLARE_ACCOUNT_ID="$(grep '^CLOUDFLARE_ACCOUNT_ID=' "$ENVF" | cut -d= -f2- | tr -d '\r"')"
node tests/pay.test.mjs
npx wrangler pages deploy public --project-name upagain --branch "$BRANCH" --commit-dirty=true 2>&1 | grep -v "Notice to agents" | tail -3
