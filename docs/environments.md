<!-- Moved out of the root CLAUDE.md on 2026-09-22 by the ICM restructure, VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## THE DEFAULT IS STILL AN iPAD AND A PHONE, BUT A DESKTOP WITH SUPPLIER ACCESS EXISTS NOW. (updated 2026-09-17)
**2026-11-09 note: the owner's Windows box is in daily use for sessions, the built-in browser and media work; the
cloud routines still run the posting and carousels. Read the dated lines below with that in mind.**
**THIS SECTION HAS BEEN WRONG IN BOTH DIRECTIONS, SO READ THE DATE ON EVERY CLAIM HERE.** Until
2026-08-16 the repo assumed a Windows box ("Python + Pillow + ffmpeg, Chrome MCP logged into
AliExpress as liron") and routed dozens of instructions through an "owner runs it locally" step.
On 2026-08-16 the owner confirmed that machine was NOT in use and the answer was iPad plus phone.
**On 2026-09-17 the owner reported having access to a computer WITH SUPPLIER ACCESS, and that from
2026-09-18 they will be working from a desktop.** Two desktop-only paths are PROVEN there since:
`supplier_check.py --backend local`, the LIVE half of the supplier audit (live selftest and a
38-product audit, 2026-09-21, below; its local backend imports `scrape.py` rather than
reimplementing it, so it inherits the warm captcha profile and the US ship-to cookies; one HEADED
run solves the captcha, then `--headless` works), and **Terapeak SOLD**, read by `sold_scout.py`
from a signed-in Seller Hub profile (2026-09-18 and 2026-10-03, docs/strategy.md). Browse
`item_summary/search` is ACTIVE-side, so on its own it measures COMPETITION and ASKING price and
says NOTHING about demand. Still open:
- **Cart-confirmed landed costs.** `fulfillment.json` still carries PLANNED-not-cart-verified notes
  for scuba-gear-bag and surf-changing-mat pooling.
**DESKTOP WORK FROM THE 2026-09-17 LIST.** Done: the live `supplier_check.py --selftest`
(2026-09-21, after the DEAD case was re-pointed off the stale neck fan; it exits 0 on both
backends), `--all` (2026-09-21, signed in, 38 products, 2 DEAD, both replaced 2026-09-22) and
Terapeak SOLD (2026-09-18, `sold_scout.py`, docs/strategy.md). The captcha wall IS probabilistic
from a residential IP too: the first, cold-profile run returned UNREADABLE on both cases and the
second read cleanly, so one wasted run is expected, not a fault. **The variant half is still NOT
covered by the rendered check**: `--all` checks liveness and price, while the exact variant to buy
needs `--variant <label>`, which confirms the label EXISTS but does not switch the price to that
variant's. See the fulfillment section. Still open: the cart-confirmed landed costs above
(scuba-gear-bag and surf-changing-mat, the two pooling notes still marked PLANNED; they correct
margins on listings that already exist). The owner said on 2026-09-17 that they do not want to hunt
suppliers or read shipping prices by hand.
**WHAT IS STILL TRUE AND MUST NOT BE FORGOTTEN: the CLOUD SESSION cannot do any of the above.** Its
chromium reaches AliExpress now (the proxy CA was the blocker, and `supplier_check.py` pins it), but
the datacenter IP gets a CAPTCHA wall, so a rendered read from here returns UNREADABLE. The work
therefore SPLITS: eBay-API and repo work runs from the cloud session, and anything needing a
rendered supplier page, a cart, or Terapeak runs on the desktop. **Say which one a task needs.**
**THE OLD DEFAULT STILL APPLIES WHEN THERE IS NO DESKTOP HANDY, and that path is PROVEN:**
`supplier_check.py --checklist --top 4` prints a sheet the owner ran from a phone on 2026-08-16,
and blast-radius ordering means 4 checks cover 10 of the 16 kits.
**BROWSERLESS: the decision stands and now needs no revisit.** It was declined 2026-08-16 as a way
to give an iPad-only owner an automated rendered check. A desktop with supplier access fills that
gap directly, at no subscription and from a residential IP, which was the argument against
browserless in the first place. `BrowserlessBackend` stays in `supplier_check.py`, working and
unused, and the standing "do NOT re-propose it" instruction is UNCHANGED.
**Before recommending ANY action, ask which environment it needs.** The repo's prose will happily
send you the wrong way, and it has now done so twice, once in each direction.

**The Windows box's built-in browser (the Claude desktop app's pane) reads Meta's Ad Library logged out
and is signed in to the owner's Instagram (found 2026-11-08).** The cloud machine gets "No ads match" from the
Ad Library (`docs/shop.md`); here a keyword search returns its "~N results" line and each ad's text, start date and
clip length, and a reel Instagram hides from logged-out readers plays with its like, comment, repost and send counts.
Reading only: no posting, no download, and the Instagram sign-in is the owner's.

