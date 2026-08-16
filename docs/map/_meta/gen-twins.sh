#!/usr/bin/env bash
# Rebuild the byte-identical twins of the map catalog.
# CLAUDE.md is the ONLY hand-edited entry file. AGENTS.md and routing.md exist so tools that
# ignore CLAUDE.md still find the catalog. Two hand-maintained entry files always drift, which
# is why these are copies and not documents.
set -euo pipefail
cd "$(dirname "$0")/.."
cp CLAUDE.md AGENTS.md
cp CLAUDE.md routing.md
echo "twins rebuilt from CLAUDE.md: AGENTS.md routing.md"
