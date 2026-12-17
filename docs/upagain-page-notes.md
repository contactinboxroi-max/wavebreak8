# Up Again page notes

Internal notes moved out of the public page source on 2026-12-17 (owner yes): Google and any visitor can read HTML comments. Kept here word for word.

## dog-stairs-for-older-dogs.html

### HTML comments

```
<!-- LIVE since 2026-12-01 (owner: "Yes, publish"). The older dog offer: docs/older-dog-offer-2026-12-01.md.
     Built in the masks page's pattern (public/masks/index.html), standalone on purpose until the owner says yes.
     Rules kept: no photo we do not own (grey boxes mark where photos go), no rating we do not have, no claim that it
     treats arthritis, eases pain, prevents injury or is vet approved. Every fact on the page is listed with its
     source at the bottom of this file. Price, promise, brand name and checkout wait on the owner.
     2026-12-04 (owner "1, 2"): design fixes from three Claude design skills, every word kept
     (docs/owner-decisions.md 2026-12-04), and the maker's size picture taken out of the gallery.
     2026-12-06 (owner: "Apply to the upagain lander", a reel of ten UI tips, instagram.com/reel/DgOXXIOtR2O): motion
     and touch only, every word kept, one line added ("Placing your order. One moment."). Marked "the reel's tips" below.
     2026-12-06 (owner "Yes" to the SEO changes, research/findings/2026-12-06-q-0199.md): the page moved from / to
     /dog-stairs-for-older-dogs (this file's name is the address; public/_redirects sends / here), the title and the
     heading start with the search words, and a canonical tag, sharing tags and a product data block were added. The
     block's price must equal pay.js's one-set price: tests/pay.test.mjs fails the deploy otherwise. No rating goes in
     the block until our own buyers' reviews exist.
     2026-12-07 (the domain job, docs/owner-decisions.md): the page's one address is now upagaindogs.com. The canonical,
     the sharing tags, the product data, sitemap.xml and robots.txt name it; every word on the page is unchanged.
     2026-12-08 DRAFT, waiting for the owner's yes (cloudflare/upagain/drafts/2026-12-08-funnel/README.md): the funnel
     stress test (owner: study reel DgcjTCqCGGJ, Mark Satterfield's six part sales page, and fix every reason a buyer
     will not buy; 10 shopper walk-throughs, 6 from the films and 4 from search, shopping results and shared links;
     docs/upagain-funnel-stress-test-2026-12-08.md). What changed is marked "funnel test" below. -->
<!-- funnel test: the fonts no longer hold back the first paint (measured on slow 4G: first text at 4.2 s). The text shows
     at once in Georgia and Arial, then takes the brand fonts when they arrive. -->
<!-- funnel test: "Money-back promise" moved from this bar to the line under the headline, so the first screen says it once -->
<!-- funnel test: the price and the promise in one line on the first screen (the reel's parts 1 and 6) -->
<!-- funnel test: real dates instead of a range (the script below fills them in; this line shows without it). The
         Christmas line was taken off on 2026-12-12 (owner: "remove the christmas line") -->
<!-- funnel test: the same promise, said as what the buyer gets rather than a test the dog must pass ("uses them within
         14 days" read to shoppers as a loophole). The terms are the policies page's, unchanged. -->
<!-- funnel test: shoppers saw "No PayPal account needed" above a big yellow PayPal button and read it as a trick, and
         no line said who handles the card -->
<!-- funnel test: a gift buyer could not tell whether the steps can go to another address or who claims the promise.
         Checkout ships to the address chosen in PayPal (functions/pay.js reads it); policies.html: ask by email with the
         order number. -->
<!-- funnel test: the reel's parts 2 to 4 for a shopper who did not see a film: the problem in owners' own situations,
       what doing nothing costs, and the other choices, said honestly -->
<!-- funnel test: "Everything you get" listed a plan, a measurement, shipping and a promise as if they came in the box -->
<!-- funnel test: each step's height added (a short legged dog's first question), the footprint given as the maker's
         own measure instead of a range, and the limits said as a plain "not for you" -->
<!-- funnel test: the reel's part 6, what happens next, step by step (docs/upagain-orders.md, thanks.html, policies.html) -->
<!-- funnel test: "Who we are" moved up beside the pay buttons; the address is the shop's own (hello@upagaindogs.com
       forwards to the owner, docs/owner-decisions.md 2026-12-07 item 8) instead of a personal Gmail -->
<!-- funnel test: the bar starts hidden and shows only once the headline has scrolled away (it covered the headline on the
     first screen of every phone and computer we tried) -->
<!--
SOURCES FOR EVERY FACT ON THIS PAGE
- 4 steps, 18 in top, beds up to about 23 in, about 28 x 16 in (Petfairs' size guide), 7 in steps, high density foam, washable zip off cover, non slip
  bottom, carry handle, arrives compressed and takes 24 to 48 hours: Petfairs item UUWWU0200502, its size guide and
  description, read 2026-12-01 (research/findings/2026-12-01-q-0169.md).
- Ships from a US warehouse, US only, free shipping: Petfairs shipping policy, read 2026-12-01.
- Damaged: Petfairs covers defects reported within 7 days of delivery with photos (its policy).
- "small dogs up to 25 lb": the owner, 2026-12-01, from q-0171 (235 foam step owners: 83% happy up to 15 lb, 59% from
  16 to 25 lb). The supplier states no weight limit.
- Two pieces, zip together: the supplier's photos; buyers of the same steps at another store said the top can slide
  off (q-0170).
- $69 launch, then $89; two sets $119; the 14 day promise: the owner, 2026-12-01 (docs/owner-decisions.md).
- 3 to 8 days: Petfairs 3 to 7 calendar days after payment, plus up to a day for us to place the order (Claude's estimate).
- Some dogs need a few days and treats: owners' reviews of dog steps (q-0165, q-0167).
- Waiting by the bed to be lifted: owners' own reasons for buying steps (q-0165).
- Buy box photos (2026-12-03): Petfairs' own 1000 px photos of each colour (item UUWWU0200502, its colour picker
  images), replacing 640 px copies that looked soft. steps-*-2.webp: that same photo placed twice, to show what two
  sets are; nothing added or changed in the unit. maker-*.webp swapped for Petfairs' 1000 px originals the same day.
- Two sets "SAVE $19 vs two singles": two single sets at today's $69 each ($138), against $119 for two (owner, 2026-12-01).
- "$20 OFF" and "SAVE $20": $89 minus $69, the launch price and the price after the first 50 (owner, 2026-12-01).
- Photos: the maker's own photos only (maker-*.webp, steps-*.webp, Petfairs item UUWWU0200502). No made-with-AI photo,
  no photo, rating or quote from another store's buyers (Google Shopping fix, docs/owner-decisions.md 2026-12-17).
- The Christmas order-by line (cut-off December 14): shown 2026-12-08 to 2026-12-12 (3 to 8 days delivery plus a day for ordering by hand, to arrive by December 23); taken off 2026-12-12 (owner).
- Not on this page on purpose: any health claim. The maker's size picture (img/maker-sizes.webp), taken out of the
  gallery 2026-12-04 (owner "1, 2"): it is labelled 4-Step but draws five standing levels, while every photo of the
  unit shows four. Its numbers stay in the fit table, from Petfairs' size guide and description.

FUNNEL TEST DRAFT, 2026-12-08 (waits for the owner's yes; docs/upagain-funnel-stress-test-2026-12-08.md)
- Decision 2: the struck $89, "$20 OFF",
  "SAVE $20" and "first 50 families, then $89" came off. The price test (product data/brand_ab.json,
  up-again-price-89-2026-12) still moves one set to $89 at paid order 51.
- Footprint about 28 x 16 in: Petfairs' size guide (q-0169), the unit we ship. The old range, which mixed in the other
  store's 24 x 15, read as a shop that does not know its own product.
- Each step about 4.5 in high: 18 in over 4 steps (arithmetic; the size guide gives no single step height).
- Foam 35D high density: Petfairs' listing for UUWWU0200502 (q-0169).
- 730 lifts a year: two a night (up, and down again) times 365.
- "Sound familiar?": owners' own situations elsewhere, experts/brands/up-again/audience.md: asking at the bedside
  [S4], "we bring her up and put her down" [S6], "she's started to miss" and being woken at night [S5].
- Put the bed on the floor: owners who did, audience.md [S7].
- A ramp to the same height takes more floor space: a slope is longer than steps that reach the same height.
- Similar steps from about $30: US web search, 2026-12-08, search summaries, not opened: YeYeBest 4 step $29.99 and
  Niubya $39.99 (Walmart), Heeyoo $33.24 (Chewy).
- Arrival dates: 3 to 8 days from the visitor's today (the range above), worked out in the browser.
- Ship to another address: checkout uses the shipping address chosen in PayPal (functions/pay.js reads it and refuses
  a non US one before any charge). Claim the promise with the order number: policies.html.
- Your card goes into PayPal's own form: the card button is PayPal's (SDK, enable-funding=card); the card number goes
  to PayPal, never to this site.
- Within a day we place your order, and tracking by email: docs/upagain-orders.md steps 2 and 3; thanks.html.
- Reviews asked about 10 days after delivery and shown as written with the buyer's OK: docs/upagain-orders.md step 5.
- "Run by one person, Liron. The steps ship from a warehouse in the US.": policies.html's contact line
  (docs/owner-decisions.md, 2026-12-06 to 07, "Yes 123"), with the country taken off and the owner's first name and
  photo added (owner, 2026-12-08, decisions 4 and 9). img/liron.webp: the owner's own photo, sent 2026-12-08.
  hello@upagaindogs.com: the same file, 2026-12-07, item 8.
-->
```

