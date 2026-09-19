# The wavebreak8 brand system

Written 2026-09-19. This is the DESIGN system: colours, type, layout, and the rules that
keep the four surfaces looking like one store. `docs/identity.md` is the different
document and stays the authority on POSITIONING (who the store is for, what it sells,
why it is honest). Where the two touch, this file cites that one rather than restating it.

It is meant to be USED. Section 9 turns it into rules a script can enforce, because a
brand document that cannot settle an argument is decoration.

## 1. Why this exists

The palette was split across about 26 compose scripts. TEAL was `#0EA5E9` on the older
kits and `#0D9488` on the newest ones. NAVY was three different values. The red CTA band
`#DC2626` is not in any brand palette at all. Band heights ranged from 210 to 300 pixels
for no reason anybody recorded.

That is not a brand system, it is 26 separate taste calls, and nothing in the repo could
tell you which one was the brand one. `brand.py` is now the single source, everything is
a ROLE rather than a raw colour, and a palette swap is one constant.

## 2. The surfaces that actually exist

Measured, not assumed. This list is short and two things are deliberately missing from it.

| Surface | Size | File | How it gets there |
|---|---|---|---|
| eBay profile photo | 800x800 | `brand/avatar.png` | upload by hand, no API |
| eBay listing images | 1600x1600 | `kit images/*.png` | `*_images_apply.py` via EPS |
| eBay listing description | HTML | per-kit `DESC_HTML` | `*_apply.py`, offer + item |
| Pinterest avatar | 800x800 | `brand/avatar.png` | upload by hand |
| Pinterest cover | 800x450 | `brand/cover.png` | upload by hand, size UNVERIFIED |
| Pinterest pin | 1000x1500 | `kit images/pins/*.png` | `pinterest_pins_ui.py` |

**There is NO eBay storefront, billboard or store logo, and this is settled.** On
2026-09-19 Trading `GetStore` returned Ack Failure, ErrorCode **13003** "User must have a
store subscription". Those three surfaces only exist for sellers with a Store
subscription. `compose_brand_images.py` used to write a 1600x400 "store banner" that
nothing could ever have uploaded, and it was removed rather than left sitting in `brand/`
looking authoritative. If a Store is ever added, the billboard is the cover art at
1600x400, which is one call to `brand.horizon()`.

## 3. Colour

Roles, never raw colours. `brand.col("deep")`, never `(7, 51, 84)`.

| Role | Palette C (sea glass, ACTIVE) | Palette A (golden hour) | Palette B (navy and teal) | What it is for |
|---|---|---|---|---|
| `sky` | `#E0F2F1` | `#FFE0B2` | `#E0F2FE` | gradient top stop, branded hero field |
| `sky2` | `#99F6E4` | `#7DD3FC` | `#7DD3FC` | gradient second stop |
| `teal` | `#14B8A6` | `#0EA5E9` | `#0D9488` | BRAND ACCENT. Gradient stop only |
| `sea` | `#115E59` | `#0369A1` | `#0F766E` | mid tone, safe under white text |
| `deep` | `#0F3D3A` | `#073354` | `#0C4A6E` | bands, footers, dark text surfaces |
| `gold` | `#F59E0B` | `#FFD678` | `#FACC15` | the accent: underlines, price bands |
| `sun` | `#F0FDFA` | `#FFF7D6` | `#ECFEFF` | sun disc |
| `surface` | `#FFFFFF` | `#FFFFFF` | `#FFFFFF` | product background |
| `surface_alt` | `#F8FAFC` | `#F8FAFC` | `#F8FAFC` | secondary background |
| `ink` | `#111827` | `#111827` | `#111827` | primary text on light |
| `ink_soft` | `#6B7280` | `#6B7280` | `#6B7280` | secondary text on light |
| `on_dark` | `#FFFFFF` | `#FFFFFF` | `#FFFFFF` | text on deep, sea or navy |

### The contrast rule, and it is measured rather than felt

**WHITE TEXT GOES ON `deep`, `sea` OR NAVY. NEVER ON `teal`.**

Measured on the ACTIVE palette C:

| Combination | Ratio | Verdict |
|---|---|---|
| ink on `surface` `#FFFFFF` | **17.74:1** | excellent, body copy |
| white on `deep` `#0F3D3A` | **12.01:1** | excellent, bands and footers |
| ink on `gold` `#F59E0B` | **8.26:1** | good, price bands |
| white on `sea` `#115E59` | **7.58:1** | good |
| **white on `teal` `#14B8A6`** | **2.49:1** | **FAILS, do not use** |

The last row is the important one. Most of the hero images composed before this document
put white Impact text on the brand teal, and on palette A that combination is **2.77:1**.
It is not a matter of taste: white on it is below every accessibility threshold there is.
That is why every band in this system is `deep`, and why the pin price band is `gold`.

