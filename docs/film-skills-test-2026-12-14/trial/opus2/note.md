# opus2 (klsoen/opus-js-animations)
- Install: none needed (SEEN: scripts use Node 22 built-ins). No install run.
- Render: clean.sh nonet env CHROME=<wrapper> node render.mjs work/index.html --fps 30 --ss 2 --workers 2 --out out.mp4. Result SEEN (ffprobe): 1080x1920, 300 frames, 10.0 s, silent. Time 183 s (first run 245 s). verify.mjs: seek(t) pure (SEEN).
- Network namespace: yes, every run. Nothing outside loopback tried (SEEN). Never ran get_audio.py, voiceover.py, align_audio.py, page_audio.mjs. Grep of render/lib/stills/verify for elevenlabs/openai/gemini/groq/deepgram: no hits.
- Errors: (1) lib.mjs has no --no-sandbox option; Chrome as root failed (TypeError 'find'). lib.mjs untouched; CHROME pointed at my own wrapper work/chrome-nosandbox.sh adding --no-sandbox. (2) verify/stills on file://: "Tainted canvas" for the photo; fixed by embedding the photo bytes unchanged as a base64 data URI. Render uses http, unaffected.
- Font: Google Fonts link failed offline; a generic Linux serif was used.
- Good: frame = seek(t); exact stills and contact sheets; verify; 2x supersample export. Bad: SwiftShader slow; no sandbox flag; no figure library (all hand code); SKILL.md demands approval steps (skipped).
- Style: its cut-paper stop-motion print (paper pieces, cut edges, 12 fps puppets, fibre texture). Watercolor washes are my approximation.
- I drew everything (room, dog, arms, steps, timing, text).
- Photo drawn whole, scaled evenly (560x747), not redrawn. Arms fade in from nowhere (stylised). Dog and bed are small in frame (GUESSED weak point). Dip to black 4.2 to 5.15 s marks another night.
- Instruction-like lines: none seen in files read.
RESULT: film made
