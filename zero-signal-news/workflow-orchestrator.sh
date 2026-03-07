#!/bin/bash
# Zero Signal News Workflow Orchestrator v3.1 (with Pipeline ID system)
# End-to-end: Wendy -> Elizabeth -> Lay -> TJ -> run_pipeline.sh

set -e

WORKFLOW_DIR="/Users/openclaw/.openclaw/workspace/zero-signal-news"
HEYGEN_PIPELINE="/Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/run_pipeline.sh"
PIPELINE_ID_GEN="$WORKFLOW_DIR/lib/pipeline-id.sh"
LOG_DIR="$WORKFLOW_DIR/logs"
SCRIPTS_PENDING="/Users/openclaw/.openclaw/workspace/scripts/pending"
SCRIPTS_APPROVED="/Users/openclaw/.openclaw/workspace/scripts/approved"
STATUS_FILE="$WORKFLOW_DIR/status.json"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
LOG_FILE="$LOG_DIR/zero-signal-news_${TIMESTAMP}.log"

mkdir -p "$LOG_DIR" "$SCRIPTS_PENDING" "$SCRIPTS_APPROVED" "$WORKFLOW_DIR/lib"

log() {
  echo "[$(date -Iseconds)] $1" | tee -a "$LOG_FILE"
}

# Clean up stale .processing files (older than 2 hours) before each run
find "$SCRIPTS_APPROVED" -name "*.processing" -type f -mmin +120 -exec sh -c 'mv "$1" "${1%.processing}"' _ {} \; 2>/dev/null || true
log "Cleaned stale processing locks"

# Generate Pipeline ID based on trigger source
PIPELINE_SOURCE="${PIPELINE_SOURCE:-cron}"
if [[ -f "$PIPELINE_ID_GEN" ]]; then
    PIPELINE_ID=$("$PIPELINE_ID_GEN" "$PIPELINE_SOURCE")
else
    PIPELINE_ID="${TIMESTAMP}-${PIPELINE_SOURCE}"
fi

write_status() {
  local stage="$1"
  local state="$2"
  local note="$3"
  cat > "$STATUS_FILE" <<EOF
{
  "workflow": "zero-signal-news",
  "run_id": "$TIMESTAMP",
  "stage": "$stage",
  "state": "$state",
  "note": "$note",
  "log_file": "$LOG_FILE",
  "updated_at": "$(date -Iseconds)"
}
EOF
}

notify_telegram() {
  local msg="$1"
  # Primary path: TJ notifies Carlos on Telegram.
  openclaw agent --agent "tj" -m "Telegram update to Carlos: $msg" --timeout 90 >/dev/null 2>&1 || true
  # Backup path: main agent sends/announces the same outcome.
  openclaw agent --agent "main" -m "Workflow notification (send to Carlos on Telegram): $msg" --timeout 90 >/dev/null 2>&1 || true
}

notify_jarvis() {
  local failure_point="$1"
  local error_message="$2"
  local attempt="$3"
  openclaw agent --agent "jarvis" -m "STRIKE 2 ESCALATION — Zero Signal workflow failure needs developer repair.

Pipeline ID: $PIPELINE_ID
Source: $PIPELINE_SOURCE
Failure Point: $failure_point
Attempt: $attempt/$MAX_RESUBMITS
Error Message: $error_message
Log File: $LOG_FILE

REQUIRED ACTION:
1. Check FAILURE_LOG.md for matching pattern
2. Diagnose root cause
3. Apply fix
4. Issue RESUME command: 'RESUME pipeline $PIPELINE_ID from stage $failure_point. Fix applied: [description].'
5. Log this failure in FAILURE_LOG.md
6. Report fix to Carlos via DM

The failing agent is waiting for your RESUME command to retry from this exact point." --timeout 240 >/dev/null 2>&1 || true
}

error() {
  echo "[$(date -Iseconds)] ERROR: $1" | tee -a "$LOG_FILE" >&2
  write_status "error" "failed" "$1"
  notify_telegram "❌ Zero Signal workflow failed. Run: $TIMESTAMP. Error: $1"
}

handle_failure_with_repair() {
  local failure_point="$1"
  local error_message="$2"
  local retries_done="$3"

  local next_try=$((retries_done + 1))
  notify_jarvis "$failure_point" "$error_message" "$next_try"

  if [ "$retries_done" -lt "$MAX_RESUBMITS" ]; then
    notify_telegram "⚠️ Failure at $failure_point. Auto-repair + resubmit attempt $next_try/$MAX_RESUBMITS starting now."
    return 0
  fi

  error "$failure_point failed after $MAX_RESUBMITS resubmits. We are not resubmitting this pipeline until we correct the problem. Last error: $error_message"
  return 1
}

