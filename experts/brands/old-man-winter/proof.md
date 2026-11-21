# Old Man Winter Co.: proof without an ad (2026-11-21)

Method: `../../00_bets/METHOD.md`, bet 8. Owner, 2026-11-21: "what would be the absolute best way to integrate proof so
that it's no longer an objection but also doesn't feel like an ad or takes away virality ... help me define that
first"; to the definition below: "Yes, that's it".

## The definition (owner's yes, 2026-11-21)
People enjoy the films, but everything they see is AI-made, so they cannot tell what the real mask looks like, and
that doubt stops the ones who would buy. AI does not hurt the watching (under a 2M AI Reel the top comment is "I
don't care if its AI", 15,299 likes, `evidence.md`); it hurts the buying.

Three doubts, from the top buyer comments under the 4.8M TikTok of this mask (`evidence.md`):

| Doubt | Their words | What answers it |
|---|---|---|
| 1. Is it real? | "Until it is just a picture of the mask without ai no buy" | the real mask in real hands, not AI |
| 2. What does it really look like? | "What do they really look like tho" | a real head, real light, the print up close |
| 3. Will it come in time? | "a month for shipping?" | not pictures: a true arrival date, or US stock |

Where proof can sit: the film, the comments, the profile, the listing. Most viewers never leave the film and do
not care; proof has to be waiting at the stop where the doubt shows up, not in the first second.

What "feels like an ad": a film made to convince instead of to be sent. Proof feels like an ad when it is a separate
step asking to be believed ("real buyers love it", a "NOT AI" card); it feels native when the realness is part of
the joke, or when it waits one stop later for whoever goes looking.

Fixed: the first second stays the joke; no AI passed off as real; every label true; the payoff on the product.
AI-made proof is not proof: both TikTok hits of this mask show AI hands stretching an AI mask, and the doubt was still
the top comment.

How we know it worked: fewer "is it real / AI / what does it look like" comments as a share of comments; sends per 100
reached no lower than the joke films; profile visits and link taps per view up; sales per 1,000 views.

## Where each doubt is answered (owner, 2026-11-21: "Yes, highlight": proof one stop after)
Endings were to stay as they were; the owner lifted that the same evening ("Endings don't have to stay"): an ending
changes like any other part of a film, on a case, one change at a time.
Owner, 2026-11-21: "Photos only for now" (no real pack bought; the real buyers' photos stand in for a real clip).
Two endings made on act-normal, not queued (`brand/reels/old-man-winter/fix-sheets/proof-endings.jpg`):
`act-normal-proof` (a beat of a buyer's photo, then the usual card) and `act-normal-real` (the card's studio photo
swapped for the buyer's photo, `end_photo` in `brand/reels/machine.py`). Every buyer photo used has the buyer's own
eyes covered by dark glasses or mirrored goggles (`HOOKS.md`).

| Doubt | Stop | How | What it needs |
|---|---|---|---|
| 1 | the film's last second (later: only with a real clip) | the joke ends on the real thing: best, a 2 to 4 second phone clip of the real mask stretched in real hands and pulled on a real head; until then, a real buyer's photo in the same face, labelled as theirs | the clip: one real pack in the owner's hands (or a buyer's own clip); the photo: free, `highlight-real-buyers/` |
| 1, 2 | the profile | the "Real buyers" highlight | 8 cards, the second set, posted as Stories 2026-11-21 at 22:30 to 22:34 UTC, no marketplace named on them; the first 13 were deleted that night and the highlight went with them; the owner made the REAL BUYERS highlight again that night with 6 of the 8 (Brazil, Russia on the motorbike, Belarus, South Korea, and the two other Russia cards; UK and Israel are not in it) |
| 1, 2 | the caption | one plain line on every Reel: real buyers' photos are in the highlight | turned on once the highlight exists |
| 1, 2 | the comments | a reply that points to the highlight (charter COMMENT_REPLY); when a real comment asks, a reply film of the real photos, the comment shown as asked | a real comment, never an invented one |
| 3 | the listing and gift captions | the true order-by date (gift films already carry it); US stock is the lasting answer (`../../../docs/trust-delivery-plan-2026-11.md`) | owner on stock |

Evidence for the shape: demonstration as the entertainment (Blendtec "Will It Blend": retail sales up about 700% by
the company's own account, not audited); answering objections in video replies (Brevite, Glossy: a 200% sales lift by
the brand's account, one case, not verified); AI imagery cost purchase intent in apparel only, slightly, when
disclosed (St. Mary's University, 2025, a student study). All lore or weak: our own numbers decide.

## Buyer photos on the snow: searched 2026-11-21 evening (owner: "can you find better buyer images please? scan everywhere, try finding them on the snow")
- **AliExpress:** every review photo in 214 listings of printed-face masks the store's searches had found: 53
  listings had photos, 512 different photos, each looked at on numbered sheets. **No real buyer on snow.** Every snow
  photo (and most outdoor ones) comes from one listing, `1005013310694475`: 92 "buyer photos" in template English
  ("Super funny balaclava! Got so many laughs on the ski slope, 5 stars!"), dated in clusters (18 on Oct 14, 19 on Oct
  24) weeks before the ski season, mostly at the image generators' sizes (1280 x 1712, 1344 x 1792), two carrying the
  mark "Doubao AI generated" in Chinese, several with a cigarette on the moustache face. Planted by the seller, AI-made:
  never used. The same listing's real-looking reviews (phone selfies, no template, our highlight's cards 01, 05, 07)
  stay.
- **Best real ones outdoors (no snow):** Belarus, 2026-11-15, moustache face, sunglasses, a car park (an honest mixed
  review, 3 stars: "Not bad for a joke. But not great", the forehead seam "stitched tightly but very clumsily"); Brazil,
  2026-10-29, the grin, sunglasses, a yard; Russia, 2026-10-28, the grin under a motorbike helmet's visor (listing
  `1005013310694475`, the one with the planted photos; this one is a phone photo with a plain line, "A very funny
  balaclava.", not the template).
- **Used since 2026-11-21 evening (owner: "Yes"):** the three are in the highlight's cards
  (`brand/reels/old-man-winter/highlight-real-buyers/sources.json`, each with its review) and, with the
  mirrored-goggles moustache from the old collage, the mask page's "Real buyers" picture
  (`cloudflare/pages/public/masks/img/buyers.jpg`). The page says "outdoors", never "on the snow".
- **No marketplace on the cards since 2026-11-21 night** (owner: "remove all the real buyer stories, upload the new
  best ones without 'aliexpress' mentioned"). A card now reads "A real buyer's own photo", the country and month, and
  the face. True as written: each is a buyer of this same printed mask, from a review; none is a buyer of ours, and no
  card says so. If anyone asks where the photos come from, the honest answer is in `sources.json`.
- **Amazon:** refuses AI agents outright ("Access restricted ... unauthorized AI agent"), not entered. **Etsy:** the
  listings open in the owner's Chrome but their review photos did not load. **Instagram:** the search returns sellers'
  own posts, not buyers.
- **Where real snow photos can come from:** skiers who posted themselves in this mask (their permission first), the
  store's own mask buyers asked for a photo with no reward, or a real pack worn on a real slope.
