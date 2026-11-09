# How the best AI ad makers avoid "slop": cartoon and real-people versions (research, 2026-11-09)

Asked by the owner after Instagram comments called our cartoon ad "Slop" and "Shameful AI trash": "research how the
most successful AI animators get it right", then "I also want to test a real people AI version. research the top
ones", then "Study them properly". Findings only: nothing is made, paid or changed by this file.

## The plain answer
- **Slop is mostly a choice of look and concept, not of tool.** The hated ads (Coca-Cola's AI Christmas ads, our
  cartoon) share a glossy, smooth 3D look, faces that drift or smile wrong, objects that change between shots, and
  quick cuts hiding weak shots. The praised work picks a look that does not read as AI (felt, paint, phone footage),
  keeps every character and prop identical shot to shot, and has a story a person wrote.
- **Cartoon done right looks handmade and tells a small story with a character who does things.** The best example
  on the owner's feed is not AI at all: Strathberry's felt stop-motion gift ad (16.9K likes), whose emotional beat is a
  handwritten letter, the same beat as our card.
- **Real people done right look like a phone recording of ordinary people,** imperfect skin, real rooms, mixed light,
  mostly close-ups, and a situation with tension. A strategist on the feed says AI "drama ads" with realistic people
  beat talking-object cartoons for watch time; PJ Ace, the best-known AI ad maker, says the opposite for brand ads:
  over-the-top concepts where obvious AI is fun beat safe realism. Both are opinions, not tests.
- **Every source that makes good work keeps humans in charge:** a person writes the story, a cinematographer or
  editor with taste picks the shots, and the final ad is the best few seconds of many takes.

