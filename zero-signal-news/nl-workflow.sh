#!/bin/bash
# Natural-language wrapper for Zero Signal workflow orchestration
# Usage:
#   ./nl-workflow.sh "start from elizabeth and run all"
#   ./nl-workflow.sh "pipeline only dry run"

set -euo pipefail

WORKFLOW_DIR="/Users/openclaw/.openclaw/workspace/zero-signal-news"
ORCH="$WORKFLOW_DIR/workflow-orchestrator.sh"

INPUT="${*:-}" 
L=$(echo "$INPUT" | tr '[:upper:]' '[:lower:]')

ENTRY="wendy"
DRY=""
ALL=""
SKIP=""

# Entry point intent parsing
if [[ "$L" =~ pipeline\ only|pipeline\-only|only\ pipeline|just\ pipeline ]]; then
  ENTRY="pipeline"
elif [[ "$L" =~ from\ tj|start\ at\ tj|start\ from\ tj|begin\ at\ tj ]]; then
  ENTRY="tj"
elif [[ "$L" =~ from\ lay|start\ at\ lay|start\ from\ lay|begin\ at\ lay ]]; then
  ENTRY="lay"
elif [[ "$L" =~ from\ elizabeth|start\ at\ elizabeth|start\ from\ elizabeth|begin\ at\ elizabeth|skip\ research ]]; then
  ENTRY="elizabeth"
elif [[ "$L" =~ from\ wendy|start\ at\ wendy|start\ from\ wendy|begin\ at\ wendy|full\ workflow|from\ start ]]; then
  ENTRY="wendy"
fi

# Flags
[[ "$L" =~ dry\ run|dry\-run|test\ run|simulation ]] && DRY="--dry-run"
[[ "$L" =~ run\ all|process\ all|all\ scripts|everything ]] && ALL="--all"
[[ "$L" =~ skip\ agents|no\ agents|pipeline\ direct ]] && SKIP="--skip-agents"

CMD=("$ORCH" "--entry-point" "$ENTRY")
[[ -n "$DRY" ]] && CMD+=("$DRY")
[[ -n "$ALL" ]] && CMD+=("$ALL")
[[ -n "$SKIP" ]] && CMD+=("$SKIP")

echo "[nl-workflow] input: $INPUT"
echo "[nl-workflow] resolved: ${CMD[*]}"
"${CMD[@]}"
