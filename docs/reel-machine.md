# The Reel machine (started 2026-11-15)

The owner, 2026-11-15: "find a way to make it repeatable. like, upload a lot of videos, some similar, some
different, explore different concepts and ideas, all free and high quality. not slop. high virality potential.
high in terms of hormozi value equation, passes mark's ad instructions, and qualifies in terms of taste." Later
the same day: "Make the machine produce videos that are 100 times better" and "Don't stop until it's actually
100 times better."

This file is the method, the bar a film must pass, and the record of each batch. The tool is
`brand/reels/machine.py` (its top comment lists the commands). Nothing in the tool posts anything: a post is the
owner's yes, as before.

## Where it stands (2026-11-15, evening)

- **27 films in 5 batches, 37 scenes, none posted.** Every film passes the tool's own check. The sheets for the
  eye are `brand/reels/old-man-winter/batch-1-sheet.jpg` to `batch-5-sheet.jpg`.
- **"100 times better" cannot be shown on this computer.** The store's Reels get about 120 views; 100 times is
  12,000. Views come from posting, and nothing here is posted. What can be measured here is the technical check
  (all pass) and fresh readers' scores, and the readers turned out unable to rank films (next point).
- **The readers cannot tell these films apart.** 36 fresh readers scored the machine's films between 3 and 7 of
  10 whatever was changed. Two more readers were given the store's most watched Reel (post 204, 286 views,
  9.5 s watched): they gave it 6, 5, 6 and 5, 4, 4. So the one film with a real number scores the same as the
  rest, and two readers of the same film differ by up to 2 points. Reader scores stay only as a check that a film
  can be followed. Ranking is by posting.
- **The last batch reads best, for what that is worth.** Batch 5 has the highest averages to watch (5.8) and to
  send (5.5) of any batch, and the single highest send score of the day (`pov-wife`, 7). Six readers cannot
  prove a gain of that size.
- **Real footage is still the ceiling, and there is no more of it to find for free.** All 24 seller films found
  were looked at. One holds real video (a mask worn in an office). The rest are AI-made, show other faces, or
  carry another company's name. The owner said "No samples" on 2026-11-15, so nothing real can be filmed.
- **What was added for that:** one real chairlift video (stock, free for business use), real buyers' photos used
  as the punchline, and AI shots that show the two things readers missed: the mask as a thing in a hand, and the
  goggles lifted so it is plainly a mask.

## Why it exists, in numbers

Read 2026-11-15 with `python meta_post.py stats`: since 2026-09-29 the store made 155 posts for 4,677 views and
18 clicks. The 25 Reels brought 3,088 of those views (about 124 each); the 130 photos and carousels brought 1,593
(about 12 each). The 3 Reels since 2026-11-12, the first cut from moving footage, have 1,240 views (about 413
each). So the work goes into Reels made of moving footage, and photo posts are not the way.

## The method: seven steps, the same for every product

1. **Find moving footage, free.** In this order: the store's own approved clips; the supplier's video
   (`python footage.py`); listing videos of the same item at other AliExpress sellers; free stock video in which
   nobody can be recognised (Pexels: free for business use, licence read 2026-11-14,
   `docs/reel-study-2026-11-14.md`). A creator's TikTok or Reel is never taken: it needs that person's yes.
   **Since 2026-11-15, when none of that gives the shot: make it** ("Making footage in Gemini", below). That is
   now the main source for the masks, because the faces come out exactly as they ship.
2. **Look at every second against the product's record** (its honesty block, the store's listing photos, real
   buyers' photos). A shot stays only if it shows what ships. What this dropped for the masks is listed below.
   This step is by eye and is never skipped: the charter says Claude checks every frame.
3. **Cut scenes** (`machine.py scenes`): each kept shot becomes one clean clip, phone-shaped or square, any
   burned-in caption left outside the crop, every repeated frame of the source left out, small sources sharpened
   once by a free model.
4. **Write recipes.** A film is one idea: a line held on screen, scenes with lengths in beats of the music, the
   real masks at the end. Films that differ in one thing only are a pair, so the numbers can say which thing
   mattered. Hooks are written with `Skill(hooksmith)`.
5. **Render and check** (`machine.py films`). Every word is checked first against the product's bans and the
   store's. Every film is then checked by the tool: no repeated frame, no jump that is not a planned cut, 4 to 20
   seconds, under 10 MB.
6. **Read.** A fresh reader (an AI model with no context, shown only time-stamped frames from
   `machine.py read`) says what the film is and where it loses them. That catches a film nobody can follow. Its
   scores do not rank films (see "Where it stands"). Then the owner's eye on the batch sheet decides.