`teal` is still the brand accent. It stays a gradient stop and a highlight. It is simply
never a background for text.

### The red CTA band is gone

`#DC2626` appeared on about 12 hero images. It is not in either palette, it fights the
product for attention, and the treatment it belongs to is not the one the store uses any
more. A call to action is a legitimate thing to have; it just has to be the brand's
accent, which is `gold`.

## 4. Typography

### The display face ships in the repo

`brand/fonts/Anton-Regular.ttf`, SIL Open Font License 1.1, license in the same folder.
Fetched by `_fetch_brand_fonts.py`.

**Why it is in the repo rather than named from the OS.** Every other compose script asks
Pillow for a Windows font by name. On Linux those names do not resolve, so
`.claude/hooks/session-start.sh` symlinks them onto Liberation Sans. That means "Impact"
renders as a NON-CONDENSED face on Linux and every title is a different width on the two
machines, silently, with no error. A font loaded by path from the repo renders identically
everywhere.

Two alternatives are kept in the folder because the owner has not reviewed the render-off:
Archivo Black (much wider, re-flows every title) and Barlow Condensed ExtraBold (rounder,
more technical). Swapping is one line, `brand.DISPLAY_FONT`.

### Body text stays on Arial

Arial and Liberation Sans are metric-compatible, so `arial.ttf` and `arialbd.ttf` ARE
already identical across both machines. Nothing is gained by moving them.

### The type scale, and the tracking rule

Tracking is SIZE-SPECIFIC: large display text gets negative tracking, small text gets
slightly positive. A single value for every size is wrong somewhere by construction.

| Role | Size | Tracking | Line height | Face |
|---|---|---|---|---|
| `wordmark` | 132 | -0.02 em | 1.0 | display |
| `display` | 150 | -0.02 em | 1.05 | display |
| `title` | 96 | -0.015 em | 1.1 | display |
| `subtitle` | 42 | -0.005 em | 1.25 | body bold |
| `label` | 38 | 0 | 1.2 | body bold |
| `caption` | 30 | +0.01 em | 1.3 | body bold |

Use `brand.role("title")` to get font, size and tracking together, and
`brand.draw_text()` to draw it. Plain `draw.text()` ignores tracking, which is the whole
point of the scale.

## 5. The wordmark

`wavebreak8`, lower case, always. Display face, `on_dark`, soft shadow, and the gold
underline on the avatar only.

Drawn by `brand.wordmark()` so the mark is literally the same mark on the avatar, the
cover, a pin and a video end card. The avatar is CIRCLE-SAFE: eBay renders a profile photo
as a circle in some placements, so the mark and its underline stay inside the centre disc
and nothing important sits in a corner.

## 6. Layout

### The two hero templates, and why there are two

Both live in `brand.py` as `hero_clean()` and `hero_branded()`. They are different jobs, so
choosing both is correct rather than indecisive.

**Position 0 uses `hero_clean`: the product alone on white, nothing else in the frame.**

Three reasons, and the third decides it:

1. **eBay's own picture standards discourage text, borders and watermarks on a PRIMARY
   image.** This is a platform rule, not a preference, and violating it is a ranking
   exposure on top of a click-through one.
2. The best-clicking listing in this store is a legacy raw product shot filling the frame.
3. **The store is ALREADY RUNNING A LIVE TEST on this exact question**, on dive-nav
   158112804122, with a 637 impression / 0 click baseline and a readout around
   2026-10-16. A signed hero everywhere would pre-empt its answer. A clean hero does the
   opposite: it makes the store consistent with the hypothesis under test and leaves
   dive-nav's own before and after intact.

**Positions 1 and up use `hero_branded`: a soft tinted field, a white card, the promise.**
That is where a buyer who has already clicked gets the store's message.

The branded frame is the H10a geometry with the H10c tint: **a flat `sky` field, not a
gradient**. A gradient behind a card competes with the card's edge, and a flat field lets
the card read as one object.

