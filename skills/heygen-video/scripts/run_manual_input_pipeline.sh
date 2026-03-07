#!/usr/bin/env bash
set -euo pipefail
# Manual-only entry point (no cron): transcript/article -> non-promotional 30-60s scripts
# Usage:
#   bash run_manual_input_pipeline.sh --input /path/to/file.txt
#   bash run_manual_input_pipeline.sh --topic "your topic"

if [[ "${1:-}" == "--input" && -n "${2:-}" ]]; then
  bash /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/run_script_pipeline.sh --manual-script "$2" --rewrite
elif [[ "${1:-}" == "--topic" && -n "${2:-}" ]]; then
  bash /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/run_script_pipeline.sh --manual-topic "$2"
else
  echo "Usage: $0 --input /path/to/file.txt | --topic 'text'" >&2
  exit 1
fi
