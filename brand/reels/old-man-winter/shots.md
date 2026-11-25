# The footage the store made in Gemini: every picture and clip, what was asked, what came back

Started 2026-11-15. The method is in `docs/reel-machine.md` ("Making footage"). The files are in
`footage/gemini/stills/` and `footage/gemini/clips/` (not in git, like all footage). A picture is 1536 by 2752.
A clip is 10.0 seconds, with sound: 720 by 1280 at 24 pictures a second from Gemini's own video tool, 1080 by
1920 at 30 from Google Vids (the same 720 picture enlarged, every fifth frame a repeat). Every one was looked at
frame by frame against the listing photos and real buyers' photos before a second of it went into a scene.

What is always in the words, because leaving it out went wrong once:
- **The face is a print.** "It is thin printed fabric ... the printed face stays exactly as in the photo, it is a
  print, so its mouth never moves." The tool still moved the printed mouth in one clip of nine (`fall-01`, 2.5 to
  7.7 s), and the whole-frame sheets did not show it. So every clip's faces are looked at close up, a quarter
  second apart, before a second of it goes into a scene:
  `python brand/reels/machine.py look <clip> 4 <x> <y> <w> <h>` (the window in the clip's own pixels). The eight
  clips in which a mask is worn were looked at that way on 2026-11-16 (the bar at 2 a second); in the ninth, the
  unpacking, the flat mask fills the frame already.
- **No logos, from any side.** The video tool draws a goggle maker's logo on the strap as soon as a head turns,
  though the pictures it starts from have none. The words still ask for plain goggles. The owner on that logo,
  2026-11-15: "The logo if fine man". So nothing is painted out any more, and a logo on a strap does not drop a
  shot.
- **No music, no speech, no captions, no text.** Only the sound the place would have.
- **A phone, not a film set.** "It looks like a casual phone snapshot taken by a friend", "handheld phone feel".
- **No bare face in the picture.** Both tools refuse to set a picture moving when it shows a person's bare face
  (2026-11-16: Vids, "That request looks like it goes against our terms"; Gemini, "I can't generate the video
  you requested right now due to interests of third-party content providers"). A refusal costs nothing. What
  works: draw the picture with only masked people in it, leave room in the frame, and ask the video tool to
  bring the bare-faced friend in ("a laughing friend leans into the open space on the left"). `duo-01` is that.

## Pictures (Create image, 9:16, with the listing photo attached)

| File | Attached | Asked for, in short | Came back | Verdict |
|---|---|---|---|---|
| `lift-stare-01.jpg` | `kit images/balaclava_3pack_moustache.png` | a friend's phone snapshot on a chairlift: the man in the next seat in this exact balaclava, mirrored goggles, green jacket, staring into the camera | our moustache face, no cigarette, the seam on the forehead; small in the frame; a goggle maker's logo on the strap | not used (made before the owner's word on logos; the second picture is closer anyway) |
| `lift-stare-02.jpg` | the same chat | the same photo, closer, goggles and strap completely plain | head and shoulders, plain black goggles, falling snow | **used**: first frame of the clip `lift-stare-02` |
| `bar-stare-01.jpg` | the same chat | the same man at the wooden bar of a ski lodge, a full glass of beer, staring into the camera, people laughing behind him out of focus | as asked; the people behind are made by the tool, no real person | **used**: first frame of `bar-stare-01` |
| `grin-lift-01.jpg` | `kit images/balaclava_3pack_grin.png` added | his buddy on the same chairlift in the grin balaclava, mustard yellow jacket, thumbs up, head tilted | as asked; the grin's missing teeth match the listing photo | **used**: first frame of `grin-lift-01` |
| `tap-turn-01.jpg` | the same chat | the buddy from behind, hood up, looking back over his shoulder, a friend's glove on his shoulder | as asked | **used**: first frame of `tap-turn-01`, which is played backwards |
| `unpack-01.jpg` | `kit images/balaclava_3pack_hero.png` (all three) | seen through the eyes of someone at a lodge table: two bare hands hold up the flat, empty grin mask; the other two lie on the table beside a torn clear bag, gloves and goggles | as asked: the thin pale edge of the eye opening, the seam, the white inside; the moustache face has no cigarette, the third face has its printed one | **used**: first frame of `unpack-01` |
| `home-01.jpg` | the same | a phone snapshot his wife took in the living room: a man in a grey hoodie and pyjama trousers in the grin mask and goggles, two thumbs up, an open box and a torn bag at his feet, a Christmas tree behind | as asked; he is small in the frame (knees up) | **used**: first frame of `home-01` |
| `trio-01.jpg` | the same | a selfie on a summit: a laughing young woman, bare faced, with two friends in the moustache and the grin masks | as asked, and a good picture | **not used as a clip**: both video tools refused it (the bare face). Kept as a still; in no film |
| `duo-01.jpg` | the same | the same selfie with only the two masked men, squeezed into the right two thirds, open space on the left | as asked: the moustache face up close holding the phone, the grin behind with a thumb up | **used**: first frame of `duo-01` |
| `fall-01.jpg` | the same | a friend's snapshot right after a fall in deep powder: the buddy in the grin mask half buried, skis crossed, a thumb up | as asked (he lies face down, skis crossed behind him); snow on the goggles | **used**: first frame of `fall-01` |
| `lot-01.jpg` | the same | a resort parking lot at dawn, empty and frosty: the local on the tailgate of an old pickup, arms crossed, skis and a thermos beside him, staring into the camera | as asked; he is small in the frame; no cigarette | **used**: first frame of `lot-01` |
| `lift-laugh-01.jpg` | `kit images/balaclava_3pack_moustache.png`, a new chat, 1:1 (2026-11-18) | for the mask page's first picture, not for a clip: a friend's snapshot on a chairlift, the local in the moustache face, plain black goggles, green jacket, staring into the camera, and two bare-faced friends beside him laughing out loud, one pointing | as asked, 2048 by 2048; the face matches the listing photo (seam, moustache, frown, nothing in the mouth); a maker's oval mark on both helmets and a small mark on his lens | not used: the marks |
| `lift-laugh-02.jpg` | the same chat | the same photo with every logo and mark removed, nothing else changed | the same picture, helmets and goggles plain, the printed face unchanged (looked at close up beside the listing photo) | **draft only**: `brand/drafts/old-man-winter/first-picture/chair-moustache-laugh.jpg`, waits for the owner's yes. Two bare faces, so it cannot be set moving |

## Clips (the picture attached as the first frame)

| File | Made in | First frame | Asked for, in short | Came back | Verdict |
|---|---|---|---|---|---|
| `lift-stare-01.mp4` | Gemini | `lift-stare-01.jpg` | he holds the stare, shakes his head once, looks ahead up the lift | the stare, a turn away, a turn back; wind and lift hum, no voice, no music (hearing model) | not used (the closer second clip took its place) |
| `lift-stare-02.mp4` | Gemini | `lift-stare-02.jpg` | 3 s of stare, a slow head shake, then goggles pushed up to show young eyes in the eye opening | 0 to 3.3 s the stare; 3.3 to 4.5 s the head shake, with a logo on the strap; 5.2 s on the goggles go up and the eye opening has a black rim | **used 0 to 5.0 s** as the scene `local` (cut with the logo painted out, before the owner's word; left as cut). **Not used from 5.2 s**: the real mask's eye opening has a thin pale edge (buyers' photos), not a black rim |
| `bar-stare-01.mp4` | Vids | `bar-stare-01.jpg` | 3 s of stare, then he lifts the beer to the printed mouth, cannot drink, puts it down and stares again | exactly that: stare to 3.2 s, the glass at the mask 4.5 to 6.5 s, down by 7.5 s; a room of people laughing and talking, a glass clinking (hearing model) | **used whole** as the scene `bar` |
| `grin-lift-01.mp4` | Vids | `grin-lift-01.jpg` | thumb up and nodding, then he lifts his goggles and pulls the mask off, laughing | thumb up and nodding to 6 s; 6.2 to 7.9 s the goggles go up (the eye opening shows its thin pale edge) and the mask comes off; 8 to 10 s a young man laughing, the mask in his glove | **used whole** as `grin`, and from 8.6 back to 2.6 s played backwards as `grin-on` (he pulls the mask on) |
| `tap-turn-01.mp4` | Vids | `tap-turn-01.jpg` | he looks over his shoulder for a second, then turns away and looks down the slope | 0 to 1.25 s the look back; turned away by 2.75 s; from 3.0 s a ring on the strap at the back of his head | **used 0 to 2.95 s, backwards**, as `tap`: a yellow hood from behind, he turns, it is the grin |
| `unpack-01.mp4` | Vids | `unpack-01.jpg` | the hands shake the mask, stretch its eye opening wide twice, then lay it beside the other two | 0 to 4 s the shake and the stretch (the print stretches with the fabric, as a print does); from 4.5 s it is laid on the moustache mask and is gone: two masks left on the table. Quiet room, a rustle; people laughing from 4 s (hearing model) | **used 0 to 4.0 s** as `unpack`. **Not used after**: a pack of three that shows two |
| `home-01.mp4` | Vids | `home-01.jpg` | two thumbs up, a small proud dance on the spot facing the camera, then both arms spread wide | exactly that: thumbs and a shimmy to 6 s, the arms out from 6.5 s; someone laughing behind the camera throughout (hearing model) | **used whole** as `home` (set in the band layout: his head sits where a held line would go) |
| (no file) | Vids, then Gemini | `trio-01.jpg` | the woman laughs harder, the moustache stays dead serious, the grin waves | refused by both: see "No bare face in the picture" above | nothing made, nothing spent |
| `duo-01.mp4` | Vids | `duo-01.jpg` | two seconds of the two men holding still for the selfie, then a laughing friend in a bobble hat leans in from the left and bursts out laughing; the moustache turns to look at her and nods | 0 to 2.2 s the two hold still; 2.3 s she leans in; 3.3 to 4.8 s she laughs hard; from 5 s the local turns his head and the side of his mask is drawn as a grey pattern the real one does not have, with a large logo on the strap; laughing throughout (hearing model) | **used 0 to 4.8 s** as `duo`. **Not used from 5 s**: the side of the mask |
| `fall-01.mp4` | Gemini | `fall-01.jpg` | a thumb up from the snow, he lifts his head and shakes the snow off like a wet dog, drops back, thumb up again | 0 to 2.3 s the thumb up, then his head starts to lift; **2.5 to 5.0 s the printed mouth closes, then opens into an O**; 5.3 s his head drops into the snow, 6.5 s it comes up, **6.8 to 7.7 s the printed grin widens as in a laugh**; 7.8 s on the thumb is up and the grin is steady; a friend laughing hard throughout (hearing model) | **used 0 to 2.3 s** as `fall` and **7.8 to 10.0 s** as `fall-up`. **Not used 2.5 to 7.7 s**: printed fabric cannot close, open or widen its mouth. This was seen only in close-ups a quarter second apart, after a film had been cut on some of those seconds; both fall films were cut again |
| `lot-01.mp4` | Gemini | `lot-01.jpg` | three seconds of stare with his arms crossed, then a slow look down at his wrist as if at a watch, back up, and one slow shake of the head | exactly that: the stare to 3.5 s, the wrist 4 to 5.5 s, up at 6 s, the head shake 7 to 8 s (a logo on the strap at 7.5 s); a light wind, nothing else (hearing model). The mask looked at close at 0.5, 4.5, 5.0 and 7.5 s: the face as it ships | **used whole** as `lot` |

## What it cost (the owner's Gemini, Plus plan, and Google Vids)

- Gemini's own meter (gemini.google.com/usage): a picture takes about 4 of every 100 of a five hour allowance
  (six pictures: 23), a clip about 33. A refused clip takes nothing.
- 2026-11-15, evening: 5 pictures and 2 clips in Gemini (the meter read 88 of 100 at the end of that window), 3
  clips in Vids.
- 2026-11-16, 00:53 to about 02:00 Israel time: 6 pictures and 2 clips in Gemini, 3 clips in Vids. The meter
  read 23 of 100 after the pictures and 88 after the two clips, so 12 of 100 were left for the owner until the
  window reset at 05:53. The week's meter read 26 of 100 before the two clips and 30 after (it resets
  2026-11-16, 16:53).
- **Google Vids stopped at six clips**: "You've hit your limits for generating videos in Vids." It does not say
  when that resets. Vids clips do not move Gemini's meter.

## Next run, written and not made

Written 2026-11-16 in a cloud session with no footage and no browser. **Nothing in this section is made,
rendered or checked: no picture, no clip, no scene, no film.** None of these recipes is in `FILMS` in
`brand/reels/machine.py`, and none goes in until its film is rendered and passes the check. Every request below
is a draft in the form that worked above; what comes back decides what is used. The calendar entry is
`reel-machine-batch7-footage`.

What steered the drafts (the fresh readers of batch 6, `docs/reel-machine.md`): a stare alone loses a reader in
one to three seconds, so every clip asks for only about one second of stillness and then a move, and every film
starts just before the first move. The films readers followed were the ones where something happens to the mask
(pulled on, pulled off, stretched), so the new shots lean that way.

### The words that end every request

**Every picture request ends with (P-END):**
"Vertical photo, 9:16. It looks like a casual phone snapshot taken by a friend, not a film set and not an
advert. Nobody's bare face is in the picture: every person either wears the balaclava with ski goggles or is
seen only from behind or as hands. The balaclava is thin printed fabric with the face copied exactly from the
attached reference picture. Ski goggles completely plain. No logos, no brand names, no text anywhere."
For the moustache face add: "Nothing is in the printed mouth: no cigarette, no pipe."

**Every clip request ends with (C-END), and names the sound of its place where it says [sound]:**
"The balaclava is thin printed fabric: the printed face stays exactly as in the photo, it is a print, so its
mouth never moves. Faces stay turned toward the camera. Goggles plain, no logos. Handheld phone feel, like a
friend's phone video, not a film set. Only the sound this place would have: [sound]. No music, no speech, no
captions, no text."
"Faces stay turned toward the camera" is new and untried: it is there because a head turned sideways got a side
the real mask does not have (`duo-01`, from 5 s).

**Who is who, the same in every picture:** the local is the moustache face, dark green jacket, plain black
goggles, hood or beanie so no hair shows (`kit images/balaclava_3pack_moustache.png` attached). The buddy is the
toothless grin, mustard yellow jacket, hood up (`kit images/balaclava_3pack_grin.png`). A picture with both, or
with the flat masks, attaches `kit images/balaclava_3pack_hero.png` and names the face in words. Where a shot
starts from a picture the laptop already holds, no new picture is asked for.

**Before any of it is cut:** every picture at full size against the listing photo; every clip's faces close up,
a quarter second apart (`python brand/reels/machine.py look <clip> 4 x y w h`); `python hear.py <clip> --scene`
for a voice or music that got in. Record each picture and clip in the two tables above, used or not.

**How to read a draft recipe:** held line (whole from the first frame), second line, the beat it lands on,
the track (`spring` 0.39 s a beat, `comical` 0.43, `kidding` 0.5, `sun` 0.5, or none), and the ending:
"It's a ski mask." when the mask never comes off, "Old Man Winter Co." when the mask is seen as a thing. Clip
seconds and beats assume the clip comes back as asked; set both again from the real clip.

### What the run costs, and the order to make it in

The eleven written lines need 6 new pictures and 9 clips (shots A to H). The ten new lines add 4 pictures and 4
clips (shots J to M); five of the ten are cut from shots A to H, and one more shares shot L's clip. By the meter above (a picture about 4 of 100, a
clip about 33, a tenth left for the owner), Gemini alone gives two clips a window, so 13 clips are seven windows
unless Google Vids has reset. Try one clip in Vids first.

Order, by what the readers followed and by how many films a clip feeds:
1. Shot J (the nose pinch) and shot K (the mask stretched in two hands): something happens to the mask.
2. Shot L (the mask goes on in the car) and shot M (three hands, three masks).
3. Shot D and shot H: one clip each, two written lines each, and each feeds a third film.
4. Shot B, both clips: no new picture needed.
5. Shots F, A, G, E, C.

### Shots for the eleven written lines

#### Shot A, `lift-pair-01`: the bar comes down (not made)
- **Picture:** "A friend's phone snapshot from the end seat of a chairlift, looking along the chair. Nearest the
  camera sits a man in a dark green ski jacket, wearing this exact balaclava with the big white moustache face,
  hands on his knees, looking into the camera. Beyond him sits his buddy in a mustard yellow jacket, hood up,
  wearing the toothless grin balaclava from the reference picture, leaning forward to look into the camera too.
  The safety bar is up, above their heads, in the picture. Snowy trees below." + P-END, with the moustache line.
- **Clip:** "One second of both men holding still. Then the man in green, without looking, reaches up with one
  hand and pulls the safety bar down in front of them in one hard move. His buddy in yellow flinches and grabs
  the bar with both gloves. The man in green puts his hand back on his knee and keeps looking into the camera.
  The buddy slowly raises one hand, palm up, as if to say 'really?'." + C-END, sound: "wind, the hum of the
  lift, the clank of the bar".
- **Seconds wanted, in order:** 0 to 1 still; 1 to 2.5 the bar comes down; 2.5 to 4 the flinch and the grab;
  4 to 6 the local still, the buddy's palm up.
- **Look for:** the bar drawn as one solid thing all the way down; both printed mouths still through the flinch.
- **Draft recipe `bar-drop`** (written line 2, "the bar dropped without warning"; batch 2's `bar-down` tells it
  on a seller's file): held "When he drops the bar\nwithout saying a word"; second "Every. Time."; clip 0.6 to
  4.6 s; second line lands on beat 4 of 8, as the bar hits; `kidding`; a boom on the bar; ending "It's a ski
  mask."; tall.

#### Shot B, from `lift-stare-02.jpg` (the picture exists on the laptop; two clips, neither made)
- **Picture:** none new. First frame: `footage/gemini/stills/lift-stare-02.jpg` (the local, head and shoulders,
  plain black goggles, falling snow).
- **Clip B1, `lift-stop-01`:** "One second of him looking into the camera. Then the chairlift jolts to a stop:
  the chair swings forward and back, and he sways with it. As the swinging slows he leans slowly toward the
  camera until his face nearly fills the picture, and holds there." + C-END, sound: "wind, then the lift hum
  cutting out, a creak of the chair, then only wind".
  **Seconds wanted:** 0 to 1 still; 1 to 3.5 the jolt and the sway; 3.5 to 6 the slow lean in; 6 to 8 held close.
- **Clip B2, `lift-phone-01`:** "One second of him looking into the camera. Then he slowly raises one gloved
  finger and holds it upright against the printed lips, the sign for 'quiet'. He holds it there, then lowers the
  hand and looks ahead up the lift." + C-END, sound: "wind and the hum of the lift".
  **Seconds wanted:** 0 to 1 still; 1 to 3 the finger rises; 3 to 5.5 held at the lips; 5.5 to 7 the hand down.
- **Look for:** B1, the face close up at the end of the lean (the print must not sharpen into a real face);
  B2, the lips under and beside the finger (a glass held at the print came back right in `bar-stare-01`).
- **Draft recipe `lift-stops`** (written line 5): held "POV: the lift stops.\nIt's just you and him."; second
  "He has opinions."; clip 0.7 to 5.7 s; lands on beat 6 of 10, as he starts to lean; no track (the lift's own
  sound going quiet is the joke; `stash` is cut the same way); ending "It's a ski mask."; tall.
- **Draft recipe `phone-call`** (written line 7): held "POV: you took a phone call\non the chairlift"; second
  "On speaker."; clip 0.6 to 5.1 s; lands on beat 5 of 9, as the finger reaches the lips; `comical`; ending
  "It's a ski mask."; tall.

#### Shot C, `ice-01`: the iciest day (not made)
- **Picture:** "A friend's phone snapshot on a steep ski slope that is bare, shiny blue ice, on a grey day. In
  the middle of the picture a man in a dark green ski jacket stands on his skis with his arms crossed, wearing
  this exact balaclava with the big white moustache face, looking into the camera. A few steps up the slope
  behind him, to the right, his buddy in a mustard yellow jacket, hood up, in the toothless grin balaclava from
  the reference picture, sits on the ice with his skis off beside him, facing the camera." + P-END, with the
  moustache line.
- **Clip:** "One second of both holding still. Then the buddy in yellow starts to slide slowly down the ice on
  his backside, arms out, passing behind the man in green from right to left, facing the camera the whole way.
  The man in green does not look round. When the buddy has slid past, the man in green gives one small shrug."
  + C-END, sound: "wind, skis scraping on ice far off, the scrape of a jacket sliding on ice".
- **Seconds wanted:** 0 to 1 still; 1 to 5 the slide, still inside the picture at 5; 5.5 to 7 the shrug.
- **Look for:** the buddy while he passes behind the local (things change when they are half hidden or leave
  the middle); if he comes out wrong on the far side, use only the seconds before.
- **Draft recipe `not-icy`** (written line 1): held "The local: 'it's not that icy.'"; second "It was that
  icy."; clip 0.6 to 5.1 s; lands on beat 4 of 9, with the buddy mid slide; `comical`; one trombone at the end;
  ending "It's a ski mask."; tall.

#### Shot D, `base-01`: he looks you up and down (not made; one clip, two written lines)
- **Picture:** "A phone snapshot taken by someone standing in front of him at the bottom of a ski hill, by a
  wooden ski rack. A man in a dark green ski jacket stands facing the camera from the waist up, wearing this
  exact balaclava with the big white moustache face, ski poles in one hand, the other hand free. Behind him,
  far off and out of focus, small skiers seen from behind." + P-END, with the moustache line.
- **Clip:** "One second of him holding still. Then he slowly tips his head down, as if looking at the boots of
  the person filming, and slowly back up to the camera. Then he lifts his free glove and lays it flat over his
  goggles and forehead, head bowed a little, a slow facepalm, and holds it. Last, he drags the glove down his
  face and off his chin, so the fabric of the balaclava pulls down and stretches with the glove and springs
  back." + C-END, sound: "wind, far off chatter of a crowd with no words, a lift running".
- **Seconds wanted:** 0 to 1 still; 1 to 3.5 the look down and back up; 4 to 6.5 the facepalm, held; 7 to 9 the
  glove dragged down and the fabric springing back.
- **Look for:** the face after the glove comes off (it must be the print as it ships again); the drag is the
  part most likely to be drawn wrong, and both films work without it.
- **Draft recipe `first-time`** (written line 3): held "POV: it's your first time\nand he can tell"; second "It
  was the jeans."; clip 0.6 to 4.1 s; lands on beat 4 of 8, as his head comes back up; `kidding`; ending "It's a
  ski mask."; tall.
- **Draft recipe `youtube`** (written line 9): held "POV: you told him you\nlearned on YouTube"; second "He
  needs a minute."; clip 3.6 to 8.1 s (to 9 s if the drag is drawn right); lands on beat 3 of 9, as the glove
  covers his goggles; `sun`; ending "It's a ski mask."; tall. "YouTube" is another company's name and the line
  is the one written on the first evening; if the owner would sooner not name it, the line becomes "POV: you
  told him you learned from videos".

#### Shot E, `drop-01`: the buddy at the edge (not made)
- **Picture:** "A phone snapshot taken from below a small snowy drop on a ski hill, looking up. At the top edge,
  in the middle of the picture, stands a skier in a mustard yellow jacket, hood up, wearing this exact balaclava
  with the toothless grin face, skis on, the tips of his skis poking over the edge, leaning forward and looking
  down into the camera. Blue sky behind him." + P-END.
- **Clip:** "One second of him looking down over the edge into the camera. He leans a little further, then
  straightens up and shakes both gloves side to side in front of him, 'no'. Then he shuffles his skis one small
  step back from the edge and sits down in the snow at the top, still facing the camera, still in the picture."
  + C-END, sound: "wind, a friend below laughing, no words".
- **Seconds wanted:** 0 to 1 the look down; 1 to 2.5 the lean; 2.5 to 4.5 the gloves saying no; 4.5 to 7 the
  step back and the sit.
- **Look for:** he stays whole and inside the picture when he steps back; the grin steady while a friend laughs
  (`fall-01` moved the printed mouth under the same sound).
- **Draft recipe `send-it`** (written line 4): held "You said 'send it.'"; second "You did not send it."; clip
  0.5 to 5 s; lands on beat 5 of 9, on the gloves saying no; `spring`; ending "It's a ski mask."; tall.

#### Shot F, `liftline-01`: he looks back in the lift line (not made)
- **Picture:** "A phone snapshot taken by the person standing right behind him in a crowded ski lift line. A man
  in a dark green ski jacket and a beanie is seen from behind, skis on, looking back over his shoulder straight
  into the camera, wearing this exact balaclava with the big white moustache face. Everyone else in the line is
  seen only from behind: helmets, hoods and jackets. The tails of his skis are at the bottom of the picture."
  + P-END, with the moustache line.
- **Clip:** "He holds the look over his shoulder for one second. Then he tips his head slowly down toward the
  tails of his skis at the bottom of the picture, and slowly back up into the camera. Then he turns his head
  away to face the front of the line, so only the back of his beanie shows." + C-END, sound: "a crowd in a lift
  line with no words, the lift machinery, skis clacking".
- **Seconds wanted:** 0 to 1 the look; 1 to 3.5 down at the skis and back up; 4 to 5.5 the turn away.
- **Look for:** the side of the mask while he turns away. The turn is wanted only to be played backwards as an
  opening (the back of a beanie, he turns, it is him), as `tap-turn-01` is; if the side is drawn wrong, drop the
  turn and start on the look.
- **Draft recipe `lift-line`** (written line 6): held "POV: you stepped on his\nskis in the lift line"; second
  "Twice."; part 1 the turn played backwards, 3 beats; part 2 clip 0.8 to 3.8 s, 6 beats; lands on beat 3 of
  part 2, as he looks down at the skis; `kidding`; ending "It's a ski mask."; tall.

#### Shot G, `powder-top-01`: he does not wait (not made)
- **Picture:** "A friend's phone snapshot at the top of a ski run after a night of fresh snow, untracked powder
  everywhere, low morning sun. Near the camera on the left, a man in a dark green ski jacket, hood up, stands on
  his skis, poles planted, wearing this exact balaclava with the big white moustache face, looking into the
  camera. A few steps behind him on the right, his buddy in a mustard yellow jacket, hood up, in the toothless
  grin balaclava from the reference picture, sits in the snow facing the camera with one ski still off, holding
  the loose ski." + P-END, with the moustache line.
- **Clip:** "One second of both holding still. The man in green looks down at his own skis, back up into the
  camera, and gives one small nod. Then he pushes off with both poles and skis away down the hill, out of the
  bottom left of the picture, and is gone. The buddy in yellow, still sitting, raises both arms, the loose ski
  in one hand, and then lets them drop." + C-END, sound: "wind, the swish of skis in soft snow, nothing else".
- **Seconds wanted:** 0 to 1 still; 1 to 3 the look down, up, the nod; 3 to 4.5 he skis out; 4.5 to 7 the
  buddy's arms up and down.
- **Look for:** nothing odd left behind where the local stood; the buddy unchanged after the local leaves.
- **Draft recipe `no-friends`** (written line 8): held "'No friends on a powder day.'"; second "He means it.";
  clip 1.8 to 6.3 s; lands on beat 3 of 9, as he pushes off; `spring`; a whoosh as he leaves; ending "It's a ski
  mask."; tall.

#### Shot H, from `bar-stare-01.jpg` (the picture exists on the laptop; one clip, two written lines, not made)
- **Picture:** none new. First frame: `footage/gemini/stills/bar-stare-01.jpg` (the local at the lodge bar, a
  full glass of beer, people laughing behind him out of focus).
- **Clip `bar-no-01`:** "One second of him looking into the camera. He tips his head slowly down toward the bar
  top on the camera's side, as if looking at the glass of the person filming, and slowly back up. He gives one
  slow shake of the head. Then he puts both hands round his glass of beer, pulls it in against his chest, and
  holds it there, looking into the camera." + C-END, sound: "a busy bar, people talking and laughing with no
  clear words, glasses clinking".
- **Seconds wanted:** 0 to 1 still; 1 to 3 down and back up; 3.5 to 5 the head shake; 6 to 8 the beer pulled in
  and held.
- **Look for:** the people behind him are made by the tool and out of focus; if one comes into focus as a clear
  face, those seconds are out. The printed mouth through the head shake.
- **Draft recipe `water`** (written line 11): held "POV: you ordered a\nwater at apres"; second "He saw."; clip
  0.6 to 5.1 s; lands on beat 4 of 9, as his head comes back up; `comical`; ending "It's a ski mask."; tall.
- **Draft recipe `last-call`** (written line 10): held "POV: you said 'last call'\nto the local"; second "He is
  not leaving."; clip 5.5 to 9 s; lands on beat 2 of 7, as the beer reaches his chest; `sun`; ending "It's a
  ski mask."; tall.

### Ten more lines, by the rules in `HOOKS.md` (written 2026-11-16, none built)

Each held line is one joke a skier knows, in plain words, with no buyer's own story, no other company's name
and no word the product record bans. Five are told on four new shots (J to M, two of them on shot L); five are cut from shots A to H above.

#### Shot J, `pinch-01`: a friend checks that it is a mask (not made)
- **Picture:** "A friend's phone snapshot on a ski hill, close: a skier in a mustard yellow jacket, hood up, head
  and shoulders, wearing this exact balaclava with the toothless grin face, looking into the camera. There is
  open space on the left of the picture." + P-END.
- **Clip:** "One second of him holding still. Then a friend's gloved hand comes in from the left edge of the
  picture, pinches the fabric of the balaclava at the printed nose between thumb and finger, and pulls it
  slowly out toward the camera, so the thin fabric stretches into a point and the printed face stretches with
  it. The hand lets go and the fabric springs back flat. The skier does not move at all. Only the hand and
  sleeve of the friend are ever seen." + C-END, sound: "wind, a friend laughing behind the camera, no words".
- **Seconds wanted:** 0 to 1 still; 1 to 2 the hand comes in; 2 to 4 the pinch and the pull; 4 to 5 the spring
  back; 5 to 7 he has still not moved.
- **Look for:** the print stretching as a print does (`unpack-01` drew that right) and the same face after.
- **Draft recipe `real-face`** (new line 1): held "POV: you had to check\nit was a mask"; second "It was a
  mask."; clip 0.7 to 5.7 s; lands on beat 8 of 12, on the spring back; `spring`; a pop on the spring back;
  ending "Old Man Winter Co." (the film itself shows it is fabric); tall. This is the film for the half of the
  readers who took the print for a real face.

#### Shot K, `stretch-01`: the moustache mask in two hands (not made)
- **Picture:** "Seen through the eyes of someone sitting on the open tailgate of a car in a snowy ski resort
  parking lot: two bare hands hold up one flat, empty balaclava by its sides, the big white moustache face from
  the reference picture, facing the camera. It is thin printed fabric with one wide opening for the eyes; the
  inside is white. Ski boots and a pair of gloves lie on the tailgate beside it. No person's face is in the
  picture." + P-END, with the moustache line.
- **Clip:** "One second of the hands holding the flat balaclava still. Then the hands pull it wide apart
  sideways, so the fabric and the printed face stretch wide, hold it, and let it spring back. They do that
  twice. The balaclava stays in the middle of the picture the whole time and is never put down." + C-END,
  sound: "a quiet parking lot, a car door far off, the soft snap of fabric".
- **Seconds wanted:** 0 to 1 still; 1 to 3 the first stretch and back; 3.5 to 5.5 the second; 5.5 to 8 held.
- **Look for:** the mask never leaves the hands (`unpack-01` lost a mask the moment it was laid down).
- **Draft recipe `big-head`** (new line 2): held "'Will it fit my big head?'"; second "It stretches."; clip 0.7
  to 4.2 s; lands on beat 3 of 9, at the widest point of the first stretch; `spring`; ending "Old Man Winter
  Co."; tall. The record says one size, fits most adults, stretchy; the line says no more than that.

#### Shot L, `car-on-01`: the mask goes on in the car (not made; played backwards)
- **Picture:** "A phone snapshot taken from the driver's seat of a car parked in a snowy ski resort lot: the
  passenger, in a mustard yellow jacket with the hood down and a grey beanie, sits belted in, turned to face the
  camera, wearing this exact balaclava with the toothless grin face and ski goggles, one glove raised in a
  small wave. Frosted window behind him." + P-END.
- **Clip:** "Two seconds of him waving at the camera. Then he pushes his goggles up onto his beanie, takes the
  balaclava at the chin with one hand and pulls it up and off his face in one move, and laughs, holding the
  balaclava in his glove beside his face." + C-END, sound: "the inside of a parked car, a heater fan, a friend
  laughing, no words".
- **Seconds wanted:** 0 to 2 the wave; 2 to 3.5 the goggles go up; 3.5 to 5.5 the mask comes off; 5.5 to 8 he
  laughs, the mask in his glove.
- **Look for:** the eye opening with the goggles up (a thin pale edge, not a black rim); the mask still the grin
  in his glove. The picture has no bare face; the tool draws the man under the mask itself, as in
  `grin-lift-01`.
- **Draft recipe `essentials`** (new line 3): held "He forgot his gloves.\nHe packed this."; second
  "Priorities."; the clip from about 6.5 back to 1.5 s, played backwards (he pulls the mask on, as `grin-on`
  does); lands on beat 9 of 12, as the mask settles; `spring`; ending "Old Man Winter Co."; tall. If he wears
  gloves in the picture the held line is wrong: ask for bare hands in the picture, or use the next recipe only.
- **Draft recipe `pass-photo`** (new line 4, same clip, backwards): held "POV: you asked him to smile\nfor his
  pass photo"; second "He smiled."; lands on beat 9 of 12; `kidding`; ending "Old Man Winter Co."; tall. Pair
  with `essentials`, as `senior` pairs with `guess-wrong`.

#### Shot M, `dibs-01`: three hands, three masks (not made)
- **Picture:** "Seen from straight above a wooden table in a ski lodge: the three flat, empty balaclavas from
  the reference picture lie side by side, faces up: the toothless grin, the big white moustache, and the grey
  haired face with its printed cigarette. A torn clear bag lies above them. At the bottom and the two sides of
  the picture, the tips of three different gloved hands rest on the table edge. No person's face is in the
  picture." + P-END, with the moustache line (the third face keeps its printed cigarette: it ships that way).
- **Clip:** "One second of nothing moving. Then all three gloved hands shoot in at the same time. Two of them
  land on the moustache balaclava in the middle and tug it between them, so it stretches; the third hand lands
  flat on the grin. All three balaclavas stay on the table and in the picture." + C-END, sound: "a lodge room,
  friends laughing and shouting with no clear words, a thump on the table".
- **Seconds wanted:** 0 to 1 still; 1 to 2 the hands shoot in; 2 to 5 the tug over the moustache; 5 to 7 held.
- **Look for:** three masks in every frame used (the record: 3 in the pack, one of each face), and the
  moustache with nothing in its mouth while it is tugged.
- **Draft recipe `dibs`** (new line 5): held "3 faces in the pack.\n3 friends."; second "Dibs on the
  moustache."; clip 0.6 to 4.1 s; lands on beat 2 of 9, as the hands land; `spring`; a boom as they land;
  ending "Old Man Winter Co."; tall.

#### Five lines that need no new shot (none built)

| Draft film | Cut from | Held line | Second line | Lands on | Track | Ending |
|---|---|---|---|---|---|---|
| `french-fries` (new line 6) | shot D, the facepalm, 3.6 to 8.1 s | POV: you asked him what 'french fries' means | Lesson over. | beat 3 of 9, as the glove covers his goggles | `comical` | It's a ski mask. |
| `wait-up` (new line 7) | shot G, 1.8 to 6.3 s | POV: you asked him to wait at the top | He did not wait. | beat 3 of 9, as he pushes off | `kidding` | It's a ski mask. |
| `way-bigger` (new line 8) | shot E, 0.5 to 5 s | My buddy: 'I've hit way bigger.' | He had not. | beat 5 of 9, on the gloves saying no | `comical` | It's a ski mask. |
| `no-lesson` (new line 9) | shot C, 0.6 to 5.1 s | My buddy: 'I don't need a lesson.' | Also my buddy: | beat 2 of 9, as the slide starts | `sun` | It's a ski mask. |
| `a-sip` (new line 10) | shot H, 5.5 to 9 s | POV: you asked the local for a sip | Get your own. | beat 2 of 7, as the beer reaches his chest | `kidding` | It's a ski mask. |

Each of these shares its seconds with a film above, as the pairs in batch 6 do (`senior` and `guess-wrong`).
Post one of a pair, not both in a row.

### What this section does not know

- Whether either tool will draw any of this as asked. Two masked people in one picture came back right once
  (`duo-01`); a second person moving behind the first (shots C and G) has not been tried.
- Whether Google Vids has reset. Whether a hand that comes in from the edge (shot J) is drawn as well as the
  friend who leaned in (`duo-01`).
- Whether any line is funny to a skier. Fresh readers cannot rank films; only posting can, and nothing is
  posted.

## Run of 2026-11-17, evening: shot J's picture failed twice (nothing used)

Chrome reconnected the same day and Gemini was signed in (Plus, usage 0%, weekly 2%). Shot J's picture request (the toothless
grin, mustard jacket, hood up, from `kit images/balaclava_3pack_grin.png`, 9:16, P-END without the moustache line) was sent twice
in one chat:
- **Try 1:** Gemini drew a REAL man's bare face (skin, grey beard, a gap-toothed mouth, small blood spots) in a yellow hood and plain
  goggles. Not a printed balaclava at all.
- **Try 2:** a follow-up saying "that is wrong ... the face is only a PRINT on stretchy polyester, a fabric edge and a seam, no real
  skin" drew the same real face again.
Neither picture is used. Neither can be animated (a bare face is refused by both video tools) and neither shows what ships.
Cost: two pictures, about 8 in 100 of one five hour window. No clip was made.
**What to try next (not tried):** attach `balaclava_3pack_hero.png` (flat masks) instead of the single face and name the grin in words;
or draw the picture with the mask held in a hand (shot K's shape, no head in it); or ask for "a person in a plain dark balaclava"
first and have the print added after. Do not send the same wording a third time.

## Batch 8, 2026-11-17 evening: two scripts in the shape of the hits (owner: "Both")

Written from `docs/reel-craft-study-2026-11-17.md` and shown to the owner in chat; the owner's answer to "Which do you like: 1, 2,
both, or neither?" was "Both". That is a yes to MAKE them, not to post them: nothing is in `brand_post.py`'s queue.

**Script 1, `found-it`** (the slippers Reel's shape): held line "POV: you found the funniest ski mask ever". As written: two hands
hold the mask in a parked car, it goes on, a rental queue looks twice, a stranger on the lift cracks up, the three real masks.
**As cut the same evening, from scenes already made, no new footage:** `unpack` (two hands stretch the grin mask, 0 to 2.3 s),
`grin-on` (it goes on, on the lift), `bar` (the local drinks in a full bar), `duo` (a friend leans in and bursts out laughing), the
real masks with "One for you, two for your crew." and "Link in bio". 12.4 s, 8.23 MB, passes the tool's check; read by Claude on
its sheet (`footage/reels/old-man-winter/found-it-read.jpg`), four frames a second. Sent to the owner as a file. Not as written:
there is no car, no queue, and the first mask is the grin, not the moustache. Sound not heard.

**Script 2, working name `whats-funny`** (the cat costume Reel's shape): held line "The perfect gift for your ski buddy doesn't
exis-". A man in a ski shop bent over laughing, the cause unseen; then the buddy in the mask, dead still; the crew; the bar; the
real masks. Needs one new clip, the laughing man:
- **Picture `shop-back-01.jpg`** (made, used as a first frame): a ski rental shop aisle, a man in a navy jacket with the hood up
  seen from behind, no face anywhere. Asked for in Gemini's image tool with no reference picture. It came back right the first time.
- **Clip `shop-laugh-01`** (asked for in Gemini's own video tool, portrait, about 19:45 Israel time): he turns round already
  laughing at something behind the camera, points, doubles over, straightens up wiping his eye. The picture holds no bare face,
  so the tool is asked to draw his face itself, as it did for the friend in `duo-01`. Result: see below when it is in.

Also that evening: the shot K picture asked for earlier (the moustache mask held flat in two hands at a tailgate) did get made;
it was not looked at closely and is not used. Gemini allowance used that evening: four pictures and one clip.

**Result, the same evening.** `shop-laugh-01.mp4` came back right on the first try (Gemini's own video tool, 720 by 1280, 24 a
second, 10.0 s, with sound): 0 to 1 s his back, 1 to 3 s he turns laughing and points past the camera, 3 to 5 s doubled over,
5.5 to 7.5 s he wipes his eye, then laughs on. No mask is in it and none was asked for. Scene `shop-laugh` is 1.2 to 5.2 s.
**`whats-funny` is cut:** `shop-laugh` (3.1 s), `tap` (the hood turns: the grin), `local` (the stare), `duo` (a friend bursts out
laughing), the real masks. 12.4 s, 8.18 MB, passes the tool's check; read by Claude on its sheet, four frames a second. One thing
seen: at about 7.5 s the local turns his head and the mask's side shows, the same seconds `whole-crew` already uses. Sound not
heard. Both films were sent to the owner as files. Neither is in the posting queue.

**The owner on the two films, 2026-11-17:** "I like video 2. I don't like the scene in video 1 where he puts on the mask where
it's actually he takes it off but in reverse". `found-it` was cut again the same hour with `grin` (the same man on the lift, the
mask on, thumb up, played forwards, 0.4 to 3.5 s) in place of `grin-on`. It passes the check and was looked at on its sheet. The
reversed scene `grin-on` stays in the older films that use it (`forty-years`, posted; `trip-days`, `started-going` and one more,
queued): the owner has not said what to do with those.

**The owner again, the same evening:** "I don't like the fact he drinks through the mask". `found-it` now uses the bar shot from
0 to 2.3 s, before the glass leaves the table (it drifts a twentieth closer so it does not read as a still). Passes the check;
the bar seconds were looked at on the sheet: the glass stays on the table. The drinking is still in older films: `whole-crew`
(posted), `apres-sip` (the whole joke is the drink) and others that take `bar` from 2.4 s. The owner has not said what to do
with those.

## The double take film (begun 2026-11-17, late evening)

The owner on `found-it`, after two fixes: "I don't love the video", then "I want you to make something better than all the
winning videos do". Told in reply that nobody can promise that (the same hit film had 26,700 and 9,500,000 views), and what would
be built instead: the product's own joke, three times over. One man in the mask who never moves; a stranger who looks, looks
again and cracks up; three places. Nothing played backwards, no drinking, every shot new.

| Clip | First frame (already on disk) | Asked for | State |
|---|---|---|---|
| `bar-waitress-01` | `stills/bar-stare-01.jpg` | he never moves or lifts the glass; a waitress with a tray comes in behind his shoulder, looks twice, bursts out laughing, points | MADE, first try, Gemini's video tool, 10.0 s with sound. He is still for all 10 s and the glass stays on the table; she arrives at 1.5 s, looks 2 to 4 s, laughs 4.5 to 8.5 s. Printed face looked at close up, two a second: unchanged. Scene `bar-waitress`, 1.0 to 8.0 s. Sent to the owner raw |
| `lift-laugh-01` | `stills/lift-stare-02.jpg` | the skier in the next seat leans into the picture, looks, looks away, looks back, cracks up | MADE 2026-11-20, first try, Gemini's video tool (clean-shot wording, no phone or POV words), 10.0 s, 720 by 1280 at 24 a second, with sound. He never moves; the skier leans in at 1.25 s, looks 1.5 to 2.25 s, looks away 2.5 to 3.75 s, looks back 4 to 5 s, laughs 5.25 s to the end. Printed face looked at close up two a second: unchanged. Flaw: a small white logo on the skier's helmet at about 4.0 to 4.75 s (paint it out or cut round it). Not yet a scene |
| lot | `stills/lot-01.jpg` | two skiers walk past carrying skis; one stops, nudges the other, both laugh | not made |

What worked tonight, twice out of twice: start from a picture that holds no bare face close up, and ask the video tool to bring the
stranger in. What failed twice: asking the image tool to draw the mask on a head from the flat product photo (it drew a real face).
Gemini's five hour window stood at 80 in 100 after this clip (two clips and five pictures tonight), so the other two wait:
calendar `double-take-film-clips-2-3`.

## The spectacle opening: a viral hook remade for skiers (2026-11-19)

The owner sent a streetwear Reel (instagram.com/reel/De0X31PSRWb, veyraarchives, 11,192 likes on an account of 5,114
followers; watched as 40 frames, sound not heard): a truck spills boxes on a highway, one lands at the camera's feet, a
hand opens it, the product is inside, then the product worn. The owner: "I want to take already viral hooks like the
truck and remake them" for the store's own audience, "must stay free of course", and "I don't have to send you viral
reels, you can just watch them yourself". Paid hook packs were read and set aside: three Gumroad packs state no usage
rights, and the one example shown is a stranger's phone video. Creatify puts a product into set openings, free only with
a watermark.

| File | Tool | From | Asked for | What came back | State |
|---|---|---|---|---|---|
| `stills/box-lift-01.jpg` | Gemini picture | words only | a skier's own view up a slope, every chair of the lift carrying a stack of plain boxes | as asked, nobody in it | **used**: first frame of `box-lift-01` |
| `clips/box-lift-01.mp4` | Gemini video | `box-lift-01.jpg` | the stack tips, boxes fall, one slides to the ski tips, gloves open it | 0 to 3.2 s the fall and the slide; 3.2 to 8.2 s the box sits (the owner: "It takes too long for the box to be opened"); 8.2 to 9.4 s the flaps open; after that an empty inside | **used** 0 to 3.2 s as `box-fall`, 8.2 to 9.4 s as `box-open` |
| `stills/box-masks-01.jpg` | Gemini picture | the clip's frame at 9.4 s and `kit images/balaclava_3pack_hero.png` | the same box, flaps open, the three masks inside | looked at full size against the listing: three faces as they ship, flat, empty, pale edge on the eye opening, a clear bag | **used**: first frame of `box-masks-01` |
| `clips/box-masks-01.mp4` | Gemini video | `box-masks-01.jpg` | the gloves lift the grin mask out and hold it up | 0 to 0.4 s right. From 0.5 s the sleeves turn blue. From 1.5 s the lifted mask is redrawn as another face (grey hair at the sides, a collar, other teeth) | **used** 0 to 0.4 s as `box-masks`, held. **Not used after**: not the face that ships |

**The film `crew-drop`** (batch 10): `box-fall`, `box-open`, `box-masks` (held, drifting closer), `duo`, the real masks.
10.4 s, passes the tool's check, read by Claude on its sheet four frames a second. Its pair is `crew-order` (batch 6: the
lodge table, then `duo`), which has no spectacle. The first cut went from the flaps to the lodge table; the owner: "the
mask should be inside the box what the hell and I don't like that cut". Sound not heard. Neither is in the posting queue.
Gemini's five hour window stood at 76 in 100 after this (three pictures, two clips, one stopped GIF made by mistake by
the "Animate image" button, which sends "animate this image into a GIF" at once: do not press it).

**Still wanted:** a moving shot of a mask leaving the box that stays the face that ships. Two ways not yet tried: ask
only for a slow push on the open box with nothing lifted, or lift the mask a hand's width and keep it in the middle.

**Third cut, the same evening** (the owner, asked whether to queue it: "Fix it first"). The held frame is replaced by a
push on the checked picture at its full size: `clips/box-masks-push-01.mp4`, 2.2 s, made by
`python brand/reels/push_still.py footage/gemini/stills/box-masks-01.jpg <out.mp4>` (ease out, a little hand shake),
from the whole picture to the three masks filling the width. It is labelled "AI-made picture". No video tool had
allowance: Gemini at 76 in 100 until 23:53, and Google Vids offered 3 s ("Exceeds your remaining quota" above that)
and then refused even those ("You've hit your limits for generating videos in Vids"). `crew-drop` is 10.4 s, passes
the check, read on its sheet. Sent to the owner. Not in the posting queue.

**Fourth cut, the moving version** (the owner: "wait for the moving version. figure out how to make the best video.
re-render the whole thing if needed", then "no other free ways?"). Checked that evening: Meta AI, signed in as
wavebreak8, answers "Video generation is not available to you"; Higgsfield 0 credits; vidIQ 0 until 2026-12-03; Vids
refused. **Google Flow** (flow.google.com) is on the owner's plan with 250 credits of its own, apart from Gemini's
(they reset 2026-11-21 10:35). The owner clicked its first-use window and its "Rights to use this image, I agree"
window; no later upload asked again. A clip there costs 18 credits (6 s, first frame) or 12 (4 s, first and last
frame), model Omni 1.2 Flash, 720 by 1280 at 24 a second with sound, saved from the clip's page (download, 720p).

| File | Tool | From | Asked for | What came back | State |
|---|---|---|---|---|---|
| `stills/box-lift-grin-01.jpg` | Gemini picture | `box-masks-01.jpg` and `kit images/balaclava_3pack_grin.png` | two black gloves hold the grin mask up over the box, two masks left inside | refused once ("I'm having a hard time fulfilling your request"), drawn when told plainly it is a fabric product nobody wears; beside the listing photo: the same seam, spots, beard, teeth, pale edge | **used**: first frame of the stretch, last frame of the grab |
| `clips/box-lift-grin-01.mp4` | Flow, 18 credits | `box-lift-grin-01.jpg` | one shake, then the eye opening stretched wide twice | as asked for all 6 s; close up 4 a second: the same face, the print stretching with the fabric | **used** as `box-stretch` |
| `clips/box-grab-01.mp4` | Flow, 12 credits | first frame `box-masks-01.jpg`, last frame `box-lift-grin-01.jpg` | the gloves reach in and lift the grin mask out | the first wording was refused ("might violate our policies about generating sexual content", credits refunded); reworded as a product unboxing of printed ski balaclavas it came back right: reach 0.75 to 1.75 s, lift 2 to 2.75 s, three faces as they ship, black sleeves | **used** as `box-grab` |

What this taught: a video tool keeps a face it is SHOWN and redraws one it must enlarge. So draw the end of a move as a
picture first, check it against the listing, and give the tool both ends. And do not press Gemini's "Animate image"
button (it sends "animate this image into a GIF" at once).

`crew-drop` is now `box-fall` (0.3 s on, 7 beats), `box-open`, `box-grab` (from 0.6 s), `box-stretch`, `duo`, the real
masks: 12.4 s, 8.09 MB, passes the check, read on its sheet four frames a second. One thing seen: from about 6 to
8.5 s the held line sits over the top of the lifted mask (its forehead; the eye opening and the grin are clear). The
push on a still (`push_still.py`) is deleted. Sent to the owner. Not in the posting queue. Flow credits left: about 220.

**Fifth cut: one unbroken shot** (the owner on the fourth: "I hate it. I want it continuous"; on the raw preview of this
one: "good"). A third Flow clip, `clips/box-bridge-01.mp4` (12 credits, 4 s), runs from the fall clip's own frame 84
(`stills/box-landed-frame-84.jpg`, the box landed and closed) to `box-masks-01.jpg`: the gloves take the box at 0.5 s and
the flaps open on the three masks by 2.5 s. So the chain is fall, bridge, grab, stretch, each clip starting on the frame
the one before ends on; the frames either side of each join were compared (mean difference 2.5 to 7 in 255). Each clip
is left in its resting tail, where nothing moves. `box-open` is gone. `crew-drop` is 14.3 s, 8.31 MB, passes the
check, read on its sheet: box lands 3.0 s, gloves 3.5 s, masks seen 6 s, lifted 8 s, stretched 10 s, the crew 11 s.
The one cut left is to the crew on the summit. Sent to the owner. Not in the posting queue. Flow credits used: 54 of 250.

## Which viral hooks to remake next (2026-11-19, late evening; the owner: "find the best one's FOR ME ... it needs to go viral in MY NICHE means my TARGET AUDIENCE. so think about that first", and "I'm not saying it has to be ski reels")

Read that evening, likes off each Reel's own page, 12 to 24 frames each, no sound heard. Likes are not views.

| Reel | Likes | What it does | In the ski niche |
|---|---|---|---|
| `DcfLdwgJEPM` skeezy.storee, 8.1 s | 660K | 0 to 3.5 s a snowboarder in a lift line tips back and falls flat in front of the crowd; cut; the same rider lands a big jump. No words | yes |
| `DFdms5-BoyH` uniqsevenclo, 11.1 s | 236K, 952 comments | "Be honest. Would you wear this?" over a person posing in the clothes, then the back prints | no |
| `DNTdLJliEDP` whiteroot.wax, 6.4 s | 122K | a meme: a famous actor's interview face over a snowy slope, the line "When you're barely scraping by and get added to the group chat 'Japan Ski-Trip 2025'" | yes |
| `DBbEI6JIYo6` slopy.mov, 7 s | 100K | "Snowboarding with Friends >>>", three riders hit one jump together at dusk | yes |
| `C92f2CiInsu` y.g.studios, 11.1 s | 46K | a bagged hoodie is thrown into frame, hands tear it open and lay it out | no |
| `DZ_edNngHUH` memobottle, 14.7 s | 39K | a plain paper wall; a blade slits it from behind; a hand bursts through with the offer written on its palm | no |
| `DdUO0sKPset` cozmoz.store, 12.2 s | 13K | a jacket folds and changes by itself, stop motion | no |
| `De0X31PSRWb` veyraarchives, 15.1 s | 11K (its plain talking Reel: 83) | the truck and the boxes: remade as `crew-drop` | no |

What the three ski hits share (Claude's reading of three films, thin): the crew or friends are in it or named; a
crash or a money-and-trip joke every skier knows; 6 to 8 seconds; a phone's look; at most one line at the top.

**The lift line fall, made and dropped (2026-11-19, late).** Remade from the 660K lift line Reel in Flow: three pictures
(`stills/liftline-stand-02.jpg`, `liftline-flat-01.jpg`, `liftline-down-02.jpg`, each checked beside the listing) and two
clips that meet on the middle one (`clips/liftline-fall-02.mp4`, `liftline-walkup-01.mp4`). The owner on the raw preview:
"it came out so sloppy... don't try to force or fake authenticity", then "don't redo it". Seen in the frames: he lets
go, raises his arms and sits down while the board balances by itself; the "walk up" glides like a drone; the prompts had
asked for a friend's handheld phone video and a POV line. Recipe and scenes removed; the files stay on disk.
**"Would you wear this?" dropped before rendering (2026-11-19, late).** A question held over four shots already posted
(126 to 256 views each), opening on a man seen from behind: no scroll stopper in frame one and no new moment. Claude
advised against it; the owner: "yes" to dropping it and finding a new hook.

**More hooks read the same night** (owner: find hooks for the niche, no low likes). Ad-maker searches ("cgi ad", "ai product
commercial", "product reveal transition") gave agency demos at 61K likes and under. The owner's Explore page, 100K and up:
| `Dd7ff4GTfoy` dtc_driven, 9.8 s | 402K | a hand opens a car door, close; the camera pulls back and the whole car is revealed; no words |
| `Dd1tc-JJHDV` coolacloy, 8.2 s | 306K | openly computer-made: a glowing figure in a meadow under a planet; no product |
| `DcJv7COMi3t` gegraev | 694K | a car launch (not watched) |
Claude's pick for the next film: the car reveal's shape. Frame one an extreme close-up of the grin's printed teeth and
beard (odd from the first frame), the camera pulls back and it is a ski mask on a rider on a ridge. A clean shot that
does not pretend to be a phone video; the product is in every frame.

**`pull-back` made (2026-11-19, late; the owner: "Yes, build it").** Pictures `stills/ridge-grin-01.jpg` and
`stills/ridge-mouth-01.jpg` (Flow, each checked beside the listing photo), clip `clips/ridge-pullback-01.mp4` (Flow, 15
credits, first and last frame). Film 5.9 s: 0 to 1.5 s the printed mouth, 2 s the goggles, 4 s the rider on the ridge,
4.75 s the three real masks, "It's a ski mask." No line over the reveal. 5.09 MB, passes the check, read on its sheet.
Sound not heard. Sent to the owner; not in the posting queue. Flow credits used tonight: about 111 of 250.

## GTA 6 launch film, `gta-trip` (2026-11-20; brief `experts/brands/old-man-winter/briefs/2026-11-20-gta-launch.md`)
The owner: "Yes, GTA VI film", "make something crazier", "Make the visuals GTA-6 like". First frame
`stills/gta-chase-03.jpg` (Flow, Nano Banana 2.1, a game render; two earlier drafts redrawn: helmets and a bare-faced
driver, then five people). Clip `clips/gta-chase-01.mp4` (Flow, Omni 1.2 Flash, 24 credits, 8 s, first frame only):
0 to 4.25 s the three race at the camera, the patrol snowmobile behind; 4.5 s they hit a ledge; 6.5 s they fly over the
camera; from 7 s the snowmobile sits stopped on the ledge. Faces looked at close up at 0, 1.5, 3, 4, 5.25 and 6 s: the
grin, the moustache and the old woman stay as printed. No logo, no text, no game interface.
Rejected by the owner the same hour: "The video looks like shit", "Cheap game look", "how are people supposed to know
we're talking about GTA 6?", "it looks lazily done". Its scene and recipe were taken out of `machine.py`; the clip
stays in `clips/` as a record. Then: "study first. get the idea first". The study and the new idea:
`experts/brands/old-man-winter/evidence.md` (GTA 6 launch week) and the brief, version 3 (proposed).

## GTA 6 launch film, `gta-13` (2026-11-20; brief version 3, execution A, the owner: "yes idea", "A, young then old")
| File | Made with | From | What came back | Used |
|---|---|---|---|---|
| `stills/lift-2013-01.jpg` | Flow, Nano Banana 2.1, words only | | three young friends on a chairlift facing the camera, lime, orange and blue jackets, beanies, goggles up, wired earbuds, the middle one holds a phone; a real photo look; no logo | **used** as `lift-2013`, held 1.6 s (bare faces, so never set moving) |
| `stills/lift-2026-01.jpg` | Flow, Nano Banana 2.1, an edit of the picture above | the 3-pack listing photo | the same picture, the three now in the grin, the moustache and the old woman (cigarette as printed); real eyes in the eye openings, the seam between the eyes. Looked at beside the listing photo | first frame of the clips below |
| `clips/lift-2026-01.mp4` | Flow, Omni 1.2 Flash, 24 credits (later shown "failed, refunded" in Flow though it downloaded) | `lift-2026-01.jpg` | 3.25 to 3.75 s the pinch and stretch; but the printed mouths move like real faces (the grin laughs, the woman's mouth opens) and heads turn | not used |
| `clips/lift-2026-02.mp4` | Flow, 24 credits | Flow's agent took the 2013 picture by itself | a bare young cheek stretched: nothing of ours in it. Shows Flow does set bare faces moving | not used |
| `clips/lift-2026-03.mp4` | Flow, 24 credits | `lift-2026-01.jpg`, attached by hand and checked | 0 to 1 s still; 1.5 s the glove reaches; 2.5 to 3.0 s the moustache mask pulled far out to the side, the print stretching with the fabric; 3.5 s back; from 4 s all three face the camera. Printed faces hold (looked at 12 times across the clip). A goggle maker's "O" on the right strap 2.0 to 3.5 s: left, by the owner's ruling of 2026-11-15 ("The logo if fine man") | **used** 0 to 4.7 s as `lift-2026` |

Credits: 130 before, 58 after the three clips (pictures cost none). Corrected 2026-11-20: this line first said 82,
counting the "refunded" label on clip 1; Flow's agent read 58 left later that day, so clip 1 was charged. Lesson: in
Flow's agent panel attach the first frame by hand on every request and check its preview; "the same first frame" let
it pick another picture. Owner on the film: "What's the joke here? What's the hook? What's the payoff?"; not posted.

## GTA 6 film, version 4, `gta-waiter` (2026-11-20; brief `2026-11-20-gta-waiter.md`; owner: "Make the film")
| File | Made with | From | What came back | Used |
|---|---|---|---|---|
| `stills/gta-sb-01.jpg` | Flow, Nano Banana 2.1, two edits | `lift-2026-01.jpg` | the friends left and right in goggles down and black neck warmers (no face shows), then a commercial look: centred, warm late sun, black gloves; the moustache mask looks down at his phone | **used** as `waiter-phone`; first frame of the clip |
| `stills/gta-sb-02.jpg` | Flow, Nano Banana 2.1, an edit | `gta-sb-01.jpg` | the same, he looks toward the camera, the phone screen glowing | last frame of the clip |
| `stills/gta-sb-03.jpg` | Flow, Nano Banana 2.1, an edit | `gta-sb-02.jpg` | the middle seat empty, skis and poles standing in it, the friends turned to it. The left friend's helmet became a cap with goggles | **used** as `waiter-gone` |
| `clips/waiter-01.mp4` | Flow, Veo 3.1 Fast, 720p, 20 credits | first `gta-sb-01.jpg`, last `gta-sb-02.jpg`, both uploaded and attached by hand | 0 to 2 s he lifts a glove to his face; 1.25 to 3.5 s another chair passes overhead (where the words go); 3.5 to 6.75 s a push in to a close stare, the printed face steady (looked at a quarter second apart: moustache and mouth never move, the eye opening's pale edge stays); 7 s it jumps back out to the last frame | **used** 4.25 to 6.75 s as `waiter-stare` |

| `stills/gta-sb-04.jpg` | Flow, Nano Banana 2.1, an edit | `gta-sb-01.jpg` | the middle seat empty, skis and poles leaning in it; both friends exactly as in `gta-sb-01` (the helmet kept) | first frame of `waiter-03` |
| `clips/waiter-02.mp4` | Gemini, Create video, 9:16 (no Flow credits) | `gta-sb-01.jpg` uploaded | locked-off camera, the lift sways; eyes down to 1.75 s, the phone glows 0.75 to 1 s, eyes up to the lens at 2 s and held; printed face steady (looked at a quarter second apart), hands stay on the phone | **used** 0 to 2.6 s as `waiter-phone` |
| `clips/waiter-03.mp4` | Gemini, Create video, 9:16 (no Flow credits) | `gta-sb-04.jpg` uploaded | the lift moves, the seat stays empty, the friends turn to it 1 to 2.5 s and shift; no printed face in it | used 0.6 to 3.6 s as `waiter-gone` until the vanish clip below replaced it; not used now |
| `stills/gta-sb-05.jpg` | a frame of `waiter-02.mp4` at 2.6 s | | wide, the moustache mask staring at the camera | first frame of `waiter-04` |
| `clips/waiter-04.mp4` | Flow, Veo 3.1 Fast, 720p, 20 credits (a first try, "his whole body bursts into a cloud of sparkling powder snow", failed and was not charged) | first `gta-sb-05.jpg`, last `gta-sb-04.jpg`, uploaded and attached by hand | 0 to 1.1 s he stares, printed face steady (looked at 8 a second); 1.12 s he bursts into snow, his skis and poles fly up and drop into the empty seat; 3.25 to 4.25 s the friends turn to the seat; from 4.75 s another chair passes overhead | **used** 0.9 to 4.5 s as `waiter-vanish` (owner: "I want to 'see' the person disappearing") |

The first cut held `gta-sb-01` and `gta-sb-03` as stills with a slow push; the owner: "Why are the first and third
scenes stale?", then "Make the flow make sense. Animate it all".

Credits: 58 before, 38 after the stare, 18 after the vanish. Flow's agent read the prices that day for an 8 s 9:16 clip with first and last frame:
Omni 1.2 Flash 24 (720p), Veo 3.1 Lite 10, Fast 20, Quality 100; every one 720p at most. Pictures 0.

## GTA 6 film, version 5, `gta-skip` (2026-11-20; brief `2026-11-20-gta-v5.md`, idea 2; owner: "make it")
Started from scratch after the owner called `gta-waiter` "AI slop". One made shot only; the chat is drawn by our code.
| File | Made with | From | What came back | Used |
|---|---|---|---|---|
| `clips/chat-skip.mp4` | `brand/reels/chat.py` (no AI) | | the SKI TRIP group chat: Mike, Jake, Dave typing, "Not coming.", "It's OPENING DAY", "GTA 6 is out." | **used** as `skip-chat` |
| `stills/skip-couch-01.jpg` | Flow, Nano Banana 2.1, words plus the moustache listing photo (`kit images/balaclava_life_moustache_ski.png`, uploaded) | | dark room, TV glow, the moustache mask on a couch with a controller, ski jacket on, helmet beside him. First draw had a black rim round the eye opening (fixed by an edit: thin pale edge, real eyes) and a garbled lift ticket ("SKI UFT TICKET") | not used |
| `stills/skip-couch-02.jpg` | Flow, Nano Banana 2.1, an edit | `skip-couch-01.jpg` | the same with the ticket and paper scraps removed: no writing anywhere | first frame of the clip |
| `clips/skip-couch-01.mp4` | Flow, Veo 3.1 Lite, 720p, 10 credits (Gemini's video allowance was used up) | `skip-couch-02.jpg`, uploaded and attached by hand | locked off, the TV light moves; 1 to 1.5 s a small head shift and a hand move; printed face steady (looked at a quarter second apart), one real blink at 4.75 s | **used** 2.0 to 5.2 s as `skip-couch` |

Sound: the iPhone tri-tone on each message is Apple's own file (`reels/sfx/tritone.mp3`, source in `reels/sfx/README.md`).
Credits: 18 before, 8 after.

## Christmas one take, `no-gag-gifts` (2026-11-21; brief `experts/brands/old-man-winter/briefs/2026-11-21-three-ideas.md`, idea 1)
Owner: "make some actually good films instead", then "Yes, start with 1", then "Yes, go ahead" (downloads, up to 40
Flow credits). Made in the owner's Chrome (Claude in Chrome); the built-in browser is not signed in to Google.
| File | Tool | Asked for | Came back | Verdict |
|---|---|---|---|---|
| `stills/christmas-sofa-01.jpg` | Gemini, Create image, 9:16, `balaclava_3pack_moustache.png` and `_grin.png` attached | five adults in plaid Christmas pyjamas on one sofa, two in the moustache, three in the grin, dead still, the middle one holding an open gift box | 1536 by 2752; at full size every print as listed, pale-edged eye opening, real eyes in it, moustache mouths shut, no cigarette | **used** (last frame) |
| `stills/christmas-box-01.jpg` | Gemini, same chat | close up, looking down into the same box: the moustache mask flat on the tissue, face up | the printed face staring up out of the box | **used** (first frame) |
| `clips/christmas-pull-01.mp4` | Flow agent, Omni 1.2 Flash, 720p, first and last frame, 12 credits (it first offered 360p for 4) | one continuous pull-back from the box to the sofa | 4 s, 24 a second, with sound; not one take: a cut at 1.17 s (frames 27 to 28) from the box to the man on the sofa, then a smooth pull-back to the last frame and a 1.5 s hold; faces looked at close up after the cut: the prints hold | **used** as `xmas-box` (0 to 1.05 s) and `xmas-sofa` (1.17 to 4 s); its own sound left out (a loud swell 1 to 2.5 s, not heard) |
Gemini's "Animate image" button on a picture asks for a GIF, not a video: started by mistake and cancelled. Film 5.5 s,
"We said no gag gifts / this year", the kidding track, the approved card; passes the check, no Gemini star. Flow
credits used: 12. Sent to the owner; not in the posting queue.

## Double down, batch 18 (2026-11-21; brief `experts/brands/old-man-winter/briefs/2026-11-21-double-down.md`)
Owner: "try a few ideas. queue the best ones. double down on the one's that did best." peek-a had 1,163 views and a
30.5% skip, pull-back 439 and 6 shares, the other ten 144 to 260. Made in the owner's Chrome (Claude in Chrome).
| File | Tool | Asked for | Came back | Verdict |
|---|---|---|---|---|
| `clips/wife-laugh-01.mp4` | Gemini, Create video, 9:16, words only (free) | a woman at a kitchen counter at Christmas, back to the camera, turns and bursts out laughing at something behind it, points, covers her mouth, doubles over | right the first time: 10 s, 720 by 1280; 2.5 s she turns, 3 to 4 s points laughing, 4 to 5.5 s hand over mouth crying with laughter, 6 to 7 s doubled over | **used** 2.4 to 7.8 s as `wife-laugh` |
| `clips/door-laugh-01.mp4` | Gemini, Create video, 9:16, words only (free); the first try "encountered an error", the second came back | a man on his snowy front step at dawn with a ski bag and helmet turns, sees something in the driveway, bursts out laughing, drops the helmet, doubles over | drawn wide; 3.8 s laughing, 4.8 s points, 5.3 s drops the helmet, from 6 s doubled over; the ski bag moves from his side to his back near 6 s (left in) | **used** 3.8 to 7.8 s, a closer window (432 of 720 columns), as `door-laugh` |
| `clips/lift-laugh-01.mp4` | Gemini, Create video, 9:16, words only (free); one try failed while two ran at once | a lift operator in a red jacket at the loading station turns, bursts out laughing at something behind the camera, points, grabs the rail | drawn wide; 1.5 s he turns, 2 to 4 s laughs and points, 4.5 to 5 s leans on the rail, 6 s wipes his eyes; Gemini printed "I'm having a hard time fulfilling your request" beside the finished clip | **used** 1.6 to 5.6 s, a closer window (450 of 720 columns), as `lift-laugh` |
| `stills/` (in Flow only) | Flow, Nano Banana 2.1, edits | `ridge-grin-01.jpg` with the moustache from `kit images/balaclava_3pack_moustache.png`; an extreme close-up of the printed moustache | the rider on the ridge in the moustache, goggles, mustard jacket; the close-up first showed the listing photo's white band over the eyes, fixed by an edit (the goggles' lower rim at the top) | first and last frames of the clip |
| `clips/stache-pullback-01.mp4` | Flow, Omni 1.1 Flash, 720p, 4 s, first and last frame, 7 credits | one smooth pull-back from the moustache to the rider | 0 to 0.9 s the white band, which the real mask does not have; at 3.3 s his hood vanishes | not used |
| `clips/stache-pullback-02.mp4` | Flow, the same, 7 credits | the same from the fixed close-up, hood down throughout | one steady move back, goggles throughout, hood down, moustache and mouth steady (looked at 6 a second) | **used** 0.05 to 3.95 s as `stache-pull` |
Gemini's video tool refused two requests made at the same moment ("I seem to be encountering an error"; then "I'm
getting a lot of requests right now"): ask for one clip at a time. Films, each passing the tool's check and read at 4
frames a second: `wife-laugh` 5.9 s, `door-laugh` 5.9 s (the crop moved up once: the held line sat on his face),
`pull-stache` 5.5 s, `lift-laugh` 5.9 s (the moustache on the chair after it: one place). All four queued. Flow credits: 238 before, 224 after.

## crew-drop again, batch 19 (2026-11-21 evening)

The owner, offered "Fix the mask page" or "More crew-drop films": "2"; then, asked whether the box should land already
open ("he just has to reveal it"): "Yes". crew-drop had 1,310 views and reach 1,074 (the most non-followers of any post)
2.5 hours after posting. Brief: `experts/brands/old-man-winter/briefs/2026-11-21-crew-drop-again.md`. One thing changed:
what drops the boxes. The stretch (`box-stretch`), the crew (`duo`) and the real masks are crew-drop's own.

| File | Tool | From | Asked for | What came back | State |
|---|---|---|---|---|---|
| `stills/heli-drop-01.jpg` | Gemini picture | `box-lift-01.jpg` | the same run, trees and skis; the chairlift swapped for a red and white helicopter with a cargo net of boxes | as asked, a pilot only as a speck in the cockpit | **used**: first frame of `heli-drop-02` |
| `stills/drone-drop-01.jpg` | Gemini picture | `box-lift-01.jpg` | the same, with six delivery drones each carrying a box down the run | as asked, no logo | **used**: first frame of `drone-drop-01` |
| `clips/heli-drop-01.mp4` | Flow, 12 credits | `heli-drop-01.jpg`, `box-landed-frame-84.jpg` | the drop ending on crew-drop's landed box | started on the landed box (the pictures were attached in the wrong order), tilted up to the drop, back down | not used |
| `clips/heli-drop-02.mp4` | Flow, 12 credits | first `heli-drop-01.jpg`, last `box-masks-01.jpg` | the drop, the box lands and opens, gloves at the flaps | 0 to 2.6 s right (net down, boxes scatter, helicopter climbs away, the box slides to the tips and opens on the three faces); from 2.7 s the gloves come in as warped dark shapes and a yellow patch flashes on a cuff | **used** 0 to 2.6 s as `heli-fall`; frame 62 kept as `stills/heli-open-frame-62.jpg` |
| `clips/open-lift-01.mp4` | Flow, 12 credits | first `heli-open-frame-62.jpg`, last `box-lift-grin-01.jpg` | gloves come in and lift the grin | as asked, every frame read: gloves as gloves, the three faces hold, the flaps fold out wider as the camera comes overhead | **used** as `open-lift` |
| `clips/drone-drop-01.mp4` | Flow, 12 credits | first `drone-drop-01.jpg`, last `heli-open-frame-62.jpg` | a drone drops its box, it lands and opens | right, except 1.2 to 1.5 s a second drone flies right behind the first and they overlap, then part; it ended with the side flaps splayed wide, not on the asked frame | **used** as `drone-fall`; last frame kept as `stills/drone-open-frame-95.jpg` |
| `clips/drone-lift-01.mp4` | Flow, 12 credits | first `drone-open-frame-95.jpg`, last `box-lift-grin-01.jpg` | the same lift from the drone's own last frame | as asked, every frame read | **used** as `drone-lift` |

Learned: Flow takes the pictures in the order they are attached, whatever the words say; attach the first frame first
and say it again in the words. And it may not land on the last frame asked for: draw the next clip from the frame it
really ends on. Open-lift at the drone's end snapped the flaps in at the join; the jump check let it through, the
every-frame sheet showed it.

Films, each one unbroken shot to the crew, every frame read, joins compared on a sheet: `heli-drop` 11.7 s (the box
opens on the faces at 2.4 s), `drone-drop` 12.5 s (2.7 s). Both queued, one each among peek-a's lines. Flow credits:
224 before, 164 after (five clips).

Owner on the two films the same evening: "Something's off about the films. Specifically the box scene. It's too
smooth and has wierd sounds and also it has cuts that make it not flow." Both pulled from the queue. Found:
- Sound: every Flow clip carried its own made-up sound (heard with `hear.py`): the helicopter clip a loud engine hum
  (minus 17 to 20 dB) that fell to near silence (minus 57 dB) where the lift clip began; the drone clip music and
  bangs; the lift clips a faint rustle. So the sound jumped at every join.
- Smooth: each 24 a second Flow clip was redrawn at 30 a second by the interpolation network (`smooth`), on top of
  Flow's own eased motion between two pictures.
- Flow: frame-to-frame change showed the picture going still for 0.3 to 0.6 s at each join and then jumping one
  frame (helicopter film 5.8 s); in the drone film the open box sat still 1.3 s before the gloves.
Fixed: the five box scenes carry no sound of their own and play Flow's own pictures (no `smooth`, a quarter
quicker); every join is cut on the pair of frames measured to match best; the drone film's still stretches go by 3
times quicker (`hurry`, new in the Reel tool). Now: no frame step over 20 except the cut to the crew and the end card,
a 0.4 s hold on the open box in each, music only under the box. heli-drop 10.9 s, drone-drop 10.9 s. Out of the
queue until the owner has looked.

Owner on that re-cut: "helli film: between second 2-3 the video feels like it's going from fast motion to regular
motion which comes off looking bad. drone film: same kind of problem, little bit different. also, I didn't want you
to completely remove the sound effects, I just wanted them to fit exactly what's going on in the video because they
came off wierdly." Found: playing Flow's 24 pictures a second at 30 ran every box scene a quarter fast, and the drone
film's still stretches ran 3 times fast; heard moment by moment (`hear.py` with labels for rotor, drone, thud,
cardboard, gloves), every clip's own sound sat on its picture (the rotor while the helicopter is in view, a thud at
2.05 s where the box lands, the drones' buzz, the gloves' rustle); what made it weird was the Reel tool setting each
clip to the same loudness, up to 40 times louder, so a faint rustle came out as loud as the engine. Fixed: true speed
drawn in between as crew-drop is (`smooth`), each clip's own sound kept at its own size with a part's `gain`, joins
on measured frames, and for the drone a new lift (`clips/drone-lift-02.mp4`, Flow, 12 credits, from
`stills/drone-open-frame-82.jpg`, gloves in by 0.3 s) in place of the one that sat still 0.8 s. heli-drop 11.7 s,
drone-drop 12.9 s; both pass the check; no frame step except the cut to the crew and the end card. Flow credits: 152.

## Versions of winners, batch 21 (2026-11-22; brief `experts/brands/old-man-winter/briefs/2026-11-22-versions-of-winners.md`; owner: "make all of them. go")
Made in the owner's Chrome. Gemini: two clips from words alone (free; the second came on a redo after "I encountered an
error"). Flow (project "Nov 22 - 09:48"): pictures by Nano Banana 2.1 from the listing photos (no credits), clips by
Omni 1.2 Flash, 720p, 4 s, 12 credits each. Flow credits: 202 before; 178 after the first two clips (read on Flow's
own page); seven clips approved in all by 08:26 UTC, so 118 if each took 12 (not re-read).
| File | Tool | Asked for | Came back | State |
|---|---|---|---|---|
| `clips/parcel-laugh-01.mp4` | Gemini video, words alone | a man in a ski cabin doorway looks into an open parcel, freezes, looks up, back in; two friends lean in, all three laugh; the inside never seen | as asked, first try: freeze 0.5 s, looks up 1.5 to 2.2 s, friends 5.0 s, laughing 6 to 8 s | **used**: `parcel-freeze`, `parcel-crew` |
| `stills/chair-trio-01.jpg` | Flow picture, hero photo | three riders on a sunny chairlift, one face each, black goggles | the three faces as they ship, looked at close up | first frame of `chair-trio-01` |
| (in Flow) parcel box, parcel lift | Flow pictures, hero photo | looking down into the parcel, three masks inside; then a hand holding the moustache up | as asked; the lift picture shows two hands on the box and a third arm lifting | first and last frame of `parcel-lift-01`; not yet saved to disk |
| `clips/parcel-lift-01.mp4` | Flow, 12 | the hand reaches in and lifts the moustache | reach 0.6 to 2 s, lift 2.1 to 2.9 s, read 8 a second; the third arm is in it | **used** as `parcel-lift`, the window leaving out the right 15 in 100 |
| `clips/chair-trio-01.mp4` | Flow, 12 | the three sit dead still, the middle one raises a thumb | as asked, thumb at 3.1 s, read 8 a second; drawn a little wider than its first frame | **used** as `chair-trio` |
| `clips/chair-point-01.mp4` | Gemini video, words alone | two riders on a chairlift spot something below, point, laugh; never shown | as asked: points 2 s, both stare 3.5 to 5 s, laughing 5.5 s on | for film D, not yet a scene |
| `clips/chair-stretch-01.mp4` | Flow, 12 | from the rider's seat, gloves hold the moustache mask limp, shake it, stretch it wide twice | as asked: shake 0.25 to 0.6 s, stretched 0.9 to 1.3 s and 2.3 to 2.9 s; the face holds, read 8 a second | for film C, not yet a scene |
| `stills/under-lift-01.jpg` | Flow picture | from the chair, a skier stopped on the bumps below looks up, the moustache | as asked | last frame of the mogul clip |
| (in Flow, not saved) three skiers look back; ski away clip; far skier picture; mogul clip; lift crew picture; lift crew clip; reveal clip | Flow | films C, D, B | made or being made; Chrome stopped saving files from Flow after 08:16 UTC (seven saves had worked), so none of these is on disk or looked at frame by frame | waits for the owner to allow downloads from flow.google.com in Chrome |

Film `group-chat` (A): 8.8 s, passes the check, read on its sheet 4 a second; a copy for the owner's eye at
`rough/group-chat-rough-1.mp4`. Not in the posting queue.

Found the same day: `clips/lift-laugh-01.mp4` of 2026-11-20 (the chairlift double take, the moustache and the skier beside
him) is gone; the lift operator clip of 2026-11-21 was saved over it under the same name. Only its sheets remain.

A mistake by Claude at about 08:17 UTC: a shell line moved the newest video in the owner's Downloads folder (an
unrelated file of 2026-05-30, 2,017,574 bytes) into the footage folder; it was not opened, and was moved back at once
as `Downloads/moved-back-2026-05-30-video.mp4`. Its first name is not known.

**The same day, after the owner's look** (`experts/brands/old-man-winter/evidence.md`, "Shapes lost"): group-chat and
ski-trip queued; lift-crew and this-guy judged weird. Downloads from Flow came back once the owner allowed automatic
downloads for flow.google.com in Chrome's site settings.
- **The film check learned the join fault** (`brand/reels/studio.py`, `check`): a planned cut that steps between 12
  and 48, more than four times the motion round it, with the picture alike on both sides (over 0.7) is a problem. It
  fails the first lift-crew (step 25, alike 0.78) and passes group-chat, ski-trip and crew-drop.
- **lift-crew made again as ONE shot:** `clips/crew-pinch-01.mp4`, Flow, 18 credits, 6 s, from
  `stills/wb8-crew-goggles-first-frame.jpg`, uploaded by hand so Flow could not take the other picture. Goggles on
  throughout, nothing comes off; the glove pulls the cheek out and the print stretches like cloth (frames 58 to 76
  read close up, one a frame). Film 6.2 s, passes the check; `rough/lift-crew-rough-2.mp4`. Not queued.
- **this-guy not made again:** the idea needs a masked skier skiing, and the AI skiing is what failed.
- Flow clips in all: nine at 12 and one at 18, so 126 credits if Flow charged as quoted (202 before; not re-read).

## Campaign pictures for the mask page (2026-11-22, owner: "find a way to make realistic AI photos")
Asked for as an advertising photograph, not a phone snapshot. Gemini, Create image, with TWO pictures attached:
`kit images/balaclava_3pack_hero.png` (the flat masks) and `cloudflare/pages/public/masks/img/buyers.jpg` (how the
real mask sits on real heads). The words that did it: "A professional advertising campaign photograph ... full frame
camera with a 135mm lens ... photographed straight on from the front at a distance so we see all three full bodies",
"exactly as worn in the second attached picture of real buyers: you can tell it is printed fabric", dark eyewear
over the eye opening, "no real skin or hair shows anywhere", one plain colour jacket each, no logos, no text.
- `footage/gemini/campaign/lift-portrait-01.jpg`: three skiers on a chairlift, sitting like a family portrait.
  First try. Faults: the right skier showed the studio's white eye panel, a mark on the yellow sleeve, a letter on
  a glove.
- `footage/gemini/campaign/lift-portrait-02.jpg`: the same picture after one fix request in the same chat ("Keep
  this exact photograph ... Change only three things"). All three faults gone, nothing else moved. Looked at close
  up. Used in the page drafts (`cloudflare/pages/drafts/masks-v2/`). Not on the live page.
- Cost: two pictures of the owner's Gemini allowance, no money. Download: the picture's download button, or the
  button in the large view; the file takes about 20 seconds to reach Downloads.
- `footage/gemini/campaign/heads-row-01.jpg`, `heads-row-02.jpg` (owner, the same day: "The grandpa mask shows a
  blank fabric in the eye area", about the supplier's studio pictures used as face tiles). The five faces on plain
  white display heads, goggles over the eye opening, 16:9, with `pack5row.jpg` and `buyers.jpg` attached. The words
  that did it: "the white area across the eyes is NOT fabric, it is only the empty inside of the hood seen through
  the hole ... goggles ... cover it completely". First try right; set beside `pack5row.jpg`, all five prints match.
  One fix request made the lenses solid black (01 showed faint eye shapes through them). Cut into five tiles,
  `cloudflare/pages/drafts/masks-v2/face-<name>.jpg`. The LIVE page still shows the studio pictures with the white
  area. Two more pictures of the Gemini allowance.
- **Corrected the same hour, on the owner's eye.** (1) `lift-portrait-02.jpg` was NOT clean: the middle skier showed
  the white band under his sunglasses (owner sent the crop). Sunglasses are smaller than the eye opening, so the
  tool drew the studio's white inside around them. `lift-portrait-03.jpg`: one fix request, ski goggles pulled down
  over the whole opening on all three ("completely cover the wide eye hole ... edge to edge. No white fabric");
  looked at close up, no white on any of the three. Always ask for goggles, never sunglasses. (2) The display heads
  (`heads-row-*`) are dropped: owner "what the hell is this?" (heads on a shelf; a worn mask close up goes weird).
  (3) Owner's choice for the faces section, "mix as above": real buyers' photos for the grin and the moustache
  (`buyer-grin.jpg`, `buyer-moustache.jpg`, whole photos from the approved set), and for the cigarette, laughing and
  stern faces the supplier's flat picture with the eye opening cut out as a real hole by code (`flat-<name>.png`,
  no AI), shown on a dark tile. The AI chairlift photo stays as the top picture, labelled.

## ski-flip, our half of the outfit trend stitch (2026-11-25; piece `experts/brands/old-man-winter/pieces/ski-flip/`)
The owner: "Same angle, same speed, music", then "Ok" to one try after being told the result cannot be promised. Made
in the owner's Chrome (Claude in Chrome), Gemini, Plus plan. The words left out "friend's phone video" and
"handheld" (the owner on faked authenticity, 2026-11-19) and described the camera's place and moves plainly.

| File | Tool | From | Asked for | What came back | Verdict |
|---|---|---|---|---|---|
| `stills/ski-flip-01.jpg` | Gemini picture, 9:16 | `kit images/balaclava_life_moustache_ski.png` | camera at knee height on a kicker's landing, the skier at the top of the run in, in this mask, plain goggles, helmet | the place as asked; the skier a bare smiling face in pink lensed glasses, no mask | not used |
| (none) | Gemini, the same chat | `cloudflare/pages/public/masks/img/buyer-moustache.jpg` added | change only his head to the printed mask | "I encountered an error doing what you asked", twice | nothing made |
| `stills/ski-flip-02.jpg` | Gemini picture, 9:16, a new chat | `kit images/balaclava_3pack_moustache.png` and `cloudflare/pages/public/masks/img/buyers.jpg` | the same words plus "exactly as worn in the second attached picture of real buyers", "no real skin and no real hair" | as asked: helmet, black goggles, the printed moustache face, small (about 60 pixels across at 1536 wide); a small mark on the jacket | first frame of the clip |
| `clips/ski-flip-01.mp4` | Gemini video, Portrait | `ski-flip-02.jpg` | one real time shot: rides in fast, one tucked backflip up and over the camera, the camera tilts up and swings round, lands and skis away; takeoff 1.5 s, overhead 3.5 s, landing 4 s | 10.0 s, 720 by 1280, 24 a second, with sound. Read every frame 1.33 to 5.29 s: rides in to 1.4 s; 1.42 to 1.62 s stands still at the lip, one pole held out flat; 1.67 s jumps from a standstill; 2.0 to 3.5 s turns upside down overhead while the camera tilts up; 3.71 to 3.79 s upside down to upright in two frames, a blended frame at 3.75 s (a head appears between the boots); 3.79 to 4.1 s lands facing the camera in a flat clearing; 4.2 to 4.6 s skids round; from 4.7 s skis away. Close up at 16 moments (`clips/ski-flip-01-faces.jpg`): from 0 s on the face is a young bare-faced man in goggles, no moustache at any moment | **not used**: the mask is gone, the flip ends by a morph, he lands the wrong way round |

Cost: Gemini's meter read 19 of 100 before and 58 after (two pictures and one clip; the two errors showed no cost);
the window resets 19:53 Israel time. Sound not heard.

What it taught: the video tool drew the small printed face as a real one from the first second, as it redraws any
face it must enlarge (box-masks, 2026-11-19). A skier small in the first frame does not carry the mask through a flip
in this tool. Pexels, searched the same evening for "ski backflip" (vertical) and "freestyle ski flip": no backflip
from the landing looking up; the nearest real ski stunt is 28902827, already in paths.

The owner on the clip, the same evening: "I don't think even 1000 tries will achieve what I was going for". No
further AI tries for this shot.

Then "No" to a stock version (a real Pexels stunt, then a cut to our mask). The piece is dropped.
