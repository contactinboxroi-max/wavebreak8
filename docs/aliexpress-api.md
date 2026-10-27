# AliExpress Open Service app. Built 2026-09-22, FIRST REAL CALLS LANDED 2026-09-23.

**WHAT THIS IS.** An app registered on `openservice.aliexpress.com` (App Console) so this store
can READ its own AliExpress order status and logistics tracking numbers through an API, instead
of copying them into eBay by hand. It is the dropshipping-side counterpart to the eBay Sell
APIs already in use.

**WHAT IT IS NOT, AND THE DISTINCTION IS LOAD-BEARING.** It does NOT place orders and no
approval will change that. (CORRECTED 2026-10-01: the app IS permitted to call
`aliexpress.ds.order.create`; see "ORDER CREATE IS PERMITTED" below. Nothing calls it yet,
and paying stays the owner's either way.) Carting on AliExpress needs a rendered browser with a live session,
and the cloud session has none that can reach the network (`docs/environments.md`). The
CLAUDE.md guardrail 2 rule stands unchanged: a landed cost or cart total cannot be confirmed
from a cloud session, so purchases STOP at cart and the owner pays. This app buys nothing.

## The app record, as submitted 2026-09-22

- **App Name** Wavebreak8
- **App Category** Drop Shipping
- **Callback URL** `https://contactinboxroi-max.github.io/wavebreak8/callback`
- **App Logo** `brand/render/app_logo_512.png`, rendered from `brand.py` (palette C, locked
  wordmark, gold rule). The console recommends 100x100; 512x512 was accepted.
- **App Description** 250 characters, names the job as reading our own order status and
  tracking and pushing it into eBay, single-seller, internal, no resale of data.
- **Apply Online** submitted the same day. The Overview button then flipped to **Apply
  Offline**, which is the UNDO. Do not press it.

## THE CALLBACK URL 404s ON PURPOSE. Do not "fix" it.

Nothing is hosted at that address and nothing needs to be. After a seller approves the app,
AliExpress redirects the BROWSER there with a one-time `?code=...` on the end. The code is read
out of the address bar by hand. The page showing a GitHub 404 is the expected behaviour, and it
is the same by-hand step the Pinterest OAuth flow already uses, minus the local helper server.

**`http://localhost:8080/callback` WAS TRIED FIRST AND WAS REJECTED**, measured 2026-09-22:
"Callback URL is Error, you must start with 'https://'". That rules out the localhost pattern
that `pinterest_scope_grant.py` relies on, so the two flows are NOT interchangeable.

**THE DOMAIN WAS CHOSEN FOR A SECURITY REASON, NOT CONVENIENCE.** Whatever address sits in that
box is where a temporary key to the seller account gets delivered. A third-party URL would put
that code in someone else's server logs. `contactinboxroi-max.github.io` is a domain nobody else
controls.

**DO NOT ENABLE GITHUB PAGES ON THIS REPO TO MAKE THAT URL RESOLVE.** Checked live 2026-09-22
via the GitHub API: the repo is **private** and `has_pages` is **false**. Turning Pages on would
publish the whole tree, which includes supplier costs, margins and strategy. The 404 is the
feature.

## THE IP WHITELIST IS DELIBERATELY EMPTY.

The console's own note: "If no [IP is] specified, this function is disabled by default." So it
is OPTIONAL, and it is left blank on purpose.

**FILLING IT IN WOULD BREAK CLOUD SESSIONS.** It binds API calls to one server address. A cloud
session's outbound address is not stable, so a whitelist would lock out the caller and fail
later as an error that looks nothing like an IP problem. Blank is what keeps this reachable from
a cloud session rather than desktop-only.

## WHAT IS NOT ESTABLISHED. Be strict about this.

**"Online" is not "authorized".** The console says the app is live. It does NOT say which APIs
it may call. The Pinterest precedent is exactly this shape: the account reads fine, the token
mints, and the useful write returns 403 code 29 because the app is on a trial tier (see
`docs/strategy.md` and `marketing_pins_post.py`). Expect to find out per endpoint.

**THE ONLY PROOF AN API CALL LANDS IS A REAL CALL LANDING.** This repo already paid for that
lesson on the eBay side: probes stayed green for the entire period real writes were denied,
because what was gated was an effective change rather than an HTTP method. Do not read this
doc's "app is live" as evidence about any endpoint.

## Next steps, in order, and the first one is owner-only

1. **OWNER: put the App Key and App Secret into the environment** as `ALIEXPRESS_APP_KEY` and
   `ALIEXPRESS_APP_SECRET`, alongside the eBay credentials (`docs/environments.md`). CREDENTIAL
   is one of the four owner-only classes that no setting unlocks. **Never in chat, never
   committed.** The secret was RESET on 2026-09-22 during setup, so any earlier copy is dead.
2. **Seller authorization** via the console's Auth Management, which is where the callback URL
   is finally used and where the `?code=` comes back.
3. **Exchange the code for a token**, then make one small read call and record what it returns.
   Nothing here is written until that call has actually run.

**THE NETWORK IS NOT A BLOCKER FROM A CLOUD SESSION, measured 2026-09-23.** An unauthenticated
`GET https://api-sg.aliexpress.com/sync?method=aliexpress.ds.product.get` returned HTTP 200 with
`MissingParameter` "app_key ... is not supplied", an application-layer answer, so the host is
reachable and not CAPTCHA-walled the way product pages are. The keys are the gap: neither
`ALIEXPRESS_APP_KEY` nor `ALIEXPRESS_APP_SECRET` was set in the environment that day.
**WHY IT MATTERS NOW:** the 2026-09-22 US-stock shortlist (`docs/lanes.md`) needs per-variant price,
ship-from and delivery time, and product pages CAPTCHA from a cloud IP 5 of 5. If the app is
granted the dropshipping product and freight calls, that read moves off the desktop. Unproven
until a real call lands.

**WIRED 2026-09-23, NOT YET RUN WITH REAL KEYS.** `aliexpress_api.py` signs requests (IOP
HMAC-SHA256), builds the approval link, exchanges the code for a token, and reads
`aliexpress.ds.product.get` plus `aliexpress.ds.freight.query` for the US-stock shortlist. Every
reply is saved RAW to `product data/ae_api/`, because the parsed field names are EXPECTED, not
observed. Measured with a made-up key the same day: `/sync` and `/rest/auth/token/create` both
answered `InvalidAppKey`, so the request shape reaches the app-key check. The signature itself is
unproven until real keys sign a call. No new dependency (requests only).
**THE OWNER SAVED THE KEYS ON 2026-09-23, AND THE SESSION THAT WAS OPEN COULD NOT SEE THEM.**
Environment variables load at session START. This is the same rule as every other credential here.

## RUN ORDER, for the first session that can see the keys

**Owner, before starting that session (one restart covers all of it):**
1. Approve the app with the store's AliExpress buying account: the console's Auth Management, or
   `https://api-sg.aliexpress.com/oauth/authorize?response_type=code&force_auth=true&redirect_uri=https://contactinboxroi-max.github.io/wavebreak8/callback&client_id=<App Key>`
   (that link follows AliExpress's published pattern and is unverified here). It ends on a GitHub
   404, which is correct. Copy the text after `code=` from the address bar.
2. Save it as the environment variable `ALIEXPRESS_AUTH_CODE`. **Never in chat.**
3. Start the new session straight away. The code's lifetime is unverified and a code is single-use.

**The session:**
1. `python aliexpress_api.py --check`: all of KEY, SECRET and AUTH_CODE should read "set".
2. `python aliexpress_api.py --exchange`: writes `.aliexpress_token.json` (gitignored). On an
   expired or used code, print `--auth-url` for the owner and stop.
3. `python aliexpress_api.py --product 3256807973542906`, then READ the raw file in
   `product data/ae_api/` and correct the parsing to the real field names before step 4.
4. `python aliexpress_api.py --shortlist`: the nine 2026-09-22 candidates; writes
   `product data/us_stock_reads.json`.
5. **Persist the token, or the next container loses it.** The owner opens `.aliexpress_token.json`
   in the session's files and copies `access_token` into the environment as
   `ALIEXPRESS_ACCESS_TOKEN`. Never through chat. Record the token lifetime the reply states here.
6. Record in this doc which endpoints actually answered, replacing "expected" with "observed".

## RUN ORDER EXECUTED 2026-09-23 (date checked against eBay's HTTP `Date` header). OBSERVED, not expected.

**Steps 1 to 4 and 6 ran. Step 5 (persist the token) is OWNER-ONLY and still open.**

1. `--check`: KEY, SECRET and AUTH_CODE all read "set". ACCESS_TOKEN not set, token file absent.
2. `--exchange`: **the code was accepted and a token came back.** This is the first proof that the
   IOP signature is right, because `/auth/token/create` is a signed call. Lifetimes the reply
   stated: `expires_in` **2592000** s (30 days, access token expires **2026-10-23 07:29 UTC**) and
   `refresh_expires_in` **5184000** s (60 days, refresh token expires **2026-11-22 07:29 UTC**).
   The code is now spent. Nothing in this repo refreshes the token yet, so after 2026-10-23 the
   owner approves again (step 1 of the owner list) unless a refresh call is added first.
3. `--product 3256807973542906`: **`aliexpress.ds.product.get` ANSWERED** (`rsp_code` 200, 24
   variants) and **`aliexpress.ds.freight.query` ANSWERED** on 7 of 8 variants that run. The
   parser's expected field names were right: `offer_sale_price`, `sku_price`,
   `sku_available_stock`, `sku_id`, `ae_sku_property_dtos` with `sku_property_name` and
   `property_value_definition_name`, and a "Ships From" property per variant. Three corrections
   went into `aliexpress_api.py`:
   - **A failed freight lookup read as a success.** DS replies fail INSIDE their wrapper
     (`result.success: false, code: 506`) beside a clean top level, so `error_of()` passed it
     through as an empty delivery line. It now checks `result.success` and `rsp_code`.
   - **`shipping_fee_cent` is DOLLARS, not cents.** It reads `"3.59"` beside
     `shipping_fee_format` `"$3.59"`. Commented in the code.
   - **The app is rate-limited.** Back-to-back freight calls drew `ApiCallLimit` "this ban will
     last 1 seconds" on 9 lookups in the first shortlist run. Calls are now paced 0.6 s apart with
     one retry. The re-run drew **0** ApiCallLimit errors.
4. `--shortlist`: all 9 products read, written to `product data/us_stock_reads.json`, raw replies
   in `product data/ae_api/`. Up to 8 US-shipping variants per product are freight-checked.

| Product | Lane | Freight quoted | What came back |
|---|---|---|---|
| 3256807973542906 | dry-bag-single | 8 of 8 | $6.41 (2L) / $7.88 (5L), US 4-10 days, **$3.59 shipping**, stock 0 to 2 |
| 3256812679592472 | trekking-poles | 2 of 5 | $11.34, US 3-9 days, free, stock 93 / 99 |
| 3256812168091417 | trekking-poles | 2 of 5 | $10.12, US 3-9 days, free, stock 96 / 99 |
| 3256812713054149 | camping-hammock | 2 of 2 | $6.87, US 3-9 days, **$2.99 shipping**, stock 994 / 995 |
| 3256812679604406 | water-shoes | 8 of 8 | $16.66, US 3-9 days, free, stock 1 to 8 per size |
| 3256811807683616 | water-shoes | 0 of 8 | 505 x5, 506 x3; stock 0 on 7 of 8 |
| 3256811912214100 | packing-cubes | 0 of 8 | 505 x7, 506 x1, **despite stock 42 to 50** |
| 3256812050059317 | pool-float | 0 of 1 | 505, despite stock 44 |
| 3256812781549956 | headlamp | 0 of 6 | 505 x4, 506 x2 |

**RE-READ 2026-09-23 ~09:58 UTC, same day, a later session. Prices, fees, delivery windows
and stock came back IDENTICAL on every quote that landed.** What moved is only which variants
answered: dry-bag 4 of 8 (was 8 of 8), each trekking-pole listing 3 of 5 (was 2 of 5),
water-shoes 7 of 8, and the second water-shoe listing quoted ONE variant ($13.72, $2.99
shipping, US 3-9 days, stock 1; the rest still 505). **505 held for a third run on
packing-cubes, pool-float and every headlamp variant**, so read those three as not quotable to
a bare `shipToCountry` US, not as a flake. The headlamp's real US prices ($9.32 to $23.14)
are all over its $6.20 budget, whatever the freight does.

**READ THE TABLE WITH THESE LIMITS, THEY ARE MEASURED:**
- **506 `DELIVERY_SERVICE_EXCEPTION` DOES NOT REPRODUCE.** The hammock read 506 on both variants in
  the first run and quoted cleanly on both in the second; one trekking-pole colour went the other
  way. Treat 506 as "no answer this time", never as "does not ship". Re-run before ruling out.
- **505 `DELIVERY_NOT_AVAILABLE_TO_YOUR_ADDRESS` held across both runs on packing-cubes** and does
  NOT track stock (42 to 50 units, still 505). The request sends only `shipToCountry` US, no
  address. Whether a real address changes it is UNTESTED.
- **A freight quote does not prove stock.** The dry-bag's stock-0 variants still got a US 4-10 day
  quote. Read `sku_available_stock` beside the quote, and note that a US-warehouse stock of 1 to 8
  per size is thin enough to sell out between the read and an order.
- **`free_shipping: false` on the dry-bag and hammock.** The $10 Choice-cart threshold in
  CLAUDE.md is a cart rule; this is the API's per-item answer and it is not the same thing.
- **Every price here is a CANDIDATE cost.** The cart is still authority (guardrail 2). The API
  prices look like sale prices (`offer_sale_price` is about half `sku_price`), so they may move.

**STEP 5 WAS NOT DONE, AND THAT IS THE CHOSEN PATH (2026-09-23).** The token was not persisted.
The owner could not open `.aliexpress_token.json` from their device (the GitHub app shows the
repo, and the file is gitignored, so it is never there), and copying the token into a sendable
file was refused by the session's own safety check ("Credential Materialization"), correctly.
**So the next session that needs AliExpress has NO token.** Run `--check`; if ACCESS_TOKEN reads
"not set", ask the owner to approve again (owner step 1 above, or `--auth-url`), save the new code
as `ALIEXPRESS_AUTH_CODE`, start a fresh session, and run `--exchange`. A code is single-use.

## SEALED 2026-09-23 (owner go): THE TOKEN VAULT AND THE WEEKLY RENEWAL. This supersedes step 5.

**The token no longer needs copying by anyone.** It is ENCRYPTED with a key derived from
`ALIEXPRESS_APP_SECRET` and kept as the only file (`ae_token.enc`) on its own branch,
**`claude/aliexpress-token-vault`**. A separate branch, so any session on any branch can reach it
and no merge can touch it. **Never merge that branch and never delete it.** A session looks for a
token in this order: `ALIEXPRESS_ACCESS_TOKEN`, the local `.aliexpress_token.json`, the vault.
Verified the same day: with the local file deleted, a real `--product` read unlocked the vault and
answered; a one-byte change to the ciphertext is REFUSED rather than decrypted to garbage.
**The encryption is stdlib (HMAC-SHA256 as keystream plus an HMAC tag)** because the distro's
`cryptography` is broken in this container (`_cffi_backend` missing) and pip cannot replace a
Debian-owned copy. Adding it to requirements.txt would break the session-start install.
**What the lock protects and what it does not:** anyone with the repo alone sees scrambled text.
Anyone with the repo AND the App Secret can read the store's AliExpress orders. It buys nothing.

**THE HARD LIMIT, MEASURED BY A REAL REFRESH: EACH OWNER APPROVAL LASTS AT MOST 60 DAYS.** A
refresh returned a new 30-day access token AND a new refresh token, but `refresh_token_valid_time`
did NOT move (2026-11-22 07:29 UTC before and after). So renewing can keep access alive only up
to the approval's own end, and **nothing automated can extend that. Only the owner approving again
does.** Current approval ends **2026-12-26** (owner re-approved 2026-10-27; the weekly routine,
fired by hand, exchanged the code and vaulted a 30-day access token). That day the first code the
owner saved was refused ("InvalidCode: Invalid authorization code", tried about 3 minutes after it
was saved); a second approval, copied only up to the next `&` and run within about 2 minutes,
worked. So copy the code alone and run `--renew` right after saving it.

**`python aliexpress_api.py --renew`** does the whole job: exchanges a NEW `ALIEXPRESS_AUTH_CODE`
if the owner saved one (a spent code is recognised by a hash stored in the vault and never
retried), refreshes when under 10 days of access remain, re-vaults, and prints **OWNER ACTION**
when fewer than 14 days of approval remain or it has lapsed.

**THE ROUTINE: "AliExpress token renewal (weekly)", `trig_011d3fc4T2CyTJgDVWRyGUtp`, Mondays 06:00
UTC**, a fresh session each run, push notification to the owner. It runs `--renew` and reports in
plain words. Weekly so that a code the owner saves is picked up within 7 days. **Whether a code
survives 7 days is UNVERIFIED**; if a run reports the exchange failed, the fallback is to start
any session right after saving the code and ask it to run `--renew`.

**THE OWNER'S WHOLE JOB, about every 60 days, when the notification says OWNER ACTION:**
1. Open the approval link (any session prints it with `--auth-url`) and approve.
2. Copy the text after `code=` from the address bar of the GitHub 404 page.
3. Replace `ALIEXPRESS_AUTH_CODE` in the environment settings with it. Nothing else.

**ROUTINE STATUS 2026-09-23: PROVEN, after one fix by the owner.** The first two test fires ran
in sessions with NO repository attached (a routine created through the tool stores no source),
so there was nothing to run, and both still ended "succeeded". **A routine run "succeeding" means
the session ended cleanly, not that the job landed.** The owner attached
`contactinboxroi-max/wavebreak8` in the routine's settings; the third fire read the vault and
reported correctly (30 days of access, approval to 2026-11-22). A push FROM a routine session is
still unobserved, because no refresh was due; the first real one is due around 2026-10-13, when
under 10 days remain.
~~**THE ROUTINE READS THE CODE FROM `claude/hormozi-store-constraint-ixwoz1` UNTIL IT IS MERGED**,
because master has no `aliexpress_api.py`. Deleting that branch before a merge breaks renewal.~~
**NO LONGER TRUE, checked 2026-09-24:** that branch is fully on master, which carries
`aliexpress_api.py` (since 356dbaa, 2026-09-23) and names `.aliexpress_token.json` in `.gitignore`.
The routine's own prompt already prefers master. Found by the staleness audit in
`docs/goal-driven-design.md` section 8.

**NO PLAINTEXT TOKEN FILE ANY MORE (fixed the same day).** The routine session found
`.aliexpress_token.json` sitting un-ignored: `.gitignore` named it only on the hormozi branch, so
on a master checkout the readable token was one `git add .` from being committed. (Since that
branch merged, master's `.gitignore` names it too; checked 2026-09-24.) The script now
writes the token ONLY to the vault and unlocks it in memory each run.

## ORDER TRACKING READ, 2026-09-24 (`order_guard.py`). OBSERVED, on a made-up order number.
- **`aliexpress.ds.order.tracking.get` IS PERMITTED.** With `ae_order_id` 8000000000000000 it
  answered `result.ret false, code 1001, "TRACKING DATA NOT FOUND"`, an application answer that
  only comes back after the permission check. This is the call `order_guard.py` uses.
- **`aliexpress.trade.ds.order.get` IS NOT PERMITTED:** `code 15, isv.insufficient-permission`.
  So this app can read a parcel's tracking but not the order itself (status, items, amount).
- **A real tracking reply has never been read.** No real AliExpress order number is on record in
  this repo. `order_guard.py` expects `tracking_detail_line_list` with `logistics_no`,
  `carrier_name` and `detail_node_list`, which is EXPECTED, not observed; it saves every reply to
  `product data/ae_api/<id>.tracking.json` (gitignored, it can carry the buyer's town) and stops
  on any other shape. The first real order settles it: read that raw file and correct the parser.
- `error_of()` does not catch this call's failure shape (`ret`, not `success`), so
  `order_guard.ae_track()` checks `ret` itself.

## ORDER CREATE IS PERMITTED, 2026-10-01. OBSERVED, on a product that does not exist.
- **Probe, run once on the owner's "run the probe":** `aliexpress.ds.order.create` with
  `param_place_order_request4_open_api_d_t_o` naming product id 1 and a fake US address answered
  `result.error_code PRODUCT_NOT_EXIST, is_success false`, an application answer that only comes
  back after the permission check. No order was created. The same minute, the control
  `aliexpress.trade.ds.order.get` answered `code 15, isv.insufficient-permission`, as on 2026-09-24.
- **An empty request proves nothing:** both calls answer `MissingParameter` before any permission
  check, so a probe has to carry the parameter.
- **The App Console shows two permission groups, both Active:** System Tool and
  AliExpress-dropship (owner's screenshot, 2026-10-01). The group page lists groups, not calls.
- **NOT OBSERVED, only reported by outside tools (Ali2Woo, ShopBase's connector):** an order made
  this way lands in the owner's AliExpress account as "Awaiting payment" and the owner pays it
  there; AliExpress cancels unpaid orders after a time not yet known. The first real call settles
  both. Reading the order's amount back stays impossible while `trade.ds.order.get` is refused,
  so the owner still gives the total paid for `order_prep.py --cart=`.

## ONE-PER-BUYER PROMO PRICES ARE VISIBLE IN `product.get`, 2026-09-24. OBSERVED.
- **Each SKU in `ae_item_sku_info_dtos` can carry `buy_amount_limit_set_by_promotion` and
  `limit_strategy`.** On the inflatable neck pillow (3256812778719351, global id 1005012965034103)
  all 3 US-stock SKUs read `offer_sale_price` 5.94, `sku_price` 66.09,
  `buy_amount_limit_set_by_promotion` "1", `limit_strategy` "create_order_fail": the $5.94 is a
  promotion for one unit per buyer, and an order past it fails. The 2026-09-23 raw read of the same
  item carries the same limit. The price after the promotion is NOT in the reply.
- **Organic prices read "999" or carry no field.** The remote organizer (1005009905982018) and the
  curtain lights (1005009559134196) carry none, and the owner's signed-in carts matched or beat their
  API prices. Of the 44 saved raw replies that carry the field, 36 have a limit of 1 on some SKU.
- **So this one-per-shopper risk no longer needs a signed-in cart to catch.** `aliexpress_api.product()`
  keeps both fields per SKU (`promo_limit`, `limit_strategy`); `one_per_buyer(sku)` is True under
  `REPEAT_QTY` (5). `--product` prints the mark beside the price, and `winner_match.py` marks the row
  and never lets it pass the $1.00 floor. `python aliexpress_api.py --selftest` covers the parse.
- **Not the same thing as the signed-out new-shopper price** (the neck fan's $1.09 in
  `supplier_check.py`). That one is shown only on the page and does not appear in this reply.
- **Live parts, read 2026-09-24:** all 38 parts that live listings use (`suppliers.parts()`) read
  cleanly, and **none** carries a one-per-buyer price on any option. `suppliers.py` still checks
  liveness only, not price; add the mark there if a live part ever shows one.
