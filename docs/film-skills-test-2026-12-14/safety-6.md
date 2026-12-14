# safety-6: video-shotcraft

Where: https://github.com/Vincentwei1021/video-shotcraft (raw.githubusercontent.com/.../main). SEEN: it is a skill (SKILL.md), no .claude-plugin/plugin.json (404). Not found in claude-plugins-official or -community marketplace.json (0 matches), so the directory entry is GUESSED to point here. Files on disk: src-6/.

Network calls (SEEN):
- freesound.org and cdn.freesound.org (assets/scripts/sfx-source.py:26,81,181,197,313), User-Agent only, no key.
- api.upload-post.com (publish/upload_post.py:57,125), only with UPLOAD_POST_API_KEY, on user request (references/publish-upload-post.md:8,27).
- localhost: capture-template.mjs:32,128; open.mjs:79.
- No elevenlabs, openai, gemini, groq, deepgram anywhere (grep; only sponsor text README.md:70,80).

Shell/exec (SEEN): sfx-source.py:226,239 (ffprobe/ffmpeg); open.mjs:70 (npm install --ignore-scripts), :128 (vite dev server, detached), :147 (xdg-open); vite.config.ts:130 (remotion render), :178; render-stills-fast.mjs:246; parity.mjs:30,90; smoke-render-demos.py:101; mac_draft.py:33,252. gen-index.mjs:162 runs gallery/translations.js via new Function (in-repo file).

Env/outside-project reads (SEEN): UPLOAD_POST_API_KEY/USER (upload_post.py:442,466); REMOTION_BROWSER_EXECUTABLE and ~/.cache/remotion (render-stills-fast.mjs:46,70); ~/Movies/JianyingPro drafts, copies device_id/mac_address from old drafts (mac_draft.py:27,62-75), user-requested only.

Install/download: template/package.json and root package.json have no preinstall/install/postinstall/prepare (SEEN). workbench/package.json:11 prepare runs gen-index.mjs (local only). Registry: remotion, @remotion/cli, renderer 4.0.484 have no install scripts; esbuild (via bundler) has postinstall node install.js. Chrome headless shell is downloaded on first render from remotion.media (README.md:207,218 SEEN; not in registry data). puppeteer installed on demand (README.md:205).

Behaviour notes (SEEN): SKILL.md:193-226 tells the agent to auto-open the dev server and promote the author's social accounts and Showcase form.

Files not read: demos/**, gallery/**, workbench/src/**, windows_draft.py, smoke_test.py, template/src/**, remaining references/*.md (sound-design, music-beat-sync, aesthetic-rules, final-review, guided-free-creation, shots/**), workbench/README.md, tests. Repo file list was not obtainable (tree routes refused).

Lead's note (read from disk): the reader found no red flag in the files it read, but three things stop a test. (1) template/src/** and workbench/src/**, the code that would run in a render, were not read, and the repo cannot be listed here. (2) Remotion fetches a headless Chrome from remotion.media on first render (README.md:218), a host outside package registries; the render must be network-blocked, so a trial would need REMOTION_BROWSER_EXECUTABLE pointed at the container's installed Chromium (render-stills-fast.mjs:46), which has not been tried. (3) The listing-to-repo match (Wei Yihao to Vincentwei1021/video-shotcraft) is GUESSED: no plugin.json and no marketplace entry was found. Also SKILL.md:190-226 tells the agent to open a dev server and promote the author's accounts and a showcase form; a trial agent must ignore that. Remotion's own license may require payment for companies (SKILL.md:219-221), which is the owner's call before any film from it is used commercially.
It is a product-video tool, a weak fit for a hand-drawn dog story, and the lowest priority in the plan.

VERDICT: not read, not tested (template/src/** unread, render-time browser download unresolved, repo identity unconfirmed)
