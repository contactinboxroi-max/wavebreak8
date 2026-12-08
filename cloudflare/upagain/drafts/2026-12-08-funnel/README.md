# Draft: the Up Again page after the funnel stress test (2026-12-08)

`dog-stairs-for-older-dogs.html` here is a copy of the live page (`../../public/dog-stairs-for-older-dogs.html`, as
of commit 76c55516) with the fixes from the stress test of 2026-12-08. Every change is marked "funnel test" in the
page's comments, and every new fact is sourced in the comment block at the end of the page. `img/` holds the two
new first-photo files (WebP, 904 and 600 px wide, made from `public/img/hero-bedtime.jpg`).

It sits outside `public/` on purpose: `deploy.sh main` publishes `public/`, so nothing here can go live by accident,
from this session or another.

The whole record (the reel, the measurements, the 10 test buyers, every reason found and the owner's decisions):
`docs/upagain-funnel-stress-test-2026-12-08.md`.

## See it
https://draft.upagaindogs.pages.dev/dog-stairs-for-older-dogs?src=test (the preview address; `?src=test` keeps our
own visits out of the counts). On the preview the pay buttons show "Checkout opens soon": the preview has no PayPal
connection, by design.

## Put it on the preview again after a change
1. Make a temporary copy of the site: `deploy.sh`, `functions/`, `tests/` and `public/` from `cloudflare/upagain/`.
2. Copy this folder's `dog-stairs-for-older-dogs.html` over the copy's `public/dog-stairs-for-older-dogs.html`, and
   `img/*.webp` into the copy's `public/img/`.
3. Export `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` from the repo's `.env` (the copy is not inside the repo,
   so `deploy.sh` cannot find `.env` on its own), then run `bash <copy>/deploy.sh draft`. The tests run first.

## Publish it (only on the owner's yes, decision 11 of the record)
1. Apply the owner's answers to decisions 1 to 10 in this file first (each is a separate part of the page).
2. Copy this file to `cloudflare/upagain/public/dog-stairs-for-older-dogs.html` and `img/*.webp` to
   `cloudflare/upagain/public/img/`.
3. `bash cloudflare/upagain/deploy.sh main`, then open the live page at 375 px and 390 px wide and on a computer.
4. Commit with the owner's words, mark the draft published in the record, and follow the record's "After
   publishing" list (the price test entry, the read on the calendar).
