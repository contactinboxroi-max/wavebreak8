# The footage the store made in Gemini: every picture and clip, what was asked, what came back

Started 2026-11-15. The method is in `docs/reel-machine.md` ("Making footage"). The files are in
`footage/gemini/stills/` and `footage/gemini/clips/` (not in git, like all footage). A picture is 1536 by 2752.
A clip is 10.0 seconds, 720 by 1280, 24 pictures a second, with sound. Every one was looked at frame by frame
against the listing photos and real buyers' photos before a second of it went into a scene.

What is always in the words, because leaving it out went wrong once:
- **The face is a print.** "It is thin printed fabric ... the printed face stays exactly as in the photo, it is a
  print, so its mouth never moves."
- **No logos, from any side.** The video tool drew a goggle maker's logo on the strap as soon as a head turned,
  twice, though the pictures it started from had none. Since then every clip's words say "goggles and strap
  plain black, no logo, no letters, no symbols from any side", and every frame is still looked at.
- **No music, no speech, no captions, no text.** Only the sound the place would have.
- **A phone, not a film set.** "It looks like a casual phone snapshot taken by a friend", "handheld phone feel".

## Pictures (Create image, 9:16, with the listing photo of the face attached)

| File | Attached | Asked for, in short | Came back | Verdict |
|---|---|---|---|---|
| `lift-stare-01.jpg` | `kit images/balaclava_3pack_moustache.png` | a friend's phone snapshot on a chairlift: the man in the next seat in this exact balaclava, mirrored goggles, green jacket, staring into the camera | our moustache face, no cigarette, the seam on the forehead; small in the frame; a goggle maker's logo on the strap | not used (the logo) |
| `lift-stare-02.jpg` | the same chat | the same photo, closer, goggles and strap completely plain | head and shoulders, plain black goggles, falling snow | **used**: first frame of the clip `lift-stare-02` |
| `bar-stare-01.jpg` | the same chat | the same man at the wooden bar of a ski lodge, a full glass of beer, staring into the camera, people laughing behind him out of focus | as asked; the people behind are made by the tool, no real person | kept for a clip |
| `grin-lift-01.jpg` | `kit images/balaclava_3pack_grin.png` added | his buddy on the same chairlift in the grin balaclava, mustard yellow jacket, thumbs up, head tilted | as asked; the grin's missing teeth match the listing photo | kept for a clip |
| `tap-turn-01.jpg` | the same chat | the buddy from behind, hood up, looking back over his shoulder, a friend's glove on his shoulder | as asked | kept for a clip that is played backwards (the tap, then the turn) |

## Clips (Create video, Portrait, with the picture attached as the first frame)

| File | First frame | Asked for, in short | Came back | Verdict |
|---|---|---|---|---|
| `lift-stare-01.mp4` | `lift-stare-01.jpg` | he holds the stare, shakes his head once, looks ahead up the lift | the stare, a turn away, a turn back; wind and lift hum, no voice, no music (hearing model) | not used: the logo shows on most frames |
| `lift-stare-02.mp4` | `lift-stare-02.jpg` | 3 s of stare, a slow head shake, then goggles pushed up to show young eyes in the eye opening | 0 to 3.3 s the stare; 3.3 to 4.5 s the head shake, with a logo on the strap; 5.2 s on the goggles go up and the eye opening has a black rim | **used 0 to 5.0 s** as the scene `local`: the logo painted out and four frames drawn again (`paint`, `mend`). **Not used from 5.2 s**: the real mask's eye opening has a thin pale edge (buyers' photos), not a black rim |
