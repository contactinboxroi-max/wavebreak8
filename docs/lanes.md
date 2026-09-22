<!-- Moved out of the root CLAUDE.md on 2026-09-22 by the ICM restructure, VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## THE BUNDLE THESIS FAILED ITS FIRST DIRECT TEST. (2026-09-16, `lane_screen.py`)
This store's founding strategy is "differentiate via bundle kits, not single items". It had
never been tested against a measured alternative. It has now, and it lost.
`lane_screen.py` screened **40 candidate lanes we do not sell in, PLUS all 16 we do, through
the identical code path**, ranking each on the share of its Best-Match head that has ever sold
a unit (`estimatedSoldQuantity`, normalised per 30 days by listing age). The baseline is what
makes it readable: **median soldShare candidates 66.7% against ours 26.7%**, and median
best-listing-per-month **7.5 against 1.3**. Our 26.7% independently reproduces the 26% the
competitor research measured by a different route, which is the cross-check that says the
method is reading the same thing.
**THE DAMNING PART IS THE PAIRED COMPARISON, because it holds the product family constant:**
```
  single product lane        vs   our bundle lane in the same family
  dry-bag-single      86.7%       adventure-drybag-kit      40.0%
  dry-bag-single      86.7%       beach-dry-set-v4          33.3%
  snorkel-mask-single 86.7%       pro-dive-kit              33.3%
  fishing-pliers     100.0%       fishing-tool-kit          40.0%
  snorkel-gear-bag    66.7%       scuba-mesh-gear-bag-kit   40.0%
  swim-goggles        80.0%       pool-swim-kit              6.7%
```
Six for six, the SINGLE PRODUCT lane outsells the bundle lane we built beside it. That
corroborates the competitor research's "the winners are mostly single products, not curated
bundles" with our own measurement rather than someone else's.
**SELLER COUNT IS THE TELL WE ALREADY HAD AND NEVER READ.** Our dead lanes are THIN:
family-bundle 5 sellers, surf-changing-mat 5, dive-nav 11, kids-snorkel 12, swim-buoy 16, all
at 0 to 18% soldShare. The candidate lanes mostly carry 54 to 93. A bundle is by construction
a narrower query than its parts, so bundling manufactured the thin lane it then failed in.
`ctr_scout.py` saw this on dive-nav (11 active listings, we rank #2, we are cheapest, zero
clicks) and it reads as a general property now, not one bad lane.
**THE PRICE GATE IS THE CATCH AND IT IS REAL.** The highest-demand lanes are CHEAP, and this
account's cost structure punishes cheap: 15.54% effective fees + $0.40 fixed + 12% promoted.
luggage-scale (100% soldShare) has a $10.99 lane median, which leaves **$7.56 for goods and
profit**; swim-cap leaves $5.39. So demand does not equal buildable, and every candidate still
needs a BOM at a margin, which is still a rendered-cart question this container cannot answer.
**WHAT THIS DOES NOT SAY.** It is an ACTIVE-side read of the Best-Match head, so absolute
levels are flattered, identically for both sets. `estimatedSoldQuantity` is eBay's estimate.
n=15 per lane makes the aggregate solid and ANY SINGLE ROW noisy, so do not pick a lane off one
row. Full table in `product data/lane_screen.json`.
