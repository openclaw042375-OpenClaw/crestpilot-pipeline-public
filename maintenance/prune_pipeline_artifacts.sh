#!/usr/bin/env bash
set -euo pipefail

WORKSPACE="/Users/openclaw/.openclaw/workspace"
cd "$WORKSPACE"

# Delete generated script artifacts
find scripts -maxdepth 1 -type f \( -name 'script_*.txt' -o -name '*.processing' -o -name 'script_*.json' \) -delete || true
find scripts/processed -maxdepth 1 -type f \( -name 'script_*.done' -o -name 'script_*.txt' -o -name 'script_*.json' \) -delete || true

# Delete HeyGen/downloaded video artifacts
find video_library -maxdepth 1 -type f \( -name 'video_*.mp4' -o -name 'video_*.json' \) -delete || true

echo "Prune complete at $(date)"