Be strict about what the dive-nav test can prove, because the evidence is genuinely mixed.
A control read on an unmerged branch found the banner is NOT disqualifying by itself
(pro-dive carries one and ranks #15 of 2350), and image COUNT separated the listings in that
read. So the clean hero is a documented default, not a settled finding, and it is the first
thing to revisit if the 10-16 readout moves.

### The pin layouts are UNDER TEST, not chosen

Eight layouts are live in `brand_pin_styles.py`, split into two families:

- **P3 family (no bands at all):** `P3a` control, `P3b` rule above the price, `P3c` promise in
  caps, `P3d` price only.
- **P8 family (coloured bands):** `P8a` control, `P8b` head only, `P8c` thin foot,
  `P8d` head and foot swapped.

Compose any of them with `python compose_pin_images.py <key> --style P3b`. The test, its
hypothesis and its read date are registered in `product data/brand_ab.json`, and the
reasoning for what is testable at all is in `docs/brand-testing.md`.

### Bands

One height per surface, from `brand.SURFACES`. The old 210/226/250/272/300 spread was
arbitrary. Bands use `deep`, and the price band uses `gold`.

## 7. The promise line, and the guarantee sub-line

`brand.PROMISE` is carried FIRST on every surface. The per-listing guarantee brand
(Clear-View, Stay-Dry, Smooth-Sailing, and eight more) becomes the SUB-LINE.

`docs/identity.md` measured 11 guarantees across 16 listings and called it noise rather
than a system: a buyer who saw two listings would have no reason to connect them, so every
listing paid full price to establish trust and none of it compounded.

**The promise is "The layer around your gear"**, chosen because it is the only option that
unifies a dry bag, a compass and a pair of fishing pliers under ONE idea, which is the
entire job. It is a direct compression of the position `docs/identity.md` measured.

It is also the most ABSTRACT of the candidates, so two things follow and both bind:
the sub-line must always carry something concrete, and listing copy must keep explaining
what the kits actually are.

**The 11 guarantees are not renamed in a batch.** On a rehab account that is 16 listing
revisions for a cosmetic gain. They decay naturally: the next listing and every rewrite
carries the promise first and its own guarantee second.

## 8. The honesty constraints

These are not style rules and they do not bend for a design. They are the store's moat,
they are already enforced in code (`autonomy.NEVER_CLAIM_BY_LISTING`,
`fishing_tool_kit_apply.guard_copy()`, `selfcheck.py`), and a brand system that made them
harder to honour would be a regression.

- **No em dashes, anywhere.** Chat, drafts, listings, buyer replies, code, commits.
- **Never put an unverified claim on an image.** An image is not a place where a spec can
  be softened or hedged, and the store's whole position is that its photos show what
  ships. Ski travel kit says UNPADDED on the hero. That stays.
- **Never a stock or AI photo of a product we do not sell.** This is the
  not-as-described failure class, and it is why `docs/vendor.md` declined the design
  resources repo.
- **The product shown is the product that ships.** The pin images reuse the listing's own
  hero PNGs precisely so a pin cannot show something the listing does not.
- **A refused claim stays refused.** XXL and "shoulder strap" on the scuba gear bag, the
  word "padded" on the ski kit, any 5 to 7 piece count on the fishing kit. Do not add one
  back because a layout has space for it.

## 9. Rules a script can enforce

1. Colour comes from `brand.col(role)`. A raw hex in a compose script is a bug.
2. Text is drawn with `brand.draw_text()`, so tracking applies.
3. Fonts are loaded with `brand.load()`, which FAILS LOUD. Pillow's silent fallback
   renders text at about a fifth of the intended width and raises nothing, so a missing
   font must be an error rather than a wrecked asset that reports success.
4. White text never goes on `teal`.
5. Position 0 of a listing gallery carries no text.
6. New assets are named for their destination. If nothing uploads a file, do not produce
   it.
7. `python brand.py` prints the active system. A render can say which system made it.

## 10. What changed, and what deliberately did not

**Changed:** `brand.py` added. `compose_brand_images.py` and `compose_pin_images.py`
rewritten on it. The billboard asset removed. The em dash in the old billboard subtitle
removed. `brand/avatar.png` and `brand/cover.png` replace `brand_avatar.png` and
`brand_billboard.png`, both of which are in git history.

**Not changed, on purpose:** prices, titles, item aspects, promoted bids, videos, order
flow, `listings.json` and `fulfillment.json`. A brand system that moves a price is a
pricing change wearing a design costume.

**The 2026-10-16 freeze was overridden by the owner on 2026-09-19**, so the listing
re-skin runs before the readout. The cost was stated and accepted: the readout then
carries delivery and brand together, and if it says pivot, the re-skin was spent on lanes
being abandoned. One guard survives the override: **dive-nav 158112804122 position 0 does
not change before 2026-10-16**, because it is the live image test.

## 11. Open questions

- **The Pinterest cover size is UNVERIFIED.** 800x450 is the working assumption. Confirm
  in the UI at first upload and correct `brand.SURFACES["pin_cover"]`.
- **The eBay profile photo could not be read** without a browser, so whether the old
  `brand_avatar.png` was ever uploaded by hand is UNKNOWN. Check before uploading the new
  one, so the change is a deliberate one.
- **The Pinterest palette split** is pre-registered in the plan: golden-hour A against
  navy/teal B, one variable, paired within listing, read at four weeks. Directional only.
  The traffic cannot carry a significance claim and pretending otherwise is the mistake
  the promoted-bid A/B already made.
