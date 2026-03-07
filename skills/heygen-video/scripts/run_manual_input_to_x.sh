#!/usr/bin/env bash
set -euo pipefail

# Manual article/transcript -> generate conversational scripts -> video+X for each new script
# Usage:
#   bash run_manual_input_to_x.sh --input /path/to/article.txt
#   bash run_manual_input_to_x.sh --topic "your topic"

PIPELINE_DIR="/Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts"
SCRIPTS_DIR="/Users/openclaw/.openclaw/workspace/scripts"

before_file="/tmp/manual_before_$$.txt"
after_file="/tmp/manual_after_$$.txt"
new_file="/tmp/manual_new_$$.txt"

ls -1 "$SCRIPTS_DIR"/script_*.txt 2>/dev/null | sort > "$before_file" || true

if [[ "${1:-}" == "--input" && -n "${2:-}" ]]; then
  bash "$PIPELINE_DIR/run_manual_input_pipeline.sh" --input "$2"
elif [[ "${1:-}" == "--topic" && -n "${2:-}" ]]; then
  bash "$PIPELINE_DIR/run_manual_input_pipeline.sh" --topic "$2"
else
  echo "Usage: $0 --input /path/to/file.txt | --topic 'text'" >&2
  exit 1
fi

ls -1 "$SCRIPTS_DIR"/script_*.txt 2>/dev/null | sort > "$after_file" || true
comm -13 "$before_file" "$after_file" > "$new_file" || true

count=$(wc -l < "$new_file" | tr -d ' ')
echo "New scripts generated: $count"

if [[ "$count" -eq 0 ]]; then
  echo "No new scripts found; exiting."
  exit 1
fi

while IFS= read -r script; do
  [[ -z "$script" ]] && continue
  echo "Running full video+X pipeline for: $script"
  bash "$PIPELINE_DIR/run_pipeline.sh" --content-mode informational --skip-research --script-file "$script"
done < "$new_file"

echo "Manual input -> video -> X completed for $count script(s)."
