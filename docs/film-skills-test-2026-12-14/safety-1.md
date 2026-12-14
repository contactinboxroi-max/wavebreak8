Safety read: Safiullah-Rahu/claude-video-skills (branch main). Nothing run.

Network (SEEN):
- engine/fonts/get_fonts.py:12,50: github.com/google/fonts raw, fonts only (header check, :60).
- engine/audio/tts.py:93: Kokoro KPipeline, repo hexgrad/Kokoro-82M, so a Hugging Face model download (GUESSED, library behaviour).
- footage-music-video/scripts/footage.py:70-205: curl to mixkit, pixabay, coverr, images-api.nasa.gov, archive.org, openverse; footage.py:284 curl download.
- hf_resume.py:17,63: huggingface.co.
- generative-music-video/scripts/gmv.py:145,148,412,453: download.pytorch.org, pypi, fonts.google.com, fonts.googleapis.com.
- gen_song.py, gen_plate.py, gen_music.py:16: 127.0.0.1:8188 (local ComfyUI).
- x-posts-news-reel/SKILL.md:147,155: platform.twitter.com, cdn.syndication.twimg.com.
- THIRD_PARTY.md: GSAP from jsDelivr at render time (which files, GUESSED).
- No elevenlabs, openai, gemini, groq or deepgram host anywhere (grep of all files).

Exec (SEEN): render.mjs:6,70,100 (ffmpeg, local 127.0.0.1 server, headless browser); make.sh:15-23; sound.py:572; analyze_video.py:43; footage.py curl/ffmpeg; gmv.py:56,148-149 (pip install torch, demucs, openai-whisper); npm install; npx -y hyperframes@0.8.210 (SKILL.md files). No shell=True, eval or pipe-to-shell found.

Env/outside files (SEEN): FFMPEG_PATH, EXPLAINER_PY, EXPLAINER_BROWSER*, GMV_HOME, PICK_DEVICE; ~/.generative-music-video, ~/.claude/skills (tts.py:25, tempo.py:16). No secrets or keys read.

Installs: README.md:16-21 (npm install, pip kokoro etc.). ffmpeg-static has an install script that downloads a binary (package-lock.json:104).

hyperframes@0.8.210 (registry metadata, SEEN): no install, preinstall or postinstall script. bins hyperframes and hyperframes-localize-fonts. Deps: puppeteer-core, @puppeteer/browsers (can fetch Chrome), giget (fetches templates), open, hono, esbuild, fontkit, adm-zip; sharp optional. Publisher HeyGen via GitHub Actions trusted publishing, Apache-2.0. Transitive install scripts GUESSED.

Files not read: the 61 SKILL.md files were grepped, not read in full (only engine SKILL.md to line 160); all assets/sample, assets/template, kit and app source (JS/HTML/TS) not downloaded; sound.py, analyze_video.py, explainer.js, footage.py, gmv.py, hf_resume.py, other scripts grepped only; sr_upscale, voice_qwen, capture_posts.mjs not found.

Lead's note (read from disk): 115 files are on disk, but the engine and app source that would render (assets, kit, template, JS/HTML/TS) was not downloaded, and the 61 SKILL.md files and most scripts were only grepped. No red flag was seen in what was read, but that is not a full read. The render path is `npx -y hyperframes@0.8.210`, a remote package whose dependencies include puppeteer-core and @puppeteer/browsers (can fetch Chrome) and giget (fetches templates) (registry metadata, SEEN by the reader); it needs the network at run time, which the network-blocked render rule forbids, and its transitive install scripts are GUESSED. ffmpeg-static runs an install script that downloads a binary (package-lock.json:104). Several skills curl stock-footage hosts and pip install torch (footage.py, gmv.py); none of those would be run.
Plan rule: no guess from partial files. A trial needs a second read of the engine and app source and a way to install hyperframes with scripts off and the browser taken from the container's Chromium. Lowest priority in the plan; not retried now.

VERDICT: not read, not tested (engine and app source not downloaded, 61 SKILL.md grepped only, npx -y hyperframes needs the network)
