# safety-4: MarcinSufa/claude-watch-video (plugin watch-video v2.6.1)

Network (all stdlib urllib unless noted):
- SEEN: Groq/OpenAI Whisper upload, transcribe.py:63-64,451,457-462. Deepgram, transcribe.py:69,528,542-553. Sends audio.wav. Runs only if `--whisper groq|openai|deepgram` is passed; "auto" only picks captions or local (watch_video.py:913-915).
- SEEN: no key set means exit before any request: resolve_api_key checks flag, env GROQ/OPENAI/DEEPGRAM_API_KEY, ~/.watch-video/credentials.json, then die() (transcribe.py:134-170, dispatch 1118-1135).
- SEEN: no ElevenLabs, Gemini-STT or Jira-transcription code anywhere (grep of every downloaded file). Gemini/Groq/DeepSeek/OpenAI/Anthropic appear only in highlights.py:71-73,196,231, run only with `--highlights-prompt` plus a key (watch_video.py:1126; key die at highlights.py:104-135).
- SEEN: Jira, host = "site" from ~/.atlassian-token/credentials.json: fetch.py:263-268,395; post_to_jira.py; watch_batch.py:75-84. Only for a Jira key/URL input or `--post-to-jira` (y/N prompt, post_to_jira.py:696-706).
- SEEN: yt-dlp for http(s) URL inputs only (fetch.py:61-100).
- GUESSED: faster-whisper downloads model weights from Hugging Face on first local run (transcribe.py:357; docs say one-time download, whisper-providers.md:25).

Exec: SEEN ffmpeg/ffprobe via subprocess (frames.py:64,85,112; probe.py:32,53; transcribe.py:183; watch_video.py:391); the scripts re-invoke each other with sys.executable (watch_video.py:179,217; watch_batch.py:157; relabel_speakers.py:256). No shell=True, eval, exec or obfuscation seen.

Env/files outside project: SEEN API-key env vars, ~/.watch-video/credentials.json, ~/.atlassian-token/credentials.json, ~/Downloads (only for input "auto", fetch.py:184), TMPDIR workdir.

Installs: SEEN none automatic; pip/apt only as printed hints and docs (setup.md:7-17).

Offline on a local MP4: SEEN frames, probe and report need only python, ffmpeg and ffprobe, with `--no-audio` (watch_video.py:615,896). Transcription also needs pip faster-whisper plus the model download.

Files not read: mcp-server/ (server.py grepped only), ocr.py, dedup.py, report.py bodies (grepped only), references/ beyond grep, docs/, tests.

VERDICT: no red flag seen
