#!/usr/bin/env bash
# Publish Up Again (public/ and functions/) to the Cloudflare Pages project "upagaindogs" (address upagaindogs.pages.dev, made
# 2026-12-02). The first project "upagain" (upagain-al6.pages.dev, 2026-12-01) was deleted on 2026-12-03 (owner: "Just remove
# it completely"): this is the only Up Again project.
#     bash cloudflare/upagain/deploy.sh draft    a preview address (draft.upagaindogs.pages.dev), not the main one
#     bash cloudflare/upagain/deploy.sh main     the live address: only on the owner's yes to publish
# Uses the Cloudflare keys already in the environment (a cloud session), else reads them from the repo's .env (the main
# checkout's when run from a worktree); prints nothing of them.
set -e
cd "$(dirname "$0")"
BRANCH="${1:?which branch: draft or main}"
if [ -z "$CLOUDFLARE_API_TOKEN" ] || [ -z "$CLOUDFLARE_ACCOUNT_ID" ]; then
  ENVF=../../.env
  [ -f "$ENVF" ] || ENVF="$(git rev-parse --path-format=absolute --git-common-dir)/../.env"
  export CLOUDFLARE_API_TOKEN="$(grep '^CLOUDFLARE_API_TOKEN=' "$ENVF" | cut -d= -f2- | tr -d '\r"')"
  export CLOUDFLARE_ACCOUNT_ID="$(grep '^CLOUDFLARE_ACCOUNT_ID=' "$ENVF" | cut -d= -f2- | tr -d '\r"')"
fi
node tests/pay.test.mjs
node tests/count.test.mjs
[ ! -f tests/page-outcomes.test.mjs ] || node tests/page-outcomes.test.mjs
[ ! -f tests/search-page.test.mjs ] || node tests/search-page.test.mjs
npx wrangler pages deploy public --project-name "${PROJECT:-upagaindogs}" --branch "$BRANCH" --commit-dirty=true 2>&1 | grep -v "Notice to agents" | tail -3
# IndexNow (owner "Yes 1 to 10", 2026-12-07, item 5): after a live publish, tell Bing and the other IndexNow engines
# (Yandex, Seznam, Naver, Yep; not Google) that the sitemap's addresses changed. The key is public by design: IndexNow
# reads public/<key>.txt on upagaindogs.com to check the ping is ours. 200 or 202 means received, not indexed.
INDEXNOW_KEY=53b443dc1e9a634d38496d01c6970bc3
if [ "$BRANCH" = main ] && [ -z "$PROJECT" ]; then
  URLS=$(grep -o '<loc>[^<]*' public/sitemap.xml | sed 's/<loc>//; s/.*/"&"/' | paste -sd, -)
  curl -s -o /dev/null -w "IndexNow ping: %{http_code}\n" -H "Content-Type: application/json; charset=utf-8" \
    -d "{\"host\":\"upagaindogs.com\",\"key\":\"$INDEXNOW_KEY\",\"keyLocation\":\"https://upagaindogs.com/$INDEXNOW_KEY.txt\",\"urlList\":[$URLS]}" \
    https://api.indexnow.org/indexnow || echo "IndexNow ping: failed (the publish itself is done)"
fi
