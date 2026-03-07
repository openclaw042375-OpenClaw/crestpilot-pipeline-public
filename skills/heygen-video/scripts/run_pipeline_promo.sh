#!/usr/bin/env bash
set -euo pipefail
# Entry point 2: Promo-only pipeline (deployment guide)
# - Skips research pipeline
# - Generates promo script for openclaw-guide
# - Continues full video pipeline
bash /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/run_pipeline.sh --content-mode promotional --skip-research --product openclaw-guide "$@"