7. **Post, read at 72 hours, repeat.** Views, sends, saves, likes and watch time, each film beside the others.
   An idea that clearly leads gets three new versions (new opening, new line or new order). An idea that clearly
   trails is dropped. The rest get one more try with a different first shot. New footage means new scenes and
   new ideas. Under about 200 views a film cannot be judged at all, and that is said plainly.

### Making footage in Gemini (found 2026-11-15, evening)

The owner's Chrome is signed in to gemini.google.com on a Google AI Plus plan, so this costs nothing more. Two
of its tools do the work, in two steps, because a picture is cheap and a video is not:

1. **A picture first** (the "+" in the box, Create image, 9:16), with the store's own listing photo of ONE face
   attached (`kit images/balaclava_3pack_moustache.png` or `_grin.png`). The words ask for "a casual phone
   snapshot taken by a friend", say the balaclava is "thin printed fabric" with the face "copied exactly", and
   say "no logos". It comes back at 1536 by 2752. Look at it at full size against the listing photo before going
   on: the face, nothing in the mouth of the moustache face, no logo. A follow-up in the same chat keeps the same
   man and jacket ("New vertical photo of the same man ... now he sits at the bar").
2. **Then that picture set moving** (a new chat, Create video, Portrait, the picture attached as the first
   frame). The words give two or three beats in order ("he holds the stare, then shakes his head once") and
   always end with the four fixed lines in `brand/reels/old-man-winter/shots.md`: the face is a print and never
   moves, no logo from any side, only the sound the place would have, a phone and not a film set. It comes back
   as 10.0 seconds, 720 by 1280, 24 pictures a second, with sound.
3. **Watch it** (`python brand/reels/machine.py look <clip>`, then close-ups of any doubt) and **hear it**
   (`python hear.py <clip> --scene`: wind and a lift, or did a voice or music get in). Only the seconds that
   show what ships go into a scene; the rest is written down in `shots.md` with the reason.

What it costs is the plan's allowance, read at gemini.google.com/usage: a picture takes about 5 in 100 of a five
hour window, a video about 33 in 100 (and about 2 in 100 of the week). So about three videos every five hours.
The owner uses the same account for their studies: leave about a tenth of each window, and say in the report
how much was used.

How a file gets in and out without a file window (Claude cannot work one): open the "+" menu, `find` the first
hidden file input after "Upload files", `file_upload` to it; hover the result and click its download button (the
owner allowed downloads for this work on 2026-11-15); it lands in Downloads and is moved to
`footage/gemini/stills` or `clips`.

Two traps, both met on the first evening: the video tool draws a goggle maker's logo on the strap as soon as a
head turns sideways, even from a picture without one; and with the goggles lifted it drew a black rim round the
eye opening, where the real mask has a thin pale edge. The first is painted out by the tool (`paint`, `mend`),
the second is simply not used.

### What a fresh reader is asked (step 6), word for word

One reader a film, each a new AI model run that is given only the film's `-read.jpg` sheet and these questions:

> You are looking at a short vertical video from a social media feed, shown as time-stamped frames (4 a second
> for the first 5 seconds, then 2 a second). You have no other context. 1. In one sentence: what is this video
> and who is it for? 2. What is being sold, if anything? 3. Stop score, 0 to 10: seeing only the first frame for
> one second in a feed, how likely is a US adult who skis or snowboards to stop scrolling? 4. Watch score, 0 to
> 10: how likely to watch to the end? 5. Send score, 0 to 10: how likely to send it to a friend? 6. The second
> where you would most likely swipe away, and why. 7. Anything confusing, fake-looking or off-putting.

The watch and send scores are the same two the study of 2026-11-14 used, so batches can be read side by side.
Then: the films of 2026-11-14 scored 5 and 6 of 10.

## The bar a film must pass