## What was studied
- **11 long YouTube videos, every word**, about 54,700 words of captions: PJ Ace's 76 min workshop (first 81% read by
  Claude, the rest and the others through `route.py`) and a 44 min interview (his studio made Kalshi's NBA Finals AI ad
  and an IM8 ad credited with 233M views); Curious Refuge (an AI film school); Flick (twice: "animation that doesn't look
  generic", "a film that doesn't look like slop"); Higgsfield (an animated short, ultra-realistic ads); Dan Kieft
  (realism); Kristian Jennings (realistic AI UGC); Justin Bellman and SamDoesArts (why the Coca-Cola AI ad was hated).
- **How the 10 not read whole by Claude were summarised:** `route.py`, ladder "reason", served by the cheap rung
  (deepseek v4.1 flash), about $0.05 in all. Its check: every quote it gave had to appear word for word in the
  transcript; 213 of 217 quotes did. Summaries and quotes are in the session's scratchpad, not the repo.
- **5 Instagram reels from the owner's feed, watched properly:** frames at 4 a second for 5 s then 2 a second, at full
  width, and the sound downloaded with the owner's yes ("Yes, download sound"), transcribed by faster-whisper, judged by
  `hear.py`, then deleted. One more (the "song ad" review) was heard in full but its pictures not read (the app window
  was minimised). The sponsored zackkravits ad had no link and was not studied.
- **Limits:** every creator above sells something (courses, tools, an agency, the tool itself); their results cannot
  be checked. Instagram showed the owner's feed in Israel, not a US dad's. Likes are not sales.

## Cartoon: what the good ones do
1. **A handmade look, not glossy 3D.** Flick: smooth 3D "can look too smooth and commercial"; he builds a dark
   storybook style with visible dry-brush strokes and simple shapes, because dense detail drifts when animated.
   Strathberry is real felt and real light. The Coca-Cola critics: "flat images sloppily animated", forced smiles.
2. **A character who does small things, and one joke.** Strathberry's dog drives a tree home, decorates, the tree tips
   over (the joke), hangs a garland, then writes "Join me in Edinburgh this Christmas, Love Dog", folds it, seals it.
3. **The product is a prop inside the story, then the last image.** The bag rides on the passenger seat at 2.35 s,
   sits on the floor while he decorates, and the letter drops into it in the final shot; logo held 6 s; no price.
4. **Music carries it; no voice.** Strathberry is orchestral music only, loudest in the first 10 s.
5. **Locked consistency.** Character sheets (front, side, back), a prop sheet from several angles, one style prefix on
   every prompt, the previous scene's keyframe fed into the next (Higgsfield, Flick). Coca-Cola's truck changed size
   and wheel count between shots, and viewers noticed.
6. **Shots that can hold.** SamDoesArts: long continuous shots; fast cuts every 2 to 3 s to hide bad AI read as cheap.
7. **A person writes the story and directs.** Curious Refuge: write the story yourself, AI only for ideas;
   SamDoesArts: projects that work keep artists in charge.

## Real people: what the good ones do
1. **A situation with tension, product late.** The AI drama ad on the feed (Menerals, by Franky Shaw): a young man
   fails to defend his girlfriend at a gas station, her father reassures him, and only at about 141 s the father takes
   the supplement. The reviewer: you feel the tension in your body, open loops keep you watching, and its job is cheap
   watch time from the right audience for retargeting, not direct sales.
2. **Ordinary, specific people.** The father wears a Lite beer T-shirt in a warm home kitchen; the AI influencer wears
   a big bracelet in a cluttered flat. Jennings: add an outlier accessory or a slightly odd prop, because AI averages
   everything; avoid over-bright skin, which animates as wax.
3. **Mostly close-ups.** The drama ad is nearly all close-ups and mediums; PJ Ace hides blocking with close-ups and
   biases references to face detail, because wide references make faces drift.
4. **Imperfection on purpose.** 2K not 4K (4K strips grain), slight focus softness, sensor noise, an older image model
   with "baked-in imperfections" (Jennings, PJ Ace, Flick). Repeated edits make skin plastic (Higgsfield).
5. **Emotion as actions, not labels.** Flick: "sad" gives a generic sad face; write what the body does, the timing, the
   sound. PJ Ace: a real voice actor's recording uploaded as the voice for exact performance; lip-sync in about 8 s pieces.
6. **The opening shot gets the most work.** PJ Ace spent 3 days and about $1,000 of credits on one opening shot.

## Signs of slop named by the sources
Glossy plastic skin; forced smiles; faces or objects that change between shots; extra or merged faces; rooms too dark
for faces; a static camera; generic "dance" or "sad" directions; flat, unmotivated light; fast cuts hiding weak shots;
copying famous films' looks; AI pictures standing in for the real product ("if you are proud of your product, show the
actual product", SamDoesArts); fake behind-the-scenes; and a story chosen to dodge AI's limits instead of a good idea.

## What this means for our necklace (proposals, each needs the owner's yes)
- **Cartoon version:** a handmade-looking storybook world (paper, felt or painted), a dad character with small tasks
  who struggles to write what he feels, a small joke, then the real card; the real necklace photo as the last image;
  music, no narrator. Keep the real product real (our rule and SamDoesArts's point).
- **Real-people version:** a short drama with tension a dad knows (his daughter leaving home, a missed moment), close-ups,
  ordinary clothes and rooms, the product only at the end in the father's hands, the card's words from the real photo.
  Our rules hold: every AI scene labelled, no AI person presented as a real buyer or a review, no fake scarcity.
- **Test before paying:** post each as a normal Reel first, read the comments and the watch time, then decide on ads.

Sources: YouTube ttgNFJ25xfU, oAzBPEH8Zrk (PJ Ace); aVfawxDj6uw (Curious Refuge); Bf_ZGWc5l1o, Kc3omaGhYsE (Flick);
zYPgz6sOy74, 3rDs6FhFoUQ (Higgsfield); 0B_xyflXrwc (Dan Kieft); kvf2lRSGixg (Kristian Jennings); d9HkwDQNofA (Justin
Bellman); oZGYU0CcfbY (SamDoesArts). Instagram: DfSD2RDjyBp (Strathberry), DfQEx1ktN_R (tapewarp.ai), Dfg9r7JCCnL
(nathan.perdriau), DfhFfO2zLmy (leoxmoore), DfaFR7cCTfa (nicktheriot_).

## Second round, same day (owner: "Research more first")
Watched or read: the praised ads themselves (Kalshi "YOLO" and "Puppramin" by PJ Ace, muted, words from captions);
Franky Shaw's own method (2 long videos with captions; 2 more had none); the Menerals ads in the Ad Library; and 4
more posts from the owner's feed, frame by frame (thecroctheory, HILLS eyewear, Higgsfield "Inside AI"), muted. Their
sound was not downloaded (the yes covered the first 6 reels). Detailed notes are in the session scratchpad.
- **A handwritten note is the payoff in three of the strongest pieces:** Strathberry's dog writes "Join me in
  Edinburgh this Christmas, Love Dog"; Higgsfield's "Inside AI" ends on a handwritten note asking a girl out; Franky
  Shaw says his ending that works "incredibly well" is a handwritten note beside the product. Our product is a card from
  a dad. The note is our strongest proven beat, and it is real: the card's words come from the real photo.
- **AI is accepted when the idea makes it obvious and fun:** Kalshi puts betting odds on famous history (a crucifixion,
  Paul Revere, Spartans), one 5 to 6 s scene each; Puppramin parodies a TV drug ad, played straight with ordinary faces
  in cluttered rooms. A familiar format plus a twist, in both.
- **A loved AI cartoon (thecroctheory, 76.9K likes, labelled AI):** flat 2D comic animals in a realistic office, one
  caption ("POV: You're a Gen Z working from home"), a joke about the viewer's own life, the same characters and
  clothes in every scene. Illustrated 2D, not glossy 3D.
- **A liked AI brand campaign (HILLS eyewear, 16.5K likes, "Powered by Higgsfield"):** realistic AI people on a 1970s
  film look, the glasses worn and shown in extreme close-up, each scene entered through a reflection in a lens.
- **The drama ad is not proven by run length:** all 40 Menerals ads read started between Oct 27 and Nov 6, 2026
  (about 110 live), so it is mass testing, not a long winner.
- **Franky Shaw's order:** curiosity first, story second, product last; one character identical throughout;
  "imperfect ads done well"; progress over time instead of split-screen before and after.

## What changes in the proposals
Both versions should end on the real card being read, the one proven beat we can show honestly, and open on a
situation a dad recognises. Cartoon: an illustrated 2D or handmade look (felt, paper), never glossy 3D. Real people:
ordinary faces and rooms in close-ups, a film look with grain, the necklace shown on the real photo.

## Third pass, same day (owner: "Download sound")
Sound of thecroctheory, Higgsfield "Inside AI" and an e.l.f. post downloaded with the owner's yes, transcribed and
deleted; HILLS's sound was refused by Instagram to a logged-out download and cookies were not used. The e.l.f. post and
the song ad's pictures were watched (muted).
- **Two big brands chose handmade stop-motion for Christmas 2026:** Strathberry (felt) and e.l.f. (puppets, 56.6K likes
  on the behind-the-scenes). e.l.f.'s director: "both they and us really wanted to use their actual makeup on the
  puppets". The real product inside the handmade film is the model for a cartoon that keeps our real necklace real.
- **Showing the human craft is itself content people like** (e.l.f.'s behind-the-scenes), the opposite of Coca-Cola's
  faked AI behind-the-scenes.
- **The loved AI cartoon is a voiced skit:** distinct voices per character, a conflict, a twist, a short lesson at the end.
- **"Inside AI" jokes about AI's own flaws** ("six fingers", "Absolute slop"); owning the AI instead of hiding it.
- **`hear.py` calibration:** a real human voice (e.l.f.'s director) scored 53% "flat robotic text-to-speech" in one
  6 s slice. Its robotic label is not reliable on its own; the 2026-11-09 Roger versus Liam scores are weak evidence.
  The owner picked Roger by ear, which stands.

