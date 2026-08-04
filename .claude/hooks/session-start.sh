#!/bin/bash
# SessionStart hook for Claude Code on the web.
# Installs the Python deps this store-ops repo needs (dotenv, requests, Pillow,
# numpy, imageio/imageio-ffmpeg, playwright) so verify.py / order_prep.py /
# compose_*.py / video_*.py etc. run without a manual pip install every session.
#
# Does NOT touch credentials or network policy - those are environment-level
# settings the owner configures outside this hook (see CLAUDE.md).
set -euo pipefail

if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then
  exit 0
fi

cd "$CLAUDE_PROJECT_DIR"

pip install --quiet --disable-pip-version-check -r requirements.txt

# The Chromium binary is already pre-installed in this image
# (PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers); this only installs the
# `playwright` python package above, never re-downloads the browser.
