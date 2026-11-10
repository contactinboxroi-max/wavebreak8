#!/bin/bash
# SessionStart hook: rebuild the Python + media toolchain in Claude Code on the web.
# The remote container is ephemeral, so these vanish between sessions and were
# otherwise reinstalled by hand every time. Idempotent, safe to re-run.
set -euo pipefail

# Local machines (the desktop) already have this toolchain. Web only.
# But the desktop is the only place a signed-in supplier page can be read, so announce any
# queued desktop checks there (desktop_queue.py). Lists only, no browser: never blocks start.
if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then
  cd "${CLAUDE_PROJECT_DIR:-$(dirname "$0")/../..}" 2>/dev/null || exit 0
  python desktop_queue.py --hook 2>/dev/null || python3 desktop_queue.py --hook 2>/dev/null || true
  exit 0
fi

cd "${CLAUDE_PROJECT_DIR:-$(dirname "$0")/../..}"

# 1. Python deps.
python3 -m pip install --quiet --disable-pip-version-check -r requirements.txt
# Some container images carry a system Pillow built for another Python. pip counts it as
# installed, so nothing loads and every carousel post stops (2026-10-19 20:05 run). Own copy then.
python3 -c "from PIL import Image" 2>/dev/null \
  || python3 -m pip install --quiet --disable-pip-version-check --ignore-installed pillow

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

# 4. typesafe-sdk, for the Jev second opinion in ctr_scout.py. DELIBERATELY NOT IN
# requirements.txt: Jev is a pilot that failed one of its three preregistered bars, so
# nothing in this repo may depend on it, and every entry point in jev_filter.py returns
# None without it. But "install it by hand each session" is a step nobody performs, and
# the whole point of the second opinion is that its disagreement log accumulates on its
# own. So: installed here where it CAN be, never required anywhere.
#
# ONLY WHEN THE KEY IS PRESENT. No TYPESAFE_API_KEY means Jev cannot run whatever is
# installed, so the install would be pure waste.
#
# NEVER FAILS THE HOOK. `set -e` is on and this is the last thing that should ever take
# down the toolchain: if this pip call dies (no network, package pulled, pip wedged), the
# font aliases above still have to hold, because a missing font silently wrecks every
# composed image with no error, which is a far worse failure than losing a pilot.
JEV="not configured"
if [ -n "${TYPESAFE_API_KEY:-}" ]; then
  if python3 -c "import typesafe_sdk" >/dev/null 2>&1; then
    JEV="ready"
  elif python3 -m pip install --quiet --disable-pip-version-check typesafe-sdk >/dev/null 2>&1 \
       && python3 -c "import typesafe_sdk" >/dev/null 2>&1; then
    JEV="installed"
  else
    JEV="UNAVAILABLE (ctr_scout runs fine, the Jev second opinion is skipped)"
  fi
fi

# NOTE: this hook deliberately does NOT provision .env. eBay and Cloudflare
# credentials are secrets and belong in the environment's configured
# environment variables, never in a committed script.
echo "wavebreak8 toolchain ready (python deps, ffmpeg, font aliases). jev: $JEV"
