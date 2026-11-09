# Which necklace ad to make next (research, 2026-11-09)

The owner asked: "Let's research which ad we should make next", then "Go" and later "Resume". This builds on
`docs/ai-ads-findings-2026-11-09.md` (what is wrong with our two ads) and `docs/necklace-ad-breakdowns.md` (the 6
long-running daughter gift ads). These are findings, not authorization: the script, the copy, any paid
Higgsfield run and any new ad each need the owner's yes, and only the owner turns an ad on.

## The plain answer
- **Make one new ad body and put 3 different openings on it.** The body is a hand opening the black box and
  the voice reading the card, with no faces. The 3 openings each say a different thing to the dad in the first
  3 seconds. One variable: the opening.
- **Why this shape:** the advertiser spending hardest on our exact buyer and our exact words (Hope Rings, a
  "Love, Dad" ring) runs one body under dozens of different openings, each calling out one kind of dad. And the
  longest-running ad seen today (Worthy Always, since Jul 2025) is nothing but a hand opening the product so the
  words can be read. Our own two ads lose people after the opening (hold 8.0% and 12.7%) and never show a hand
  on the box.
- **The cartoon comes after, not now.** It gets far more clicks per viewer (44.1 against 15.7 per 100 three
  second viewers), but nobody in this niche runs a cartoon ad, so there is nothing to copy, and a real talking
  cartoon is the most work. Once an opening wins, it becomes the cartoon's first line.
- **Clicks are not sales.** No sale has been read since 2026-11-08 (0 then). The Nov 10 read in
  `docs/meta-one-necklace-plan.md` comes first; if either running ad sells, that changes this.

## How far this can be trusted
- Meta's Ad Library, US, active ads, sorted by total impressions, read logged out in the built-in browser on
  2026-11-09: about 70 gift-seller video ads across the searches "hug ring", daughter necklace and gift words.
  Ad text, start dates and opening frames were read; whole ads were not watched to the end, except the 6 in
  `docs/necklace-ad-breakdowns.md`.
- **Not done:** the Hope Rings ads were not stepped through frame by frame, so how fast their product appears is
  not known. The second try today was refused by the browser (navigation to facebook.com denied), and it was not
  retried.
- A long run or many copies is a sign someone keeps paying, not proof the ad makes money. Openings are in my own
  words except where quoted.
- Judged by Claude, not `route.py`: a choice with no checkable right answer.

## What the proven ads do (new today)
| Advertiser | Sells | Running since | What the ad does |
|---|---|---|---|
| Hope Rings | "Love, Dad" hug ring | at least Apr 11, 2026, many ads started Sep 2026 | Same ad text on every ad. Only the opening changes: a home-video moment plus one line naming one kind of dad (a daughter growing up too fast, a divorced dad, a dad of several daughters, "still your little girl"), a creator version, and a still ring photo at 50% off |
| Worthy Always | book-shaped pendant | Jul 2025, top by impressions | One phone shot from the first frame: a hand opens the pendant page by page so each message can be read, one caption the whole time ("A letter for my daughter"). No faces |
| Lavisure | necklace | Apr 9, 2026 | One shot of the necklace worn while a hand shows what it does. The story is told in long text above the video, aimed at mothers |
| Any cartoon ad | | | **None** among about 70 gift-seller video ads |

## The openings, sorted into angles
Every proven opening seen so far (today's 3 advertisers, the 6 breakdowns, the 25 openings in the plan) fits one
of 5 angles. The 6th is ours.
| Angle | What the dad hears first | Proof seen | Ours today? |
|---|---|---|---|
| 1. **Her reaction** | She will cry when she reads it | Bencartz, 450 days (the only exact quote kept: "Make your daughter cry for hours in just 30 seconds") | No |
| 2. **The imperfect dad** | He is not perfect, he never finds the words, but he loves her | Krestella, 371 days; the Bencartz card itself | Close: our "I never know how to say it out loud" |
| 3. **Which dad are you** | A call-out to one kind of dad: girl dad, she grew up too fast, divorced, several daughters | Hope Rings, many openings; "girl dads" in the plan's 25 | No |
| 4. **The letter** | The words themselves, read off the gift in a hand | Worthy Always, since Jul 2025; That Certain Gift (a bracelet), 67 days | No |
| 5. **The promise** | Tell her you will always stand by her | Krestella 38 s, 370 days | No |
| 6. **Talking objects (cartoon)** | A joke: the old gifts confess why they fail | Cool Breath, since Jan 23, 2026, in mouthwash, not gifts | Our cartoon is a skin, not this |

Angle 1 leans on making her cry, close to the "pushing a buyer into grief" line in the Do not copy list; it is
listed as proof, not proposed.

## The ad to make next, if the owner says yes
**The body (about 15 to 20 s, made once):**
- One hand-held shot of the black box from the first frame, the lid lifting, the necklace and card in view,
  the camera moving the whole time. A voice reads the card. Ends on the real listing photo with the price, the
  30 day refund and the Christmas date, as today.
- **The card's words come from the real photo only** (charter goal 7). An AI hand can open the box, but where
  the card must be read, the shot cuts to or overlays the real card photo; any frame where the necklace, box or
  card drifts from the product file is dropped.
- Other route: real hands on a real sample ($6.58, 9 to 14 days), which would arrive around Nov 18 to 23,
  leaving little time before the Christmas date.

**Three openings (3 s each, words on screen and spoken), one per angle.** Example lines only; copy needs the
owner's yes:
- Angle 3: "Girl dads: the words you never say out loud."
- Angle 4: "A letter to my daughter, in a box."
- Angle 2: "I'm not good at saying it. So I put it on a card."

**Read:** each opening in its own ad, about 500 impressions each, on hook and hold first, then link clicks.

**Cheaper version of the same test:** 3 static image ads with the same 3 lines over the real box photo. No AI and
no render cost, and it finds the winning line before any video is paid for.

## What this needs before it can start
1. The owner's yes to the 3 lines (or other lines).
2. A free Higgsfield price estimate (`higgsfield_video.py`) before any paid run; not run yet.
3. The Nov 10 read of the running ads, in case one sells.
4. A new ad goes back to Meta review and needs the AI label ticked again (the 7.5 hour gap of 2026-11-07).
