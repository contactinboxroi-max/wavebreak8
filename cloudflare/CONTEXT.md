# cloudflare: what the store serves from Cloudflare Pages

One job: hold the two small sites the store publishes, exactly as deployed. Nothing here sells:
every buy button leaves for eBay.

| Path | What it is | Written by | Deployed by |
|---|---|---|---|
| `pages/public/gifts/` | the Christmas gift page, wavebreak8.pages.dev/gifts. Not a sales path since 2026-11-06 (`docs/shop.md`); kept online so old pins and sent emails still open | by hand, each change shown to the owner first | `python compose_carousel.py deploy` (the whole `pages` folder goes up each time) |
| `pages/public/c/<job>/` | the slide pictures of each Facebook and Instagram carousel, served so Meta can fetch them | `python compose_carousel.py render <job>` | the same deploy |
| `pages/public/index.html`, `privacy.html`, `robots.txt`, `sitemap.xml` | the plain home and privacy pages eBay and Meta ask an app to have | by hand | the same deploy |
| `pages/functions/` | `count.js` counts gift page visits and eBay taps with no identifiers (`python gift_counts.py` reads it); `ebay-deletion.js` answers eBay's account deletion notice | by hand | the same deploy |
| `card/` | the Hanukkah card page of the stopped Etsy work | by hand | `python deploy_card.py cloudflare/card --project wavebreak8-card` |

## The trap
A deploy replaces the whole site. A half-made carousel folder or an unreviewed edit to the gift page
goes live with the next carousel deploy, so never leave either in the working tree.

## What checks it
`python meta_post.py --selftest` fails when the gift page's item list (`meta_post.PAGES`) names a
listing that is not live. `python site_check.py` reads the live pages.
