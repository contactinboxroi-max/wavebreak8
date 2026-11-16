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
