---
brand: old-man-winter
date: 2026-11-26
status: approved   # the idea: "Yes 1 to 6 and 8." (2026-11-26, fix 8); the four lines: "ok" (owner, 2026-11-26)
---
# Brief: gift-buyer-angle

**The owner's words (2026-11-26):** "Yes 1 to 6 and 8." Fix 8 of `docs/shop.md` (section of 2026-11-26): one Reel a
day whose first line speaks to the person buying the gift, read against the films that speak only to skiers.

**Why (Mark's trap, `docs/instagram-saves.md`, last section):** our films get seen and clicked, and nobody buys. The
mask ad of 2026-11-18 to 2026-11-22 drew 12.4% clicks and 1 buy tap in 369 visits; about 17,000 free Reel views since
2026-11-16 brought 0 MASK comments from strangers. Mark: a cheap click with no sale often means the message draws the
wrong people. Every film so far is a joke for a skier. The person who pays is often someone else: wives buying for
husbands is the most repeated buyer pattern (4 of 64 US reviews, brief `2026-11-22-wider-focus.md`).

**Candidate tested (the variable):** `angle`, buyer against skier. Everything else is held to what already travels:
the three proven pictures (`python brand_post.py vars`), the voice rule (`../voice.md`), the same caption facts.

## The four films (no credits: proven pictures, new first frame line only)
The voice rule holds: the "I" is the guy, one ordinary moment, someone else in it, no punchline in the words. What is
new: the someone else is the person who buys him the gift, so she (or the crew) is who he sends it to. No line says
how the mask arrived, fits or looks (voice limit 1: never a buyer).

| Film | Picture | Line on the first frame | Who it is sent to | Payoff on the product |
|---|---|---|---|---|
| gift-asked | dad-on | My wife asked what I want / for Christmas so I sent her this | the wife | he pulls the old face on |
| gift-lied | dad-on | Told my wife I don't need / anything this Christmas | the wife | the old face: he lied |
| gift-list | shop-laugh | My Christmas list this year / has one thing on it | the wife, the family | the hood turns: the face |
| gift-crew | box-fall | I'm doing Christmas for the / whole ski crew this year | the crew's organiser | the crew in the three faces |

- **The joke, one line each:** he is too old to want anything, except this; the old face is the only gift that makes
  sense for him.
- **Hook (first frame, silent):** the proven picture; the line is the only change.
- **The one payoff on the product:** the old face, as in each picture's proven film.
- **Viral hook, moved:** "Sending this to my wife" / "what I want for Christmas" is the send-it-to-the-buyer format of
  the gift season; moved onto a guy who will not admit he wants anything. Weak point, said first: no reference Reel
  with its views was read for this exact shape (vidIQ at 0 credits until 2026-12-03). It rests on our own pictures.
- **Caution:** gift-crew is close to santa-crew (queued, box-fall). If santa-crew posts first and travels, gift-crew
  says less; if both post, they are read as two buyer-angle films only if santa-crew is tagged buyer too (it is not:
  "Secret Santa for the ski crew: done" speaks to the crew).

## The caption: one new word, so each film shows its own buyer signal
Reels carry no link, and the bio link is one for every film, so page visits cannot be tied to a film. The comment word
can. These four ask **"Comment GIFT and we'll send you the link 👇"** in place of "Comment MASK if you want one".
A stranger's GIFT comment is a buyer's signal on that film alone. Needs: `comment_reply.py` to answer GIFT as it
answers MASK (`DM_WORD`). The owner's own accounts' comments are not counted.

## How it is read
- One a day from the day the owner says yes, in the 3:00 PM ET slot (noon holds the normal-one and not-ready pair, so the slot moved; 2026-11-26 to 2026-11-29: gift-crew, gift-asked, gift-list, gift-lied), against the skier films on the same proven
  pictures in the same days (the queue's normal-one, not-ready, santa-crew and the rest).
- At 48 hours each: travelled (800+ views) or not (`python brand_post.py vars`, row ANGLE), and strangers' GIFT or
  MASK comments.
- Buyer angle wins only on a clear gap: 3 of 4 travelled against 0 or 1 of 4, or 2 or more stranger comments
  against none. Anything closer: no difference, said so, and the next big swing (a new picture) goes next.
- Each film's recipe in `brand/reels/machine.py` carries `"angle": "buyer"` so the report reads it.
