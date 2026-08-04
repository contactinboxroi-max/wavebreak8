#!/bin/bash
# SessionStart hook: rebuild the Python + media toolchain in Claude Code on the web.
# The remote container is ephemeral, so these vanish between sessions and were
# otherwise reinstalled by hand every time. Idempotent, safe to re-run.
set -euo pipefail

# Local machines (the Windows box) already have this toolchain. Web only.
if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then
  exit 0
fi

cd "${CLAUDE_PROJECT_DIR:-$(dirname "$0")/../..}"

# 1. Python deps.
python3 -m pip install --quiet --disable-pip-version-check -r requirements.txt

# 2. ffmpeg, needed by compose_video.py. Skip the apt work if already present.
if ! command -v ffmpeg >/dev/null 2>&1; then
  apt-get install -y -qq ffmpeg >/dev/null 2>&1 \
    || { apt-get update -qq >/dev/null 2>&1 && apt-get install -y -qq ffmpeg >/dev/null 2>&1; }
fi

# 3. Font aliases. The compose scripts ask Pillow for Windows font files by name
# (arialbd.ttf, segoeuib.ttf, arial.ttf, segoeui.ttf) and fall back to a tiny
# bitmap default when they are missing, which silently wrecks every composed
# image and video frame. Liberation Sans is metric-compatible with Arial, so
# alias the Windows names onto it rather than editing the scripts (they must
# keep working unchanged on the Windows machine).
FONTDIR=/usr/share/fonts/truetype/wavebreak8-aliases
LIB=/usr/share/fonts/truetype/liberation
if [ -d "$LIB" ]; then
  mkdir -p "$FONTDIR"
  ln -sf "$LIB/LiberationSans-Bold.ttf"    "$FONTDIR/arialbd.ttf"
  ln -sf "$LIB/LiberationSans-Bold.ttf"    "$FONTDIR/segoeuib.ttf"
  ln -sf "$LIB/LiberationSans-Bold.ttf"    "$FONTDIR/calibrib.ttf"
  ln -sf "$LIB/LiberationSans-Regular.ttf" "$FONTDIR/arial.ttf"
  ln -sf "$LIB/LiberationSans-Regular.ttf" "$FONTDIR/segoeui.ttf"
  ln -sf "$LIB/LiberationSans-Bold.ttf"    "$FONTDIR/ariblk.ttf"
  ln -sf "$LIB/LiberationSans-Bold.ttf"    "$FONTDIR/impact.ttf"
  fc-cache -f "$FONTDIR" >/dev/null 2>&1 || true
fi

# NOTE: this hook deliberately does NOT provision .env. eBay and Cloudflare
# credentials are secrets and belong in the environment's configured
# environment variables, never in a committed script.
echo "wavebreak8 toolchain ready (python deps, ffmpeg, font aliases)."
