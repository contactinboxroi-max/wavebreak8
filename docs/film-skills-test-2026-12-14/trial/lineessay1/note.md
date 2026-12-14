Candidate: lineessay1 (explainer-engine + explainer-line-essay only).
Install: `npm install --ignore-scripts` in engine copy, via clean.sh net. SEEN: ok, 0 vulnerabilities, ffmpeg-static script not run.
Render: clean.sh nonet env FFMPEG_PATH EXPLAINER_BROWSER_PATH node render.mjs work --workers 3. SEEN: 324 frames, 103 s, out.mp4 1080x1920, 30 fps, 10.8 s, no audio.
Namespace: yes (unshare -rn). Candidate reached nothing but its own 127.0.0.1 page server. Greps for elevenlabs/openai/gemini/groq/deepgram: no hits. No tts, sound, npx, hyperframes run.
Errors and workarounds:
1) Chrome aborted as root: added --no-sandbox in MY COPY of render.mjs.
2) "Socket path too long": passed env TMPDIR=/tmp/le1 (short dir, deleted after).
3) ERR_INTERNET_DISCONNECTED on 127.0.0.1: helper has no `ip`, loopback stayed down. A 6-line python wrapper (lineessay1/lo_up_exec.py) brings lo up inside the namespace, then execs node. No external network.
404s (SEEN): font files and data/vo.json absent; text fell back to Inter.
Good: deterministic seekable render, pen draw-on, halftone glow, hand wobble worked at once.
Bad: near-black neon-line look, NOT warm watercolor (SEEN). Arms read poorly as diagonal lines (SEEN). Dog is a long-bodied line sketch. Scene sits lower-middle, empty space below.
Tool supplied: renderer, kit (pen, ground, glow, stroke draw-on, wobble). I drew: dog, bed, steps, arms, window, timeline, text, end card (photo as is, HTML img 630x840).
Instructions in files aimed at me: none seen (SKILL.md says run make.sh and voice; ignored).
Safe zone: GUESSED from coordinates, frames SEEN.
Files: out.mp4, frame-*.png, work/scene.js.
RESULT: film made
