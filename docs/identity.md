# What wavebreak8 is

Written 2026-08-20, from evidence already in this repo rather than from ambition. Until now
the store had 16 per-listing personas and no store-level identity, which meant every new
decision was re-argued from scratch and nothing connected one listing to the next.

This is meant to be USED. The last section turns it into decision rules, because an
identity document that cannot settle an argument is decoration.

---

## Who it is for

Read the 16 kits together and one audience falls out, though nobody ever wrote it down:

**People at the water's edge who already own the expensive thing and are missing the layer
around it.**

Not one kit sells a hero item. No wetsuits, no kayaks, no rods, no boards. Every single one
sells the supporting layer: the bag that carries the wet gear home, the anti-fog that makes
the mask usable, the strobe that backs up the torch, the mat you stand on to peel a wetsuit
off in a car park.

That is a real position, and a defensible one. The hero-item lanes are dominated by brands
and price. The support layer is fragmented, unbranded, and full of buyers who already
demonstrated they spend money on this hobby.

The one outlier is the ski kit, which is the same shape (transport for gear you already own)
in a different season. It is not a category drift, it is the same thesis in snow.

## What it actually sells

Curation and honesty, delivered as a bundle. Concretely, a buyer pays for:

1. **Not sourcing four items from four sellers.** The fishing kit is four tools from four
   different AliExpress sellers. Assembling it yourself is four shipments and four risks.
2. **Someone having checked.** The image-integrity audit, the variant checks, the BOM
   verification. Every kit ships what the photos show, which is not true of the lane.
3. **A US-facing returns position.** 30 days, seller pays return shipping. That is above
   market for this category and it is a real cost we absorb.
4. **Copy that does not lie.** See below. This is the actual moat.

**Be straight about the limit.** A determined buyer can source the components cheaper. The
margin is a convenience and curation fee, not a secret. That is a normal retail proposition
and it does not need dressing up, but it does mean the store cannot win on price and should
stop trying.

## The values, which are already enforced in code

This is the unusual part, and it was operating long before anyone called it a value system.
Every one of these is a place the store gave up easy money to avoid an overclaim:

| Listing | The lane does this | We do this instead |
|---|---|---|
| Ski travel kit | implies airline-grade protection on this exact bag | says **UNPADDED** on the hero image, in the value panel and in bullet 1 |
| Fishing tool kit | pads piece counts (top comp is a "7-Piece" whose extras are sheaths) | says **"4 real tools. No padded piece count."** |
| Dive light | "90000LMS", "300000LM 5*leds" (measured in the live lane, 2026-08-20) | honest IP68 / 100M, real lumens |
| Scuba gear bag | a 60L comp calls itself XXL | refuses XXL and refuses "shoulder strap", because neither is documented |
| Kayak deck bag | implies waterproof | says the bag is **MESH**, the pouch is the waterproof piece |
| Surf changing mat | implies submersible | says waterproof-**LINED**, not submersible |

These are not aspirations. `autonomy.NEVER_CLAIM_BY_LISTING` refuses copy that breaks them,
`fishing_tool_kit_apply.guard_copy()` hard-fails a build that drops the honest line, and
`selfcheck.py` audits every live title against them on every run.

**The value in one line: we would rather lose the click than win the return.** On an account
at 83.3% feedback that is not just ethics, it is arithmetic. One overclaim-driven return plus
a negative costs more than the sales the overclaim wins.

## Is it helpful and fair?

Honestly assessed rather than asserted:

**Fair.** Delivery is `EconomyShippingFromOutsideUS`, which names itself. Handling is 2 days.
Returns are 30 days with the seller paying return shipping. Nothing about origin, timing or
contents is hidden, and the honesty rules above go further than the category norm in the
direction that costs us money.

**Helpful.** Genuinely, for the buyer who wants the supporting layer without becoming a
sourcing project. Less so for a buyer who enjoys sourcing, and that buyer is not the target.

**The honest weakness.** Shipping is slow because it is China-direct. That is disclosed but
it is still the thing most likely to disappoint, and no amount of good copy fixes it. The
right response is to keep the handling promise (2 days) tightly, because it is the only part
of the delivery clock we control.

