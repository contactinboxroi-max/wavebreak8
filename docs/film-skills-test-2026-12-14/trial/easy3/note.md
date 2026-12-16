Candidate: uvallie/claude-easy-video-skills, animation engine (SVG frames, resvg, ffmpeg). Source copied to tool/.

Install: `clean.sh easy3 net npm install --ignore-scripts` in tool/animation/engine. SEEN: worked; resvg linux binary arrived.
Render: `clean.sh easy3 nonet sh -c "cd tool/animation/engine && node work/scene.cjs --sheet"` (engine's own video()). SEEN: exit 0, 1080x1920, 10.0 s, no audio.
Render time: 7m47s for 300 frames (my wobble and grain filters are slow). Rendered twice; second run fixed the arms.
Network namespace: yes (nonet). SEEN: no network error, nothing reached out. Grepped render, kit, motion for elevenlabs, openai, gemini, groq, deepgram: none. voice.cjs not run, no key made, check.sh not run.
Errors: none.

Well: frame(t) as SVG is easy; example, text, easing, keyframe helpers sufficed; photo embedded as is via base64 image; 1080x1920 preset; ffmpeg automatic; --sheet contact sheet handy.
Badly: no art or characters supplied, so all hand-coded flat vector (not watercolor; I added wobble filter and paper grain to fake pen feel); no limb helper; slow with filters; docs in Ukrainian with an interview flow; Arial Black missing, so I used DejaVu Serif.

I drew: room, bed, steps, the dog (one function reused in every shot), arms, timing, captions, end card. Tool supplied: render loop, helpers, ffmpeg, fonts.
Weak spots SEEN in frames: arms are blue ribbon shapes with faded base; dog small and stiff on the steps.

Instruction lines: SKILL.md tells the agent to ask to install things, create .env with GEMINI_API_KEY, run check.sh. Ignored. Nothing else.

RESULT: film made
