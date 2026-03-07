#!/usr/bin/env bash
# ═══════════════════════════════════════════════════════════════
# pipeline_master.sh — Cascading Pipeline Orchestrator
# Version: 1.0
# Created: 2026-03-02
# ═══════════════════════════════════════════════════════════════
#
# AUTO-CASCADE: Each step triggers the next automatically.
# ENTRY POINTS: Start at any stage (research/script/video/post).
#
# Location: /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/pipeline_master.sh
#
# Usage:
#   ./pipeline_master.sh --start-at research [--topic "custom"]
#   ./pipeline_master.sh --start-at script [--product openclaw-guide | --script-file path]
#   ./pipeline_master.sh --start-at video --script-file path/to/script.txt
#   ./pipeline_master.sh --start-at post --video-id <id>
#
# Trigger Words (for Carlos):
#   "research and generate" → --start-at research
#   "generate video from script" → --start-at script --script-file <path>
#   "make video from this" → --start-at video --script-file <path>
#   "post this video" → --start-at post --video-id <id>
#
# ═══════════════════════════════════════════════════════════════

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE="/Users/openclaw/.openclaw/workspace"
SCRIPTS_DIR="${WORKSPACE}/scripts"
VIDEO_DIR="${WORKSPACE}/video_library"
LOG_DIR="${WORKSPACE}/logs"
PIPELINE_LOG="${LOG_DIR}/pipeline.log"

# Python scripts
RESEARCH="${SCRIPT_DIR}/research_topics.py"
SCRIPT_WRITER="${SCRIPT_DIR}/run_script_writer.py"
VIDEO_GEN="${SCRIPT_DIR}/generate_video.py"
VIDEO_AGENT="${SCRIPT_DIR}/video_agent.py"
POLL="${SCRIPT_DIR}/poll_video.py"
DOWNLOAD="${SCRIPT_DIR}/download_video.py"
POST_X="${SCRIPT_DIR}/post_to_x.py"

# HeyGen config
AVATAR_ROLODEX=(
fb9b67a013ea4017b71279eb11e949d1
)
VOICE_ID="0f9d28d96367499192de60df46eec019"
WIDTH=720
HEIGHT=1280

# Parse args
START_AT="research"
TOPIC=""
PRODUCT="openclaw-guide"
SCRIPT_FILE=""
VIDEO_ID=""
SKIP_POST=false

while [[ $# -gt 0 ]]; do
  case $1 in
    --start-at) START_AT="$2"; shift 2 ;;
    --topic) TOPIC="$2"; shift 2 ;;
    --product) PRODUCT="$2"; shift 2 ;;
    --script-file) SCRIPT_FILE="$2"; shift 2 ;;
    --video-id) VIDEO_ID="$2"; shift 2 ;;
    --skip-post) SKIP_POST=true; shift ;;
    *) echo "Unknown option: $1"; exit 1 ;;
  esac
done

log() {
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$PIPELINE_LOG"
}

# ═══════════════════════════════════════════════════════════════
# STAGE 1: RESEARCH
# ═══════════════════════════════════════════════════════════════

run_research() {
  log "--- STAGE 1: RESEARCH ---"
  
  if [[ -n "$TOPIC" ]]; then
    log "Custom topic provided, skipping research: $TOPIC"
    SCRIPT_FILE=$(python3 "$SCRIPT_WRITER" --topic "$TOPIC" | jq -r '.script_file // empty')
  else
    log "Running research: reddit,x"
    python3 "$RESEARCH" --sources reddit,x --limit 3 | tee -a "$PIPELINE_LOG"
    
    # Get newest script from queue
    SCRIPT_FILE=$(ls -t "$SCRIPTS_DIR"/script_*.txt 2>/dev/null | head -n1)
  fi
  
  if [[ -z "$SCRIPT_FILE" || ! -f "$SCRIPT_FILE" ]]; then
    log "ERROR: No script generated"
    exit 1
  fi
  
  log "Script ready: $SCRIPT_FILE"
  START_AT="script"  # Cascade to next stage
}

# ═══════════════════════════════════════════════════════════════
# STAGE 2: SCRIPT GENERATION
# ═══════════════════════════════════════════════════════════════

run_script() {
  log "--- STAGE 2: SCRIPT GENERATION ---"
  
  if [[ -z "$SCRIPT_FILE" ]]; then
    log "Generating script: product=$PRODUCT"
    SCRIPT_FILE=$(python3 "$SCRIPT_WRITER" --product "$PRODUCT" | jq -r '.script_file // empty')
  fi
  
  if [[ -z "$SCRIPT_FILE" || ! -f "$SCRIPT_FILE" ]]; then
    log "ERROR: Script file not found: $SCRIPT_FILE"
    exit 1
  fi
  
  log "Script validated: $SCRIPT_FILE"
  START_AT="video"  # Cascade to next stage
}

