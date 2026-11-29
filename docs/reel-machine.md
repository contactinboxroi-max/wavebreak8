# The Reel machine (started 2026-11-15)

The owner, 2026-11-15: "find a way to make it repeatable. like, upload a lot of videos, some similar, some
different, explore different concepts and ideas, all free and high quality. not slop. high virality potential.
high in terms of hormozi value equation, passes mark's ad instructions, and qualifies in terms of taste." Later
the same day: "Make the machine produce videos that are 100 times better" and "Don't stop until it's actually
100 times better."

This file is the method, the bar a film must pass, and the record of each batch. The tool is
`brand/reels/machine.py` (its top comment lists the commands). Nothing in the tool posts anything: a post is the
owner's yes, as before.

## Where it stands (2026-11-16)

- **Newer than the lines below, 2026-11-17:** the live numbers are `python brand_post.py status`. That day the
  hits of five Reels stores were read frame by frame (`docs/reel-craft-study-2026-11-17.md`), two clips were made
  in which other people react to the mask (`shop-laugh`, `bar-waitress`), and the posting queue was changed to 18
  films: three lengths, two ideas each, each idea three times with only its line changed (batch 9 in
  `brand/reels/machine.py`; the owner's yes and the eight films taken out are in `docs/owner-decisions.md`, last
  entry; the read is calendar `batch9-variation-read`). The owner does not want a mask "put on" by a clip played
  backwards, or anyone drinking through a mask. A third film of reactions is half made (calendar
  `double-take-film-clips-2-3`).
- **49 films in 6 batches, 49 scenes, none posted.** Every film passes the tool's check, picture and sound
  (all 49 rendered on 2026-11-16). The sheets for the eye are `brand/reels/old-man-winter/batch-1-sheet.jpg` to
  `batch-6-sheet.jpg`.
- **Batch 6 is the one to look at: 22 films cut from footage the store made itself**, in the owner's Gemini and
  Google Vids, out of its own listing photos, at no cost ("Making footage in Gemini" and "Batch 6" below). The
  faces are the three that ship, each scene carries the sound of its place, and the films follow the shape of
  the most seen ads for this mask. No seller's file is in them.
- **"100 times better" was not measured, and cannot be on this computer.** The store's Reels get about 120
  views; views come from posting, and nothing is posted. No multiple is claimed. What was measured: the check
  (all pass) and one fresh reader a film. Their scores sit where every batch has sat (6.0 to stop, 5.5 to watch,
  5.7 to send, of 10) and cannot rank films ("The yardstick" below). Their words were used; their scores were
  not.
- **What the readers' words say, for what that is worth:** a stare alone loses them in one to three seconds;
  the films where the mask is pulled on, pulled off or stretched in two hands are the ones they follow; about
  half took the printed face for a real one at first. The films were changed for each of those.
- **Claude's pick to post first, by eye, one of each kind:** `forty-years` (the mask goes on), `senior` (the
  mask comes off), `crew-order` (the pack, then the crew), `act-normal` (a friend cracks up), `apres-sip` (the
  local cannot drink), `sick-day` (the local as your boss). The six sent on 2026-11-15 (`pov-wife`,
  `guess-age`, `singles-wave`, `last-run`, `not-his-face`, `spot`) had no answer; they are cut from sellers'
  films and the store's first AI film, and are the older work.
- **Nobody here has heard a film.** Loudness, peaks and silence are measured, and a free model names each
  clip's sound (laughing, wind, a room). Whether a tune fits the joke is for the owner's ear.
- **In batch 6 everything that moves and shows the mask is AI-made, and says so on screen.** Real footage would
  still beat it; the owner said "No samples" on 2026-11-15, and that stands.
- **What only the owner can open, each one click or sign-in:** Flow's first-use window ("Review our privacy
  policy", flow.google.com), AI Studio's "Acknowledge" on its upload notice (aistudio.google.com), and sign-ins
  to Meta AI (meta.ai) and Bing's creator (bing.com/images/create). None is needed for the next batch: Gemini
  and Vids are enough, inside their allowances.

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
   This step is by eye and is never skipped: the charter says Claude checks every frame. A face in a clip is
   also looked at close up, a quarter second apart (`machine.py look <clip> 4 x y w h`): a printed mouth that
   moves for a second does not show on a sheet of whole frames (found the hard way, batch 6).
3. **Cut scenes** (`machine.py scenes`): each kept shot becomes one clean clip, phone-shaped or square, any
   burned-in caption left outside the crop, every repeated frame of the source left out, small sources sharpened
   once by a free model.
4. **Write recipes.** A film is one idea: a line held on screen, scenes with lengths in beats of the music, the
   real masks at the end. Films that differ in one thing only are a pair, so the numbers can say which thing
   mattered. Hooks are written with `Skill(hooksmith)`.
