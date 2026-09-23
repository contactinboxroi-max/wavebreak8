# AliExpress Open Service app. Built 2026-09-22, waiting on access.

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
