Safety read of uvallie/claude-easy-video-skills (branch main, all files read from disk, nothing run).

Network calls (all SEEN):
- generativelanguage.googleapis.com (Gemini TTS), animation/engine/lib/voice.cjs:50-52. Needs GEMINI_API_KEY; key() throws if missing (voice.cjs:28-37).
- api.elevenlabs.io (TTS), voice.cjs:76-79. Key check first: header built via key('ELEVENLABS_API_KEY') at line 77, throws if absent. Not callable without a key check.
- api.openai.com (TTS), voice.cjs:90-91, same key check (line 91).
- No groq, deepgram or other hosts. Whisper runs locally (transcribe.py:61-68).
- Docs/SKILL text names brew.sh, aistudio, yt-dlp (instructions only, SEEN: animation/SKILL.md:21, formats-and-captions.md:48).

Shell/exec (SEEN): ffmpeg via spawn/spawnSync (render.cjs:27,43; voice.cjs:115); subprocess ffmpeg (cut_edl.py:43,53); bash scripts call ffmpeg, ffprobe, jq, sed (lib.sh, reframe.sh:20, burn_captions.sh:14-22). No eval, curl, wget or pipe-to-shell.

Env/outside-project reads (SEEN): process.env and .env of the project/parent only (voice.cjs:29-34); check.sh reads the three key names from env/.env, values not shown (animation/check.sh:32-34). Fixed ffmpeg-full paths probed (lib.sh:13).

Install/download steps (SEEN, all instructed, ask-first): brew/winget/apt, npm install in engine (animation/SKILL.md:21-22), pip install requirements.txt (faster-whisper, numpy, scipy, soundfile, yt-dlp; video-editing/SKILL.md:25), Whisper model download on first run (~3 GB). No unchecked binary download-and-run. Plugin has no hooks or .mcp.json (404, GUESSED complete, no API list).

Files not read: README.uk.md, LICENSE, assets/*.gif (images), package-lock.json (404, absent), any unreferenced files in the repo (listing unavailable).

VERDICT: no red flag seen
