# Operating wavebreak8 from a Mac (travel setup)

Written for a six-week trip (Japan, then Thailand) with no access to the usual
Windows machine, working from a borrowed MacBook. Goal: fulfill orders with the
least manual work, and nothing else mandatory.

The short version: the fulfillment path is portable and needs two pip packages.
The only thing that does not travel is the `.env` file.

---

## 0. Before you lose access to the Windows machine

**This is the one irreversible step. Everything else can be done later from anywhere.**

Copy `.env` off that machine. It sits in the repo root next to `CLAUDE.md`.

It is gitignored (`.gitignore` blocks `.env` and `*.env`) and has never been
committed, verified against full history across all branches. So cloning the
repo will NOT bring it. There is no copy on GitHub, and no way to recover it
from this repo. If it is lost, the credentials must be re-minted from
developer.ebay.com plus a fresh consent flow via `oauth.py`.

Order fulfillment reads only four values:

```
EBAY_ENV=production
EBAY_PRODUCTION_APP_ID
EBAY_PRODUCTION_CERT_ID
EBAY_PRODUCTION_REFRESH_TOKEN
```

Trading `GetOrders` authenticates with the OAuth token alone, so `EBAY_DEV_ID`
is not needed for this path. Copy the whole file anyway. It is the same effort
and the other scripts want the policy IDs.

`EBAY_PRODUCTION_REFRESH_TOKEN` is the value that matters most. eBay user
refresh tokens last about 18 months, so it will outlive the trip. Access tokens
are minted from it at runtime and last two hours, which is handled automatically.

**Transfer it through a password manager or an encrypted note.** Not email, not
chat, not a screenshot in the camera roll. Do not paste it into a Claude
conversation, and never commit it.

---

## 1. Set up the Mac

macOS ships with `python3`. Check it is 3.8 or newer:

```sh
python3 --version
```

Clone and install. A virtualenv keeps this off your partner's system Python:

```sh
git clone <repo-url> wavebreak8
cd wavebreak8
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

That installs `requests` and `python-dotenv`. That is the entire dependency set
for fulfillment and for every read-only audit.

Now put `.env` in the repo root. Then:

```sh
python3 preflight.py
```

`preflight.py` is read-only and checks the whole chain in dependency order:
python version, packages, `.env` presence, the four credentials (reporting only
SET or MISSING, never values), both registry files, the fulfillment coverage
join, token minting, and one real `GetOrders` call. It prints READY or lists
what failed. Fix the first failure and re-run, since they cascade.

Seeing READY means `order_prep.py` will work.

---

## 2. Daily order flow

Unchanged from the Windows workflow:

```sh
python3 order_prep.py <buyer-username-or-name>
```

It resolves the buyer's unshipped order into a prep plan: which AliExpress items
to order, which exact variant to pick on each PDP, and the ship-to address to
enter at checkout. It is read-only and orders nothing.

Then the cart step, and the standing rule holds everywhere: **stop at cart, owner
pays.** Claude never pays.

### Driving the cart

On Windows this ran through Chrome MCP logged into AliExpress as "liron".

**Two things do not travel with the clone, and neither is recoverable from git.**

1. **The MCP configuration.** It lives in the Claude client config on the
   machine, not in this repo. Nothing in the repo records which browser MCP
   server was used, so there is no exact package name to reproduce here. Pick
   one when you install Claude Code on the Mac and configure it there.
2. **The AliExpress session.** `scrape.py` keeps a persistent browser profile at
   `.ae_profile/`, which is gitignored. A fresh clone has no logged-in session
   and no captcha trust. You will log in again on the Mac.

**Expect bot friction on the first run.** AliExpress is actively hostile to
automated browsers, and `scrape.py` is built around that: persistent profile,
pinned user agent, US cookies injected, `--disable-blink-features=Automation
Controlled`, and an explicit reCAPTCHA wait that asks you to solve it by hand
once so the profile is trusted afterward. Whatever browser Claude drives will
meet the same defenses. Budget for solving a captcha the first time, and prefer
a setup that persists its profile between runs, otherwise you re-solve every
session.

So: log in once, solve anything it shows you, and confirm the top-nav flag reads
US before the first cart.

Force US shipping context every time. AliExpress defaults to IL on this account
and prices differ:

```
https://www.aliexpress.us/item/<id>.html?shipTo=US
```

The standing rule is unchanged and does not relax because the browser is
automated: **stop at cart, owner pays.**

### If the browser route stalls mid-trip

`order_prep.py` is pure API and does not depend on any of the above. It prints
the supplier URLs, the exact variant to pick, and the ship-to address, so you
can always cart by hand. Slower per order, but it is a real fallback rather than
a dead end, and it is worth knowing that before you are relying on it.

Note that `scrape.py` additionally needs `playwright` plus a browser download
(`python3 -m pip install playwright && python3 -m playwright install chromium`).
That is only for scraping supplier PDPs when building or repairing a listing.
Fulfillment never calls it.

---

## 3. Image and video composition

This used to be the section saying composition did not work on a Mac. It does
now. The 20 `compose_*_images.py` scripts and `compose_video.py` no longer
hardcode `C:/Windows/Fonts`, they call `fonts.py`, which resolves the same
logical font names on any platform.

It is not installed by default, since fulfillment does not need it:

```sh
python3 -m pip install -r requirements-media.txt
python3 fonts.py
```

`fonts.py` run directly prints how every font resolves on this machine, marking
each `ok` (the real face) or `sub` (a substitute). Do that before composing, not
after.

**On macOS you should see `ok` for the four fonts that matter.** Arial, Arial
Bold, Arial Black and Impact all ship in `/System/Library/Fonts/Supplemental`,
so a Mac renders with the same faces Windows used and output matches. Segoe UI
and Calibri are Windows-only and fall back to Arial. Nothing depends on them:
they were already second and third choices behind Arial in `compose_video.py`.

**Re-rendered images will not be byte-identical to what is committed**, even
when the font is the same, so do not blind-commit regenerated art. Look at it
first. If a font ever resolves as `sub` on a machine you publish from, treat
every text position as suspect, since substitute faces have different metrics
and panels are laid out by measured text width.

## 4. What still does NOT work on macOS

**Anything requiring the browser for supplier liveness.** Same as always: a
plain fetch of an AliExpress PDP returns an SPA shell that looks identical for a
live item, a dead item, and a redirect. Liveness needs a rendered page. See
`supplier_audit.py`, which covers the offline half only.

---

## 5. Note on using a borrowed machine

You are putting production credentials for a live seller account on someone
else's laptop. Worth being deliberate about:

- Keep everything inside the repo directory and the virtualenv.
- `.env` is gitignored, so a stray `git add .` will not commit it. Do not
  override that.
- When the trip ends, delete the clone, including `.env`. If you would rather
  not think about it later, rotate the refresh token when you get home. That
  invalidates whatever remains on the machine.