# ═══════════════════════════════════════════════════════════════
# STAGE 3: VIDEO GENERATION
# ═══════════════════════════════════════════════════════════════

run_video() {
  log "--- STAGE 3: VIDEO GENERATION ---"
  
  if [[ -z "$SCRIPT_FILE" || ! -f "$SCRIPT_FILE" ]]; then
    log "ERROR: No script file provided for video generation"
    exit 1
  fi
  
  # Select random avatar
  AVATAR_ID="${AVATAR_ROLODEX[$RANDOM % ${#AVATAR_ROLODEX[@]}]}"
  log "Avatar: $AVATAR_ID | Video Agent mode | portrait 45s"
  
  # Submit to HeyGen Video Agent with strict scene/B-roll prompt builder
  RESULT=$(python3 "$VIDEO_AGENT" \
    --avatar-id "$AVATAR_ID" \
    --script-file "$SCRIPT_FILE" \
    --orientation portrait \
    --duration-sec 45)
  
  VIDEO_ID=$(echo "$RESULT" | jq -r '.video_id // empty')
  
  if [[ -z "$VIDEO_ID" ]]; then
    log "ERROR: Video generation failed"
    echo "$RESULT" | tee -a "$PIPELINE_LOG"
    exit 1
  fi
  
  log "Submitted! video_id: $VIDEO_ID"
  
  # Poll for completion
  log "Polling for completion (120s intervals, 35min timeout)..."
  POLL_RESULT=$(python3 "$POLL" --video-id "$VIDEO_ID" --interval 120 --timeout 2100)
  
  VIDEO_URL=$(echo "$POLL_RESULT" | jq -r '.video_url // empty')
  
  if [[ -z "$VIDEO_URL" ]]; then
    log "ERROR: Polling failed or timeout"
    echo "$POLL_RESULT" | tee -a "$PIPELINE_LOG"
    exit 1
  fi
  
  log "Video ready! Downloading..."
  
  # Download video
  DOWNLOAD_RESULT=$(python3 "$DOWNLOAD" --video-id "$VIDEO_ID" --url "$VIDEO_URL" --output-dir "$VIDEO_DIR")
  
  VIDEO_FILE=$(echo "$DOWNLOAD_RESULT" | jq -r '.file_path // empty')
  
  if [[ -z "$VIDEO_FILE" || ! -f "$VIDEO_FILE" ]]; then
    log "ERROR: Download failed"
    echo "$DOWNLOAD_RESULT" | tee -a "$PIPELINE_LOG"
    exit 1
  fi
  
  log "Downloaded: $(basename "$VIDEO_FILE")"
  START_AT="post"  # Cascade to next stage
}

# ═══════════════════════════════════════════════════════════════
# STAGE 4: POST TO X
# ═══════════════════════════════════════════════════════════════

run_post() {
  log "--- STAGE 4: POST TO X ---"
  
  if $SKIP_POST; then
    log "Skipping X post (--skip-post flag)"
    exit 0
  fi
  
  if [[ -z "$VIDEO_ID" ]]; then
    log "Finding oldest unposted video..."
    VIDEO_ID=$(ls -t "$VIDEO_DIR"/*.json 2>/dev/null | head -n1 | xargs -I{} jq -r 'select(.posted != true) | .video_id // empty' {} | head -n1)
  fi
  
  if [[ -z "$VIDEO_ID" ]]; then
    log "No video to post (specify --video-id or ensure video exists)"
    exit 1
  fi
  
  log "Posting video_id: $VIDEO_ID"
  python3 "$POST_X" --video-id "$VIDEO_ID" | tee -a "$PIPELINE_LOG"
  
  log "Posted to X successfully!"
}

# ═══════════════════════════════════════════════════════════════
# ORCHESTRATOR
# ═══════════════════════════════════════════════════════════════

log ""
log "==========================================="
log "  CASCADE PIPELINE — Start: $START_AT"
log "==========================================="

case "$START_AT" in
  research)
    run_research
    run_script
    run_video
    run_post
    ;;
  script)
    run_script
    run_video
    run_post
    ;;
  video)
    run_video
    run_post
    ;;
  post)
    run_post
    ;;
  *)
    log "ERROR: Invalid --start-at value: $START_AT"
    log "Valid: research, script, video, post"
    exit 1
    ;;
esac

log ""
log "==========================================="
log "  CASCADE COMPLETE"
log "==========================================="