## Running from a CLOUD session, not just the Windows box (added 2026-08-04)
**Credentials now come from EITHER `.env` OR real environment variables.** `list.py` and `oauth.py`
built config from `dotenv_values()` alone, so they could only ever see a file on disk. A cloud
session has no `.env` (gitignored, fresh clone every time), so configuring the credentials as
environment variables would have changed NOTHING: every script still exited "Missing EBAY_APP_ID".
Config is now `os.environ` with `.env` layered on top, so the Windows box is unaffected. Blank
entries in `.env` are skipped rather than blanking a real environment variable.
PROVEN 2026-08-04 with `.env` moved away entirely: `verify.py` ran against live production off
environment variables alone and reported IN SYNC.
**Set these on the environment (EBAY_ENV=production means the PRODUCTION keys win, the plain
sandbox ones are dead weight):** `EBAY_ENV`, `EBAY_PRODUCTION_APP_ID`, `_CERT_ID`, `_DEV_ID`,
`_REFRESH_TOKEN`, `_MERCHANT_LOCATION_KEY`, `_FULFILLMENT_POLICY_ID`, `_PAYMENT_POLICY_ID`,
`_RETURN_POLICY_ID` (plus `_RUNAME` to rotate).
**SUPPLY BOTH REFRESH TOKENS AS `<NAME>_B64`, NOT RAW, AND NOT QUOTED.** An eBay refresh token
looks like `v^1.1#i^1#p^3#...` and carries SIX `#` characters. The cloud env var box is parsed as
`.env` format, where an unquoted `#` starts a comment and the rest of the line is DROPPED, so a
raw token is stored as `v^1.1`, 5 chars of 96, and eBay answers
`Token refresh failed 400: invalid_grant`. That error reads like an expired or revoked token and
sends you hunting in the wrong place. No other key in this project contains a `#`.
**THIS PARAGRAPH USED TO SAY "WRAP IT IN DOUBLE QUOTES" AND THAT DID NOT WORK.** Quoting is the
textbook fix and it is not wrong about the format, but it failed twice on 2026-08-05, and the
second failure is the instructive one: the box already held the TRUNCATED `v^1.1` from the first
bad paste, so adding quotes around what was there preserved 5 characters perfectly. The tell was
that the stored value came back 5 chars with NO leading `"`. Had the full value been pasted and
the parser still eaten the comment, it would have been 6 (`"v^1.1`). **Whenever you re-quote a
value, REPLACE it from source first. Quoting a truncated value is a no-op that looks like a fix.**
It failed again after a clean full repaste, cause unidentified, at which point fighting the parser
stopped being worth it.
**So `list.py::_expand_b64()` decodes any `EBAY_*_B64` at config load, and `oauth.py` calls the
SAME helper rather than keeping a second copy** (it builds its own CFG, so it was blind to `_B64`
until 2026-08-05; it is the ROTATION tool, so a token it thinks is missing while every other
script sees it is how you mint a replacement for a credential that was fine).
**THE `EBAY_` PREFIX IS LOAD-BEARING, NOT TIDINESS.** `cfg` starts as the WHOLE process
environment, so an unscoped version hard-exits every script in this repo over some unrelated
program's `FOO_B64`. The first version written here was unscoped; the cloud session implemented
the same function independently the same day, scoped it, and that is the version that survived.
base64's alphabet is
`A-Za-z0-9+/=`, which contains no `#`, no quote and no whitespace, so there is nothing left for
ANY `.env`-style parser to mangle. A raw non-empty `<NAME>` ALWAYS wins, so this is a fallback for
environments that cannot carry the value, never an override, and the Windows `.env` path is
untouched. A malformed `_B64` HARD-EXITS rather than being skipped, because a silently ignored
credential looks identical to a wrong one, which is the entire failure this episode was.
Generate the lines locally (they are secrets, so they go to the terminal and nowhere else):
`python -c "import base64;from dotenv import dotenv_values;d=dotenv_values('.env');[print(n+'_B64='+base64.b64encode(d[n].strip().encode()).decode()) for n in ('EBAY_REFRESH_TOKEN','EBAY_PRODUCTION_REFRESH_TOKEN')]"`
**Do NOT write those lines to a file in the repo, even base64. Encoding is not encryption.** The
env var box itself warns "These are visible to anyone using this environment", and that warning is
correct: the credentials in it are readable, and base64 does not change that by one bit. It is
accepted here ONLY because the account is single-user, so the blast radius equals the Anthropic
login. **Rotating the refresh token after any change is the owner's, never Claude's** (charter dial
CREDENTIAL: never; the tool is `oauth.py`), and if this environment ever gains a second user, the
eBay credentials come out of it the same day.
Also note the diagnosis trap: the first "paste the whole file" advice was tested by sourcing the
file in bash, where a mid-value `#` is NOT a comment, so it looked fine and still failed. Bash is
not the same parser. Test the parser you are actually using, which here means re-running
`store_status.py` in a NEW cloud session (env vars are copied once at session start, so a running
session keeps the values it started with).
CRLF endings are harmless by contrast: `cfg()` strips every value.
**`.claude/hooks/session-start.sh` rebuilds the toolchain on every web session** (deps from
`requirements.txt`, ffmpeg, font aliases). Off `CLAUDE_CODE_REMOTE` it only lists the desktop queue
(`desktop_queue.py --hook`, see DESKTOP QUEUE below). It is idempotent and deliberately does NOT
provision secrets.
**FONT TRAP: the compose scripts ask Pillow for Windows font files by name** (arialbd.ttf,
segoeuib.ttf, arial.ttf, impact.ttf). On Linux none resolve and `load_font()` silently falls
through to `ImageFont.load_default()`, a bitmap face: "wavebreak8" rendered **57px wide instead of
272px** at 48pt. Every composed image and video frame would be visibly wrecked with no error. The
hook symlinks those names onto Liberation Sans (metric-compatible with Arial) so the scripts stay
byte-identical across both machines. If images ever look wrong on a new machine, check fonts FIRST.
**What a cloud session CAN do:** everything eBay-API (verify, coverage, analytics, listing
create/revise, promoted, volume pricing, aspects, titles, video attach, EPS upload, order
planning), plus image and video composition.
**INCLUDING THE WRITE, as of 2026-08-12.** Every read, every dry run, all the composition work AND
the `--commit` step run here. This line previously said "up to the write, NOT including the write"
and that is now WRONG: it described the state before commit **045591b** added the `permissions`
and `autoMode` blocks to `.claude/settings.json`. Proven by a live 12% -> 13% -> 12% promoted-bid
round trip on adventure-drybag-kit 158121294734, POST 200 and GET-verified in both directions, then
confirmed clean by an independent ad GET, `check_pulled()` OK and `verify.py` IN SYNC. Full
evidence, and the three things it does NOT establish (which settings key did it, other endpoints,
and that the guardrails still bind), are in `docs/rules/cloud-writes.md`.
**PLUS TWO THINGS THIS SECTION USED TO DENY, MEASURED 2026-08-05:**
- **LIVE eBay LISTING PAGES ARE READABLE via the WebFetch tool.** Proven on snorkel-care
  158086617150: returned the real title, $23.95, condition New, and the $22.75 / $21.56 volume
  tiers, i.e. the buyer-facing page as a shopper sees it. **Plain `curl` to ebay.com does NOT
  work (403 bot page), so use WebFetch, not requests.** This is the only route here to what a
  listing LOOKS like rather than what the API says about it.
