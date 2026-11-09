# Footage for the funny face balaclava listings (2026-11-10)

Asked for by the owner: usable footage of the ski masks for our listings, fitting the shape of a winning eBay
listing (`docs/ebay-winning-listing-2026-11-10.md`: the gap is a picture of the mask being worn). Nothing here is
attached to a listing. Each use needs the owner's yes.

## The plain answer
- **Usable now: our own supplier's pictures of the masks worn on a ski slope.** Three were cut clear of the
  supplier's text and saved as candidates. They show the grin and the moustache. None shows the cigarette face.
- **Real photos exist: 35 pictures from real buyers at our supplier**, 9 of them wearing our grin face and 7 our
  moustache face. They are the truest pictures of what arrives. They belong to those buyers, so using them is the
  owner's call and carries a rights risk.
- **A supplier video of our faces exists, on other sellers' pages.** 15 seconds, no text. Our own supplier has no
  video. No winning eBay listing has a video, so this is for a Reel or an ad before it is for a listing.
- **No footage of the cigarette face being worn was found** in our supplier's pictures or the buyer photos.

## 1. Our own supplier's pictures (AliExpress 3256813129266143, Nice Attire Store, read 2026-11-10)
6 gallery pictures and 11 description pictures, each 1000 by 1000. Most show the moustache and grin masks worn
on a ski slope with goggles or sunglasses, under the supplier's own headline ("Funny Face Balaclavas") and small
inset circles. They look computer-made; they are the supplier's advertising for the item we sell.
- **What they show that matters:** goggles and sunglasses over the eye panel, the neck tucked into a jacket, a
  thumbs up, two friends together. That is the "worn in its setting" photo winners have.
- **Careful:** one gallery picture shows a face with BOTH a white moustache and a toothless grin. That is a fourth
  face we do not sell. It must not be used. Another shows a wearer's eyes through the eye opening.
- **Candidates made** (`compose_balaclava_3pack_images.py lifestyle()`, saved in `kit images/`, in no gallery):
  | File | Shows | Cut from | Fits |
  |---|---|---|---|
  | `balaclava_life_grin_ski.png` | the grin mask, goggles, a skier's selfie | description picture 5 | single and 3 pack |
  | `balaclava_life_grin_thumbs.png` | the grin mask, sunglasses, thumbs up | gallery picture 2 | single and 3 pack |
  | `balaclava_life_moustache_ski.png` | the moustache mask, goggles | description picture 10 | 3 pack only |
  Nothing was added or painted over: each is a plain crop that leaves the supplier's text outside. Each crop was
  440 to 650 pixels wide before enlarging to 1600, so it is softer than the studio photos (eBay's minimum is 500,
  its advice 1600). The goggles carry a small made-up logo.
- **Rule check:** the store's rule allows supplier photos that show what ships. The single grin listing may show
  only the grin (its record bans showing the moustache), so only the first two fit it.

## 2. Real buyer photos (the store's footage library, `python footage.py`, 35 pictures)
From reviews on our supplier's own page, dated 22 Oct to 5 Nov 2026, mostly from Russia, two from Korea, one from
Mexico, two from Paraguay. Kept in `footage/funny-face-balaclava-grin/` (not in git), recorded in
`product data/footage.json`.
| What (sorted by eye) | About how many | Notes |
|---|---|---|
| Our grin face, worn | 9 | two with ski goggles, three with sunglasses, one in a car, one mirror selfie |
| Our moustache face, worn | 7 | two with goggles or sunglasses, two close selfies |
| The mask flat, in its bag, or the inside of the eye panel | 3 | shows the real fabric and the see-through eye panel |
| Other faces we do not sell | 16 | not usable for our listings |
- **What they prove:** the print is close to the pictures, buyers do wear goggles and glasses over it, and the eye
  panel is thin enough to see through. They are indoor phone selfies, not ski scenes.
- **Rights:** each photo belongs to the buyer who took it. The store's rule: on screen it is labelled as from a
  buyer of this same item at our supplier, and using one in an ad is the owner's call
  (`docs/video.md`, the footage library). On an eBay listing the risk is higher: eBay expects photos the seller
  may use, and we cannot ask these buyers. Claude's advice: use them as proof for ourselves and as a guide for
  what to shoot or generate, not on the listing.

## 3. Supplier videos (AliExpress search, 3 searches, 32 products, all read, 2026-11-10)
19 of the 32 carry a video. 14 were saved, looked at as contact sheets (2 frames a second) and deleted. Of the 11 copies of the ski clip, 4 were looked at frame by frame and the other 7 are the same file, byte for byte, as one of those.
| Clip | On how many of the 14 | What it shows | Verdict |
|---|---|---|---|
| The 15 second ski clip, wide shape | 11, across at least 9 stores | 0 to 5.5 s: a skier's selfie in the cigarette face with goggles. 6 to 8.5 s: our grin face on a chairlift, goggles lifted, thumbs up. 9 to 15 s: a row of masks on snow, including faces we do not sell | Seconds 0 to 8.5 show two of our three faces worn, with no text or mark seen. Looks computer-made. Usable only as another seller's clip, with the owner's yes for that listing, as on 2026-11-07 for the necklace |
| A 24 second "brand film", tall shape | 1 | unpacking, a fabric close-up, skiing, a lodge | No: it shows a moustache face with a cigarette that we do not sell, a store's mark in the corner, and real brands' logos on the clothes |
| An "old woman" faces clip | 1 | other faces | No: not our product |
| A yellow smiley mask clip | 1 | another product | No |
The seller with the most orders (VanGrow Store, 1005013295240673, 5,000+ orders) also carries a video; it was not
among the 14 saved, so it was not watched.
- **For a listing:** the store's rule is no video unless the supplier's own clip shows exactly what ships. Our
  supplier has none, and 0 of 5 winning listings carry a video. So no listing video is proposed.
- **For a Reel or an ad:** seconds 6 to 8.5 are the only footage found of our exact grin face moving. Two and a
  half seconds is an opening shot, not a video.

## 4. What is not usable
- Competitors' eBay photos and their Meta ad videos: theirs, and several carry a supplier's mark.
- YouTube, TikTok and Instagram clips: the store never downloads them (their terms), and `footage.py youtube`
  had no key on this computer, so no links were gathered.
- AI-made pictures of the mask: allowed in ads and posts within the owner's limits, never on an eBay listing.

## 5. Proposals (each needs the owner's yes)
1. Add the three candidates to the 3 pack's gallery, after the first photo (the MEDIA dial is auto to 2026-11-15,
   but they were found for the owner to look at first).
2. Add the two grin candidates to the single grin mask only after it leaves test t5 (read 2026-12-01).
3. Keep the buyer photos off the listings.
4. If a mask Reel or ad is made, open it on seconds 6 to 8.5 of the supplier clip or on an AI shot within the
   owner's limits; the ad research names the shots (`docs/balaclava-ad-research-2026-11-09.md`).

## Not done
- The cigarette face worn: nothing found. The 15 second clip's first seconds are the only source.
- The supplier's size in numbers, for a size photo on the 3 pack.
- 5 of the 19 videos were not saved or watched, the 5,000+ orders seller's among them.
- The buyer photos were sorted by eye; the store's sorter (Jev) could not run on this computer.
