# anim5: animation-studio 1.1.0 (Afaq Rashid)

Install: none. No package.json in the source (SEEN). Grep for elevenlabs/openai/gemini/groq/deepgram over engine and scripts: zero hits (SEEN).
Render: `clean.sh anim5 nonet work/run.sh video` (run.sh: bring loopback up, then CHROME_PATH=full chromium, FFMPEG_PATH=/usr/bin/ffmpeg, `node engine/render.js video`). 324 frames verified, 103 s (SEEN). out.mp4 is that silent video re-encoded by me with ffmpeg (crf 18, no audio); `mux` needs music.wav so was not used. ffprobe: 1080x1920, 30 fps, 10.8 s (SEEN).
Network namespace: yes, always. The tool only used 127.0.0.1 (SEEN). Two fixes:
1. The image has no `ip`, so loopback was unreachable (ENETUNREACH, SEEN). I added a python ioctl step (work/lo.py) inside the same nonet command.
2. render.js starts Chrome without --no-sandbox, which fails as root. I added it in my copy.
Errors: a 404 for the Devanagari font, harmless (SEEN).
Did well: native 9:16, safe-area helper, watercolor style, wobbly hand lines, fast stills command, photo drawn as is.
Badly: no side-view or climbing dog (Ch.dog is front view), so I drew one. Default font is plain sans, not hand lettering (GUESSED fallback). Arms fade into the left edge by a mask and read as ribbons (SEEN). Dog is stiff (SEEN).
Tool supplied: engine, G.* primitives, watercolor look, render pipeline. I drew the room, bed, steps, dog, arms, timing and end card.
Lines that tried to instruct me: none beyond SKILL.md steps for song.js and mux; ignored.
Safe zone checked by eye on stills only (GUESSED; qa command not run).

RESULT: film made
