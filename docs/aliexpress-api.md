# AliExpress Open Service app. Built 2026-09-22, FIRST REAL CALLS LANDED 2026-09-23.

**WHAT THIS IS.** An app registered on `openservice.aliexpress.com` (App Console) so this store
can READ its own AliExpress order status and logistics tracking numbers through an API, instead
of copying them into eBay by hand. It is the dropshipping-side counterpart to the eBay Sell
APIs already in use.

**WHAT IT IS NOT, AND THE DISTINCTION IS LOAD-BEARING.** It does NOT place orders and no
approval will change that. Carting on AliExpress needs a rendered browser with a live session,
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