run_agent_stage() {
  local agent_id="$1"
  local message="$2"
  local retries_done=0
  local handoff_to="$3"

  # Prepend Pipeline ID context to agent message
  local full_message="Pipeline ID: $PIPELINE_ID | Source: $PIPELINE_SOURCE | Entry: $ENTRY_POINT
HANDOFF PROTOCOL:
- Acknowledge receipt within 5 minutes via Telegram group chat
- Use structured handoff format with Pipeline ID
- If you cannot proceed, immediately flag failure (don't hang silently)
- Pass to: $handoff_to

$message"

  log "Triggering $agent_id..."
  write_status "$agent_id" "running" "Agent stage started"
  notify_telegram "▶️ Stage started: $agent_id | Pipeline: $PIPELINE_ID"

  while true; do
    if openclaw agent --agent "$agent_id" -m "$full_message" --timeout 240 2>&1 | tee -a "$LOG_FILE"; then
      write_status "$agent_id" "completed" "Agent stage completed"
      notify_telegram "✅ Stage complete: $agent_id | Pipeline: $PIPELINE_ID"
      return 0
    fi

    if ! handle_failure_with_repair "$agent_id stage" "openclaw agent returned non-zero" "$retries_done"; then
      return 1
    fi

    retries_done=$((retries_done + 1))
    log "Retrying $agent_id stage (attempt $retries_done/$MAX_RESUBMITS resubmits)..."
  done
}

wait_for_files() {
  local dir="$1"
  local pattern="$2"
  local timeout_sec="$3"
  local label="$4"
  local retries_done=0

  while true; do
    local elapsed=0
    while [ "$elapsed" -lt "$timeout_sec" ]; do
      # Accept both .md and .txt formats
      if compgen -G "$dir/*.md" > /dev/null 2>&1 || compgen -G "$dir/*.txt" > /dev/null 2>&1; then
        log "$label detected in $dir"
        return 0
      fi
      sleep 10
      elapsed=$((elapsed + 10))
    done

    if ! handle_failure_with_repair "wait_for_files:$label" "Timed out waiting for $label in $dir" "$retries_done"; then
      return 1
    fi

    retries_done=$((retries_done + 1))
    log "Retrying wait for $label (attempt $retries_done/$MAX_RESUBMITS resubmits)..."
  done
}

DRY_RUN=false
VERBOSE=false
PROCESS_ALL=false
SKIP_AGENTS=false
ENTRY_POINT="wendy"  # wendy|elizabeth|lay|tj|pipeline
MAX_RESUBMITS=2

stage_num() {
  case "$1" in
    wendy) echo 1 ;;
    elizabeth) echo 2 ;;
    lay) echo 3 ;;
    tj) echo 4 ;;
    pipeline) echo 5 ;;
    *) echo 1 ;;
  esac
}

while [[ $# -gt 0 ]]; do
  case $1 in
    --dry-run)
      DRY_RUN=true
      shift
      ;;
    --verbose)
      VERBOSE=true
      shift
      ;;
    --all)
      PROCESS_ALL=true
      shift
      ;;
    --skip-agents)
      SKIP_AGENTS=true
      shift
      ;;
    --entry-point)
      ENTRY_POINT="$2"
      shift 2
      ;;
    *)
      shift
      ;;
  esac
done

if [[ ! "$ENTRY_POINT" =~ ^(wendy|elizabeth|lay|tj|pipeline)$ ]]; then
  echo "Invalid --entry-point: $ENTRY_POINT (use wendy|elizabeth|lay|tj|pipeline)" >&2
  exit 1
fi

log "=== Zero Signal News Workflow Started ==="
log "Pipeline ID: $PIPELINE_ID"
log "Dry Run: $DRY_RUN | Verbose: $VERBOSE | All: $PROCESS_ALL | Skip Agents: $SKIP_AGENTS | Entry: $ENTRY_POINT"
notify_telegram "🚀 Zero Signal workflow started. Pipeline ID: $PIPELINE_ID | Entry: $ENTRY_POINT"
write_status "startup" "running" "Pipeline $PIPELINE_ID initialized"

if [[ ! -f "$HEYGEN_PIPELINE" ]]; then
  error "Pipeline script not found: $HEYGEN_PIPELINE"
  exit 1
fi