| Kind | The rule | Who checks |
|---|---|---|
| Technical | No repeated frame; every cut on a whole frame and on a beat; nothing sped up or slowed unevenly (a scene cut since 2026-11-15 evening plays at its true speed); no stray caption from another seller; no other company's logo; 4 to 20 s; under 10 MB | `machine.py` |
| Sound, measured and never heard | Every film set to the same loudness (-14 LUFS, within 2); no peak over -1 dB; no half second of dead silence. Whether the tune fits the joke is not checked by anything here | `machine.py` (`studio.check`), then the owner's ear |
| Honest | Only faces that ship; nothing the product does not have; no banned word; no warmth claim; no line that reads as a buyer's own story; AI-made scenes labelled on screen and with Instagram's AI label; stock video labelled "Stock video"; ends on the real product photo (charter goal 7) | Claude by eye at step 2, `machine.py selftest` for words |
| First second | A face or an odd thing that reads with no sound; one line of 8 words or fewer that names the viewer or opens a question | reader, then owner |
| Value (Hormozi) | Dream outcome on screen: someone laughing or staring. Likelihood: the mask is seen coming off, held in a hand, or with the goggles lifted, so it is plainly a thing you can wear. Effort: the offer in seven words at the end. Time: the delivery record and the Christmas date go in the caption, from the page, never on the picture | Claude |
| Mark | One idea a film. Films differ a lot from each other, pairs differ in one thing. Plain words. The feeling first, then the reason, then the ask. A small yes asked of the viewer where it fits (send this, count them, spot it, guess) | Claude |
| Taste (the owner's saves and words) | Moving footage; real buyers' photos and the real masks at the end; no white product page (owner, 2026-11-11: "feels slop"); no voice; 12 seconds or less; cuts on the beat | owner |

Two layouts. **Tall:** the scene fills the screen and the line is held over it. **Band:** the line sits in a
white band above a square picture, large and never over a face, the way a meme page sets a joke; square and wide
sources only go in this one.

## What the tool can do since 2026-11-15, evening

The owner's go-ahead that evening covered free software and materials. What was added, and what each is:

| What | How | Its source and licence |
|---|---|---|
| The graphics card does the heavy work | torch 2.11.0 in its "cu126" build, the last line of builds that still runs a GeForce GTX 1050 Ti (its list of supported cards must name `sm_61`; read from pytorch.org's own index) | PyTorch, BSD |
| Sharpening on every source under 1080 wide | Real-ESRGAN, about 1.1 s a frame on the card where the processor took about 5. New scenes take it at half strength over a plain enlargement (`sharpen=0.5`): at full strength a real-looking clip starts to look painted. The 22 older scenes were cut again this way | weights from its makers' GitHub release, BSD-3 |
| True speed for 24 and 25 a second sources | RIFE 4.26 draws the frames in between (`smooth`), 0.14 s a frame. Looked at on the fastest motion on hand (a glove lifting goggles): no tearing. The older scenes keep their old speed, a quarter fast, because the 27 films are timed on them | weights from its author's page (huggingface.co/hzwer/RIFE), MIT, copyright 2021 hzwer; the network is written out in the tool, the weights are loaded as numbers only |
| A scene's own sound | cut to the same seconds and laid under the music, or alone | the clip's own |
| A logo painted out | `paint` (a pale mark boxed in, above and below, by the strap's own shade, inside a window; hair, sky and windows are never touched) | OpenCV |
| A shot played backwards | `reverse`: a turn towards the camera is made as a turn away, so the first frame can be the checked picture | |
| Words that land | `words=True`: the second line lands word by word on its beat. The held line is whole in the first frame (a reader saw a first frame that read only "POV: powder") | |
| A punch, a freeze | `punch`: the picture jumps a tenth closer on a beat and settles; `hold`: one frame held while it drifts closer | |
| An ending that loops | `loop=True`: the masks sit over the film's own first frame, blurred. `pops=True`: the three masks land one after another (two readers called the still card "abrupt") | |
| Four tracks, or none | `spring` (the owner's pick), `comical`, `kidding`, `sun`; `track=None` leaves only the scene's sound | Mixkit Stock Music Free License, `reels/music/README.md` |
| Sound effects laid by rule | a pop when a line lands, a boom on a punch or a freeze, a whoosh on cuts when asked | Mixkit Sound Effects Free License, `reels/sfx/README.md` |
| One loudness, and a sound check | each film is set to -14 LUFS by one fixed gain with a limiter; the check measures loudness, peaks and dead silence | ffmpeg's own meter |
| A way to watch and hear a clip | `machine.py look <clip>`; `hear.py <clip> --scene` | |

**What stays unheard.** Claude cannot hear. The three new tracks were picked by a measured tempo and by a free
model's ranking of descriptions, not by an ear; the effects by their titles. A film can pass every check and
still carry a tune that does not fit. The owner's ear decides, and a film can be re-made on another track, or
none, in a minute.

## The free tools, checked on 2026-11-15

| Tool | What it gave without paying, accepting terms or opening an account |
|---|---|
| **Gemini** (gemini.google.com, the owner's Plus plan) | **Pictures and 10 second videos with sound from our own listing photo.** The main find. Also a music maker (not used: its terms for a business's posts were not read) |
| Flow (flow.google.com; Whisk now opens there too) | Stops at a first-use window, "Review our privacy policy". The owner's click |
| AI Studio (aistudio.google.com) | Video (Gemini Omni 1.2 Flash) and music (Lyria) are paid there. A free picture model, Nano Banana 2 Lite, is on the list, but attaching a picture raises "Start creating with media ... uploads may be used to develop and improve Google products" with an Acknowledge button. The owner's click |
| **Google Vids** (docs.google.com/videos, the same plan) | **Opens with no wall, and its "AI video clip, Animate" makes the same 10 second clips (up to 15 s) from a picture, on an allowance of its own:** three clips made there on 2026-11-15 did not move Gemini's meter. Its limit was not reached and is not known. A clip is saved by inserting it into the project and File, Download, MP4 (1080 wide, every fifth frame a repeat, which the tool leaves out). The project "Untitled video" is in the owner's Drive |
| Meta AI (meta.ai) | Not signed in: its makers sit behind the sign-in. The owner's |
| Bing's creator (bing.com/images/create) | Not signed in. The owner's |
| vidIQ | 0 credits; the free plan's 150 come back on 2026-12-03 |
| Higgsfield | 0 credits; the trial ends 2026-11-17. Paying is the owner's |

## The study of 2026-11-15: the most seen ads, frame by frame

Meta's Ad Library (logged out, US, active video ads, "funny ski mask", sorted by most seen) held about 1,700
ads. The seven most seen different films (8 to 28 seconds) were fetched as study copies and watched at four
frames a second (the copies are in no film and not in the repo). What they share:

- **One joke line held at the top from the first frame to the last**, small white words with a dark edge:
  "Send this to your ski buddy" (the most seen), "Babe stop buying dumb stuff you're already 38..." with a small
  "Me:", "The perfect gift for fisher doesn't exi-".
- **A person in the first frame, doing something.** A hand taps the shoulder of someone in a hood and they turn
  round; a man pulls the mask on in a shop while his friend cracks up; a hand reaches for the mask.
- **The mask as a thing.** A hand pinches and stretches the fabric; a clear bag is opened on a coffee table and
  three masks are laid in a row; a mask is pulled on over a face.
- **Then people together**: three on a chairlift, three on a sofa, a gondola where everyone is laughing.
- **Shots of 1.5 to 2.5 seconds**, 10 to 19 seconds in all, and a last line such as "Comment 'mask' if you want one".
- **Several are AI-made too.** One uses the very car window clip from seller A. The note of 2026-11-14 that all
  twelve were real phone footage was wrong for at least these. What they do well is look like a phone.

The ski humour crowd itself: @jerryoftheday (2.1 million followers) gets 150 thousand to 1.4 million views a
Reel with real clips of falls under a short caption in capitals ("ICICLE ROULETTE", 1.4 million). We have no
real falls, and no real mask to film. The lesson taken is the caption's length and the phone look.

## Old Man Winter Co. (the masks)

### The footage that was found, and what step 2 did with it

Two searches of AliExpress listings through the API on 2026-11-15 saved 24 listing videos of old man masks. All
24 were looked at. The search words: "funny old man ski mask toothless", "old man winter ski mask", "funny human
face balaclava", "ugly face ski mask funny", "funny balaclava beard teeth print", "3D realistic face balaclava
snowboard funny", after "funny balaclava moustache face mask ski", "old man face balaclava smoking cigarette" and
"grandpa face ski mask". No buyer has posted a video of the mask.

| Film (letter in the tool, item) | What it is | Kept | Dropped, and why |
|---|---|---|---|
| A (1005013392454539) | AI-made, 720 by 960 | the chairlift selfie where the mask is pulled off; the car window | the top 100 rows (its maker's caption); the two group selfies and the skier (the moustache face with a cigarette); the man at the lodge door |
| B (1005013438876454) | AI-made, 720 by 960 | a gloved hand lifting the grin mask, cut tight | the top rows (its maker's caption); the man holding the mask and the close shots of him (his moustache mask has a cigarette, ours has none); the three in black; the ski shop walk (the head sits under the held line); the car selfie |
| The film six sellers share (1005013320120868 and five more) | AI-made, wide | nothing | its slope selfie shows a cigarette; its row of masks has a fourth face we do not ship. Its chairlift shot of the grin (goggles lifted, a thumbs up) is in no scene yet: look at it full size first |
| G (1005013347275381) | AI-made gift story, phone-shaped | the puzzled man with a gift box; the first 2 seconds of the box opened; the snowboarder; the crew high-fiving | the close-up on the snowboard (the mask grows an open mouth with a missing tooth); the box shot after 2 seconds (the printed mouth opens, which fabric cannot do) |
| H (1005013383156371) | AI-made still pictures, square, 1.5 s each | four: the cabin door, the selfie with five friends, the snowboard, the lodge table | the two pictures of the cigarette face; the product pictures on white; one plain close-up |
| M (1005013393396689) | AI-made, wide | the grin on a motorcycle | the close-ups of an ear and of the eye opening (they look like skin, which printed fabric does not); the three masks on stands (the cigarette face) |
| R (1005013338809794) | **real phone video**, an office, the moustache mask | the turn of the head, 1.5 s | the rest: the wearer's eyes show through the opening |
| K (1005013382435065) | AI-made, wide | the moustache face under goggles on a summit (no cigarette: looked at full size at 0.3, 3.2 and 4.3 s against the pack photo); the grin laughing; the grin waving; the goggles lifted | nothing |
| P (1005013340478949) | AI-made, 720 by 960 | the mask handed over in a clear bag, the bag opened, the mask held up (a real buyer's photo shows the pack does come in a clear bag) | the top fifth of every frame (its maker's caption, "I regret buying this for my husband", which the store may not say: nobody here bought it); the three in a row and the group selfie (the cigarette face); the snowboarder (his head is under the caption); the lodge shot (0.6 s) |
| 1005013360009485 | a TikTok account's video, marked AI-generated by TikTok | nothing | it is someone's TikTok |
| 1005013344095626, 1005013333153088 | AI-made | nothing | another company's name across the picture |
| 7 more | other faces or other masks | nothing | not what ships |

**The moustache face in most sellers' films has a cigarette and a grey moustache.** The one we ship is pinker,
with a lighter moustache and no cigarette (real buyers' photos in `footage/funny-face-balaclava-3pack/`). **The
cigarette face** is one of ours, but a cigarette in a picture is a risk if a Reel is ever boosted
(`docs/balaclava-three-faces-2026-11-09.md`). It still shows at the end, in the real photo of the pack, as in the
owner's approved film.

Every moving scene but two is AI-made, or very likely so: the sellers' films show garbled jacket logos and a mask
that looks like skin. A real mask is printed fabric and looks flatter. Every film says "AI-made scene" on screen
while such a scene is on, carries Instagram's AI label, and ends on the real photo of the pack. The films are
honest about that, and still the real thing in a real hand would beat them
(docs/reel-study-2026-11-14.md: "Nothing made on this computer replaces it").

**Real material in use:** 11 of the 35 buyers' photos on disk (the other 24 show faces we do not ship or a
buyer's eyes), the one real video (R), and one stock clip: a phone held on a moving chairlift (Pexels id
36019048, in `footage/stock/` since 2026-11-14; nobody in it can be recognised, so nobody is shown as vouching
for the mask).

### The scenes (37), in `footage/scenes/old-man-winter/` (not in git; `machine.py scenes` rebuilds them)

| Scene | What it shows | Made by |
|---|---|---|
| `lift-stare`, `red-light`, `party`, `mask-off`, `beside-face` | The owner's approved film, shot by shot: the chairlift stare, the red light, the party, the mask pulled off, the mask held beside the same face | the store (AI) |
| `grin-reveal`, `grin-car` | Chairlift selfie in the toothless grin, goggles up, then the mask pulled off; the grin at a car window | seller A (AI), sharpened |
| `grin-held` | A gloved hand lifts the grin mask into the picture | seller B (AI), sharpened |
| `gift-puzzled`, `gift-opens`, `gift-board`, `gift-crew` | The gift story: a man and a gift box, the box opened, a snowboarder, the crew | seller G (AI) |
| `cabin-door`, `crew-selfie`, `crew-board`, `crew-lodge` | Four still pictures of the grin among laughing friends, each given a slow push; square | seller H (AI pictures) |
| `grin-ride` | The grin on a motorcycle; square | seller M (AI) |
| `stache-stare`, `grin-laugh`, `grin-wave`, `grin-goggles` | The moustache face on a summit, closing in; the grin laughing; waving; lifting his goggles so the mask's eye opening shows; square | seller K (AI) |
| `unbox-walk`, `unbox-bag`, `unbox-pull` | Seen from a seat in the snow: the mask handed over in a clear bag, the bag opened, the mask held up; square | seller P (AI) |
| `real-turn` | The real moustache mask on a real head, turning | seller R (real video) |
| `lift-ride` | The view from a moving chairlift | stock (real video) |
| `buyer-grin`, `buyer-moustache`, `real-1` to `real-9` | Real buyers in the masks under their own goggles or sunglasses; `real-9` is the mask laid flat, as it arrives | buyers at our supplier (real photos) |

Measured while cutting: film H is still pictures (its frames do not differ); G and P hold 24 or 25 pictures a
second in a 30 a second file, so one frame in five or six is a repeat and is left out; the stock clip is 60 a
second, so every second frame is kept. Measured while rendering: the film reader dropped the last frame of every
scene file, which showed as one repeated frame the first time a recipe needed that frame; the check caught it
and the reader was fixed the same day.

### Batch 1: eight films on the first eight scenes (tall)

| # | Film | Held line | Scenes (then two real buyers' photos, then the real masks) | Length | Tests | Reader: stop, watch, send |
|---|---|---|---|---|---|---|
| 1 | `send-this-mask` | Send this to your ski buddy | grin-reveal, grin-held, lift-stare, grin-car | 10.5 s | the share line; opens on the mask being pulled (pair with the next) | 5, 6, 6 |
| 2 | `send-this-stare` | Send this to your ski buddy | lift-stare, grin-reveal, grin-held, grin-car | 10.5 s | the share line; opens on a stranger's stare | 6, 5, 5 |
| 3 | `pov-dad` | POV: your dad on the ski trip | lift-stare, party, mask-off | 10.5 s | a POV line: the viewer's own dad | 6, 5, 5 |
| 4 | `count` | Count the double takes | lift-stare, red-light, party | 9.0 s | a game: count along | 6, 5, 4 |
| 5 | `not-his-face` | That is not his face | grin-reveal, grin-car, grin-held | 10.5 s | an open question, answered by one long reveal | 7, 6, 5 |
| 6 | `dont-buy` | Do not buy your dad this | party, red-light, lift-stare, mask-off | 12.1 s | the Christmas gift, told as a warning | 6, 5, 5 |
| 7 | `spot` | One of these is a ski mask | beside-face, mask-off, grin-reveal | 10.9 s | a puzzle in the first frame: two identical faces | 7, 5, 5 |
| 8 | `nothing-changed` | Dad finally took the mask off | mask-off | 6.6 s | one gag in one shot, short enough to loop | 6, 5, 4 |

Captions are in the tool (`caption_of`); each ends "AI-made scenes. The two buyers' photos and the three masks at
the end are real." and five plain hashtags.

**The first version, and what eight fresh readers said of it.** One reader a film, scores of 10 for stop, watch
and send:

| Film (first version) | Stop | Watch | Send |
|---|---|---|---|
| send-this-mask | 6 | 5 | 6 |
| send-this-laugh (opened on the party) | 5 | 5 | 5 |
| pov-dad (lift, red light, party, mask off) | 5 | 4 | 4 |
| count | 6 | 5 | 4 |
| not-his-face | 7 | 6 | 5 |
| dont-buy | 6 | 6 | 5 |
| spot | 5 | 5 | 4 |
| crew ("One old man is funny. Three is a ski trip.") | 6 | 4 | 4 |

The averages were 5.8, 5.0 and 4.6: no better than the films of 2026-11-14 (5 and 6). What the readers agreed on:
all eight named the AI look and the "AI-made scene" label as a reason to distrust the film; all eight called the
ending flat, small or at odds with the AI scenes before it; six said the party and the red light have nothing to
do with a ski line; five found the second line of words too small; four said the mask is never seen on a real
person, and one that the peeling AI mask promises more than printed fabric gives.

**What the second version changed, for those points only.** Two real buyers' photos (the toothless grin and the
moustache, each under the buyer's own ski goggles, the same photos the owner approved in earlier posts) come
before the ending of every film, labelled "A real buyer's own photo". Each film stays in one setting (the ski
lines keep to ski scenes; in pov-dad the party is "back at the cabin"). The second line is larger, the ending's
words are larger and appear at once. `crew` is gone: it promised three men together and the footage cannot show
them. `nothing-changed` takes its place. The "AI-made scene" label stays: it is the store's rule, and the
owner's to change.

**The second read (eight new readers).** The scores are in the table at the top of this section. The averages
are 6.1, 5.3 and 4.9, against 5.8, 5.0 and 4.6: a third of a point up, inside one reader's swing. All eight still
name the AI look. The buyers' photos split them: three called them the best or most trusted part of the film,
three called them a drop in energy after the polished scenes. They stay, because they are the one part of each
film that shows what a buyer gets.

### Batch 2, "the local": five jokes every skier knows, on the grumpy face (band, 5 to 6 seconds)

The thought: batch 1 shows a mask, and a mask is not a reason to send a film to a friend. A joke is.

| Film | Held line | Scenes | Length | Reader: stop, watch, send |
|---|---|---|---|---|
| `bar-down` | When he drops the bar without saying a word | lift-stare | 4.7 s | 6, 4, 4 (first version) |
| `dad-sleep-in` | Dad when you ask to sleep in on the ski trip | lift-stare | 4.7 s | 6, 5, 4 (first version) |
| `lodge-round` | Dad after buying one round at the lodge | party | 4.7 s | 6, 6, 4 (first version) |
| `catfish` | Reverse goggle catfish | grin-reveal | 6.2 s | not read |
| `lot-local` | Me on a powder day, then: The local I just cut in the lift line | grin-reveal, grin-car, lift-stare | 6.2 s | not read |

The first version set the words over the picture. Six readers scored it 5.7, 4.5 and 3.7, under batch 1: the
words covered the face, and "nothing moves" in a four second shot. Three more jokes were read and dropped: the
boss who pulls up (6, 4, 3), skiers in summer (4, 4, 3; rebuilt in batch 4 on a shot that moves), the mask left
on at apres (6, 4, 4; rebuilt in batch 4 in a cabin). The five that stayed were set again in the band layout.
They have not been read since.

### Batch 3, "the reviews": nothing AI-made (tall, 8.6 seconds)

| Film | Held line | Scenes | Reader: stop, watch, send |
|---|---|---|---|
| `reviews` | The review photos for this ski mask | eight real buyers' photos cut on the beat, then the mask laid flat: "this is what arrives" | 6, 5, 5 |
| `real-people` | Real people bought this. These are their photos. | the same | 5, 4, 4 |

A pair: the same pictures under two lines. The readers no longer named an AI look (there is none). They named the
kitchens: no snow, no skiing, so it reads as a party mask.

### Batch 4: a story, and friends laughing (from G, H, M and R)

| Film | Layout | Held line | Scenes | Length | Reader: stop, watch, send |
|---|---|---|---|---|---|
| `gift-story` | tall | He said 'don't get me anything for Christmas' | gift-puzzled, gift-opens, gift-board, gift-crew | 8.2 s | 4, 5, 4 |
| `gift-nobody` | tall | The gift nobody sees coming | the same | 8.2 s | 5, 5, 3 |
| `crew-laughs` | band | Send this to the friend who wears it all trip | crew-selfie, cabin-door, crew-lodge, crew-board | 6.2 s | 6, 5, 5 |
| `apres-cabin` | band | When you forget to take your ski mask off at apres | cabin-door, crew-selfie, crew-lodge | 5.1 s | 5, 6, 4 |
| `summer-ride` | band | Skiers from May to November, then: just waiting. | grin-ride | 4.7 s | 5, 6, 4 |
| `reviews-turn` | tall | The review photos for this ski mask | six real photos, the real video of the head turning, the mask laid flat | 8.2 s | 4, 6, 4 |

The averages are 4.8, 5.5 and 4.0. The gift films score lowest to stop: their first frame is a man with a box,
no mask and no snow. The readers also saw that the sellers' snowboarder turns into a skier between shots.

### The yardstick: the store's most watched Reel, given to the same readers

Post 204 (the owner's approved film, 20.3 s; 286 Instagram views, reach 224, 9.5 s watched, 1 send) was drawn as
the same sheet and given to two fresh readers with the same questions. They gave it 6, 5, 6 and 5, 4, 4.

| What was read | Readers | Stop | Watch | Send |
|---|---|---|---|---|
| Batch 1, first version | 8 | 5.8 | 5.0 | 4.6 |
| Batch 1, second version | 8 | 6.1 | 5.3 | 4.9 |
| Batch 2, first version | 6 | 5.7 | 4.5 | 3.7 |
| Batch 3 | 2 | 5.5 | 4.5 | 4.5 |
| Batch 4 | 6 | 4.8 | 5.5 | 4.0 |
| Post 204, the most watched Reel | 2 | 5.5 | 4.5 | 5.0 |
| Batch 5 (read after the yardstick) | 6 | 5.0 | 5.8 | 5.5 |

Every row sits within about a point of every other, and the two readers of post 204 are 2 points apart on the
send score. So a reader's score says nothing about which film will be watched. What the readers are still good
for is their words: where a film loses them and what they could not follow.

### Batch 5: built for what the readers named most (real skiing, the mask in a hand, plainly a mask)

| Film | Layout | Held line | Scenes | Length | Tests | Reader: stop, watch, send |
|---|---|---|---|---|---|---|
| `singles-real` | tall | POV: you took the singles line | the real chairlift video, then four real buyers ("and got paired with him", "or with him"), then the mask laid flat ("relax. it is a ski mask") | 7.03 s | nothing AI-made: real video first, real buyers as the punchline | 3, 6, 6 |
| `singles-wave` | band | POV: you took the singles line | the real chairlift video, grin-wave, grin-goggles | 7.4 s | the same joke with the stranger waving, then lifting his goggles | 4, 6, 6 |
| `pov-wife` | band | POV: your wife got you a new ski mask | unbox-walk, unbox-bag, unbox-pull, grin-wave, grin-car, two real buyers | 8.6 s | the unpacking, seen as the one who gets it (pair with the next) | 6, 6, 7 |
| `husband` | band | Do not buy your husband this | the same | 8.6 s | the same shots as a warning to the one who gives it | 6, 6, 5 |
| `last-run` | band | When someone says 'last run' out loud, then: who said that. | stache-stare | 5.07 s | a skier's superstition on one stare that closes in | 5, 4, 3 |
| `guess-age` | band | Guess how old he is | grin-laugh, grin-goggles ("it is a ski mask" when the goggles come up) | 6.63 s | a guessing game, answered by the eyes | 6, 7, 6 |

The averages are 5.0, 5.8 and 5.5. What the six readers said, and what was changed for it afterwards (so the
scores above are of the cut before these changes):

- Both readers of the singles films called the chairlift a slow first frame ("the face would stop far more
  people"). It ran 1.6 s; it now runs 0.8 s, so the first face lands inside the first second.
- One read "or him" as a line cut short. It is now "or with him".
- The reader of `last-run` did not see the stare as the answer to the line. The stare now gets its own words,
  "who said that.", as the picture closes in.
- The unpacking and the lifted goggles were followed by all four of their readers: each said what the mask is
  and that it is a mask.

The line the unpacking film came with, "I regret buying this for my husband", is the kind that travels, and the
store may not say it: nobody here bought it for a husband. `pov-wife` and `husband` say the same thing as a POV
and as a warning, which claim nothing.

## Posting

- **Today's way:** the owner names films; Claude posts each through the owner's Chrome on @oldmanwinterco (the
  create link, the file, the caption from `caption_of`, Instagram's AI switch on, share), at least an hour apart,
  and writes the link into this file. A file must be under 10 MB; the tool keeps every film under 8.
- **A sound that is trending** cannot go inside the file: it is not ours to use. It can be added in three places.
  In Instagram's phone app, when the owner posts. In Metricool, whose scheduler takes an Instagram sound, an AI
  label and a time for a Reel, but only for an Instagram account linked there and to a Facebook Page: on
  2026-11-15 the owner's Metricool has Pinterest only, and its free plan was reported by outside pages as 20
  posts a month, which Claude did not confirm on Metricool's own page. On TikTok, through the Higgsfield
  connector: its publish step shows the owner a window where a trending track licensed for business can be
  picked. No TikTok account is connected on 2026-11-15, and opening or linking one is the owner's step.
- **Higgsfield, read 2026-11-15:** 0 credits; its unlimited models are not open to this account; the trial was
  cancelled by the owner and ends 2026-11-17. So no new AI footage can be made there without paying, which is
  the owner's.
- **The main account** (wavebreak8, posted by `meta_post.py`) may show each listing once in 7 days (charter goal
  7), so it cannot carry a batch. One film a week could go there; that is the owner's call.
- **After a post:** a 72 hour read goes in the calendar for that film: views, sends, saves, likes, comments and
  watch time, read in the owner's Chrome.

## What limits the machine

- **Footage.** 37 scenes, of which one real video, one stock video and 11 real photos. Every free source the
  method names has been searched for this product. More real footage needs a sample filmed on a phone (the owner
  said "No samples" on 2026-11-15) or a creator's yes.
- **Music.** The track is free and licensed (`reels/music/README.md`), and Claude cannot hear it. Every film
  uses the same track.
- **Readers are not viewers.** They cannot rank films (the yardstick above). The only real test is posting.
- **Who made the sellers' films is not known.** Several sellers use the same files. If anyone ever claims one,
  the Reel that uses it comes down the same day.
- **Old renders.** `footage/reels/old-man-winter/` (not in git) still holds films from recipes that were dropped
  (`send-this-laugh`, `crew`, `boss`, `summer`, `apres` and others). Only the films named in this file are
  current.

## To add a product

1. Steps 1 and 2 above; put the kept shots in `SCENES` under a new brand name, with what each shows and who made it.
2. `python brand/reels/machine.py scenes --look`, look at the crops, then `scenes`.
3. Add the brand's product key to `KEY`, its caption ending to `TAIL`, and its recipes to `FILMS`.
4. `python brand/reels/machine.py films`, then `read`, then the readers, then the owner.
