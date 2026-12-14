# Safety read: animation-studio 1.1.0 (Afaq Rashid)

Where: https://github.com/i-afaqrashid/claude-animation-studio (raw.githubusercontent.com, main branch, unpinned, 88 files in src-5/). SEEN: .claude-plugin/plugin.json. I did not find it in the official or community marketplace.json (GUESSED listing only via search results).

Network calls (host, file:line):
- 127.0.0.1 only, OS-assigned port: render.js:154 (file server), :187 (Chrome devtools), :200 (WebSocket). SEEN.
- engine/tools/brand.js:139,142 fonts.googleapis.com and its font URL; :158 logo URLs read from a site page. Only on user-run `brand-from <url>`. SEEN.
- engine/tools/snap.js:17 Chrome opens a user-given URL. Only on `snap`. SEEN.
- None to elevenlabs, openai, gemini, groq, deepgram (grep of all files, zero hits). SEEN.

Shell/exec (all execFile/spawn with argument arrays, no shell): ffmpeg/ffprobe (render.js:302,324,350,546; mix.js:185; analyze.js:18), Chrome headless without --no-sandbox (render.js:175), `which` (render.js:113), node child runs (render.js:637, formats.js:13), TTS probes and calls: python3 import kokoro, piper, say, espeak-ng (voice.js:26-34,55-58). SEEN.

Env/outside-project reads: CHROME_PATH, FFMPEG, FFMPEG_PATH, PIPER_MODEL, ANIM_TTS, STEMS, LUFS, DRIVE, GAIN. Temp dir via os.tmpdir (render.js:174). No homedir, .ssh, .env, cookie reads. SEEN.

Install/download steps: none in code; SKILL.md:61 and review-and-gotchas.md:72 say ask before installing. Kokoro, if installed, may fetch model weights itself (GUESSED).

Soundtrack synthesis: song.js runs pure JS DSP (engine/audio/*), writes out/music.wav (mix.js:205). Only ffmpeg decode of user audio. No network. SEEN.

Minor: preview `/__clip` POST on localhost has no auth, but takes numbers only (render.js:652).

Files not read: font TTFs (binary), LICENSE, git history, any repo file not reachable from README/SKILL.md/imports (no tree listing route); engine/data/geo.js and large drawing files (gfx, chars, instruments) pattern-scanned, not read line by line.

Lead's note (read from disk): plugin.json names animation-studio 1.1.0, author Afaq Rashid, repository i-afaqrashid/claude-animation-studio, MIT, which matches the listing; the Anthropic directory entry itself was not found in the marketplace files, so that link is unconfirmed. My own grep over every .js, .mjs and .sh file found fetch only to 127.0.0.1 (render.js:187, player.js:83, boot.js:129) and to fonts.googleapis.com in brand.js:139-142 (user-run brand-from only), and no eval, new Function, atob, raw http/net module or WebSocket client outside render.js's local Chrome link. The large drawing files were pattern-scanned, not read line by line, so a read-through is not claimed. Files were fetched from the main branch, not pinned to a commit; the trial note must record the date. Trial rule: never run `brand-from` or `snap`; run render and the code-made soundtrack only, with the network blocked and CHROME_PATH set to the container's Chromium.

VERDICT: no red flag seen
