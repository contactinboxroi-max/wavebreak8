# wavebreak8 growth SOP - free levers (offers to watchers + feedback + cadence)

**PINTEREST PINS STOPPED 2026-11-10 (owner "Yes, stop all four", 2026-11-10; `docs/owner-decisions.md`).** No new pins, by API, by Metricool or by hand; the
access request is no longer followed up; goal 6 left the charter (306 views and 3 clicks since 2026-09-26). The pin
sections below are the record. Offers to watchers and feedback requests carry on.

Standing playbook for the FREE, repeatable growth moves that do NOT need a script. Every action
here is buyer-visible or account-level, so the OWNER runs it. Claude prepares copy and reminders;
owner clicks. No em dashes (project rule). No paid spend beyond the Promoted Listings already live.

---

## 1. Send Offers to Watchers (highest-ROI free lever)

eBay lets you send a private discount to everyone watching a listing. It is free, it pokes a warm
buyer who already flagged intent, and it does not touch the public price.

**When:** a listing has >= 3 watchers and no sale in 7 days. Check weekly (Sunday).

**Where:** Seller Hub > Listings > tick the row > Sell it faster > Send offers.

**HARD LIMIT, confirmed live 2026-07-28: multi-variation listings CANNOT take offers.**
eBay answers "Listings not eligible for offers" and there is no way through. Verified both
directions the same day: pro-dive (8 variations) rejected, snorkel-care (single SKU) shows
"Eligible (1)" and loads the form. This closes the lever on the ONE listing with real traffic,
since pro-dive is both the highest-watcher listing and the only multi-variation one. A v2 that
splits the tiers into two single-SKU listings would reopen it. watchers_prep.py now prints such
listings as BLOCKED rather than as candidates.

**Modal gotcha: "Send automated offer" is CHECKED by default** (7 day duration). That is a
standing auto-offer rule, not a one-time send: it keeps offering to new watchers for a week.
UNCHECK it unless a standing rule is what you actually want. "Allow counteroffers" is also on
by default.

**Use the Percent off field, never a flat dollar amount.** A percent scales every variation
tier. A dollar amount does not, and lands much deeper on the cheap tier.

**Discount rule (protect the floor):** the table below is a PRICE cap only, it is not a margin
check. Run `python watchers_prep.py`, which computes the deepest whole percent that keeps EVERY
tier at or above the 6% net floor, and use that number. Never exceed the "max %" column either.

| Listing | Price | Max offer % | Floor price | Note |
|---------|-------|-------------|-------------|------|
| pro-dive-kit (Complete) | 57.99 | 15% | ~49.29 | fattest margin, most room |
| pro-dive-kit (Mask) | 39.99 | 12% | ~35.19 | |
| snorkel-care-kit | 23.95 | 12% | ~21.08 | |
| kids-snorkel-set | 19.99 | 15% | ~16.99 | low landed, room to move |
| family-bundle | 64.99 | 12% | ~57.19 | |
| beach-dry-set-v3 | 27.99 | 10% | ~25.19 | |
| dive-nav-kit | 34.99 | 5% | ~33.24 | THINNEST margin, barely move |
| cruise-kit | 29.99 | 8% | ~27.59 | |
| pool-swim-kit | 24.99 | 5% | ~23.74 | thin |
| adventure-drybag-kit | 34.99 | 10% | ~31.49 | |
| swim-buoy-kit | 29.99 | 10% | ~26.99 | |
| dive-light-kit | 39.99 | 10% | ~35.99 | |
| kayak-deck-bag-kit | 34.99 | 7% | ~32.54 | velocity play, thin |
| scuba-mesh-gear-bag-kit | 34.99 | 12% | ~30.79 | 31.5% margin, room; pooling-conditional |

**Message tone:** short, friendly, no pressure, no em dashes. Example:
> Thanks for watching. Here is a little off the price if you still want it.

(Changed 2026-10-12, owner "Yes 1 to 4": the earlier example said "get you out on the water" and
"Fast tracked shipping". The first fitted only the water kits; no record backs the second.)

**Cadence guard (rehab):** send offers on at most 2 to 3 listings per day, not all at once. Looks
organic, avoids any velocity flag.

---

