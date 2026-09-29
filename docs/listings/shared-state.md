<!-- Moved out of the root CLAUDE.md on 2026-09-22 by the ICM restructure, VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## Live listings (prices/landed/net = listings.json; reorder detail = fulfillment.json)
All **17** tracked kits are promoted and, as of **2026-09-18, all at a uniform 12%**
(live-counted 2026-09-15: 17 of 17 ads read 12.0%, every adId identical to the ones recorded
here; fishing pliers 4402104234014 was created at 12% on 2026-09-18. The kayak seat's ad
4402179419014 is GONE: that listing ENDED 2026-09-22 and eBay auto-removed its ad, the same
behaviour the towels showed on 2026-08-02, so do NOT run unpromote.py as part of an end). The non-uniform 25% period ran 2026-08-03 to some unknown date and is over. See the
PROMOTE rule above for why, and do NOT restore the 25% arm expecting the old reading to still
apply. Campaign total = **18 ads**, live-counted 2026-09-22 (17 kits + exactly one untracked
legacy, sunglasses 157162832377 adId 3616755726014; 17 at the 2026-09-15 recount, +2 when the
kayak seat and fishing pliers were added 2026-09-18, -1 when the kayak seat ENDED 2026-09-22);
scuba adId 4303306508014.
It got there by subtraction: the two towels ENDED 2026-08-02 and eBay auto-removed their ads,
then `unpromote.py 156815585795 --commit` removed the neck fan's re-promoted ad 4312569263014.
Newest kit ads: fishing pliers 158307060803 = 4402104234014 (2026-09-18), kayak seat
158306856637 = 4402179419014 (2026-09-18), fishing 158144109700 =
4312243283014 (2026-08-01), beach v4 158144213253 =
4312039647014 (2026-08-02), ski 158137955003 = 4309795401014 (2026-07-31).
**Count the ads live before quoting a total here.** This line has drifted every time a listing
ended, because ending removes an ad without any script in this repo running.
beach-dry-set-v4 158144213253 is fully enrolled as of 2026-08-02: promoted (adId 4312039647014 @
12%) and volume-priced (live-verified 16/16, promo RUNNING, ENDED v3 158106701694 pruned).
**KEEP THE LESSON: a 200 from updateItemPromotion is NOT proof of enrolment.** The first attempt
that day PUT 17 ids, returned 200, and eBay stored 16, silently discarding the newly published v4.
The retry succeeded once the ENDED v3 was pruned from the same body, so the cause was that stale id
or publish-time indexing lag (v4 was minutes old); it was NOT the listing being inactive and NOT a
competing promotion, both checked and eliminated. **RECURRED 2026-09-18 with the kayak seat and
SETTLES THE QUESTION: three consecutive runs each returned 200 and each stored 16 of 17, and the
fourth run MINUTES LATER stored 17/17 with no body change at all. So it is publish-time indexing
lag, confirmed, and the fix is to re-run rather than to debug. The script's own verify line is
what makes this safe: without it, three 200s would have read as success and the listing would
have sat outside volume pricing indefinitely.** volume_pricing_apply.py now diffs SENT against
STORED and prints "eBay SILENTLY DROPPED" when they differ. Always read that verify line.
**OWNER DECISION 2026-09-24: pro-dive-kit 157159947957 STAYS in volume pricing** although the guard now
refuses it (tier $54.99 nets $0.21 per unit at 10% off, since the 2026-09-22 price cut). The script keeps it
enrolled and prints the refusal on every run; that line is expected, not a new problem. Do not re-ask before
the pro-dive price-cut readout (moved to 2026-11-15 with the kit freeze, owner 2026-09-29).
**SINCE 2026-09-24 (owner "yes, switch them") THE GUARD JUDGES A BUYER AT THE HIGHEST US TAX** (charter
`buyer_tax_ceiling`, from each tier's `costBeforeTax`). It then also refuses **dive-nav-kit** (a 3-unit order
nets $2.47, less than a single sale at $2.99) and **pool-swim-kit** (a 3-unit order nets $1.25, less than a
single sale at $1.89), and pro-dive reads -$3.41 a unit at 10% off. All three stay enrolled (the script never un-enrols an active listing, and the 16 kits
are frozen to 2026-11-15 since the owner's 2026-09-29 extension); their refusal lines are expected. They are for the owner's 2026-11-15 decision on the kits, not a new ask.
**VIDEO STATE, live-audited 2026-08-02 by `python video_audit.py`: 15 of 16 carry video.** Run that
script, never trust prose or video_ids.json alone. The only one without is ski-snowboard-travel-kit
158137955003, nothing built, deliberate (seasonal, parked).
**PROGRAMMATIC ATTACH NOW WORKS. Stop routing attaches through Seller Hub.** The old "no
programmatic attach path exists" finding was half wrong. Trading ReviseItem does still refuse
Inventory-API listings, but the Sell Inventory API carries `videoIds` and it is NOT inert on an
already-published offer. PROVEN 2026-08-02 on beach-dry-set-v4 158144213253:
`python video_attach.py beach_v4 --commit` PUT top-level `videoIds` onto
`inventory_item_group/beach-dry-set-v4-grp`, returned **204**, and GetItem then confirmed videoId
c16e0e8319f0a1c0c162a0f6ffff59fa on the listing. verify.py stayed IN SYNC (video is a gallery asset,
no price or offer touched). Flow is now `video_upload.py <job> --stage`, then `video_attach.py <job>`
dry-run, then owner `--commit`. **Single-SKU listing -> `product.videoIds` on the inventory ITEM.
Multi-variation listing -> TOP-LEVEL `videoIds` on the inventory item GROUP** (a group has no
product wrapper; eBay propagates a group change to the live listing). The GROUP path is the proven
one; the single-SKU path is written and dry-run-clean but has still never sent a PUT. Both are FULL
REPLACE, so video_attach.py GETs the live resource, adds one key, PUTs that back, and refuses to
write if the GET fails. **`videoIds` round-trip on GET is INCONSISTENT and tells you nothing.** The old rule here said it
round-trips "only if the API set it". **That is WRONG, measured 2026-08-02 across all 16 tracked
listings**: exactly two resources return a videoId (beach-dry-set-v4-grp, API-set, AND
KIT-adv-drybag, which was attached through SELLER HUB), while video_audit proves 15 of 16 listings
carry video. So a None on GET proves nothing about whether a video exists OR how it was attached.
Only Trading GetItem speaks to the LISTING. A 204 is not proof either. Read the verify line.
**THE RISK THAT FOLLOWS: an echo-the-GET full replace can omit a videoIds the listing really has,
and a full replace erases anything absent from the body.** GUARDED CENTRALLY as of 2026-08-02 by
`video_guard.py`, hooked into `list.api()`, which injects the staged videoId from video_ids.json
into any PUT to an inventory item or group. That covers all 66 scripts routing through `api()` in
one edit (re-counted 2026-09-22); video_attach.py and aspects_apply.py use requests directly and
already handle it. The
guard never overwrites a DIFFERENT video already in the body (that is a decision, not a repair), no-ops
on unknown SKUs so pre-publish creates are untouched, and is wrapped so it can never fail a call.
**THE DROP IS NOW PROVEN, 2026-09-16. THIS PARAGRAPH USED TO SAY IT WAS UNPROVEN AND THAT IS
OBSOLETE.** Seven videos were dropped off seven live listings in one run, and the mechanism is
exact: **a full-replace PUT to an OFFER re-publishes the listing, and the re-publish rebuilds it
from the INVENTORY record.** A video attached through Seller Hub lives only on the LISTING, never
on the inventory item, so the rebuild has nothing to restore and the video is gone.
**video_guard DID NOT FIRE, and it was never going to: it hooks PUTs to an inventory ITEM or
GROUP, and an OFFER is neither.** That is the real gap this episode found.
THE EVIDENCE IS THE SPLIT, and it is clean. 32 offers were PUT in one run. Every listing whose
inventory record ALREADY carried `videoIds` kept its video (scuba and dive-nav, both written by a
video_guard injection on an earlier full replace; beach-v4-grp, API-set; pro-dive-grp, guard-set).
Every listing whose video existed only on the listing lost it: kids, family, pool-swim, swim-buoy,
kayak-deck, surf-changing-mat, fishing-tool. 15 of 16 fell to **8 of 16**.
**ALL SEVEN WERE RESTORED THE SAME RUN** with `video_attach.py <key> --commit`, and restored
BETTER than they were: the videoId now lives on the inventory record, so the next re-publish
rebuilds it instead of dropping it. Back to 15 of 16, verify.py IN SYNC.
**SO THE REAL RULE IS NOT ABOUT video_guard AT ALL: A SELLER-HUB-ATTACHED VIDEO IS NOT DURABLE.**
It survives only until something re-publishes the listing. Any video worth keeping belongs on the
inventory item or group, which is what `video_attach.py` writes. Before ANY offer PUT, check
`video_audit.py` and pre-attach through the Inventory API anything that reads as carried on the
listing but absent from the record.
**TWO THINGS THIS ALSO PROVED, both previously listed as unproven from a cloud session.** (1) A
PUT to an inventory item GROUP works from here (kids + family, 204 each). (2) The single-SKU
`product.videoIds` path works (200 on all five), which had been written and dry-run-clean but had
never sent a PUT. **Its first five real sends ALL failed on 25709** `weight.value`, the same
bulk-migration residue documented in docs/ebay-api.md; groups carry no weight, which is why only
the item path hit it. `video_attach.py` now calls `title_apply.drop_bad_weight` on the item path.
**IT FIRED ON A REAL PUT FOR THE FIRST TIME 2026-08-03**, during
`title_apply.py prodive --commit`: the GET of `dive-mask-and-snorkel-set-with-grp` came back with NO
`videoIds`, so the guard injected a05b418919f0a61e2e472bdbffffe534 into the full-replace body.
Trading GetItem confirms that video IS on the listing, and `video_audit.py` after the PUT still
reads 15 of 16. **READ THAT CAREFULLY, BECAUSE IT IS NOT A VINDICATION.** The guard fired on exactly
the ambiguous case the paragraph above describes: videoIds is ABSENT from most GETs whether or not
the listing has a video, so "absent from the body" was the expected state, not a detected fault.
Nobody ran the counterfactual PUT without the guard, so whether eBay would have dropped the video is
STILL unknown. What is now demonstrated is only that the guard changes real bodies on real writes
and that a write through it left the video intact. Do not upgrade this to "the guard prevented a
drop". fishing-tool-kit 158144109700 was the LAST Seller Hub attach
(owner, 2026-08-02, videoId c12ba84f19f0acf3cd528b15ffff4729).
**GetItem CAN LIE ONCE. Never call a detach off a single read.** On 2026-08-02 two GetItem calls
returned NO VideoDetails for adventure-drybag-kit 158121294734; later calls returned videoId
a7d9860219f0ab8e2f606bd3ffff787e, stable across 4 more. The asset read `status=LIVE, moderation=null`
throughout, and the owner had NOT re-attached anything that day (the attach dates from the original
listing), so nothing changed on eBay's side between the reads. The video was on the listing the whole
time and GetItem simply omitted it. That false reading produced a confident write-up here claiming a
new failure mode and blaming a listing revise. There was no detach and there is no new failure mode.
video_audit.py now RE-QUERIES any listing that reports no video (RECHECK_WAIT, default 4s) and
reports a miss only if it survives the re-query; a read that flips is printed as a FLAKY READ rather
than silently smoothed over. Do not reintroduce a detach narrative without a miss that survives.
**LESSON THAT STANDS REGARDLESS: video_ids.json said `attached: true, status: LIVE` while GetItem
reported no video, and the media API agreed with the registry, because BOTH describe the ASSET, not
the listing.** Only Trading GetItem `VideoDetails/VideoID` speaks to the LISTING. video_audit.py
joins on itemId, never on key (video_ids keys are short, listings.json keys are long; a key join
reports "none staged" for every listing and would bury a real detach). Re-audit after any revise.
surf_changing_mat (158128630249, LIVE 2026-07-28) promoted 12% + video attached 2026-07-28.
VIDEO (live audit 2026-07-28, superseded by the 2026-08-02 audit above): all 14 carried video LIVE
then; surf_changing_mat = own-photo showcase
(strip-safe), videoId a9de2d2919f0ab410293f820ffff8725, GetItem-confirmed live. The earlier hybrids dive_light,
kayak_deck_bag, scuba_gear_bag reused a scraped supplier motion clip -> eBay moderation stripped them
~24h after 2026-07-27 attach; REBUILT 2026-07-28 as strip-safe own-photo SHOWCASE
(compose_video.py showcase <key>) and re-attached + confirmed live. adventure_drybag built same day as
own-composed STILLS (compose_video.py stills adventure_drybag) + attached. Styles: MOTION
(care/beach/dive_nav = real demo clips) + SHOWCASE (pro_dive/kids/family/dive_light/kayak/scuba =
Ken-Burns over real per-item photos, strip-safe). NOTE: Ken-Burns shake bug fixed in kb_landscape
(sub-pixel float crop); older Ken-Burns videos still carry pre-fix shake (owner opted not to rebuild).
videoIds + style in product data/video_ids.json. Attach programmatically via `video_attach.py`
(Seller Hub is now the FALLBACK, not the path). See docs/video.md. Guarantee brands: "Clear-View" (Pro Dive/Family/Care/Kids/Swim), "Stay-Dry" (Beach),
"Smooth-Sailing" (Cruise), "Adventure-Dry" (Adventure Dry Bag), "Safe-Swim" (Swim Buoy).

<!-- Moved out of the root CLAUDE.md on 2026-09-24 by the second ICM restructure (docs/goal-driven-design.md, owner go 2026-09-24), VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## Live listings. **17 tracked kits, all promoted at a uniform 12%.**
**`listings.json` holds price, landed, fees and promoted bid. Never quote them from prose.**
**COUNT THE ADS LIVE BEFORE QUOTING A TOTAL.** Campaign 92119803014 read **18 ads** on
2026-09-22 (17 kits + untracked sunglasses 157162832377). This line has drifted every time a
listing ended, because **ending a listing AUTO-REMOVES its ad** with no script running, so
do NOT run `unpromote.py` as part of an end.
**VIDEO: how many listings carry one is `python video_audit.py`'s answer, never this file's
or video_ids.json's** (this line read "15 of 16" for weeks and was wrong once the store reached
17). **And a video shows the gallery it was BUILT from**, so a gallery fix is unfinished until
the listing's video has been watched (the Adventure kit, 2026-09-23). A Seller-Hub-attached video is NOT durable: an offer PUT re-publishes the
listing and rebuilds it from the inventory record, which dropped 7 videos in one run on
2026-09-16. Anything worth keeping belongs on the inventory item or group via
`video_attach.py`.
-> Shared listing state (ads, volume pricing, the full video account): **`docs/listings/shared-state.md`**
-> The per-kit blocks (IDs, offers, categories, BOMs, guarantees, the honesty bans):
   **`docs/listings/KITS.md`**. **Read the kit's block before touching its copy**: ski-kit may
   never say "padded", fishing-tool-kit ships 4 pieces and never more.

**THE PER-KIT BLOCKS LIVE IN `docs/listings/KITS.md`.** Every ItemID, offer id, category,
SKU, group key, BOM, guarantee brand and honesty ban is there, unedited.
**READ THE BLOCK FOR A LISTING BEFORE TOUCHING ITS COPY, PRICE OR GALLERY.** Several carry
bans that exist because an overclaim on this account costs more than the sale it wins.
