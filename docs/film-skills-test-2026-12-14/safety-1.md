First read verdict: not read, not tested (engine and app source not downloaded)

Second pass, Safiullah-Rahu/claude-video-skills (main). Nothing run.

Skill picked: explainer-line-essay. It is 9:16 (1080x1920), a pen-drawn film, uses the engine only, no HyperFrames, no npx.

Read in full from disk: engine make.sh, render.mjs, audio/tts.py, audio/sound.py, qa/analyze_video.py, lib/explainer.js, fonts/get_fonts.py, package.json; line-essay SKILL.md, assets/kit.js, template/*, sample/index.html, scene.js, script.json, sound.json, references/sources.md. No network in any of them except local fetch of script.json and vo.json (kit.js:543, explainer.js:78). render.mjs: ffmpeg spawn (:79), HTTP server bound to 127.0.0.1 (:47), browser launch (:53). SEEN.
Non-safety bugs: sound.py:570 hardcodes ffmpeg.exe (fails on Linux); analyze_video.py uses arial.ttf.

Install (SEEN): no root package.json (404). Engine lock: only ffmpeg-static has an install script (package-lock.json:104; registry scripts.install = "node install.js"). Its install.js (read from the source repo tag 5.2.0, tarball itself not read, GUESSED identical) downloads github.com/eugeneware/ffmpeg-static/releases/download/b6.0/ffmpeg-linux-x64.gz plus README and LICENSE, gunzips, chmod 755. Skippable: FFMPEG_PATH set means render.mjs:27 never requires it. playwright-core has no install script and downloads no browser.

Offline: yes for the line-essay stills or silent render, with node_modules, fonts staged (missing fonts fall back, explainer.js:231), EXPLAINER_BROWSER_PATH pointing at an installed Chromium (render.mjs:53), FFMPEG_PATH. Voice needs cached Kokoro weights (GUESSED). Hyperframes: metadata lists puppeteer-core and @puppeteer/browsers but no path variable, so using an installed Chromium is GUESSED. HyperFrames templates load GSAP from cdn.jsdelivr.net (e.g. explainer-fable-storybook/assets/template/index.html:6), so they need network.

Not reachable: repo cannot be listed. 847 non-md files fetched by guessed or referenced names, pattern-scanned only. They contain no elevenlabs, openai, gemini, groq or deepgram host and no credential reads.

Files not read: all other skills' kits, templates, samples, tools, scripts (pattern-scanned only); references/analysis.md (grepped); fonts.css (url lines only); hyperframes tarball and ffmpeg-static tarball.

VERDICT: no red flag seen, for the files read in full only: explainer-engine (engine/) plus explainer-line-essay (SKILL.md, assets/kit.js, assets/template/*, assets/sample/*, references/sources.md). A trial may use only these.