## 2. Feedback rehab (Cassini trust + buyer confidence)

Account is in rehab. Rising feedback % and count both lift search rank and conversion. Every
delivered order is a feedback opportunity.

**Request timing:** 5 to 7 days after delivery confirmation (buyer has used the kit, not just
received a box). **There is no "Request feedback" button** (the owner checked every Seller Hub
order menu on 2026-10-13): Seller Hub > Orders > the order's three-dot menu > Message buyer, and
paste the message below. Then `python feedback_prep.py sent <order id>`, so no buyer is asked twice.

**Message (paste-ready, no em dashes):**
> Hi, thanks for your order from wavebreak8. Hope the kit is working out on the water. If you have a
> minute, a quick feedback rating really helps a small shop like ours. Any issue at all, reply here
> first and we will make it right, no hassle.

**Negative-feedback firewall:** the "reply here first and we will make it right" line routes an
unhappy buyer to a message instead of a public 1-star. Honor it: refund-first per the per-listing
Guarantee (Clear-View / Stay-Dry / Dive-Ready etc). One prevented negative is worth more than ten
positives during rehab.

**Target:** hold >= 98% and grow raw count. Re-check weekly with feedback%.

---

## 3. Weekly cadence checklist (owner, ~15 min, Sunday)

1. Run `python verify.py` - confirm IN SYNC, no price/fee drift.
2. Watchers sweep: run `python watchers_prep.py` (lists >= 3 watchers + no 7-day sale, with the
   capped offer % + floor per listing) -> Send Offer (section 1 caps). Sunday reminder routine live.
3. Feedback sweep: run `python feedback_prep.py` (lists orders shipped 12 to 60 days ago whose buyer
   has not left feedback, + paste message) -> Message buyer (section 2 copy), then `feedback_prep.py sent`.
4. Cross-link: if any listing description still lacks the "You may also like" block, run
   `python cross_links_apply.py <key> --commit` for ONE listing (rehab: one per day max).
5. Pinterest: post 2 to 3 pins from docs/marketing/pinterest_pins.md, rotate boards (owner account).
6. Note anything odd (a listing with views but zero watchers = title/thumbnail problem, flag for a
   copy/image pass).
7. Pinterest: see section 5. Once the push is live, a scheduled run prints the batch and the owner
   approves it. Until then, nothing posts: the owner chose to wait for Standard access rather
   than post by hand (2026-09-26, docs/owner-decisions.md).

---

## 4. Free levers already automated / live (do NOT redo manually)

- **Promoted Listings General @ 12%** - all 14 live listings enrolled (campaign 92119803014).
- **Volume pricing** (buy 2 = 5%, 3+ = 10%) - all 14 enrolled 2026-07-28, via
  volume_pricing_apply.py (promo 1616868090404@EBAY_US).
  GOTCHA: this promo does NOT auto-pick up new listings, and the script used to be create-only,
  so 7 kits sat unenrolled for two days without any warning. Run the dry-run after EVERY new
  listing - it now prints the coverage gap. Same drift class as promoted enrollment: check both.
- **Video** - all 14 carry a video (Seller Hub attach).
- **Pinterest specs** - docs/marketing/pinterest_pins.md (regenerated by `python marketing_pins.py`,
  which now HARD-FAILS on a live listing with no COPY entry instead of skipping it silently).
  The push is NOT live yet: see section 5.
- **Cross-link blocks** - docs/marketing/cross_link_blocks/ (owner injects via cross_links_apply.py).
- **feedback_prep.py** - detector: lists delivered-ish orders whose buyer has not left feedback yet
  + the paste message. Since 2026-07-28 Claude may drive the send (see guardrails below).
- **watchers_prep.py** - detector: lists listings with >= 3 watchers + no 7-day sale. Since
  2026-07-28 Claude may drive the send (see guardrails below). REWRITTEN 2026-07-28 after both
  of its outputs turned out to be unusable:
  * it now marks multi-variation listings BLOCKED (eBay will not accept an offer on them at all),
    instead of ranking pro-dive first every week as the top candidate;
  * it now prints a MARGIN-CHECKED depth (deepest whole percent keeping every tier >= 6% net)
    instead of only the price cap. The old "max offer 15%" on pro-dive computed to $0.67 net
    (1.4%) complete / $1.11 (3.3%) mask. Math regression-tested against the table below.
  Net effect today: 1 watched listing, 0 sendable. The lever is closed until a single-SKU
  listing accumulates watchers, or pro-dive is split into single-SKU listings.
