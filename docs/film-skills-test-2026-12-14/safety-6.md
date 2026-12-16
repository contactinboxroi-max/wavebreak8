First read verdict: not read, not tested (template/src unread, browser download unresolved, identity unconfirmed)

Second read (2026-12-14), run nothing.

Identity: a SKILL, not a plugin: github.com/Vincentwei1021/video-shotcraft, Apache-2.0. Profile name "Yihao"; a CSDN article says Vincent Wei. "Wei Yihao" never seen. Official and community marketplace.json: 0 matches, no .claude-plugin manifest. Directory entry NOT confirmed.

Read in full: template/ (src/**, package.json, remotion.config.ts) and the workbench render-path code. SEEN: only react and remotion imports, local staticFile assets, system fonts, no fetch, exec, env or eval.

Network SEEN: freesound.org, cdn.freesound.org (sfx-source.py:26,81,197); api.upload-post.com (upload_post.py:57, needs UPLOAD_POST_API_KEY); gh release downloads (assemble-media.py:49,56,72); PyPI via uv/uvx (music-beat-sync.md:31,248,251). No elevenlabs, openai, gemini, groq or deepgram call anywhere.
Exec SEEN: ffmpeg (sfx-source.py:226,239); vite.config.ts:130 spawns the Remotion CLI; open.mjs:70,128,147.
Env SEEN: REMOTION_BROWSER_EXECUTABLE (render-stills-fast.mjs:46); ~/Movies/JianyingPro (mac_draft.py:27).

Browser: SEEN, the download happens at first render from remotion.media, not at install (README.md:207,218). Remotion docs: --browser-executable, setBrowserExecutable() and browserExecutable are honored, the flag wins. The docs do not mention the env var, so use the flag. Whether /opt/pw-browsers/chromium works is GUESSED: README.md:214-221 says new Chrome lacks old headless mode and wants chrome-headless-shell.
Offline: SEEN all 230 lockfile URLs are registry.npmjs.org; only esbuild has an install script, and its binary comes from optional @esbuild/linux-x64 (works with scripts off per esbuild docs, GUESSED here). Config sets concurrency 4, use --concurrency=1 (README.md:214). Docs: no licenseKey, no telemetry.

Files not read: demos/**, assets/lib/*, gallery/** (translations.js, HTML), workbench/src UI and generated index files, i18n.ts, text-basic.tsx, cards/inkpress (scanned only), 124 shot cards (grep: no command, host or install), aesthetic-rules.md, final-review.md, references/sequences/**, template public/ binaries.

Trial may use: template/ only, install with scripts off, render with --browser-executable and --concurrency=1. Not workbench, demos, publish, jianying, gallery or SFX scripts.

Lead's note (read from disk): template/src and package.json hold no fetch, XMLHttpRequest, eval, child_process, process.env or http(s) URL (my grep). The package.json scripts are only remotion studio, render and still. The container has /opt/pw-browsers/chromium_headless_shell-1243, which is the build README.md:217-219 says Remotion wants, so `--browser-executable` can point at it and nothing is fetched. The listing is still unconfirmed: this is a skill, not a plugin, and the name Wei Yihao was never seen on a public page; the trial note says so. It is a product promo template, a loose fit for a drawn dog story.

VERDICT: no red flag seen, for the files read in full only: template/ (src, package.json, remotion.config.ts). A trial may use only template/, installed with scripts off, rendered with --browser-executable pointing at the container's chromium_headless_shell and --concurrency=1. Listing identity unconfirmed.