5. **Render and check** (`machine.py films`). Every word is checked first against the product's bans and the
   store's. Every film is then checked by the tool: no repeated frame, no jump that is not a planned cut, 4 to 20
   seconds, under 10 MB, and its sound (one loudness, no peak that could crackle, no dead silence).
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

1. **A picture first** (the "+" in the box, Create image, 9:16), with the store's own listing photo attached:
   one face (`kit images/balaclava_3pack_moustache.png` or `_grin.png`) or all three
   (`balaclava_3pack_hero.png`; then the words name the face: "the toothless grin from this reference picture").
   The words ask for "a casual phone snapshot taken by a friend", say the balaclava is "thin printed fabric"
   with the face "copied exactly", and say "no logos". It comes back at 1536 by 2752. Look at it at full size
   against the listing photo before going on: the face, nothing in the mouth of the moustache face. A follow-up
   in the same chat keeps the same man and jacket ("New vertical photo of the same man ... now he sits at the
   bar").
2. **Then that picture set moving**, the picture attached as the first frame. Two places make the same kind of
   clip, each on its own allowance:
   - **Google Vids first** (docs.google.com/videos, the project "Untitled video" in the owner's Drive; AI video,
     Animate; "Omni, 720p, 9:16, 10s"). A clip is ready in about half a minute. To save it: with the clip on the
     timeline selected, "Replace" under the new clip, then File, Download, MP4 video. It stopped after six clips
     ("You've hit your limits for generating videos in Vids"), and does not say when that resets.
   - **Gemini's own video tool** (a new chat, Create video, Portrait): two to three minutes a clip.
   The words give two or three beats in order ("he holds the stare, then shakes his head once") and always end
   with the fixed lines in `brand/reels/old-man-winter/shots.md`: the face is a print and never moves, plain
   goggles, only the sound the place would have, a phone and not a film set. A clip is 10.0 seconds with sound:
   720 by 1280 at 24 pictures a second from Gemini, the same picture enlarged to 1080 wide at 30 from Vids
   (every fifth frame a repeat: the scene reads it at 720 with `width=720, repeats=True`).
3. **Watch it** (`python brand/reels/machine.py look <clip>`, at 2 and then 4 pictures a second, then close-ups
   of any doubt) and **hear it** (`python hear.py <clip> --scene`: wind and a lift, or did a voice or music get
   in). Only the seconds that show what ships go into a scene; the rest is written down in `shots.md` with the
   reason.

What it costs is the plan's allowance, read at gemini.google.com/usage: a picture takes about 4 in 100 of a five
hour window, a video 33 in 100 (and about 2 in 100 of the week). So two videos and a handful of pictures every
five hours. The owner uses the same account for their studies: leave about a tenth of each window, and say in
the report how much was used.

How a file gets in and out without a file window (Claude cannot work one): open the "+" menu (in Vids, the "Add
image" box), `find` the first hidden file input, `file_upload` to it; hover the result and click its download
button (the owner allowed downloads for this work on 2026-11-15); it lands in Downloads and is moved to
`footage/gemini/stills` or `clips`. Both pages sometimes stop giving screenshots while the graphics card is
busy cutting scenes; they can still be worked by asking the page where its buttons are.

Four traps, all met:
- **A bare face in the picture, and neither tool will move it** (Vids: "goes against our terms"; Gemini:
  "interests of third-party content providers"). A refusal costs nothing. The way round: draw the picture with
  only masked people, leave room, and ask the video tool to bring the friend in. The summit selfie was made so.
- **The printed mouth can open.** It did in one clip of eight (the fall, 3.9 to 5.2 s). Those seconds are in no
  scene. Every clip is looked at 4 pictures a second for it.
- **Things vanish or change when they leave the middle of the picture.** The unpacking clip lays the mask down
  and it is gone (two masks left of three); a head turned sideways gets a side the real mask does not have. Only
  the seconds before are used.
- **With the goggles lifted** the first clip drew a black rim round the eye opening, where the real mask has a
  thin pale edge. Not used. (A later clip drew it right.)

The video tool also draws a goggle maker's logo on the strap as soon as a head turns. The first evening that
was painted out (`paint`). The owner on it, 2026-11-15: "The logo if fine man". Nothing is painted since.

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
| Technical | No repeated frame; every cut on a whole frame and on a beat; nothing sped up or slowed unevenly (a scene cut since 2026-11-15 evening plays at its true speed); no stray caption from another seller; no other seller's name across the picture (the small goggle maker's logo the video tool draws on a strap stays: the owner, 2026-11-15, "The logo if fine man"); 4 to 20 s; under 10 MB | `machine.py` |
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
| A logo painted out | `paint` (a pale mark boxed in, above and below, by the strap's own shade, inside a window; hair, sky and windows are never touched). Used once, on the first chairlift scene; not since the owner's word that the logo is fine | OpenCV |
| A Vids clip read at its own size | `width=720, repeats=True`: the enlarged export is read at 720 wide and its repeated frames are left out before the true speed step | |
| A scene's place in the band layout | `row`: the first row of the square that a tall scene gives to a band film (150 unless said), so a head that sits where a held line would go can still be used | |
| An effect by name on a beat | `sfx=[(beat, name, volume)]` in a recipe, on top of the rule-laid ones (Mixkit's "Trombone disappoint" when the glass goes back down) | Mixkit, `reels/sfx/README.md` |
| A slow push | `push` on a part: the picture drifts a twentieth closer over it, for a shot where the man sits still (readers: "nothing moves"; and a shot that still reads to the check as a repeated frame) | |
| An ending that says what it is | `end=MASK_END`: "It's a ski mask." over the three real masks, for a film in which the mask never comes off | |
| A face, close up | `machine.py look <clip> 4 x y w h`: only that window of the clip, large, a quarter second apart | |
| A peak put right | if a film's own meter reads a peak over -1 dB after the render (two of the 49 did), the sound alone is coded again a little lower; the picture is copied | ffmpeg |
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
| **Google Vids** (docs.google.com/videos, the same plan) | **Opens with no wall, and its "AI video clip, Animate" makes the same 10 second clips (up to 15 s) from a picture, on an allowance of its own:** six clips made there (three on 2026-11-15, three on 2026-11-16) did not move Gemini's meter. **The seventh was refused: "You've hit your limits for generating videos in Vids."** It does not say when that resets; still refused on 2026-11-29 (Animate, 3 s). A clip is saved by putting it on the timeline and File, Download, MP4 (1080 wide, every fifth frame a repeat, which the tool leaves out). The project "Untitled video" is in the owner's Drive |
| Meta AI (meta.ai) | Signed in as wavebreak8 since. **No video for this account:** asked to animate a picture on 2026-11-19 and again on 2026-11-29 (owner "Try meta AI first"), it answered "Video generation is not available to you" and "video generation isn't available in this tool right now". Pictures only. The faces picture `lift-unbox-03.jpg` was uploaded there on 2026-11-29 |
| Bing's creator (bing.com/images/create) | Not signed in. The owner's |
| vidIQ | 0 credits; the free plan's 150 come back on 2026-12-03 |
| Higgsfield | 0 credits; the trial ends 2026-11-17. Paying is the owner's |

### HyperFrames, tested 2026-11-16 (a tool that turns a web page of moving words into video)

The owner's slides named `heygen-com/hyperframes` (free, Apache 2.0, version 0.9.55). It was tested as one
thing only: a layer of moving words over the machine's own footage. It was installed in a throwaway folder, not
in this repository and not into Claude's setup; its usage reporting was turned off; nobody signed in to HeyGen;
none of its paid models were touched.

- **It works here, after two fixes.** It needs `ffprobe`, which this computer did not have (a build from
  gyan.dev, the one ffmpeg.org points to, was fetched and its fingerprint matched the publisher's). And it fails
  with that newest ffmpeg (9.0.2) while reading a video's frames; pointed at the older ffmpeg the machine already
  uses (7.1, `HYPERFRAMES_FFMPEG_PATH`) it renders.
- **What was made:** the words of `sick-day` over the chairlift scene, the second line springing in word by
  word in yellow. 45 seconds to render 3.9 seconds with the footage inside it; 19 seconds for the words alone as
  a see-through layer, which was then laid over the scene with the film's own sound. That layered clip passed
  `studio.check`, picture and sound (it failed only on length, being a part and not a film).
- **Verdict: it did not earn a place in the machine.** The films carry two short lines, and the machine already
  lands them word by word on the beat; in the frames the two versions read the same. What HyperFrames adds is
  how words move (a spring, a colour sweep, about 450 ready blocks). The most seen ads for this mask use none of
  that: one plain line, held. It would cost a second set of tools to keep working (Node, a browser, the two
  fixes above) and its scaffold tries by default to install skills and report usage. If a film ever needs drawn
  motion that plain words cannot give (a counting number, a map, a title card), this is the tool, and the two
  fixes are written here. The test files were deleted after the test.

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
buyer's eyes), the one real video (R), and two stock clips: a phone held on a moving chairlift (Pexels id
36019048, in `footage/stock/` since 2026-11-14) and a skier's own view of a run between pines (Pexels id
36517441, since 2026-11-15). Nobody can be recognised in either, so nobody is shown as vouching for the mask.
(A second run clip fetched that day, id 36517446, went into no film and was deleted.)

**The store's own footage, since 2026-11-15:** eleven scenes cut from nine clips that the store made in the
owner's Gemini and Google Vids from its own listing photos ("Making footage in Gemini" above; every picture and
clip is in `brand/reels/old-man-winter/shots.md`). They are AI-made and say so on screen. Their gain over the
sellers' films: the faces are exactly the three that ship, they look like a friend's phone video, they carry
the place's own sound, and nobody else's file is in them.

### The scenes (49), in `footage/scenes/old-man-winter/` (not in git; `machine.py scenes` rebuilds them)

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
| `ski-run` | A skier's own view of a soft trail between snowy pines | stock (real video, Pexels id 36517441, the same licence as the chairlift clip; nobody is in it; the first 7 s are on disk, without sound) |
| `local` | Old Man Winter, the grumpy local (the moustache face under plain goggles), in the next seat of a chairlift: a stare, then one shake of the head | the store, in Gemini (AI), with the lift's own sound |
| `bar` | The local at a lodge bar, skiers laughing behind him: the stare, a beer lifted to the printed mouth, put down again | the store: a Gemini picture set moving in Vids (AI), with the room's sound |
| `lot` | The local on the tailgate of an old pickup in an empty lot at dawn: a stare, a look at his wrist, a shake of the head | the store, in Gemini (AI), with the wind |
| `grin`, `grin-on` | The buddy (the toothless grin) on a chairlift: a thumb up, then the goggles up and the mask off, a young man laughing. `grin-on` is the same shot backwards: he pulls the mask on | the store, Gemini and Vids (AI); `grin` with its sound |
| `tap` | From behind: a yellow hood on a slope; he turns round and it is the grin (made as a turn away, played backwards) | the store, Gemini and Vids (AI) |
| `fall`, `fall-up` | The buddy face down in deep powder, skis crossed behind him: a thumb up and a shake of the head; then his head drops, comes up, and the thumb goes up again | the store, in Gemini (AI), with a friend's laughing |
| `duo` | A selfie on a summit: the local up close and the buddy behind him, both dead still; a friend in a bobble hat leans in and bursts out laughing | the store, Gemini and Vids (AI), with her laughing |
| `unpack` | The pack as it arrives: two bare hands hold up the grin mask over a lodge table and stretch its eye opening; the other two masks lie below, beside a torn clear bag | the store, Gemini and Vids (AI), with the room's sound |
| `home` | A man at home in a hoodie and pyjama trousers, in the grin mask and ski goggles, a Christmas tree behind him: two thumbs up, then his arms spread wide | the store, Gemini and Vids (AI), with someone laughing |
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
| Batch 6, first cuts (2026-11-16) | 22 | 6.0 | 5.5 | 5.7 |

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

### Batch 6: the store's own footage (22 films, 2026-11-15 evening to 2026-11-16)

The owner, 2026-11-15, evening: "make it produce 100 more times better videos. I'm expecting 10000x results ...
Hold nothing back. Let it take as long as needed." What changed against batches 1 to 5:

- **The footage is the store's own.** Eleven scenes from nine clips made in the owner's Gemini and Google Vids
  out of the store's listing photos (`brand/reels/old-man-winter/shots.md`). The faces are the three that ship,
  the clips look like a friend's phone video, and each carries the sound of its place: a lift, a bar, a friend
  laughing. No seller's file is in any of these films.
- **The shape is copied from the most seen ads for this mask** ("The study of 2026-11-15"): one joke line held
  from the first frame, a person in the first second, the mask as a thing, friends, then the pack.
- **Two characters.** Old Man Winter, the grumpy local (the moustache face): one stare or one small move, and
  one line every skier knows. The buddy (the toothless grin): the one things happen to. He turns round, falls
  in powder, pulls the mask on, and pulls it off.
- **Sound.** Four tracks instead of one, or none; each scene's own sound under the music; a pop when a line
  lands, a low hit on the punch, one trombone. Every film is set to the same loudness and its sound is measured
  (loudness, peaks, dead silence). Nobody here has heard any of it.
- **Words and endings.** The held line is whole in the first frame; the second line lands word by word on a
  beat; the picture jumps a little closer on the punch; the three real masks land one after another at the end,
  over the film's own first frame, so the Reel loops without a jump.

| Film | Layout | Held line | Second line | Scenes | Music | The ending's first words | Length | First cut's reader: stop, watch, send |
|---|---|---|---|---|---|---|---|---|
| `sick-day` | tall | POV: powder day. You called in sick. | So did your boss. | local | Comical | It's a ski mask. | 4.7 s | 6, 6, 5 |
| `last-run-local` | tall | When someone says 'last run' out loud | He heard that. | local | Just Kidding | It's a ski mask. | 5.0 s | 6, 6, 6 |
| `singles-local` | tall | POV: you took the singles line | And got paired with him. | local | Under the Sun | It's a ski mask. | 5.0 s | 6, 5, 6 |
| `yesterday` | tall | Every chairlift has this guy | 'Should've been here yesterday.' | local | Happy Spring | It's a ski mask. | 4.67 s | 6, 5, 5 |
| `stash` | tall | POV: you asked the local where the powder is | No. | local | none (the lift's own sound) | It's a ski mask. | 4.67 s | 6, 6, 5 |
| `apres-sip` | tall | When you forget to take your mask off at apres | Every. Single. Time. | bar | Comical | Old Man Winter Co. | 6.87 s | 6, 5, 6 |
| `lodge-beer` | tall | He paid $14 for that beer | He forgot about the mask. | bar | Under the Sun | It's a ski mask. | 7.0 s | 6, 6, 5 |
| `local-seat` | tall | POV: you sat in the local's seat | His seat since 1974. | bar | Just Kidding | It's a ski mask. | 5.0 s | 6, 5, 6 |
| `caught-up` | tall | POV: you finally caught up to your ski buddy | He aged waiting for you. | tap, grin | Happy Spring | It's a ski mask. | 5.87 s | 6, 6, 6 |
| `senior` | tall | POV: your buddy wants the senior lift ticket | Almost had it. | grin | Comical | Old Man Winter Co. | 6.43 s | 7, 7, 6 |
| `guess-wrong` | tall | Guess how old my ski buddy is | Not even close. | grin | Just Kidding | Old Man Winter Co. | 6.5 s | 7, 7, 7 |
| `forty-years` | tall | How to look 40 years older in 2 seconds | Done. | grin-on | Happy Spring | Old Man Winter Co. | 5.47 s | 7, 8, 7 |
| `no-more` | band | Her: no more dumb ski stuff this year | Him: | home | Happy Spring | It's a ski mask. | 4.3 s | 6, 4, 5 |
| `gift-early` | band | POV: he found his Christmas gift early | He will not take it off. | home | Just Kidding | It's a ski mask. | 5.0 s | 5, 4, 5 |
| `which-one` | tall | 3 faces in the pack. Which one are you? | Tell us in the comments. | unpack | Happy Spring | Old Man Winter Co. | 4.3 s | 6, 4, 6 |
| `crew-order` | tall | POV: you ordered ski masks for the whole crew | Worth it. | unpack, duo | Happy Spring | Old Man Winter Co. | 7.03 s | 6, 6, 6 |
| `act-normal` | tall | POV: your friends promised to act normal this trip | They lied. | duo | Just Kidding | It's a ski mask. | 5.5 s | 6, 6, 6 |
| `send-buddy` | tall | Send this to your ski buddy |  | tap, local, bar, duo | Happy Spring | It's a ski mask. | 8.6 s | 5, 6, 7 |
| `watch-this` | tall | He said 'watch this' | We watched. | ski-run, fall | Happy Spring | It's a ski mask. | 4.67 s | 6, 5, 4 |
| `shortcut` | tall | My buddy: 'follow me, I know a shortcut' | The shortcut: | ski-run, fall-up | Happy Spring | It's a ski mask. | 5.07 s | 6, 6, 5 |
| `first-chair` | tall | POV: you got to the lot at 7 for first chair | He has been here since 5. | lot | Just Kidding | It's a ski mask. | 7.0 s | 6, 5, 6 |
| `dad-502` | tall | Dad said 'we leave at 5.' You, at 5:02: | Two whole minutes. | lot | Under the Sun | It's a ski mask. | 7.0 s | 6, 4, 5 |

Captions are in the tool (`caption_of`); each ends "AI-made scenes. The three masks at the end are the real ones."
(the two fall films: "AI-made scenes. The ski clip is real stock video. ...") and five plain hashtags. Every
film passes the tool's check, picture and sound. Lengths run from 4.3 to 8.6 seconds.

**Looked at by Claude, frame by frame.** Every clip at 2 and 4 pictures a second before it became a scene, every
film on its read sheet after each render, and every final cut once more as a strip of frames a third of a
second apart. One thing got through the first look and was caught on the second: the fall clip closes the
mask's printed mouth, opens it wide, and later widens the grin as in a laugh (2.5 to 7.7 s), and a film had been
cut on part of that. The two fall scenes now keep only 0 to 2.3 s and 7.8 to 10 s, both fall films were cut
again, and the faces in all eight clips where a mask is worn were looked at again close up, a quarter second
apart (`machine.py look <clip> 4 x y w h`): the lift (both men), the bar, the turn, the selfie, the living room
and the lot hold the printed face as it is printed.

**Read once each by a fresh reader** (the scores in the table are of the first cut; scores cannot rank films,
"The yardstick" above). Averages: 6.0 to stop, 5.5 to watch, 5.7 to send. That is where every batch has sat
(batch 5: 5.0, 5.8, 5.5), so the scores say nothing new. Their words did:

- **A shot where the man only stares loses them within 1 to 3 seconds** (five readers of the chairlift and bar
  films; one: "Nothing moves except the text"). Changed: each such film now starts just before he moves, the second
  line lands in the first second, and the picture pushes in slowly. They are 4.7 to 5 seconds long now.
- **The films where something happens to the mask are the ones they followed**: the mask pulled on
  (`forty-years`: "The transformation is quick, the payoff is funny"), the mask pulled off (`senior`,
  `guess-wrong`). Changed there: each stops sooner after the reveal.
- **About half of the readers took the printed face for the man's own, or for a filter, at least at first.**
  Changed: a film in which the mask never comes off now ends on "It's a ski mask." over the three real masks, so
  the ending is the answer and not only the offer. Films that show the mask as a thing keep "Old Man Winter Co.".
- **Second lines that did not land** were rewritten: "Since 1974." became "His seat since 1974."; "He WILL
  finish it." became "He forgot about the mask."; "Wrong." became "Not even close."; "Every ski trip." became
  "Two whole minutes."; "They lied." now lands in the first half second.
- **The two living room films** ("Almost nothing changes for 5 seconds") now start just before his arms go wide
  and are 4.3 and 5 seconds long. They are still the weakest pair by the readers' words.
- **The two parking lot films** ("Almost nothing moves", "dark and static") take a closer window of the clip and
  start just before he looks at his wrist. They were not read again.
- **"We watched" with no crash to watch** (`watch-this`): a real ski run now comes first, then the thumb out of
  the snow, as in `shortcut`. There is still no crash in either: the clip has none.
- **The share film opened on the back of a hood** (`send-buddy`): it now opens with the turn under way, and the
  bar shot is shorter.
- **`sick-day-run` was dropped**: it opened on a ski run with no face in it, which its reader named, as two
  readers of batch 5 had.
- **Not changed, and said by nearly every reader:** the cut to the three masks "reads as an ad", and the
  "AI-made scene" label makes the scene look fake. Both stay: a post that shows an AI-made product ends on the
  real photo (charter goal 7), and the label is the store's rule. They are the owner's to change.
- One reader of `which-one` could not tell how you see out of the mask (the flat mask shows its white inside
  through the eye opening) and said the printed cigarette on the third face may put some people off. Both are
  the product as it ships.

### Batch 7: the same footage cut long (6 films, 2026-11-16; in the queue since the owner's "Yes, alternate" the same day)

The owner, on seeing batch 6: "They are pretty short". The big Reels read the same day run 11 to 14 seconds
(`docs/instagram-brand-research-2026-11.md`, section 3): one joke in three or four places, a new shot about
every 3 seconds. Batch 7 is that shape from the scenes already made, with no new footage.

| Film | Length | Held line, then the shots | Last shot's words |
|---|---|---|---|
| `whole-crew` | 12.88 s | "POV: the whole crew bought the ski masks": the turn, the lift, the bar, the summit selfie | Nobody takes them off. |
| `trip-days` | 14.5 s | "Day 1 of the ski trip" to "Day 4": the mask goes on, the lift, the bar, the lot | Still no faces. |
| `three-faces` | 13.27 s | "3 faces in the pack. One ski trip.": the pack in two hands, each face on the hill, the selfie | Worth it. |
| `local-day` | 11.5 s | "5 AM: first in the lot", "9 AM: judging your turns", "4 PM: forgot the mask at apres" | It's a ski mask. |
| `started-going` | 10.93 s | "My buddy got a new ski mask. How it started:" then "How it's going:": the mask goes on, a real ski run, the powder | It's a ski mask. |
| `every-trip` | 13.71 s | "Every ski trip has" the four people: the lift, the lot, the bar, the selfie | It's a ski mask. |

- **A new ending (owner, 2026-11-16: "yes 3").** The three real masks as the last shot of the joke, about 1.2 to
  1.5 seconds, with the punchline and "Link in bio" on it: no brand name, no selling line. The real photo and
  its "Real product photo" mark stay, so charter goal 7 is kept. In the tool: `end_shot`. Batches 1 to 6 keep
  the card ending until they are rendered again.
- **Checked:** the tool's check passes on all six, and Claude looked at every film on its read sheet, four
  frames a second. Three were cut again after that look: `trip-days` said "He lives in it now" over a
  different man than Day 1; `local-day` and `every-trip` opened on the dark lot shot for 3 seconds
  (`every-trip` now opens on the lift); and a 1 second last shot was over before the third mask had landed.
- **Not checked:** the sound (nobody has heard it), and fresh readers. `local-day` still opens on the dark lot
  shot, the weakest opening of the six. Four of the six are 8.2 to 8.4 MB, over the 8 MB the tool kept before;
  Meta's own limit for a Reel sent as a file is 300 MB.
- **Whether long beats short is not known.** The plan, approved by the owner ("Yes, alternate", 2026-11-16): the queue in `brand_post.py` now runs short, long, short, long after `forty-years`, 28 films in all. In words: short and long go out turn and turn
  about, and the views decide what the next footage is shot for.

**The lines.** About 30 were drafted with `Skill(hooksmith)` on the first evening for the two characters and
the pack (`brand/reels/old-man-winter/HOOKS.md`), and more on the second night by the same rules as each new
shot came in: 33 in all. 22 became the 22 films in the table (the dropped `sick-day-run` shared its line with
`sick-day`). The other eleven were not built, most for want of a shot: "It's not that icy."
on the iciest day; the bar dropped without warning (batch 2 has it); "POV: it's your first time and he can
tell"; "You said 'send it.' You did not send it."; "POV: the lift stops. It's just you and him."; "POV: you
stepped on his skis in the lift line"; "POV: you took a phone call on the chairlift"; "'No friends on a powder
day.' He means it."; "POV: you told him you learned on YouTube"; "POV: you said 'last call' to the local";
"POV: you ordered a water at apres". On 2026-11-16 the shot each of the eleven needs was written out
(picture request, clip request, seconds wanted, draft recipe), with ten more lines, in
`brand/reels/old-man-winter/shots.md`, "Next run, written and not made". None of it is made, rendered or checked.

**What is not known.** Whether any of this is better where it counts: views, sends and watch time come only
from posting, and nothing is posted. No multiple was measured, so none is claimed: not 100 times, not 2 times.
What can be said: these films show the faces that ship, move from the first second, carry sound that belongs
to the picture, and tell jokes a skier knows; the 27 before them were cut from other sellers' files. Whether
the tunes fit and the laughing sounds real is for the owner's ear.

## Posting

- **One process, five channels (since 2026-11-29, owner: "Make the posting process for all platforms more abstract.
  I feel like it's unsynced").** A film goes out on Instagram first; Facebook, TikTok, YouTube and Threads each owe
  every film Instagram has had. What a channel differs in (its number a day in the charter, who posts it, the order
  it takes films in, its own cut, its record, a pause date) is one row of `brand_post.CHANNELS`, and nowhere else.
  `python brand_post.py board` shows all five side by side: films out, films owed, what goes next, the most viewed
  film where the record holds views. The daily message carries it as the CHANNELS line. To change how a channel
  behaves, change its row. The paragraphs below are the history of how each channel started.
- **The owner's yes, 2026-11-16, word for word: "Post your pick of six, one a day".** The six: `forty-years`,
  `senior`, `crew-order`, `act-normal`, `apres-sip`, `sick-day`, one a day, in that order. The yes covers these
  six and no others. **None is posted yet:** the answer came in a cloud session, and a post goes through the
  owner's Chrome on the laptop, so the first goes out the next time the laptop is open (calendar
  `reel-machine-batch1-owner`).
- **Since 2026-11-16, about 15:10 UTC (owner: "yes plan", `docs/owner-decisions.md`): 2 Reels a day at 12:00
  noon and 8:00 PM US Eastern, and 1 Story, through `python brand_post.py due --commit`** (Meta's API, the AI
  label on, the caption from `caption_of`). Its queue is the six named films, then the other 16 of batch 6.
  The record of what went out is `product data/brand_posts.json`; `python brand_post.py status` reads each
  film's views and the stop line (30 Reels, none over 10,000 views). Since 2026-11-16 about 15:20 UTC (owner: "can't it post with my
  computer closed?", then "sure") a cloud routine posts it with the laptop closed: "Old Man Winter Reels (brand
  account)", id trig_01FLqd3qgfiscyQt2AVLVXCt, at 17:10 and 01:10 UTC (since 2026-11-20, 4 a day: also 14:10 and 22:10 UTC; the laptop's backup task below was found gone that day). For that the 22 queued films are in the
  repo, `brand/reels/old-man-winter/films/` (91,291,657 bytes); a film joins that folder when it joins the tool's
  queue. The laptop's scheduled task "Old Man Winter Reels" stays as a backup 35 minutes later (19:45 and 03:45
  Israel time): it posts only if the cloud run did not. NOT YET PROVEN: the cloud routine has not posted once;
  when it has, by itself, switch the laptop task off.
- **The first post, 2026-11-16 17:13 UTC:** `forty-years`, https://www.instagram.com/reel/Dfz3exnK9r8/, AI label on,
  and its Story. It went out from the laptop by hand, because the first cloud run (17:11 UTC) crashed before any
  gate: "No module named 'soundfile'". The poster loaded the Reel tool only to read a caption, and the cloud has
  no sound library. Fixed the same hour: the captions are a file beside the films
  (`brand/reels/old-man-winter/films/captions.json`, written by `python brand_post.py captions` on the laptop
  after the Reel tool's word check), and posting loads nothing of the Reel tool. A film added to the queue needs
  its caption written and committed the same way.
- **Comments on the brand account, since 2026-11-16:** the same cloud routine, after it posts, runs
  `python comment_reply.py list oldmanwinterco 7` and answers up to 5 plain comments a run in the brand's voice,
  each through the tool's dry run first. A comment about an order, a refund, money or a complaint is HELD by
  the tool and goes to the owner word for word. `comment_reply.py` reaches the brand account with a key asked
  from Meta each run (`key_of`), since the stored one expired. Read 2026-11-16: 0 comments on @oldmanwinterco.
  The laptop backup task posts only; it does not answer comments.
  The lines below this one are the way it was before.
- **The way before:** the owner names films; Claude posts each through the owner's Chrome on @oldmanwinterco (the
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

## Where a cloud session finds the finished films (since 2026-11-16)

The films are not in git. On 2026-11-16 (14:27 to 14:32 UTC) a laptop session copied them to the owner's Google
Drive through the Google Drive connector:

- **Folder:** "wavebreak8 reels - Old Man Winter Co", in the top of My Drive, id
  `1EFOh8FDEBKa_Lh__BHnCBLkS6zV0pY_p`
  (https://drive.google.com/drive/folders/1EFOh8FDEBKa_Lh__BHnCBLkS6zV0pY_p). Private: shared with nobody.
- **In it: 48 of the 49 current films**, each as `<name>.mp4`, the same bytes as on the laptop (Drive's size for
  each matched the file). The six the owner approved went up first: `forty-years`
  (`1vTgQ6kEW_fqXb_YJoCBxBjzf0fR-EvUg`), `senior` (`1mBmnHNIqjQUnmhfYUk4L8iMKuFrnwiOW`), `crew-order`
  (`1jpptpSpfvZl3s9zXWOy1iHhjFxXKmiGL`), `act-normal` (`1sfMq-EpTPCvMvpLObLU-wUiFi7d4Mkzv`), `apres-sip`
  (`1zBX_vPAuyTH6Fnt3fGZaTQtC4PKsj2x9`), `sick-day` (`1EMF6ZrCol7Njp5kyZVK9DA2UJXVFX34T`).
- **Not in it: `dont-buy`** (batch 1, 7,551,577 bytes). The connector refused it ("Request payload size exceeds
  the limit: 10000000 bytes"): a file goes up as text a third larger than itself, so the limit is about 7.4 MB a
  file. It is not one of the approved six. It stays on the laptop until someone drags it into the folder by hand
  or the tool renders it smaller.
- **Also not in it:** the scenes, the source clips, the read sheets and the check files (`footage/scenes/`,
  `footage/reels/old-man-winter/*-read.jpg`, `*.check.json`). The batch sheets are in git
  (`brand/reels/old-man-winter/batch-1-sheet.jpg` to `batch-6-sheet.jpg`).
- **How a cloud session reaches it:** with the Google Drive connector's tools, if that session has them: list
  with `search_files`, query `parentId = '1EFOh8FDEBKa_Lh__BHnCBLkS6zV0pY_p'`, then `download_file_content`
  with a file's id. NOT TESTED from a cloud session: the first one to try writes here whether it worked.
- **A film in Drive can be posted from the cloud without making it public.** Meta's own pages (read
  2026-11-16) give two ways to hand Instagram a Reel: a public web address (`video_url`), or the file's own
  bytes sent to `rupload.facebook.com` (`upload_type=resumable`). The second needs no public address, so the
  folder stays private. NOT BUILT and not tried: `docs/instagram-brand-research-2026-11.md`, "What the API can
  do".
- **A new or re-rendered film** is not copied by itself: a laptop session uploads it again (the film's name and
  the folder id above are enough) and the old copy is put in Drive's bin.

## What limits the machine

- **Footage.** 49 scenes: eleven of the store's own (AI-made in Gemini and Vids), five from the owner's approved
  film, 19 from sellers' films, one real video, two real stock videos and 11 real buyers' photos. New footage
  now costs only the plan's allowance: in Gemini two clips and a handful of pictures every five hours (a tenth
  left for the owner), in Vids six clips and then "You've hit your limits" with no date. A picture that shows
  a bare face cannot be set moving, and about one clip in nine moves the printed mouth. More real footage needs
  a sample filmed on a phone (the owner said "No samples" on 2026-11-15) or a creator's yes.
- **Sound.** Four tracks and eight effects, all free and licensed (`reels/music/README.md`,
  `reels/sfx/README.md`), and Claude cannot hear any of them.
- **Readers are not viewers.** They cannot rank films (the yardstick above). The only real test is posting.
- **Who made the sellers' films is not known.** Several sellers use the same files. If anyone ever claims one,
  the Reel that uses it comes down the same day. Batch 6 uses none of them.
- **Old renders.** `footage/reels/old-man-winter/` (not in git) still holds films from recipes that were dropped
  (`send-this-laugh`, `crew`, `boss`, `summer`, `apres` and others). Only the films named in this file are
  current.

## To add a product

1. Steps 1 and 2 above; put the kept shots in `SCENES` under a new brand name, with what each shows and who made it.
2. `python brand/reels/machine.py scenes --look`, look at the crops, then `scenes`.
3. Add the brand's product key to `KEY`, its caption ending to `TAIL`, and its recipes to `FILMS`.
4. `python brand/reels/machine.py films`, then `read`, then the readers, then the owner.