### Script comments

```
// PHOTOS: arrows and dots so a mouse can move the gallery (touch still swipes), and a click opens a photo full size.
// Expand the same element: where the browser can (View Transitions), the photo grows from its place on the page into
// the full view and shrinks back into it on close; elsewhere it opens and closes at once, as before.
// Rubber band, and a big target (Fitts): on a phone the whole photo is the control. Drag it down to close, sideways for
// the next photo; it follows the finger with growing resistance and springs back if let go short of the line.
// Choices: which pack and which colour. The price shown is the page's; the price charged is set by functions/pay.js.
// Crossfade with blur: the next colour's photo is fetched first (a still-loading photo says so, H), then melts in.
// Pulse to confirm: the total says the new choice and pulses once, so the change is felt, not only read
// A. the bar steps down while the choices or the pay buttons are on screen, and comes back after.
// funnel test: it also stays down until the headline has scrolled up off the screen, so it never covers the headline.
// funnel test: when it arrives, as dates (3 to 8 days from today, the page's own range).
// GET THEM scrolls to the choices without writing #buy into the address, so a reopened or shared link starts at the
// top (owner "Yes", 2026-12-06). Without script the plain #buy link still works.
// THE VISIT COUNT (owner "Yes", 2026-12-03, for the price test; functions/count.js): one plain daily total, sorted
// only by a ?src= tag on our own links (ig, fb, tt; "test" for our checks) or by the in-app browser it opened in.
// No cookie, nothing kept on the device, no identifier, and nothing sent but the visit and that tag. A browser run by a
// program (navigator.webdriver: our checks, a robot) sends nothing (owner "Yes", 2026-12-08).
// CHECKOUT, as on the mask page: PayPal's own buttons on this page; /pay sets the price and takes the payment.
// Until the owner sets the PayPal keys on the site, /pay answers with no client id and the page says "Checkout opens soon".
// Doherty: the buyer's yes in PayPal gets an answer at once, not after our server has taken the payment.
```

## policies.html

### HTML comments

```
<!-- Up Again shipping, refunds and privacy (owner: "3. fix", 2026-12-01). Live since 2026-12-01. Every line matches what
     the store does: PayPal takes payment, the owner places the order with a US warehouse supplier, nothing else is
     collected. No tracking scripts are on the Up Again pages. Since 2026-12-03 the shop page counts visits (owner
     "Yes"; functions/count.js): plain daily totals, no cookie, no identifier, no IP address kept. The "Cookies and
     counting" line below says so; any other counting added must be said there too. PayPal's buttons script keeps
     "__paypal_storage__" in the browser's local storage as soon as the page opens, before any payment (read
     2026-12-03 in a browser); the same line says so. -->
```

### Script comments

```
// Back to where the reader was on the page, not its top (theecommguy's tip 4, owner 2026-12-06). A reader who came
// from elsewhere still gets the plain link.
```

## thanks.html

### HTML comments

```
<!-- Up Again thank you page and the first three days plan the main page promises. Live since 2026-12-01; stays noindex (only buyers reach it).
     The plan is written from owners' own reviews of dog steps: treats on each step, a few short tries a day, some
     dogs need a few days (research/findings/2026-12-01-q-0165.md, q-0167, q-0170). No health claims. -->
```