- **LANE SCOUTING ON THE ACTIVE SIDE NEEDS NO BROWSER AT ALL.** Browse `item_summary/search` ran
  live from a cloud session (`snorkel anti fog kit` -> 96 listings, 76 distinct sellers). See the
  Browse section in `docs/ebay-api.md`, INCLUDING its title-filter warning: the raw median on that
  scan was $41.62
  over a $8.50-$188.00 range, which is exactly the contaminated number that section says never to
  quote. Terapeak SOLD is still browser-only, so this remains half of a paired search.
**What it CANNOT do, and authorization does not change it:** anything needing a rendered browser:
Terapeak, a signed-in AliExpress page or its gallery, cart tax at checkout, and the seller-standards
dashboard stay on the desktop or the native mobile apps. Supplier reads (product, option stock and
price, US freight) and the unpaid supplier order itself run through the AliExpress API from any
session (docs/aliexpress-api.md, `order_prep.py --place`).
**Chromium and Playwright ARE installed** (`/opt/pw-browsers/chromium`, `PLAYWRIGHT_BROWSERS_PATH`
preset, python playwright importable; do NOT run `playwright install`). The `ERR_CONNECTION_RESET`
measured on 2026-08-05 is gone; what replaced it is below.
**THE CHROMIUM HALF OF THIS IS OBSOLETE AS OF 2026-09-16. CHROMIUM NETWORKING WORKS AND
ALIEXPRESS IS REACHABLE. THE BLOCKER IS NOW A CAPTCHA, WHICH IS A DIFFERENT PROBLEM.**
The `ERR_CONNECTION_RESET` above was real when measured and is gone. Today the same launch
returns **`ERR_CERT_AUTHORITY_INVALID`**, on example.com AND on AliExpress, which is the
opposite diagnosis: the connection IS made and chromium does not trust the **agent proxy's
CA**. The proxy re-terminates TLS; the system trust store and the browser NSS store are both
set up for it; **Playwright's bundled chromium reads NEITHER, because it ships without NSS
cert integration.** Two other things the old note got wrong by implication: Playwright's own
resolver reports the browser missing even though the image ships it (point `executable_path`
at `/opt/pw-browsers/chromium-*/chrome-linux/chrome`, and do NOT run `playwright install`),
and `curl` to example.com worked all along precisely because it DOES read the CA env vars.
FIXED in `supplier_check.py` by `_proxy_ca_spki()` + `_chromium_exe()`, which pin **that one
certificate** via `--ignore-certificate-errors-spki-list`. **That is not
`--ignore-certificate-errors`**: every other host is still verified, and the environment
forbids disabling verification outright. Both helpers return None off this environment, so
the desktop path is untouched.
**WHAT IS STILL BLOCKED, AND IT IS THE REAL WALL: ALIEXPRESS SERVES A CAPTCHA TO THIS
DATACENTER IP.** The final URL is `/_____tmd_____/punish?x5secdata=...` with two live
recaptcha iframes. `scrape.has_captcha` detects it correctly, so `supplier_check.py` reports
**UNREADABLE**, never a verdict. **THE LIVE `--selftest` FAILED ON BOTH CASES FROM A CLOUD IP,
AND THE FIXTURES WERE NOT TOUCHED**, per the standing rule that editing them deletes the only
signal the checker does not work. **SUPERSEDED 2026-09-21: from the DESKTOP, after the DEAD case
was re-pointed off the stale neck fan, the live selftest PASSES and a full 38-product audit ran.**
The cloud-IP failure is real and unchanged; what changed is that the desktop is now the working
path.**
**BEWARE THE SHAPE OF THE FALSE POSITIVE, IT WAS BRIEFLY BELIEVED HERE.** The punish page
returns **HTTP 200 with ~95KB of content**, so a raw `goto` looks like a triumphant success.
It is a captcha wall wearing a clean result, the same costume as the "0 aspects" alarm. Read
the FINAL URL and run `has_captcha`; never a status code alone.
**THE WALL IS PROBABILISTIC, NOT ABSOLUTE**: on a 6-product run, the floating pouch
3256806677515929 came back ALIVE with a real scraped title while the other 5 hit the wall.
So retries with backoff are worth running, and a single UNREADABLE is not proof of anything.
**This does NOT reopen the browserless decision.** The owner declined it 2026-08-16 partly
because a datacenter IP is what AliExpress anti-bot targets, and that prediction has now been
confirmed from our own container. A hosted browser has the same IP problem; beating it needs
residential proxying, which is the more expensive tier the same note already weighed.
**THREE NON-BROWSER ROUTES TO ALIEXPRESS PAGES FAIL, confirmed 2026-08-05:** `curl` to the `.us` PDP
dies in an infinite cookie-sync redirect loop (50 redirects, ends at
`login.aliexpress.us/sync_cookie_write.htm`); WebFetch on `.us` gets the same 302 into
`login.aliexpress.com/sync_cookie_read.htm`; WebFetch on `.com` gets a 503. The WebFetch route that
works fine for eBay does NOT rescue AliExpress pages. Do not re-attempt these three. The working
non-browser route is the AliExpress API (docs/aliexpress-api.md).
**A FETCH OF THE PAGE CANNOT TELL LIVENESS, re-verified 2026-08-04.** An HTTP-redirect check does
NOT work: the known-DEAD neck-fan supplier 3256811604169448 returns 200, the SAME item id, and a
near-identical page length. Content parsing does not work either: dead and healthy PDPs are
indistinguishable in raw HTML (no title, no sku data, same markers) because the shell carries
nothing without JS. Do not re-attempt a fetch-based liveness checker. Liveness comes from the
AliExpress API (`python suppliers.py`); a rendered page only for what the API cannot see.