- **Claude-driven send guardrails** (CLAUDE.md CRITICAL rules is the source of truth): 6% net-margin
  hard floor per tier, per-send chat confirm showing buyer price + net + margin, rehab cadence of
  2-3 listings/day max, detector-flagged listings only. Any guardrail unevaluable -> STOP, hand off.

  Floor was set at 8% then lowered to 6% on 2026-07-28, because 8% blocked the 8% offer the owner
  wanted on pro-dive. Be honest about what that was: the floor got fitted to a decision already made.
  It still does the job that matters (blocks 10% and 15%), but if a future floor change is proposed
  to unblock one specific send, say so out loud rather than quietly re-fitting it again.

  pro-dive (157159947957) reference, fees 13.5% FVF + 12% promoted + $0.40:

  | disc | Complete $57.99 (landed 35.65) | Mask $39.99 (landed 23.81) |
  |------|-------------------------------|----------------------------|
  |   0% | $7.15 / 12.3%                 | $5.58 / 14.0%              |
  |   5% | $4.99 /  9.1%                 | $4.09 / 10.8%              |
  |   6% | $4.56 /  8.4%                 | $3.79 / 10.1%              |
  |   8% | $3.70 /  6.9%                 | $3.20 /  8.7%              |
  |  10% | $2.83 /  5.4%                 | $2.60 /  7.2%              |
  |  15% | $0.67 /  1.4%                 | $1.11 /  3.3%              |

  Root problem is not the floor: pro-dive only makes 12.3% at full price, so it has almost no
  discount room. Landed $35.65 on a $57.99 kit is the thing to fix.
- **Remote reminder routines** (CCR cloud, reminder-only, cannot run the scans): feedback-request
  daily 8am, crosslink-daily 9am, watchers-offer Sunday 8am. They nudge; owner runs the local script
  + clicks. Manage at claude.ai/code/routines.

## 5. What stays OWNER-only (never automate)

Replying to buyers, revising a live description, any price change, any
purchase/reorder, any publish/republish. Claude drafts and reminds; owner clicks.

CHANGED 2026-07-28 (owner-authorized): sending watcher offers and requesting feedback moved OUT of
this list. Claude may drive those two under the CLAUDE.md guardrails. Everything above is unchanged
and still owner-only. Note the per-send chat confirm is Claude's own baseline for buyer-facing sends
and cannot be pre-authorized away in a file - each send gets its own explicit go.

CHANGED 2026-09-26 (owner-authorized): posting prepared Pinterest pins moved OUT of this list,
SUPERVISED BATCHES ONLY. Claude may run the pin posting script under these guardrails (the API
script, `marketing_pins_post.py`, once Standard access is granted; until then, through Metricool,
at most 20 a month on its free plan, owner 2026-10-03 "yes to both changes"), all of
which bind: a dry run showing the batch first, and the owner's go covers exactly that batch; pins
publish one at a time; every pin is read back (board AND destination) before the next; any warning,
captcha, wrong board or failed read-back STOPS the run and hands off; at most 2 to 3 pins a day; a
pin already recorded as posted is skipped. Deleting a pin, editing the profile or anything else on
Pinterest stays owner-only. The honesty bar applies to pin copy exactly as it does to listings. The
manual queue remains the fallback whenever the script misbehaves.
**The picture is 2:3, 1000 x 1500 (`compose_pin_images.py`), never the listing's square explainer card**
(audit 2026-10-25, owner "Yes all": 10 of the 14 live pins were the square card, and Pinterest shows a
square pin at two thirds the height of its neighbours). An Etsy pin uses a 2:3 crop of the design,
not the listing's square cover.

PARKED 2026-09-26, ON PINTEREST'S OWN RULES, WHILE THE STANDARD ACCESS APPLICATION IS OPEN:
`pinterest_pins_ui.py` and `pinterest_audit.py` do not run. Pinterest's developer guidelines
prohibit automated browsing and scraping outside the API, and those two scripts exist to do exactly
that. No pins go out until approval (owner, 2026-09-26: no posting by hand); after approval they go
through `marketing_pins_post.py`.

