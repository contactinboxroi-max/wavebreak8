# Safety read: klsoen/opus-js-animations (branch main)

Network (all SEEN):
- voiceover.py:91,101,114 api.elevenlabs.io; :120 api.openai.com. Key sent as header (:70-71). api_key() (:144) runs before any request, even --list-voices, and exits without a key (:65). No unguarded call. A dummy env key would pass it, and the proxy would then authenticate.
- get_audio.py:74,78 github.com/yt-dlp/yt-dlp/releases/latest/download/<yt-dlp_linux etc>.
- get_audio.py:122-161 yt-dlp fetches the user's URL or a ytsearch.
- film-template.html:18-20 fonts.googleapis.com and fonts.gstatic.com, loaded by headless Chrome.
- threejs.md:30 curl to cdn.jsdelivr.net, plus npm i three esbuild (:54), instructions only.
- render.mjs, lib.mjs: 127.0.0.1 only.
- No gemini, groq or deepgram. Whisper weight download in align_audio.py:54 is GUESSED (library behaviour).

Exec (SEEN, list-form, no shell=True): get_audio.py:38 runs yt-dlp, brew, pipx, pip, ffmpeg, ffprobe. Also ffmpeg in analyze_audio.py:31, voiceover.py:138,195, render.mjs:163-203, page_audio.mjs:24. lib.mjs:46 spawns Chrome with a debug port.

Env and outside-project (SEEN): voiceover.py:57 reads ELEVENLABS_API_KEY or OPENAI_API_KEY only; :59 reads ~/.config/opus-js-animations/keys.env; :56 --key-file. lib.mjs:14 reads CHROME. Temp dirs in tmpdir.

Install steps (SEEN): get_audio.py:115 runs unconditionally, even for --search. It tries brew, pipx, then pip --user -U yt-dlp[default] (unpinned, :62). Last resort is urlretrieve of the GitHub binary into ~/.local/bin/yt-dlp, chmod 755 (:78-79), then executed (:80). No checksum or signature check. Update on failure repeats the same tools or yt-dlp -U. brew install ffmpeg (:109).

Render path avoiding every flagged step: yes. Use own audio file or page_audio.mjs plus render.mjs, never get_audio.py or voiceover.py. Chrome still asks Google Fonts unless the template link is removed.

Files not read: styles.md, design.md, shaders.md, tiles-and-flocks.md, painting.md, delivery.md, examples.md (grep only); production.md, threejs.md partly; LICENSE; docs/ gifs. Repo tree not listed; extra files GUESSED absent (hooks, .mcp.json: 404).

Lead's correction (read from disk): the reader's own findings show a download-and-run of an unchecked binary. get_audio.py:62 pip-installs unpinned yt-dlp, and get_audio.py:74-80 downloads github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp_linux with no checksum, chmods it 755 and executes it; get_audio.py:115 reaches this unconditionally when yt-dlp is missing. film-template.html:18-20 also loads fonts.googleapis.com and fonts.gstatic.com in Chrome, which is a host outside package registries (must-pass row 3) and will not load in a network-blocked render. voiceover.py needs an ELEVENLABS or OPENAI key, but a dummy env key would pass its check and the proxy would then authenticate the call, so voiceover.py must never run.
Both flags are in paths that an offline silent render never touches (render.mjs plus page_audio.mjs or no audio). Carried to checkpoint 2 only on the plan's own condition: get_audio.py and voiceover.py are never run, and the font link is noted as a likely font fallback.

VERDICT: red flag: get_audio.py downloads and runs an unchecked yt-dlp binary (get_audio.py:74-80); avoidable, carried forward with get_audio.py and voiceover.py never run