## Environment (essentials; full detail in docs/building-kits.md)
Windows. Python + Pillow + ffmpeg. eBay env = production. Chrome MCP logged into AliExpress as
"liron", USD. AliExpress ship-to defaults to IL - force US via `www.aliexpress.us/item/<id>.html?
shipTo=US` and verify US context. Core scripts: `verify.py` (price/status/title/bid/sku/groupKey/fees/landed-floor drift),
`order_prep.py` (fulfillment),
`suppliers.py` (which supplier parts are dead RIGHT NOW: offline from the last read, or `--live`
through the AliExpress API from any session; added 2026-09-23 so no doc has to say it in prose),
`video_audit.py` (GetItem per tracked listing, the ONLY proof a listing carries a video; re-queries
any miss because GetItem flaked once and produced a false detach report),
`video_attach.py` (attach a staged library video to a live listing via Inventory-API videoIds,
dry-run by default, `--commit` when the owner's charter allows it, dial MEDIA; PROVEN 2026-08-02),
`dashboard.py` (localhost:8000),
**`end_listing.py`** (end ONE TRACKED listing: dry-run by default, re-reads state live and
refuses a listing that is not Active, then prints the registry cleanup the end requires.
`end_untracked.py` is its sibling for listings NOT in listings.json and does NOT do that
cleanup, because its targets have none to do),
`promoted_apply.py` (add ONE listing's ad in campaign 92119803014, dry-run by default, `--commit`
when the owner's charter allows it, dial PROMO) / `unpromote.py` (remove ONE listing's ad, dry-run
by default, owner runs --commit). Growth detectors (read-only themselves, run by the daily
operator): `feedback_prep.py` (orders ripe for a feedback request; eBay has no feedback API and no
Request feedback button, so the owner sends its paste message by hand, 2026-10-13),
`watchers_prep.py` (listings ripe for Send-Offer-to-watchers; Claude may drive that send only under
docs/rules/growth-send.md and the charter's GROWTH dial: 6% net-margin floor, cadence cap, eligibility check;
since 2026-11-08 the dial is auto, up to 5 a day at most 10% off, with no per-send confirm (`python charter.py`)). watchers_prep REWRITTEN 2026-07-28: marks multi-variation listings
BLOCKED (eBay refuses offers on them) and prints a margin-checked depth instead of the bare price
cap. Which listings are ripe today is its answer, not this line.
**WHO WATCHES THE ROUTINES (2026-10-18, owner):** GitHub Actions `.github/workflows/jobs-watch.yml`,
outside the Claude account, runs `jobs_watch.py` at 13:07 and 22:07 UTC and opens an issue that
@mentions the owner when a routine's file has not changed on time; the owner gets it as a GitHub app
push (Direct Mentions on, confirmed with a test on 2026-10-18). Changing `.github/jobs-watch-test.txt`
sends a test. It exists because the usage cap stopped every routine for about 42 hours on 2026-10-16/17.
**DASHBOARD (2026-10-19, owner: build it, and "add how many eBay reads are left and what can be done
with it"):** https://claude.ai/artifact/UGrqgV1b7zohnGia8pxupi, the owner's page in the Claude app.
The daily operator refreshes it as its step 9c, after the new-products search so the eBay read count
is the day's real one. To refresh it by hand or in a routine: (1) `python app_dashboard.py` writes five
files to `product data/dashboard/`; exit 1 still writes them, with the unread goal said in them.
(2) Upload each file with the Artifact tool (`url` above, `asset: true`, `file_path` that file, one
call each). (3) With ArtifactData, `get` collection `datasets`, doc_id `numbers`, `goals`, `needs`,
`history` and `batch` (each named after its file), then one `batch` of `update`s, each pinned with
`if_version`, setting `source` to `{"kind": "file", "url": <the upload's url>, "name": <file name>}`
and `updated` to `{"at": <now, ISO>, "by": "Claude (daily operator)"}`. Change nothing else on the page.
(4) Commit `product data/dashboard/` to master: `history.csv` keeps one row a day and lives only there.
**TWO TOKEN VAULTS, NEVER MERGE OR DELETE EITHER BRANCH:** `claude/aliexpress-token-vault`
(docs/aliexpress-api.md) and, since 2026-10-18 (owner "yes 2"), `claude/pinterest-token-vault`.
Pinterest hands out a new 60-day refresh token on every refresh and a cloud session has no `.env`,
so every new one was being dropped and the environment's `PINTEREST_REFRESH_TOKEN` would have run
out about 60 days after the owner set it. `pinterest_auth.py` now pushes each new pair there,
encrypted with a key derived from `PINTEREST_APP_SECRET`, and every run takes the vault's pair when
it expires later than its own. First save and a fresh run reading it back: 2026-10-18.
**2026-11-10: three routines' instructions were corrected to the owner's decisions of that day** (the operator: one search run a day by `docs/feedback-batch.md`, the dead supplier proof, a last step proving its commits are on master; the carousels: one slot a day, `python meta_post.py slots` first, no Etsy or gift page post; the posting routine: 15:05, 17:05 and 20:05 UTC). Why and what was found: `docs/workflow-trace-2026-11.md`. The dated lines below are history.

**2026-11-22: the research machine routine** (owner "yes"; `docs/owner-decisions.md` 2026-11-22): `wavebreak8 research machine (every 3 hours)` trig_01YU5zoKmyiuj8LvW2w6yWAj, cron 35 */3 * * * UTC, claude-sonnet-5-5, no connectors (vidIQ is off by the owner's word). One question or two a run from `python research.py next`, landed and committed to master; method `research/CLAUDE.md`. Watched by `jobs_watch.py` (mark: `research/findings`, 9 hours).

**CCR ROUTINES, AS OF 2026-09-24 EVENING: ONE DAILY OPERATOR (efficiency item 4, owner go).** The
live list is the routines tool's answer (`list_triggers`), never this paragraph. What was done:
- `wavebreak8 daily operator` trig_01TM3ttuNw46bpuQhgo41Gqp, daily 08:49 UTC, push + email, default
  (since 2026-11-03 it also works the diary, step 9d: up to 5 of Claude's due items a day; `docs/owner-decisions.md`)
  (strong) model. RECREATED 2026-09-24 the same evening: the first one (trig_01FJZmi41amV4ta2hxTvmbpC,
  the old daily listing batch updated in place) was deleted by mistake with the old reminders. It
  does the whole day
  in ONE session and ONE message: `inbox.py`, orders (`new_orders.py`, `order_prep.py`,
  `order_guard.py`), buyer mail drafts, `feedback_prep.py`, every day `watchers_send.py --eligible`
  then `--eligible --commit`, each run on its own (step 6 since 2026-11-12, owner "Yes, both"; before
  that it read "Sundays `watchers_prep.py` ... Send nothing without the owner's yes"), Mondays
  `scorecard.py`, `cross_links_audit.py`, the new-product batch (`docs/feedback-batch.md`), then
  `inbox.py --owner` sent unchanged plus what it cannot know. It runs each live step through the
  charter (THE ONE RULE, owner 2026-10-01): a step whose dial reads auto runs and is reported, and
  any other step is shown and waits for the owner's yes. It creates supplier orders unpaid and pays
  for nothing. Since 2026-10-01 it also runs
  `listing_events.py sync` (the registry, volume discount, social posts and diary follow the
  product files) and `reconcile.py` (one consistency line per listing), and a dead-supplier end
  runs its own follow-ups.
- PAUSED (enabled=false, reversible, prompts kept): `wavebreak8-unshipped-order-check`
  trig_01AMZJBHW1RR2JvPxhU38KyR, `wavebreak8-feedback-request` trig_011vmunzmXPAbe23emMCD3B7,
  `wavebreak8-crosslink-inject` trig_01A5FiuH1cSSB7xJhv5nixnB, `wavebreak8-watchers-offer`
  trig_01PAcznLyPhcu3cUwpqG8W3N, `wavebreak8 weekly scorecard` trig_01AzdcFVpo1VNfWM5H7phA86. Their
  duties moved into the operator. The order check moved from 04:10 UTC into the operator's 08:49 UTC
  run, which sits well
  inside eBay's 2-day handling window.
- ON THE CHEAPER MODEL `claude-haiku-5-5` (moved from `claude-haiku-4-5-20251001` on 2026-10-18, owner "12A", so a retired model cannot stop them; a routine's model changes only on the owner's explicit ask): `AliExpress token renewal (weekly)`
  trig_011d3fc4T2CyTJgDVWRyGUtp (run one script, push one vault, report) and `wavebreak8 supplier
  check (daily)` trig_01YHrKMyF6zDsQx4acpGbNxe (its steps are in its bullet below). Times are
  list_triggers' answer.
- `cross_links_audit.py` now holds any listing the charter freezes, so the operator cannot propose
  a copy change to a frozen kit; the paused cross-link routine had been proposing one daily.

Before 2026-09-24 the store ran separate routines for the order check, the listing batch, the
scorecard, feedback, watcher offers and cross-links; the daily operator above replaced them. The
supplier check below is still live.
- `wavebreak8 supplier check (daily)` trig_01YHrKMyF6zDsQx4acpGbNxe, every day 06:24 UTC since
  2026-09-30 (owner "Yes": new listings went up to 6 days unread; it was Monday 06:30, half an
  hour after the AliExpress token renewal, which it depends on). It pushes to the phone only for a
  DEAD part (the prompt's step 9); its own after-run push and email are off. Created 2026-09-23 at
  the owner's request. Runs `suppliers.py --live`, then commits ONLY
  `product data/supplier_status.json` straight to master, so every session's `store_status.py`
  SUPPLIERS line reads a fresh result without a pull request. **That direct push to master is the
  one thing it writes, it is the reason it exists, and it was stated to the owner when created.**
  It never sources a replacement, touches a listing or buys anything. **CHANGED 2026-09-28, owner
  yes:** it now also runs `backups.py auto` and commits `fulfillment.json`, `listings.json` and
  `product data/autonomy/journal.jsonl` when that changed them: a DEAD part swaps to its
  same-photo backup through the gate (dial SUPPLIER_SWAP, 12% floor, from 2026-10-17; before that
  only proposals). Records only, never eBay; undone by `backups.py undo`.
  **CHANGED AGAIN 2026-09-28, owner go:** it also runs `lifecycle.py --live` (read-only toward
  eBay) and commits `product data/lifecycle_status.json`, plus `listings.json` when the read
  found a price, title, category or first-photo change nobody recorded as a fix.
  
  **CHANGED 2026-10-01 (owner "do all 4"):** `products.py check all` moved to the operator's
  `reconcile.py`. It now commits its AliExpress reads (`product data/ae_api/*.product.json` and
  `read_dates.json`): that is the day's one supplier read, reused by every tool for 20 hours.
  It attaches the repository itself (add_repo) and reports, and stops, if that fails or if
  `suppliers.py` is not on master. **A run that "succeeded" means the session ended
  cleanly, not that the check ran: read its report.**
  **FIRST RUN 2026-09-23 (owner "Run now", after attaching the repo): WORKED END TO END.** It
  read 37 parts, committed `supplier_status.json` straight to master as 2329d2a (so a push to
  master from a routine session IS accepted here), and reported in plain words. Two things it
  exposed, both fixed the same day: (1) the whistle 3256802388918891 read UNREADABLE on a
  `ConnectionResetError`, and two immediate re-reads returned ALIVE with 126,553 in stock, so
  `--live` now retries an UNREADABLE part ONCE (never a DEAD one) before recording it; (2) the
  session's stop hook nagged about the raw replies left in `product data/ae_api/`, and the run
  correctly refused to commit them, so the prompt now DISCARDS them after the commit and says
  never to commit them to satisfy a hook.
Full script inventory -> docs/building-kits.md.

## DESKTOP QUEUE: checks that fire when a desktop session opens. (2026-09-23)
`product data/desktop_queue.json` lists supplier checks only the desktop can do (signed-in page,
gallery images). On a LOCAL session, `.claude/hooks/session-start.sh` runs
`desktop_queue.py --hook`, which prints what is pending and tells Claude to run
`python desktop_queue.py --run` first. The hook itself runs no browser, so it cannot block a
session start. `--run` is read-only, saves `page.png` plus the gallery under
`product data/desktop_checks/<id>/`, and marks the item "read", never "done": the queued questions
are answered by looking at what it saved. Tested from the cloud: the hook path prints, and `--run`
reports the expected CAPTCHA and leaves the item pending. **Not yet run on the desktop itself.**
Add an item by appending to the JSON with `"status": "pending"`.

<!-- Moved out of the root CLAUDE.md on 2026-09-24 by the second ICM restructure (docs/goal-driven-design.md, owner go 2026-09-24), VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## THE CONTAINER CLOCK LIES. Verify the date externally before stamping one. (2026-08-16)
A cloud session's clock jumped TWICE inside one session: it read **2026-08-05**, then
**2026-08-12**, then **2026-08-16**, and git recorded commits under the wrong ones. `date`,
`datetime.now()` and the harness `currentDate` all agreed with each other while all being wrong,
so cross-checking them proves nothing. **The cheap external authority is an HTTP `Date` header:**
`curl -sSI https://api.ebay.com | grep -i ^date` (example.com agrees). Do that before writing a
date into this file, a commit message, or any registry.
**IT IS NOT COSMETIC.** `analytics_report.py` derives its window from `date.today()`, so a wrong
clock silently shifts every traffic window, and this file's whole method is dated evidence: the
A/B readout (~09-02), the seller evaluation, and the autonomy time-box are all date-driven. Dates
stamped earlier in that session as "2026-08-12" may be off by up to 4 days; they were written in
good faith off the then-current reading and are NOT re-litigated here, because guessing a second
time is worse than one known-approximate stamp.
**SEPARATE, MINOR, AND REAL: `analytics_report.py --days N` returns N+1 days** (`start = end -
days`, inclusive both ends). `--days 7` is an 8-day window. Harmless for ranking, but dividing by
N overstates the per-day rate.

-> Which machine a task needs (cloud, desktop, phone) and what each one can actually reach: **`docs/environments.md`**.

-> Seller level, defect metrics and the feedback trend: **`docs/account-standing.md`**.

-> Browse search works here, and the title-filter warning: **`docs/ebay-api.md`**.

-> The aspect trap (a GetItem audit reads 0 aspects on a healthy listing): **`docs/ebay-api.md`**.