# Upstream team stages (supports flexible entry points)
if [ "$SKIP_AGENTS" = false ]; then
  ENTRY_NUM=$(stage_num "$ENTRY_POINT")

  # Stage 1: Wendy
  if [ "$ENTRY_NUM" -le 1 ]; then
    run_agent_stage "wendy" "Zero Signal News Stage 1 (Research): produce top 5 stories and handoff top 3 to Elizabeth now. ENFORCE COVERAGE MIX RULE: top 3 must include exactly one AI/Tech story, one Markets/Business story, and one Politics/Geopolitics/Policy story (when credible candidates exist). If one lane has no credible candidate, explicitly note the gap and substitute the strongest remaining lane once. Continue workflow to the next owner unless explicitly told to stop." "Elizabeth"
  else
    log "Skipping Wendy due to entry point: $ENTRY_POINT"
  fi

  # Stage 2: Elizabeth
  if [ "$ENTRY_NUM" -le 2 ]; then
    run_agent_stage "elizabeth" "Zero Signal News Stage 2 (Writing): write 3 scripts with a hard max of 500 words each as .txt files into /Users/openclaw/.openclaw/workspace/scripts/pending and handoff to Lay. Continue workflow to the next owner unless explicitly told to stop." "Lay"
    wait_for_files "$SCRIPTS_PENDING" "scripts" 180 "pending scripts"
  else
    log "Skipping Elizabeth due to entry point: $ENTRY_POINT"
  fi

  # Stage 3: Lay
  if [ "$ENTRY_NUM" -le 3 ]; then
    run_agent_stage "lay" "Zero Signal News Stage 3 (Marketing QA): Use exec to list files in /Users/openclaw/.openclaw/workspace/scripts/pending. Review each script. For approved scripts, use exec to MOVE (not copy) them to /Users/openclaw/.openclaw/workspace/scripts/approved. CRITICAL: Remove .processing extension if present. Then handoff to TJ. Continue workflow to the next owner unless explicitly told to stop." "TJ"
    wait_for_files "$SCRIPTS_APPROVED" "approved" 180 "approved scripts"
  else
    log "Skipping Lay due to entry point: $ENTRY_POINT"
  fi

  # Stage 4: TJ
  if [ "$ENTRY_NUM" -le 4 ]; then
    run_agent_stage "tj" "Zero Signal News Stage 4 (Compliance): perform final compliance check on approved scripts and mark ready for video pipeline run now. Continue workflow to pipeline unless explicitly told to stop." "Video Pipeline"
  else
    log "Skipping TJ due to entry point: $ENTRY_POINT"
  fi
else
  log "Skipping upstream agents by request."
fi

if ! (compgen -G "$SCRIPTS_APPROVED/*.md" > /dev/null 2>&1 || compgen -G "$SCRIPTS_APPROVED/*.txt" > /dev/null 2>&1); then
  error "No approved scripts found in $SCRIPTS_APPROVED after upstream stages."
  exit 1
fi

# Video automation stage
PIPELINE_ARGS=""
if [ "$DRY_RUN" = true ]; then
  PIPELINE_ARGS="$PIPELINE_ARGS --dry-run"
fi
if [ "$PROCESS_ALL" = true ]; then
  PIPELINE_ARGS="$PIPELINE_ARGS --all"
fi

log "Triggering video production pipeline..."
write_status "video_pipeline" "running" "HeyGen/X pipeline started"
notify_telegram "🎬 Video pipeline started. Pipeline ID: $PIPELINE_ID"
PIPELINE_ARGS="$PIPELINE_ARGS --all"

pipeline_retries=0
while true; do
  if PIPELINE_ID="$PIPELINE_ID" PIPELINE_SOURCE="$PIPELINE_SOURCE" bash "$HEYGEN_PIPELINE" $PIPELINE_ARGS 2>&1 | tee -a "$LOG_FILE"; then
    break
  fi

  if ! handle_failure_with_repair "video_pipeline" "HeyGen/X pipeline command failed" "$pipeline_retries"; then
    exit 1
  fi

  pipeline_retries=$((pipeline_retries + 1))
  log "Retrying video pipeline (attempt $pipeline_retries/$MAX_RESUBMITS resubmits)..."
done

log "=== Zero Signal News Workflow Complete ==="
log "Pipeline ID: $PIPELINE_ID"
log "Full logs: $LOG_FILE"
write_status "complete" "completed" "Pipeline $PIPELINE_ID completed successfully"
notify_telegram "✅ Zero Signal workflow complete. Pipeline ID: $PIPELINE_ID | Posted outputs should be on X."
