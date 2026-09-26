# wavebreak8 brand: what the owner needs to do

Written 2026-09-19. Four things need a human. Nothing else is blocked.

Everything here is a browser action on purpose: none of these surfaces has an API. That is
measured, not assumed. `GetStore` returns ErrorCode 13003 (no Store subscription), and
Pinterest has no endpoint for profile art.

---

## 1. Pinterest sign-in is dead. Re-authorise it.

**Why:** the stored Pinterest token no longer refreshes. Measured 2026-09-19, the refresh
grant returns code 283 "The authorization grant is invalid", and the cached token returns
401 InvalidatedByCreationTime. Until this is done, no Pinterest reads and no Pinterest
posts can run at all.

**Steps:**

1. Open the Pinterest developer portal and go to app **1594926** ("Wavebreak8 Marketing1").
2. Check it has a **redirect URI** configured. Pinterest requires an exact match. If there
   is none, add `http://localhost:8080/callback`.
3. Add three lines to `.env` (never paste these in chat):
   ```
   PINTEREST_APP_ID=<from the app page>
   PINTEREST_APP_SECRET=<from the app page>
   PINTEREST_REDIRECT_URI=http://localhost:8080/callback
   ```
   The redirect URI must be character-for-character what the app page shows.
4. Run `python pinterest_scope_grant.py url`. It prints a consent URL.
5. Open that URL, sign in as the wavebreak8 business account, click **Give access**.
6. The browser lands on the redirect URI. Copy the whole `code` value out of the URL.
7. Run `python pinterest_scope_grant.py exchange "<code>"`. Codes expire in about 5
   minutes, so do this promptly.
8. **Read the line it prints: `GRANTED SCOPES`.** This is the real answer.
   - If `pins:write` is in the list, Pinterest is unblocked.
   - If it is NOT, the app's access tier is the blocker, not the token, and re-running will
     not change it. The fallback is `pinterest_pins_ui.py`, which posts through the browser
     UI and needs no scope at all.

**Tell me which of those two happened.** It decides whether pins are posted by script or by
browser.

**DONE 2026-09-26.** The owner re-ran the flow (`python pinterest_scope_grant.py url --serve`):
the code was exchanged, a fresh access token was written to `.env`, and `GRANTED SCOPES` read
`boards:read boards:write pins:read pins:write user_accounts:read`. The Google-only login was
switched off the same day, so email and password sign-in now works for the browser paths. Re-auth
again if the refresh token ever returns code 283; the 30-day access token rotates itself through
`pinterest_auth.py`.

---

## 2. Upload the new profile art

**Why:** the current profile photo is the old composed art. The new one is built from the
brand tokens, and the account has no Store, so this photo is the ONLY eBay profile surface
that exists.

**Files:** `brand/avatar.png` (800x800) and `brand/cover.png` (800x450).

**Steps:**

1. eBay: open your seller profile, edit the profile photo, upload `brand/avatar.png`, save.
   Same file also goes on Pinterest as the avatar.
2. Pinterest: edit the profile, upload `brand/avatar.png` as the avatar, and `brand/cover.png`
   as the cover.
3. **If Pinterest refuses the cover or warns about its size, write down the size it states**
   and tell me. `800x450` is a working assumption that has never been confirmed against the
   live UI, and a wrong ratio there is the same failure shape as a price read off the wrong
   storefront: it looks fine and it is not.

---

## 3. The About text says "follow the store"

Small, and optional. The profile About text is good and I would not rewrite it, with one
exception: it ends "follow the store", and this account has no Store subscription, so there
is nothing to follow. Worth changing to something that is true. Everything else in it
already matches the brand voice.

---

## 4. Approve each listing write, one at a time

**You gave the go for the re-skin, and that is noted.** Two repo rules still apply to the
live writes, and neither is something I can waive:

- **One approval covers ONE action.** A general go starts the work; it is not a standing
  pre-authorisation, so each listing's `--commit` still gets its own confirm.
- **Velocity cap: 2 to 3 store-wide owner-facing actions per day.** This is the rehab
  account rule and it governs here.

**So the loop per listing looks like this:**

1. I compose the new images. No confirm needed, nothing live changes.
2. I run the apply script as a **dry run** and show you the output.
3. I show you the listing, what changes, and the new images.
4. You say go.
5. I commit, then verify: `GetItem` picture URLs, `video_audit.py` still 15 of 16,
   `verify.py` IN SYNC.

**Two things I will check before every single commit, without being asked:**

- **`video_audit.py` first.** An offer PUT re-publishes the listing and drops any video that
  lives only on the listing. This is proven, it cost seven videos on 2026-09-16, and the fix
  is to pre-attach through the Inventory API before the PUT.
- **dive-nav 158112804122 position 0 stays frozen until 2026-10-16.** It is the live hero
  image test. Its other frames can be re-skinned; that one image cannot.

**And one thing gates the start:** the first compose needs a chosen direction from the
exploration boards. Pick an H, a P, a W and a C, and the re-skin begins.

---

## 5. Posting the pin test: do it in waves, not at once

The eight pin layouts are composed and ready: **48 pins** (8 styles for each of 6 listings).
Before they go out, two things need a decision, and the first is an account-safety one.

**RISK: 48 pins in one session from a 0-follower account looks like spam to Pinterest.**
This account has no followers and no posting history. A burst of near-identical pins pointing
at the same listings is exactly the pattern spam detection is built to catch, and a flag on a
young account is expensive to undo.

**Recommended posting order:**

1. **Wave 1, 8 pins:** one style per listing, one listing per style, so every arm gets one
   live pin. This proves the posting path works (it has never posted a pin) before anything
   larger is attempted.
2. **Wave 2, 16 pins:** spread over 2 to 3 days.
3. **Wave 3, the rest:** only if waves 1 and 2 produce no warnings and the account stays clean.

**SECOND DECISION: 5 of the 6 test listings already have an old pin.** Adding 8 new pins for a
listing that already has one means each listing carries 9 pins in total. Two options:

- **Keep the old pins** as the before-state, and accept the duplication. More clutter, but the
  old design stays measurable.
- **Replace them** as each new pin goes up. Cleaner boards, but the before-state is gone.

My recommendation is to **keep them**. The old pins are the only record of the previous
design's performance, and clutter on a 0-follower account costs nothing today.

**THIRD THING, and it is about expectations rather than risk:** an eight-arm test on this
traffic will very probably hit the kill condition (under 500 impressions, which the ledger
defines as NOT ENOUGH EXPOSURE rather than a result). Two arms would be roughly four times
better powered. The most readable part of this test is the **family** comparison, P3 against
P8, four arms each. Judge it that way and treat any single-style ranking as a hint.