**DESIGNS MODE BUILT 2026-09-26, WHILE THE APPLICATION IS UNDER REVIEW.** `marketing_pins_post.py
--designs` posts the P3/P8 test pins from `kit images/pins/` as image_base64 (no public hosting
needed), reads every pin back (board and link) before the next, and keeps state per listing and
style. `--sandbox` targets api-sandbox.pinterest.com, which needs its OWN token: a production token
gets a 401 there. One owner consent gets it:
`python pinterest_scope_grant.py url --serve --sandbox`. The first real batch posts only after
Standard access is granted.

**SANDBOX-TESTED 2026-09-26, END TO END, WITH THE OWNER'S ONE CONSENT CLICK.** Sandbox is a
separate universe: the sandbox board list came back 200 and empty, because production boards do
not exist there. So a test board was created on the sandbox (--create-board; "Wavebreak8 Sandbox
Test", id 1124774144377498501), and one design pin (pro-dive-kit P3a) went through: POST /pins
answered 201, the read-back matched board and link, and the state file was NOT written, because a
sandbox entity must never mark a real post as done. The posting path is therefore proven and waits
only on Standard access. Re-run the test any time with:
`python marketing_pins_post.py --designs --sandbox --commit --max 1 --board-id 1124774144377498501`

**A CORRECTION TO "SEPARATE UNIVERSE", MEASURED THE SAME DAY.** A later PRODUCTION read
(GET /boards, 2026-09-26) DID show the sandbox-created board "Wavebreak8 Sandbox Test" and its
test pin, because Trial-created entities are "visible only to their creator": the owner can see
them, the public cannot. So a sandbox test leaves creator-only residue in the account. Keep
tests few and meaningful for that reason, and only the owner deletes anything.

---

## 5. Pinterest - the free, evergreen, off-eBay traffic channel

Pinterest is the only social channel built in this repo, and it is the right first one: pins are
evergreen, they compound for months, and a pin viewer arriving at an eBay listing is free traffic
that costs no ad spend. The channel is CONTENT-COMPLETE and API-BLOCKED. Everything below is what
exists, what is blocked, and the two ways around it.

### What is built

| File | What it does | State |
|------|--------------|-------|
| `marketing_pins.py` | Generates the pin sheet from listings.json + the `COPY` dict | WORKS. 16 pins, one per live listing. Hard-fails if a live listing has no COPY entry. |
| `docs/marketing/pinterest_pins.md` | The ready-to-post pin sheet | Current, generated |
| `marketing_pins_post.py` | Pushes pins via the Pinterest API v5 | Written, dry-run by default. **BLOCKED on Standard access: a live POST returns 403 code 29, trial apps may only create Sandbox pins.** Has NEVER posted a pin. |
| `pinterest_scope_grant.py` | Owner OAuth helper to get a token that can WRITE | WORKS (2026-09-18). Granted pins:write + boards:write, stored a continuous refresh token |
| `pinterest_auth.py` | Hands out a valid access token, refreshing before the 30-day expiry | NEW 2026-09-18, verified |
| `pinterest_pins_ui.py` | Posts by driving the Pinterest web UI with Playwright | NEW 2026-09-18, untested, needs a desktop. **The only path that can publish publicly today** |
| `docs/marketing/pinterest_posted.json` | Posted-pin state, shared by BOTH push paths | Does not exist yet; created on first successful post |

### The blocker, and it is ACCESS TIER, not scope (measured 2026-09-18)

**The scope problem is SOLVED. The tier problem is not, and it is a different problem.**

An OAuth authorization-code flow now works and is a one-time setup:
```
python pinterest_scope_grant.py url --serve
```
`--serve` opens the consent page in YOUR OWN browser, which is already signed in, so there is no
sign-in step, and it runs a local server on `localhost:8080/callback` so the redirect page
actually loads. **The browser will label that page NOT SECURE. That is expected and harmless:**
it is plain http on localhost, the code in the URL is single-use and short-lived, and the
exchange with the app secret happens over HTTPS.

It returned:
```
GRANTED SCOPES: boards:read boards:write pins:read pins:write user_accounts:read
```
**So the app was entitled to write all along, and the "Generate Access Tokens" button was the
only limit.** The old note that the app could not write was right about the button and wrong
about the cause. The exchange also returns a **continuous refresh token** (60 day, refreshable
indefinitely), so this authorizes once.

**AND IT STILL CANNOT PUBLISH.** With both write scopes present, a live `--commit --max 1`
returned:
```
403  {"code":29,"message":"Apps with Trial access may not create Pins in production
      https://api.pinterest.com - use API Sandbox https://api-sandbox.pinterest.com instead."}
```
Per Pinterest's access-tiers doc, **Pins and Boards created with Trial access are visible only to
their creator.** No token, scope or header change fixes this. The API works, and it cannot
publish anything the public can see.

**READ THE STATUS CODE CAREFULLY, IT MISLED IN BOTH DIRECTIONS.** With the old trial token, a
pin POST returned **401** with `Missing: ['boards:write', 'pins:write']`, and 401 normally means
a bad credential. With a good OAuth token carrying both write scopes, the same POST returns
**403** and the reason is tier, not scope. Read the BODY, never the number.

**A TRIAL TOKEN ALSO EXPIRES IN 24 HOURS**, which is worth knowing: the token that read fine on
2026-09-17 answered `401 Authentication failed.` on a plain board GET by 2026-09-18. It is not a
durable read credential either. `pinterest_auth.py` now handles the 30-day access-token rotation
automatically via the refresh token, so the channel cannot silently die once a month. Since 2026-10-18 each new
token pair is also kept encrypted on the `claude/pinterest-token-vault` branch, because cloud
sessions have no `.env` and were dropping it (docs/environments.md, TWO TOKEN VAULTS).

### The two ways forward, in order of preference

**Path 1, the API (blocked on STANDARD access).** Scopes are done; the tier is not.
1. Request **Standard access**: My apps > the app > **Upgrade**. It needs three things:
   - Trial already approved (it is).
   - **A video recording of the app completing an action through the OAuth flow.** Pinterest
     explicitly accepts a screen recording of a terminal run, so record
     `python pinterest_scope_grant.py url --serve` plus a `marketing_pins_post.py --commit`
     attempt. The video must show the AUTH FLOW; a general app demo gets denied.
   - **A publicly reachable privacy policy** on a domain associated with the app. This is a real
     requirement and it is the one most likely to be missing. Sort it out BEFORE submitting.
   Reviews are periodic, so submit once and wait rather than resubmitting.
   **REJECTED ONCE, 2026-09-26.** Pinterest's email said the demo did not show the full OAuth flow
   or a Pinterest integration, so a second submission is warranted. The demo must show: the live
   consent flow end to end (`python pinterest_scope_grant.py url --serve`), and at least one
   authenticated API read that returns real account data
   (`python marketing_pins_post.py --list-boards`). Update this note when the outcome is known.
   **RE-RECORDED AND VERIFIED THE SAME DAY.** The new demo, about 25 seconds, shows the consent
   screen, the Give access click, the callback, GRANTED SCOPES with pins:write, and the boards read.
   The scope-grant script's message was fixed first (`61fb375`) so the demo no longer suggests the
   parked UI fallback. **SUBMITTED 2026-09-26** with `pinterest-demo2.mp4`. Reviews are periodic;
   update this note when the outcome is known.
   **REJECTED AGAIN, 2026-10-05.** Pinterest support (Omaira): the video showed the OAuth flow
   but not the app's actual API integration; send one continuous video with the full sign-in AND
   real API calls with their result, for example creating a pin and verifying it on Pinterest.
   The third demo's steps: `docs/marketing/pinterest_demo_3.md` (the owner records and submits).
2. Once Standard access is granted, the same command that fails today just works:
   `python marketing_pins_post.py --commit --max 3`.

**Path 2, the web UI (works TODAY, no API tier needed).** `pinterest_pins_ui.py` drives the same
web UI a human uses, so Trial access is irrelevant: it is the logged-in user publishing, not an
app. Three things to know before relying on it:
- It needs a **rendered browser on a RESIDENTIAL IP**, so it runs on the DESKTOP. A datacenter IP
  gets a captcha wall from Pinterest the same way AliExpress serves one.
- It is **UNPROVEN**. It has never posted a pin. Expect to debug the first run, and verify by hand
  that the pin exists on the board. A UI flow that reports success is not proof a pin exists.
- It shares the **same state file and the same COPY dict** as the API path, so the two are
  interchangeable and a listing posted by one is skipped by the other.
- **NO PINS BY HAND (owner, 2026-09-29).** The hand-posting advice that stood here is withdrawn;
  see docs/owner-decisions.md, FOURTEENTH amendment.

**PARKED 2026-09-26, AND THIS IS THE OWNER'S CALL RECORDED IN SECTION 5.** Pinterest's developer
guidelines prohibit automated browsing and scraping outside the API, and this path and
`pinterest_audit.py` both do that. Neither runs while the Standard access application is open. No
pins go out by hand (owner, 2026-09-29), and `marketing_pins_post.py` takes over if and when
Standard access is granted.

### THE UI PATH IS BLOCKED ON A GOOGLE DEADLOCK, AND IT IS NOT A CODE PROBLEM (2026-09-19)

**Measured, after three attempts to sign in, each failing one step further along:**
1. `--signin` opened a BLANK window, because the first version of the function never navigated.
   FIXED: it goes straight to the login URL and prints the URL as it changes.
2. The Google button answers **"This browser or app may not be secure."** That is Google-side
   detection of an automated browser, during the OAuth handshake, before Pinterest is involved.
   **Not fixable by masking the user agent, and deliberately defeating a security control is not
   something an agent should attempt.**
3. The email and password fields do not help either: Pinterest answers
   **"Your account is connected to Google - use the Google button to log in."** So for a
   Google-connected account the only button Pinterest will accept is the one Google refuses.

**THAT IS A DEADLOCK WITH NO AGENT-SIDE FIX, so do not spend another session on the automation.**
Two legitimate ways out, in order of cost:
- **UNCHECK ONE CHECKBOX, and this is the actual fix (found 2026-09-19 from the owner's own
  Settings screenshot).** In the OWNER's browser, already signed in:
  **Pinterest -> Settings -> Security -> Login options -> UNCHECK "Use your Google account to log
  in".** That checkbox is what makes Pinterest demand the Google button; the account had no
  password because Google was the only login method. Unchecking it restores the email + password
  fields and Pinterest prompts to set a password. It is a normal, reversible account setting and
  it defeats nothing. **The earlier note in this section said "create a password" without naming
  the checkbox, which sent the owner hunting; the checkbox is the thing to change.**
- **Post 2 to 3 pins by hand.** Withdrawn: the owner stopped pins by hand on 2026-09-29, and the pin
  sheet no longer carries a hand-posting block.

**ALSO VISIBLE ON THAT SETTINGS PAGE, AND RELEVANT TO THE API PATH:** Settings -> Security ->
"Apps logins" lists **Wavebreak8 Marketing** and **Wavebreak8 Marketing1** as approved apps. Those
are the Pinterest API apps behind the Trial-access 403, so the app side is already authorized; it
is the ACCESS TIER that is missing, not the consent. "Connected devices -> Show sessions" lists
logged-in devices and is NOT where a browser session lives: the script needs its own profile
session, which is what `--signin` creates.

### POSTING WORKS, AND EVERY LESSON IT COST (2026-09-19)

**STATE: 6 pins live across 4 boards, all linking to live wavebreak8 listings, all carrying
Pinterest's own `utm_source=Pinterest` tag so traffic is attributable in the eBay analytics
report.** `python pinterest_audit.py` is the authority on what exists; the posted-state file is a
claim.

**THE FLOW THAT WORKS, and it is TWO STEPS because one is not enough:**
1. Upload the 2:3 image (`compose_pin_images.py` builds it) rather than passing a media URL.
2. Fill title, destination link and description EXPLICITLY, each read back to confirm it stuck.
3. Click the board ROW to SELECT it, and verify the builder's header actually changed.
4. Click Publish.
5. READ THE PIN BACK to confirm the board AND the destination.

**SIX WRONG CONCLUSIONS, ALL THE SAME SHAPE.** Every one was an absence or a coincidence standing
in for evidence. This is the most useful record in this section:
1. Login tested `"/login" in url`; the signed-out page is the BARE homepage. A login wall passed
   as a healthy session.
2. Its replacement tested for the ABSENCE of anonymous markers and called a demonstrably
   signed-in profile signed out.
3. The board picker was declared "accepted from the URL" because selectors matched nothing.
4. There is no "Publish" BUTTON; the control is a DIV whose text reads Publish.
5. `force=True` reported a successful click and SAVED NOTHING. A false success indistinguishable
   from a real one. JS click is now tried BEFORE force for exactly this reason.
6. **"board_id selects the board" was a COINCIDENCE.** The builder was showing the LAST BOARD
   USED. Passing the Cruise board id opened the builder on "Dry Bags and Water Carry".

**THE TWO DEFECTS THIS PRODUCED, both still live and both needing an owner decision:**
- **ORPHAN `1124774075719156653`**: image only, no destination, no title. Publishing empty because
  `url` is the MEDIA SOURCE param on this builder, so uploading a file overrides it and takes
  `description` with it. It can never convert and only occupies board space.
- **MISPLACED `1124774075719157287`**: the cruise-kit pin published to "Dry Bags and Water Carry"
  instead of "Cruise and Travel", while the log said the right board. The link works, so it still
  drives traffic to the right listing; it is just filed wrong.

**DO NOT DELETE A PIN WITHOUT ASKING.** Removal is public and irreversible, and it is not in the
owner's authorized-action list. Surface it, offer it, wait.

**AND DO NOT TRUST ANY STATE FILE THIS SCRIPT WROTE.** A machine crash mid-session truncated
`pinterest_posted.json` so a LIVE pin read as `pinId: null`. The file is now rebuilt by reading the
boards with `pinterest_audit.py`, which is the same rule as `verify.py` diffing listings.json
against live eBay and `video_audit.py` refusing to believe the registry about a video.

**DO NOT** point Playwright at the owner's personal Chrome profile to inherit its session. Chrome
holds a lock while running, and newer Chrome encrypts cookies with app-bound encryption so a
copied profile usually will not decrypt anyway. The profile also contains the owner's unrelated
personal browsing, which an automation tool has no business reading.

### Owner setup, DONE 2026-09-18

1. ~~Create the two missing boards.~~ **DONE.** "Snow Travel and Gear" (id 1124774144377465215) and
   "Fishing and Angling" (id 1124774144377465217) now exist.
2. ~~Fill the board ids.~~ **DONE.** All seven `BOARDS` ids are filled, so no pin skips on a
   missing board any more.
3. ~~Authorize the app.~~ **DONE.** See the blocker section above.
4. **STILL OPEN: add `marketing_pins_post.py` to `.claude/settings.json` `autoMode.allow`.**
   OWNER EDIT ONLY. Self-modification is denied by design and must not be routed around. It takes
   effect in the NEXT session, same as the `6b1416a` and 2026-08-12 precedents.
   `pinterest_scope_grant.py`, `pinterest_auth.py` and `pinterest_pins_ui.py` are likewise not
   named there.
5. **STILL OPEN: request Standard access**, which is the only thing that unblocks the API path.

### Cadence and the honesty bar

- **2 to 3 pins/day**, rotating boards so no single board floods and it looks organic.
- **Per-batch approval.** A scheduled run prints the batch and STOPS for the owner's go. It never
  runs `--commit` itself. This matches the SUPERVISED autonomy mode, so no autonomy change is
  needed and no owner-only decision is triggered.
- **The listings' honesty bar applies to pin copy exactly as it does to the listings.** The ski
  sleeve is unpadded and the copy says so. The fishing kit is 4 pieces with no sheath and no
  lanyard. Do not soften either to make a better hook.

### Read this before judging Pinterest on the 2026-10-16 numbers

A pin visitor lands on the listing page and **counts as a VIEW**. The 2026-10-16 read's primary
metric is **CTR** (search impressions to clicks), which Pinterest does not touch, so the read
stays attributable. But **views and sales become JOINT** between the delivery change and this
channel. Record the first post date so the split can be bounded, and do not credit Pinterest with
a view it did not cause. Pinterest also does not repair the feedback badge, which is the only real
deadline this store has.
