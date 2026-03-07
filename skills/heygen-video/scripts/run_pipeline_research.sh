#!/usr/bin/env bash
set -euo pipefail
# Entry point 1: Research-isolated pipeline
# - Runs research brief generation
# - Generates research-mode script (no product promo bleed)
# - Continues full video pipeline
bash /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/run_pipeline.sh --content-mode informational "$@"
