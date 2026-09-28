<!-- Moved out of the root CLAUDE.md on 2026-09-22 by the ICM restructure, VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

- **Pro Dive Kit** 157159947957 - cat 71161. group `dive-mask-and-snorkel-set-with-grp`. 8 var
  v01-v08, axes Package Option + Color (Black/White/Blue/Yellow). Weight 1.5 lb all. Complete tier
  (v05-v08) offers 208971920011/918011/923011/916011. Mask tier (v01-v04) offers 208971921011/
  919011/917011/922011. Only listing with real traffic + a CVR window. Reorder: base 3256804453967780
  ("<Color> Set Mount" full / "<Color> Mask Mount" mask) + antifog 3256808266481523 + mesh
  3256809198370250 (order 4+).
  **REPRICED 2026-09-22 (owner go): Mask + Mount Only 39.99 -> 36.99, Complete 57.99 -> 54.99**,
  to fire eBay's watcher price-drop alert at 16 watchers. Undo: `python pro_dive_reprice_apply.py
  --revert --commit`. Keep/revert rule is in calendar.json `pro-dive-price-cut-readout`.
- **Snorkel Care Kit** 158086617150 - single-SKU, Green. SKU `KIT-snorkel-care-kit`, offer
  208951241011. Style = template for composite images. Reorder: keeper + antifog + mouthpiece
  (fulfillment.json). Cart <$10 -> pays ship.
- **Kids Snorkel Set** 158091394019 - cat 71161. group `kids-snorkel-set-grp`. 4 var
  kids-snorkel-v01..v04, axis Color. Offers Green 209403447011 / Yellow 209403471011 / Red
  209403491011 / Blue 209403508011. Source 3256807148383180 ($7.36 landed, codes G/YY/R/L).
- **Family Snorkel Bundle** 158092139802 - cat 71161. group `family-snorkel-bundle-grp`. 5 curated
  combos (NOT cartesian), SKU prefix `KIT-fam2-`, qty 2/combo. Black+Blue 209542440011 / Blue+Blue
  209542452011 / Black+Red 209542468011 / Yellow+Yellow 209542517011 / White+Blue 209542537011.
  Reorder: adult 3256804453967780 "<Color> Set Mount" + kids 3256807148383180 (L/R/YY/G), ONE Choice
  cart. v1 158092018890 ENDED 2026-07-17.
- **Beach Dry Set v4** 158144213253 - cat 87089. **MULTI-VARIATION, SIZE ONLY.** group
  `beach-dry-set-v4-grp`, 3 SKUs `KIT-beach4-6l/12l/24l`, axis Capacity 6L/12L/24L, offers
  221997134011 / 221997141011 / 221997163011. LIVE 2026-08-02, replaced v3 158106701694 (offer
  212826159011 withdrawn same run; v3 had replaced v1 158098978138). Guarantee "Stay-Dry". Reorder:
  bag 3256805854917781 (Blue=L, ordered size) + pouch **3256806677515929** (Black) + PVC waist pack
  **3256808830355571** (Black).
  **TWO reasons v4 exists.** (1) v3 was the worst-performing kit of its age cohort (7 impressions /
  0 views at 10 days). That is an invisibility problem, not a conversion problem, and size is the
  axis buyers actually type ("20L dry bag"); colour is not, so colour was deliberately left for v5
  rather than shipping 15 SKUs on a rehab account. (2) **The v3 BOM BROKE between 2026-07-22 and
  2026-08-02**: its floating pouch 3256811467458989 went DEAD under US ship-to, and its cash/card
  pouch 3256811824788746 lost Pink (the photographed variant) and went $3.32 -> $7.12. Same failure
  mode as the neck fan: the page still loads, so nothing flagged it. Both replacements are CHEAPER
  than the parts they replace, so v4's 12L tier out-margins v3 (28.4% vs 26.9%) at a dollar LOWER
  price. **LANDED IS NOT MONOTONIC: 24L lands CHEAPER than 12L** ($10.88 vs $12.05) because only the
  24L cart ($10.05) clears the $10 US free-ship threshold. 6L ($8.40) and 12L ($9.29) take ~$1.99
  flat ship. **24L is the fattest tier in the store at 36.9% and the one to push.** If the bag price
  ever drops below ~$5.08 the 24L cart falls back under $10 and the whole ladder needs recomputing.
  Cat 87089 variations confirmed 2026-08-02 by `_probe_87089_vars.py` (GetItem tally of 30 live
  comps: 28 in-cat, 21 carrying `<Variations>`) because GetCategoryFeatures is Akamai-blocked here.
  VIDEO beach4_branded.mp4, own-photo showcase (strip-safe), videoId
  c16e0e8319f0a1c0c162a0f6ffff59fa, ATTACHED 2026-08-02 via video_attach.py and GetItem-confirmed.
  Bag stills carry a stamped size badge because the supplier photo is printed "6L" and this listing
  sells three capacities off it. Do NOT reuse the v3 video (ORPHANED, shows the pink card pouch).
  GALLERY BADGE CORRECTED LIVE 2026-08-02 by `beach4_gallery_revise.py --commit`: the 3 composed
  panels published at launch carried a badge that sat too low and left the printed "6L" legible on
  the 12L and 24L pages. Re-uploaded to EPS and PUT onto the group + all 3 inventory items, GetItem
  PictureURL confirms the new urls on the live listing, video survived, verify.py IN SYNC.
  Gallery is a NEW 6-image EPS set, NOT reused from v3: layer 3 physically changed from a pink card
  pouch to a black PVC waist pack, so every v3 frame showing that pouch was a "not as described"
  liability. Bag photo prints "6L"; `stamp_size()` overlays the size each appearance stands in for.
  **FULFILLMENT FOR THIS KIT WAS BROKEN UNTIL 2026-08-04 and nothing flagged it.**
  `order_prep.pick_tier()` matched only on Package Option, and the SKU fallback its own comment
  promised was never implemented, so it returned None. v4 is the first Capacity-axis multi-var and
  postdates that code: an order for it could NOT be resolved to a bag size at all. Now matches on
  SKU first (longest-first, so `6l` cannot match inside another label), then falls back to a single
  unambiguous variation axis for blank-SKU pre-rehab orders. `parse_order` also keeps EVERY
  variation axis instead of just Color and Package Option, which is what hid Capacity downstream.
  Verified all 3 tiers resolve both ways and the 24L plan builds at $10.05. **Any future kit on a
  NEW axis should be order-tested the same way before it can sell.**
  v5 idea: add Colour as a second axis (bag ships R/Y/L/O/G).
- **Dive Navigation Kit** 158112804122 - cat 1300. single-SKU 3-piece. SKU `KIT-dive-nav-kit`, offer
  214653726011. THINNEST margin (16.8% @12%). Reorder: compass 3256807881346615 (Wristband Compass)
  + slate 3256805913911437 ('1 Page' w/ pencil) + lanyard 1005010426720784. Reprice/repackage
  candidate if Aug-4 shows traffic-no-conversion.
- **Cruise Essentials Kit** 158117343063 - cat **93839** (Other Travel Accessories). single-SKU
  5-piece, COUNTER-SEASONAL (winter Caribbean). SKU `KIT-cruise-kit`, offer 215442472011. Aspects
  Color=Multicolor, Department=Unisex Adults. Reorder (ONE Choice cart, subtotal must clear **$10**
  US free-ship threshold): pouch 1005006863830681 (Black) + hooks 1005006912748007 (3pc Black) + RFID
  1005007038227129 (either variant OK; default $2.96 or $2.39 grid both clear $10) + lanyard
  1005004373438103 (dark blue) + badge 1005008715647741 (Black). CART-TAX TEST DONE 2026-07-26:
  US-ship subtotal $11.84 (pouch 2.15 + hooks 3.04 + RFID 2.96 + lanyard 1.60 + badge 2.09) ->
  Shipping FREE, est total $11.67 pre-tax. LOW STOCK at test: RFID "1 left", lanyard dark blue
  "2 left". v2 idea: color variation once proven.
- **Swim Training Kit** 158119731817 - cat **74051** (Swimming > Goggles). single-SKU 4-piece,
  COUNTER-SEASONAL (indoor pool / lap swim, year-round). SKU `KIT-pool-swim-kit`, offer
  216545555011. Diversification #2. Guarantee "Clear-View". THIN margin (~15.8% @12% / 23.8% @4%
  mature). Reorder (ONE Choice cart, subtotal $13.28 > $10 US free-ship): goggle 3256807121837230
  (Black electroplate) + cap 3256806808835010 (YM300 Black) + ear/nose set 3256807158813616 (dark
  variant, w/ case) + mesh bag 3256807068512988 (Default black; single-unit $2.73 NOT $2.59). LOW
  STOCK at lock 2026-07-26: goggle "5 left", cap "3 left", bag "2 left" - reconfirm at order-time.
  v2 idea: color variation once proven.
- **Adventure Dry Bag Kit** 158121294734 - cat **87089** (reused proven leaf from Beach v3, not
  gated). single-SKU 3-piece OUTDOOR dry-bag system, LIVE 2026-07-26 (offer 216897180011). SKU
  `KIT-adv-drybag`. Guarantee "Adventure-Dry". DISTINCT from Beach (outdoor kayak/fishing/camping vs
  beach/valuables) - do NOT cannibalize Beach's live traffic + Aug-4 CVR window. Net $9.54 / 27.3%
  @12%. Aspects Color=Multicolor, main bag=Blue. Reorder (ONE Choice cart, subtotal $15.00 > $10 US
  free-ship): rugged 20L 3256811634940679 (20L Blue) + 5PC nesting set 3256811634580798 (Default) +
  IPX8 pouch 3256809762426441 (Black). NO video (own-composed stills only pending; supplier footage
  gets stripped). v2 idea: size x color multi-var once proven.
  **THE REORDER LINE ABOVE IS SUPERSEDED, ALL THREE PARTS (2026-09-22 and 2026-09-23).** Current:
  20L 3256805820950973 code **L3 sky blue** $5.62 + 5PC set 3256806958014542 **"mixed 5pcs"**
  $9.23 + pouch 3256811891315035 black $2.49. Landed **18.64**, net **~$6.31 / 18.0%** at 12%,
  NOT the $9.54 / 27.3% above, which costed the set at a single bag's price. `fulfillment.json`
  is the authority; the why is in `docs/fulfillment.md`.
  **HONESTY BAN, ADDED 2026-09-23: DO NOT WRITE "2-20L", "15L" OR "20L" ABOUT THE NESTING SET IN
  ANY NEW COPY.** Its own size chart (the supplier photo S950385e592a5492e81c1ffca2542c90b0, the
  same on both sellers) reads **1.5L (W 21cm H 19cm) / 2.5L (W 30cm D 24cm) / 3.5L (W 37cm D 24cm)
  / 4.5L (W 39.5cm D 27.5cm) / 6L (W 43cm D 33cm)**. "2L / 5L / 10L / 15L / 20L" came from the
  supplier's TITLE, and the supplier's own chart contradicts it. The live title ("Dry Bag Set
  20L + 5 Nesting") never carried it: its 20L is the main bag, which is true.
  **FIXED LIVE 2026-09-23 by `adventure_size_fix.py --commit`, owner go, a THIRD freeze
  override.** Description bullet now reads "5 small nesting dry bags (about 1.5L, 2.5L, 3.5L, 4.5L
  and 6L)" and "a full size ladder" became "one big bag, five small ones". Gallery [0] hero and
  [1] value re-rendered with the real sizes AND with the photo of the ONE mixed set of 5 that ships
  (the old frames showed five single-colour sets, 25 bags); [3] is now the supplier's labelled size
  chart. [2] bag and [4] pouch untouched. Item PUT 200, offer PUT 204, both GET-verified AS SENT,
  GetItem first PictureURL is the new hero, video a7d9860219f0ab8e2f606bd3ffff787e survived,
  `verify.py` IN SYNC, `video_audit.py` 15 of 17. Journal 6f0d9b1600f6. Undo:
  `python adventure_size_fix.py --revert --commit` (before state saved in
  `product data/adventure_size_fix_before.json`). **The ban above still binds any NEW copy.**
  **The mixed set is what the photos now promise**, so `fulfillment.json` must keep picking
  "mixed 5pcs" (navy, black, green, orange, red); a single-colour set would now be off-photo.
  **THE VIDEO WAS STILL WRONG AFTER THAT, AND WAS REPLACED THE SAME DAY.** The July video
  a7d9860219f0ab8e2f606bd3ffff787e was built from the July frames, so it still played "2-20L",
  the 20L/15L/10L/5L/2L rows, the 25-bag photo and the dead pouch. "Video survived the PUT" had
  been read as good news without anyone watching it. Rebuilt from the corrected frames and swapped:
  **live video now ce54814f1a00ab8e4243137affffc294** (`video_attach.py --replace`, GetItem
  confirmed, the frames eBay SERVES re-read after the swap). Journal a61024d74e63. **LESSON: a
  video is a copy of the gallery at the moment it was built. Any gallery fix on a listing with a
  video is unfinished until the video is checked frame by frame.**
- **Open Water Swim Buoy Kit** 158124328784 - cat **79801** (Swimming > Inflatable Floats & Tubes,
  breadcrumb-confirmed on comparable sold listing). single-SKU 3-piece OPEN-WATER SWIM SAFETY bundle,
  LIVE 2026-07-27 (offer 217562603011). SKU `KIT-swim-buoy`. Guarantee "Safe-Swim". DATA-DECIDED over
  5 candidates on Terapeak (26 sellers low-comp, avg sold ~$24.75). Persona = open-water
  swimmer/triathlete, hi-vis ORANGE, one-size buoy (no fit-return risk). Swim Training Kit adjacency,
  does NOT cannibalize it (pool/goggles vs open-water/safety). Net $8.58 / 28.6% @12%. Aspects
  Color=Orange, Material=PVC. Reorder (ONE Choice cart, subtotal $12.43 > $10 US free-ship): buoy
  3256812260722068 (Orange, waist belt; re-sourced 2026-09-28 from 3256807159301515, which read
  SHIP_TO_COUNTRY_PROHIBITED; same six photos, $10.78, see fulfillment.json) + floating pouch 1005006863830681
  (Black, reused Cruise) + whistle 3256802388918891 (Orange 1PC). Video swim_buoy_branded.mp4 =
  HYBRID (reused Cruise floating-pouch demo clip + Ken-Burns real buoy + whistle photos), ATTACH via
  Seller Hub. Motion clip may strip ~24h -> fall back to showcase. v2 idea: buoy color x size
  multi-var once proven.
- **Dive Light Safety Set** 158124480574 - cat **29575** (Scuba & Snorkeling > Lights, GetItem-
  confirmed on 4 live comps). single-SKU 2-piece DIVE LIGHT kit, LIVE 2026-07-27 (offer
  217583260011). SKU `KIT-dive-light`. Guarantee "Bright-Dive". DATA-DECIDED (Terapeak diving-
  flashlight lane, $30.08 avg sold, 56 sellers, 75% free-ship 90d). Persona = safety-minded rec
  diver (night/wreck/spearfishing). MOAT = HONEST IP68/100M spec + backup marker strobe vs fake-
  '300000LM' single-torch junk. ELECTRONICS risk (lithium 18650) owner-accepted. Net $10.89 / 27.2%
  @12%. Aspects Color=Black, Battery=Lithium-Ion (18650), Waterproof=IP68. Reorder = TWO separate
  Choice carts (different sellers): torch 3256807182295197 (battery-incl pkg, $12.40 clears $10 free-
  ship alone) + strobe 3256803541471682 (default single, $2.82 +~$1.99 flat ship). Landed ~$18.50.
  Video dive_light_branded.mp4 = HYBRID (real torch supplier demo clip: diver lighting reef +
  swimming with lit torch, 2 motion beats + Ken-Burns strobe still). Torch clip scraped from PDP
  runParams WITHOUT gallery-click (video URL in page source). Motion beat may strip ~24h -> falls
  back to strobe still. ATTACH via Seller Hub (staged videoId in video_ids.json). v2 idea:
  color/lumen multi-var once proven.
  **TWO LIVE CHANGES ON THIS LISTING CAME FROM UNMERGED BRANCHES, AND MASTER HAD NO RECORD OF
  EITHER. Both confirmed live 2026-09-17.** (1) The gallery was widened from **4 frames to 8** and
  published on 2026-08-20 by `claude/autonomous-shop-management-s1nadu` (`1ceda17`, with `5f80f39`
  composing it), with a new search thumbnail, so this is the store's widest gallery. (2) The title
  was rewritten on 2026-08-27 by `claude/business-growth-strategy-vjvjm8` (`371140d`) and still
  reads "Underwater Scuba Diving Flashlight IP68 100M Waterproof Dive Torch + LED Strobe". **Both
  changes are LIVE and both match what those branches intended, so the reconciliation is already
  done: only the RECORD was missing, not the change.** This listing is the second instance of the
  pattern described in the PROMOTE section above, and with the promoted-bid revert it is why that
  section now says a branch is not a record until it is merged. Neither branch is merged; see that
  section before touching either.
- **Kayak Deck Bag Kit** 158124606956 - cat **87089** (reused proven Beach/Adventure leaf, not
  gated). single-SKU 2-piece KAYAK/SUP DECK bundle, LIVE 2026-07-27 (offer 217606946011). SKU
  `KIT-kayak-deck-bag`. Guarantee "Deck-Ready". DATA-DECIDED over 7 candidates on Terapeak (19
  sellers LOW comp, avg sold $34.53, 73% free-ship). Persona = recreational kayaker/SUP paddler,
  black mesh bungee-mount deck bag + floating phone pouch. MOAT = DECK ORGANIZATION + phone-safe.
  Honest: bag is MESH (drains/quick-dry), the pouch is the waterproof piece. DISTINCT from Adventure
  Dry Bag (mesh quick-access on-deck vs sealed dry-sack) - do NOT cannibalize it. Net $8.70 / 24.9%
  @12% (OWNER-ACCEPTED velocity play at market avg; mature 4% = 32.9%). Aspects Color=Black,
  Material=Mesh/Nylon. Reorder = TWO SEPARATE Choice carts (different sellers, neither clears $10):
  deck bag 3256812583154471 (base 'Large' 37.5x29.5cm Black, $9.66 +~$1.99 ship) + floating pouch
  1005006863830681 (Black, reused Cruise, $2.15 +~$1.99 ship). Landed ~$16.97. Video
  kayak_deck_bag_branded.mp4 = HYBRID (reused Cruise floating-pouch demo clip + Ken-Burns deck-bag
  stills). Motion beat may strip ~24h -> falls back to stills. ATTACH via Seller Hub (staged videoId
  in video_ids.json). v2 idea: bag color x size multi-var once proven.
- **Scuba Mesh Gear Bag Kit** 158125441569 - **TITLE REWRITTEN LIVE 2026-08-16** to "Large Mesh
  Scuba Diving Duffle Bag Snorkeling Gear + Phone Pouch + Anti-Fog Kit" (was "Scuba Snorkel Dive
  Gear Mesh Bag Duffel + ..."). **THIS WAS THE STORE'S WORST IMPRESSION-TO-CLICK OFFENDER**: 86
  impressions / 0 views over 30d, 32 / 0 in the week to 08-15. `ctr_scout.py` measured the cause and
  it was NOT price (we ask 0.90x the lane median with 41% of 100 filtered comps cheaper, so
  repricing would have spent margin on the wrong lever). Two title faults: **18 of the top 25 comps
  spell it "Duffle" and we wrote "Duffel"** (different search token, so we were absent from the
  dominant spelling of our own category), and **every ranked comp leads with a SIZE word while we
  carried none** - the same lesson Beach v3 -> v4 already paid for. **"XXL" and "shoulder strap"
  were REFUSED though both are high-frequency**: a 60L comp in this lane calls itself XXL and ours
  is 70x28x28cm (43L cylindrical to 55L rectangular) so the claim would overclaim, and NOTHING in
  our records documents a shoulder strap. No litre figure either, shape undocumented. Do not add
  any of the three later. **RE-READ DONE 2026-09-15 AND THE REWRITE DID NOT WORK.** 30 days after:
  **61 impressions / 0 views**, against 86 / 0 in the 30 days before, and 10 impressions in the
  last week against 32 in the week before the rewrite. It also lost share, 7.3% of store
  impressions down to 5.4%. Store-wide impressions fell about 16% over the same period, so part of
  that is the tide, but zero views across 61 impressions is the same signal as zero across 86.
  **The title was not the binding constraint here**, so do not spend another rewrite on this
  listing before the store has a distribution story at all. cat **29576** (Scuba & Snorkeling > Gear Bags, GetItem-
  confirmed on 5 comps, published clean = NOT gated). single-SKU 3-piece SCUBA/SNORKEL GEAR-HAUL
  bundle, LIVE 2026-07-27 (offer 217747245011). SKU `KIT-scuba-gear-bag`. Guarantee "Dive-Ready".
  DATA-DECIDED over broad Terapeak scout (36 sellers, avg sold $34.70, 43% free-ship); scout winner
  kayak-anchor lane KILLED on BOM freight-trap, pivoted to freight-safe fabric bag. Persona =
  recreational scuba diver/snorkeler hauling wet gear (fins/mask/snorkel/wetsuit). MOAT = gear-HAUL
  mesh duffle (drains + dries), a job NO existing kit does. Honest: bag is MESH (drains, not sealed);
  pouch is the waterproof piece. DISTINCT from Snorkel Care (mask care), Adventure Dry Bag (sealed),
  Kayak Deck Bag (on-deck). Net $11.02 / 31.5% @12% (mature 4% = 39.5%). Aspects Color=Black,
  Material=Mesh/Polyester. Reorder = ONE Choice cart (all 3 pool > $10 US free-ship, PLANNED not yet
  cart-verified - RED ~13% if they do not pool): mesh duffle 3256810429518521 (base Black 70x28x28cm,
  $9.11) + floating pouch 1005006863830681 (Black, reused Cruise, $2.15) + anti-fog 3256808266481523
  (Default 20ml, reused Snorkel Care, $2.37). Landed ~$14.65. RECONFIRM pooling at first cart before
  pay. Video scuba_gear_bag_branded.mp4 = HYBRID (reused Cruise pouch clip + Ken-Burns bag/antifog
  stills). Motion beat may strip ~24h -> falls back to stills. ATTACH via Seller Hub. v2 idea: bag
  size x color multi-var once proven.
- **Surf Changing Mat Kit** 158128630249 - cat **87089** (reused proven Beach/Adventure/Kayak leaf,
  published clean = NOT gated). single-SKU 2-piece SURF/DIVE CHANGING bundle, LIVE 2026-07-28 (offer
  218495412011). SKU `KIT-surf-changing-mat`. Guarantee "Change-Dry". DATA-DECIDED (cold-water swim
  lane KILLED on margin -> pivoted to bag lane; ~17 sellers low comp, avg sold ~$28-32). Persona =
  surfer/open-water swimmer/triathlete/diver at THE CHANGING MOMENT. MOAT = stand on 70cm waterproof-
  lined mat to peel off wetsuit sand-free, drawstring it shut into a carry bag holding the wet suit +
  floating phone pouch. Honest: mat is waterproof-LINED (holds a dripping suit off your car), NOT
  submersible; pouch is the fully-sealed piece. DISTINCT from Beach Dry (valuables) / Adventure Dry
  Bag (sealed roll-top) / Kayak Deck Bag (on-deck mesh) / Scuba Gear Bag (wet-gear duffle) - owns the
  changing moment, no cannibalization. PRICED BELOW comp avg for velocity ($24.99 vs ~$28-32). Net
  $7.07 / 28.3% @12% (mature 4% = 36.3%). Aspects Color=Blue Camo, Material=Oxford Cloth/Polyester.
  Reorder = ONE pooled Choice cart (both Choice): mat 1005006186892429 ('1 Piece' Blue Camo 70cm,
  $7.52, seller OutdoorExplore 97.1%) + floating pouch 1005006863830681 (Black, reused Cruise, $2.15).
  Pooled ~$9.67 floor / ~$10.15 US-ship -> aim to clear $10 US free-ship. Landed ~$11.15. RECONFIRM
  pooling at first cart before pay (worst-case no-pool = ~$14.70 landed / 14.1% -> bump price or add
  tiny 3rd Choice item). Video surf_changing_mat_branded.mp4 = own-photo SHOWCASE (strip-safe, no
  supplier motion clip). ATTACH via Seller Hub. PENDING owner: Promoted General @ 12% + volume
  pricing + video attach. v2 idea: mat color x size multi-var once proven.
- **Ski & Snowboard Travel Kit** 158137955003 - cat **21229** (Snow Sports > Skiing, Snowboarding &
  Snowshoeing > Accessories > Bags & Backpacks). single-SKU 2-piece SKI/SNOWBOARD TRANSPORT bundle,
  LIVE 2026-07-31 (offer 220093532011). SKU `KIT-ski-travel`. Guarantee "Snow-Ready". **FIRST listing
  this account has ever placed in Snow Sports and it published clean = NOT gated.** Leaf resolved by
  Trading GetItem against 25 live comps, 25/25 returned 21229; every documented CATEGORY lookup route
  is dead here (GetSuggestedCategories + GetCategories are Akamai-blocked, Taxonomy and the Browse
  category-suggestion path 403), so GetItem-tallying comps is THE method on this account FOR
  CATEGORY. **That is a statement about CATEGORY lookup only. Browse `item_summary/search` is NOT
  blocked** (see the scouting note below). VariationsEnabled=true, so the v2 multi-var
  idea is viable. Persona = skier/snowboarder who already owns the gear and needs to move it
  car-to-mountain. **MOAT IS HONESTY:** the bag is an UNPADDED polyester sleeve and we say so on the
  hero image, in the value panel and in bullet 1 of the description, because 7 of 79 supplier reviews
  flag "thin material" and the lane is full of listings implying airline-grade protection on this
  exact bag. **Do NOT soften that copy. Do NOT add the word "padded" anywhere.** On an 85.7% account
  one overclaim-driven return plus a negative costs more than the sales the overclaim wins. Net
  $10.75 / 26.9% @12% (mature 4% = 34.9%). Aspects Color=Black, Material=Polyester,
  **Sport/Activity=Skiing (ONE value only - cat 21229 caps it at 1 and a 2-value list 25002s on
  publish; snowboard reach rides in the title and in Type)**. Reorder = TWO separate Choice carts
  (different sellers, but the bag clears $10 US free-ship ALONE so freight risk is the lowest of any
  kit): bag 3256810086129447 (Black, OutdoorExplore 97.1%, $15.07 free-ship, supplier brand "MARJAQE"
  stays out of our copy) + straps 3256810386577265 (Black, Stone Fully Managed, $2.27, only 20 units
  at lock - reconfirm). Landed ~$18.64; worst case no-pool ~$20.78 = 21.5%, still above floor. NO
  VIDEO, deliberate. **SEASONAL: listed into a lane whose data window is Nov-Feb. Near-zero traffic
  until ~October is EXPECTED, not failure. Do NOT reprice, re-title or end it on the Aug-4 read or
  any read before ~November. Parked on purpose.** v2 idea: bag length (155/182cm) x color multi-var.
- **4 Piece Angler Fishing Tool Kit** 158144109700 - cat **179997** (Fishing > Fishing Equipment >
  Pliers & Hook Removers). single-SKU 4-piece ANGLER HAND-TOOL bundle, LIVE 2026-08-01 (offer
  221971246011). SKU `KIT-fishing-tool-kit`. Guarantee "Tackle-Ready". **FIRST FISHING listing this
  account has ever placed and it published clean on the FIRST commit = NOT gated, AND no 25002, so
  cat 179997 needs no required specifics past the ones we sent.** Leaf GetItem-confirmed on 3 live
  comps; VariationsEnabled=true so the v2 multi-var idea is viable. Persona = shore/bank/pier/kayak
  angler who owns rods and tackle and is missing the hand-tool layer. Cross-links Kayak Deck Bag
  158124606956 (kayak anglers) without cannibalizing it. **THE PIECE COUNT IS 4 AND MUST NEVER GROW.**
  Corrected down from a claimed 6 because the supplier title for the pliers reads "with Sheath &
  Lanyard" and the gallery shows neither (the wire across the handles is the return spring). The lane
  pads counts (top comp is a "7-Piece" whose extras are a lanyard and sheaths) so the MOAT IS
  HONESTY: hero says "4 real tools. No padded piece count.", description says no sheath and no
  lanyard ship. `fishing_tool_kit_apply.py` carries a **`guard_copy()` that hard-fails the build** if
  sheath / lanyard / rustproof / saltwater proof / any 5-6-7-piece claim appears, or if the "4 real
  tools" line goes missing. Do NOT weaken that guard. Material claim is "stainless, corrosion
  resistant", NEVER rustproof. Net $6.63 / 26.5% @12% (mature 4% = 34.5%); no-pool downside 22.0% is
  the agreed FLOOR, do NOT reprice below $24.99. Aspects Color=**Multicolor** (not Black: the
  scissors PDP has no colour axis so the handle ships blue/black/red/orange at seller choice),
  Material=Stainless Steel, Type=Fishing Pliers. **GALLERY IS 100% OWN-COMPOSED (6 EPS PNGs, ZERO raw
  supplier mirrors)**, a deliberate break from every prior kit forced by the image-integrity audit:
  3 of 4 components had an unusable gallery frame (branded wrong-variant gripper w/ "Fish Grip" logo
  + 15KG scale, PROBEROS-watermarked scissors hero, 4PCS zinger pack shot). Reorder = ONE pooled
  Choice cart, all four Choice, FOUR different sellers: pliers 3256809319525846 (black, $4.10) +
  gripper 3256806718406668 (**variant E**, trigger style, no scale, $3.20) + scissors 3256805826801205
  (single SKU, $1.60) + zinger 3256807377911459 (**1pc**, NOT a multi-pack, $1.88). Subtotal $10.78
  clears the $10 US free-ship threshold by only **$0.78** across four sellers, so RECONFIRM pooling
  at first cart. Landed ~$11.59. Video fishing_tool_branded.mp4 = own-photo SHOWCASE (strip-safe).
  PENDING owner: Promoted @ 12% + volume pricing + video attach. v2 idea: pliers colour multi-var.
- **Kayak Seat** 158306856637 - **ENDED 2026-09-22T10:35:45Z by `end_listing.py`, NEVER SOLD
  (QuantitySold 0), 0 watchers lost, 4 days live.** Removed from listings.json (17 tracked, was
  18) because verify.py iterates it and an ended entry reads as drift; **KEPT in fulfillment.json
  and `product data/kits/kayak_seat.json`, both marked ENDED**, because those are the record of
  how it was built and what a rebuild would need. Its ad went with it (campaign 19 -> 18,
  live-counted 2026-09-22, no `unpromote.py` run) and the volume promo pruned the ended id
  (18 -> 17, verified RUNNING). It was the FIRST listing built from a measured lane and the first
  SINGLE PRODUCT, published 2026-09-18 at $39.99 on a recorded landed of $17.98.
  **IT IS KEPT HERE BECAUSE IT IS THE MOST EXPENSIVE RESEARCH THIS STORE HAS BOUGHT AND THE
  LESSON IS NOT ABOUT KAYAK SEATS.** Two defects, measured rather than assumed, and independent:
  **(1) A SINGLE PDP READ SHOWS ONLY THE DEFAULT VARIANT'S PRICE.** The recorded $17.98 was an
  EXPIRED PROMO on a variant we were not selling. Clicking each swatch reads Green **$32.70** and
  Grey $26.47, so at $39.99 the advertised variant LOST **$4.12 per sale (-10.3%)** and Grey
  netted 5.3%, under the 12% floor. `_probe_variant_price.py` now clicks a named variant and
  reads ITS price. **Read the variant you will actually buy, and treat a promo price as a price
  that ends.** Same family as `price-default--current` vs `--original` and the logged-out $1.09
  bait: a price read without the right context is not a cheap reading, it is a wrong one that
  looks fine.
  **(2) DELIVERY WOULD HAVE KILLED IT AT ANY MARGIN.** The page reads **Nov 06 - 14 (45-53
  days)** with NO "Fast delivery" tag, where known-good store suppliers read Sep 28 - Oct 3 WITH
  it, against the 13-33 days our listings render. On an account whose only two lifetime negatives
  are "cancelled by seller" and "never got it", with the badge at 81.8% and decaying, that is
  disqualifying on its own. **Check the supplier's delivery window against the rendered estimate
  BEFORE pricing, not after.**
  **THE LANE EVIDENCE IS STILL GOOD AND IS NOT WHAT FAILED.** Terapeak SOLD (`sold_scout.py`) 90d
  to 2026-09-18: 99 units across 27 listings, sold median $44.99, goods budget $23.20 -> PASS.
  The lane passed; the BOM did not. Rebuilding was rejected ON EVIDENCE, not preference: black
  seats WITHOUT a storage bag are genuinely viable ($16.14 = 31%, $18.54 = 23%, $19.62 = 22%,
  delivering Sep 29 - Oct 13), but this listing advertised green WITH a bag in its title and all
  4 gallery frames, and green with a bag costs $51.70-$61.82. **Re-sourcing would change what the
  buyer receives, which is a listing REBUILD rather than a supplier swap**, and the freeze exists
  so the delivery read stays clean. If rebuilt, it is a NEW listing with an honest black-no-bag
  title and gallery, and the price gate re-run against the real variant price.
- **Fishing Pliers** (SINGLE, **LIVE 2026-09-18**) - **ItemID 158307060803**, offer
  **269588429011**, $14.99, cat 179997, SKU `KIT-fishing-pliers`. Files:
  `fishing_pliers_apply.py`, `compose_pliers_images.py`,
  `product data/kits/fishing_pliers.json`. **READ THAT JSON BEFORE REPRICING.** Lane: 100%
  soldShare, 268 units/90d, sold median $14.90. Supplier 3256812556642215, page-verified
  **$6.66 + FREE SHIPPING** (delivery Sep 26 - Oct 1, 82.8% within 12 days), 2000 orders,
  Choice, variant **N01** (the colour codes are N01-N08 and N01 is black, resolved by swatch
  colour-matching against the hero frame). Net $3.80 / 25.4%. Promoted adId 4402104234014 @ 12%.
  **THE SEARCH CARD READ $3.44 AND THE PAGE READS $6.66: the card was quoting a NEW-USER
  DISCOUNT (the page's own promo figure is $3.33).** That is the mechanism behind the whole
  "card can be 4x below the page" trap, so assume a card price is the promo floor until a page
  read says otherwise. The builder REFUSED `--commit` while the cost was unverified, which is why
  this was caught at build time. **IF A CART ADDS THE ~$1.99 FLAT SHIP the margin falls to
  12.1%, under the floor: STOP at cart rather than absorbing it.**
  **DELIVERY SPEED IS NOW A PER-SUPPLIER FACT WORTH READING.** pliers ship Sep 26 - Oct 1
  ("82.8% within 12 days"), inside our 13-33 day estimate. **The kayak seat ships Oct 23 - 31,
  i.e. 35-43 days, OUTSIDE it** - watch that on its first order.
