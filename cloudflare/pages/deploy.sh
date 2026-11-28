#!/usr/bin/env bash
# Publish the site to one Pages project. Since 2026-11-23 the mask page answers on two addresses, so a change to
# the mask page or the checkout goes to BOTH:
#     bash cloudflare/pages/deploy.sh wavebreak8        the whole site (public/ and functions/)
#     bash cloudflare/pages/deploy.sh oldmanwinterco    the brand's address: the mask page, the privacy page and
#                                                       functions/ only (3 MB, not the other products' 80 MB)
# Reads the Cloudflare keys from the repo's .env; prints nothing of them.
set -e
cd "$(dirname "$0")"
PROJECT="${1:?which project: wavebreak8 or oldmanwinterco}"
export CLOUDFLARE_API_TOKEN="$(grep '^CLOUDFLARE_API_TOKEN=' ../../.env | cut -d= -f2- | tr -d '\r"')"
export CLOUDFLARE_ACCOUNT_ID="$(grep '^CLOUDFLARE_ACCOUNT_ID=' ../../.env | cut -d= -f2- | tr -d '\r"')"
DIR=public
if [ "$PROJECT" = "oldmanwinterco" ]; then
  DIR="$(mktemp -d)/site"
  mkdir -p "$DIR"
  cp -r public/masks "$DIR/masks"
  cp public/privacy.html public/_routes.json "$DIR/"
  cp brand-root/robots.txt brand-root/sitemap.xml "$DIR/"   # Google reads the brand address's own page list (2026-11-29)
fi
npx wrangler pages deploy "$DIR" --project-name "$PROJECT" --branch main --commit-dirty=true 2>&1 | grep -v "Notice to agents" | tail -3