---

## What this makes it adaptable to, and what it does not

**Adaptable, structurally.** The autonomy system is built on action CLASSES, not products, so
it does not care what is being sold. `_templates/` starts a new kit from a clean base rather
than a copy of the last one. Categories are resolved by GetItem-tallying live comps, which
works in any leaf. The store has already published clean into Snow Sports and Fishing, two
categories it had never touched, on the first commit each time.

**Mutable, deliberately.** `decisions.json` freezes decisions with an expiry date so they can
be revisited rather than calcifying. `lessons.json` is regenerated whole from evidence.
`calendar.json` forces dated commitments to resurface. Nothing here is designed to be
permanent except the honesty rules and the owner-only boundaries.

**What it is NOT adaptable to, and this is the real constraint:** the rehab velocity cap. One
listing at a time, 2 to 3 store-wide actions a day. Any strategy requiring a fast catalogue
pivot is off the table until the account's standing supports it. The system is versatile at
the level of WHAT it sells and slow at the level of HOW FAST it can change.

---

## Two identity faults this audit found

**1. Eleven guarantee sub-brands across sixteen listings.** Clear-View, Stay-Dry,
Smooth-Sailing, Adventure-Dry, Safe-Swim, Bright-Dive, Deck-Ready, Dive-Ready, Change-Dry,
Snow-Ready, Tackle-Ready. That is nearly one per listing, which is not a brand system, it is
noise. A buyer who saw two of our listings would have no reason to connect them, so every
listing pays full price to establish trust and none of them compounds. The store name appears
nowhere a buyer would notice it.

The fix is not to rename eleven things at once on a rehab account. It is to make the NEXT
listing, and every rewrite after it, carry one store-level promise with the specific
guarantee as a sub-line. Let the eleven decay naturally.

**2. Image count is below the lane on 5 of 7 measurable listings.** Worst is dive-light at 4
images against a lane median of 12 and a top-10 median of 11. See the appearance section of
the audit; this is an identity problem as much as a merchandising one, because a 4-image
listing reads as a hobby seller regardless of what the copy says.

---

## Decision rules this yields

Use these to settle an argument without re-deriving the whole position.

1. **If it is a hero item, we do not sell it.** We sell the layer around it.
2. **If the claim is not in the component registry, it does not go in the copy.** Not
   softened, not implied. Absent.
3. **If we cannot beat the lane on honesty or curation, we do not enter it.** We will not
   win on price and should stop pricing as though we might.
4. **If a kit needs a claim we cannot make to be competitive, kill the kit, not the rule.**
5. **A new listing carries the store promise first, its own guarantee second.**
6. **Match the lane's image count before touching its title.** A title cannot fix a listing
   that looks unfinished in the grid.
7. **Price position is a decision, not a residue.** Above the lane median needs a stated
   reason a buyer can see in the gallery, or it is just a worse offer.

## See

- `docs/autonomy.md` for how the honesty rules are enforced rather than remembered
- `docs/strategy.md` for the lane-by-lane history and the kill taxonomy
- `autonomy.NEVER_CLAIM_BY_LISTING` for the enforced list
- `product data/autonomy/decisions.json` for what is currently settled and until when

<!-- Moved out of the root CLAUDE.md on 2026-09-24 by the second ICM restructure (docs/goal-driven-design.md, owner go 2026-09-24), VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->
<!-- Note added 2026-09-24: two claims in the block below were superseded before the move. The fee model (13.5% + $0.40) was corrected to an effective 15.54% on 2026-08-03 (docs/checks.md), and the bundle-kit strategy gave way to new single products on 2026-09-23 (docs/owner-decisions.md, FOURTH amendment). -->

## What this is
eBay store **wavebreak8** (snorkel / dive / beach / travel niche). Supplier = AliExpress (Choice
items preferred for free ship). Strategy: differentiate via **bundle kits**, not single items
(Path-2, China-ship). Fee model = FVF 13.5% + $0.40 + promoted % (per-listing).
