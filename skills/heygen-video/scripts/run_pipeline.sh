#!/usr/bin/env bash
# ═══════════════════════════════════════════════════════════════
# run_pipeline.sh — Zero Signal Video Pipeline
# Version: 4.0
# Updated: 2026-03-05
# Changelog:
#   1.0–3.0 — See previous versions
#   4.0 — Architectural refactor:
#         • Script writing REMOVED — Elizabeth agent owns this
#         • Research REMOVED — Wendy agent owns this
#         • All HeyGen config pulled from pipeline-config.json (not hardcoded)
#         • Avatar rotation: sequential with file-based index tracking
#         • This script only handles video production (Steps 3-8)
#         • Expects approved scripts in /scripts/approved/
# ═══════════════════════════════════════════════════════════════
#
#   ╔═══════════════════════════════════════╗
#   ║         Z E R O   S I G N A L        ║
#   ║     Video Production Pipeline v4.0   ║
#   ╚═══════════════════════════════════════╝
#
# This script is the AUTOMATION layer only. It picks up approved
# scripts and turns them into posted videos. The agent team
# (Wendy → Elizabeth → Lay → TJ) handles everything upstream.
#
# What this script does:
#   1. Pick up approved script from /scripts/approved/
#   2. Load HeyGen config from pipeline-config.json (avatars, voice, dimensions)
#   3. Get next avatar in sequential rotation
#   4. Submit to HeyGen
#   5. Poll every 2 min until video is ready (35 min timeout)
#   6. Download MP4 with validation + retry (3 attempts, fresh URLs)
#   7. Write sidecar .json metadata
#   8. Post to X (Twitter) via post_to_x.py
#   9. Archive script to processed/
#   10. Log everything
#
# What this script does NOT do (agents handle these):
#   - Research (Wendy)
#   - Script writing (Elizabeth)
#   - Marketing QA (Lay)
#   - Compliance check (TJ)
#
# Usage:
#   bash run_pipeline.sh                        # process next approved script
#   bash run_pipeline.sh --script /path/to.md   # process specific script
#   bash run_pipeline.sh --skip-post            # skip X posting
#   bash run_pipeline.sh --dry-run              # preview only, no API calls
#   bash run_pipeline.sh --all                  # process ALL approved scripts
#
# ═══════════════════════════════════════════════════════════════

set -euo pipefail

# ─────────────────────────────────────────────
# PATHS — macOS OpenClaw (absolute, no guessing)
# ─────────────────────────────────────────────

OPENCLAW_ROOT="/Users/openclaw/.openclaw"
OPENCLAW_CONFIG="${OPENCLAW_ROOT}/openclaw.json"
WORKSPACE="${OPENCLAW_ROOT}/workspace"
SCRIPTS_APPROVED="${WORKSPACE}/scripts/approved"
SCRIPTS_PROCESSED="${WORKSPACE}/scripts/processed"
VIDEO_DIR="${WORKSPACE}/video_library"
LOG_DIR="${WORKSPACE}/logs"
PIPELINE_LOG="${LOG_DIR}/pipeline.log"
SKILLS_DIR="${WORKSPACE}/skills/heygen-video/scripts"
PIPELINE_CONFIG="${WORKSPACE}/pipeline-config.json"

# Python scripts (automation only — no script writer)
VIDEO_AGENT="${SKILLS_DIR}/video_agent.py"
GENERATE_VIDEO="${SKILLS_DIR}/generate_video.py"
POLL_VIDEO="${SKILLS_DIR}/poll_video.py"
POST_TO_X="${SKILLS_DIR}/post_to_x.py"

# ─────────────────────────────────────────────
# DEFAULTS
# ─────────────────────────────────────────────

SPECIFIC_SCRIPT=""
SKIP_POST=false
DRY_RUN=false
PROCESS_ALL=false

# ─────────────────────────────────────────────
# PARSE ARGS
# ─────────────────────────────────────────────

while [[ $# -gt 0 ]]; do
    case "$1" in
        --script)     SPECIFIC_SCRIPT="$2"; shift 2 ;;
        --skip-post)  SKIP_POST=true; shift ;;
        --dry-run)    DRY_RUN=true; shift ;;
        --all)        PROCESS_ALL=true; shift ;;
        --content-mode)
            # Accepted but ignored — agents handle content mode now
            shift 2 ;;
        --help|-h)
            head -45 "$0" | tail -40
            exit 0
            ;;
        *)
            echo "Unknown option: $1"; exit 1
            ;;
    esac
done

# ─────────────────────────────────────────────
# SETUP DIRECTORIES
# ─────────────────────────────────────────────

mkdir -p "$SCRIPTS_APPROVED" "$SCRIPTS_PROCESSED" "$VIDEO_DIR" "$LOG_DIR"

# ─────────────────────────────────────────────
# LOGGING
# ─────────────────────────────────────────────

log() {
    local msg="[$(date '+%Y-%m-%d %H:%M:%S')] $1"
    echo "$msg" | tee -a "$PIPELINE_LOG"
}

log_error() {
    local msg="[$(date '+%Y-%m-%d %H:%M:%S')] ERROR: $1"
    echo "$msg" | tee -a "$PIPELINE_LOG" >&2
}

# ─────────────────────────────────────────────
# TELEGRAM (optional)
# ─────────────────────────────────────────────

notify() {
    local message="$1"
    local pipeline_tag="${PIPELINE_ID:-}"
    local tagged_message="$message"
    if [[ -n "$pipeline_tag" ]]; then
        tagged_message="[Pipeline ${pipeline_tag}] ${message}"
    fi

    # Path 1: Always try OpenClaw agent relay (works even when Telegram env vars are absent)
    if command -v openclaw >/dev/null 2>&1; then
        openclaw agent --agent main --message "ALERT: ${tagged_message}" --timeout 90 >/dev/null 2>&1 || true
    fi

    # Path 2: Direct Telegram fallback
    local bot_token="${TELEGRAM_BOT_TOKEN:-}"
    local chat_id="${TELEGRAM_CHAT_ID:-${TELEGRAM_ALERT_CHAT_ID:-2017363986}}"

    # If token isn't in env, attempt to read rasco bot token from openclaw.json
    if [[ -z "$bot_token" && -f "$OPENCLAW_CONFIG" ]]; then
        bot_token=$(python3 - << PYEOF
import json
try:
    with open('${OPENCLAW_CONFIG}') as f:
        cfg = json.load(f)
    print(cfg.get('channels', {}).get('telegram', {}).get('accounts', {}).get('rasco', {}).get('botToken', ''))
except Exception:
    print('')
PYEOF
)
    fi

    if [[ -n "$bot_token" && -n "$chat_id" ]]; then
        curl -s -X POST "https://api.telegram.org/bot${bot_token}/sendMessage" \
            -d "chat_id=${chat_id}" \
            -d "text=${tagged_message}" \
            > /dev/null 2>&1 || true
    fi
}

# ─────────────────────────────────────────────
# LOAD ALL CONFIG
# API keys from openclaw.json
# HeyGen config from pipeline-config.json
# ─────────────────────────────────────────────

load_config() {
    if [[ ! -f "$OPENCLAW_CONFIG" ]]; then
        log_error "openclaw.json not found at $OPENCLAW_CONFIG"
        return 1
    fi

    if [[ ! -f "$PIPELINE_CONFIG" ]]; then
        log_error "pipeline-config.json not found at $PIPELINE_CONFIG"
        log_error "This file holds HeyGen avatar/voice/dimension config."
        log_error "Expected location: ${PIPELINE_CONFIG}"
        return 1
    fi

    eval "$(python3 << PYEOF
import json, sys

# API keys from openclaw.json
with open('${OPENCLAW_CONFIG}') as f:
    oc = json.load(f)

heygen_key = oc.get('env', {}).get('HEYGEN_API_KEY', '')
openrouter_key = oc.get('env', {}).get('OPENROUTER_API_KEY', '')

# HeyGen config from pipeline-config.json
with open('${PIPELINE_CONFIG}') as f:
    pc = json.load(f)

hg = pc.get('heygen', {})
avatars = hg.get('avatars', [])
voice = hg.get('voice', '')
dims = hg.get('dimensions', {})
width = dims.get('width', 720)
height = dims.get('height', 1280)
rotation_mode = hg.get('rotation', 'sequential')
rotation_file = hg.get('rotationIndexFile', '/Users/openclaw/.openclaw/workspace/video_library/.avatar_rotation_index')
poll_cfg = hg.get('polling', {})
poll_interval = poll_cfg.get('intervalSeconds', 120)
poll_timeout = poll_cfg.get('timeoutSeconds', 2100)
download_retries = hg.get('downloadRetries', 3)
min_file_size = hg.get('minFileSize', 50000)
post_cfg = hg.get('postprocess', {})
remove_outro_seconds = float(post_cfg.get('removeOutroSeconds', 2.2))

errors = []
if not heygen_key:
    errors.append('HEYGEN_API_KEY not found in openclaw.json env block')
if not avatars:
    errors.append('No avatars found in pipeline-config.json heygen.avatars')
if not voice:
    errors.append('No voice found in pipeline-config.json heygen.voice')

if errors:
    for e in errors:
        print(f'echo "CONFIG ERROR: {e}" >&2')
    print('return 1')
    sys.exit(0)

avatar_str = ' '.join(f'"{a}"' for a in avatars)
print(f'HEYGEN_API_KEY="{heygen_key}"')
print(f'export HEYGEN_API_KEY')
print(f'OPENROUTER_API_KEY="{openrouter_key}"')
print(f'export OPENROUTER_API_KEY')
print(f'AVATAR_LOOKS=({avatar_str})')
print(f'VOICE_ID="{voice}"')
print(f'WIDTH={width}')
print(f'HEIGHT={height}')
print(f'ROTATION_MODE="{rotation_mode}"')
print(f'ROTATION_FILE="{rotation_file}"')
print(f'POLL_INTERVAL={poll_interval}')
print(f'POLL_TIMEOUT={poll_timeout}')
print(f'DOWNLOAD_RETRIES={download_retries}')
print(f'MIN_FILE_SIZE={min_file_size}')
print(f'REMOVE_OUTRO_SECONDS={remove_outro_seconds}')
PYEOF
    )" || return 1

    log "Config loaded:"
    log "  API keys: openclaw.json"
    log "  HeyGen config: pipeline-config.json"
    log "  Avatars: ${#AVATAR_LOOKS[@]}"
    log "  Voice: $VOICE_ID"
    log "  Dimensions: ${WIDTH}x${HEIGHT}"
    log "  Poll: every ${POLL_INTERVAL}s, timeout ${POLL_TIMEOUT}s"
    log "  Post-process: trim final ${REMOVE_OUTRO_SECONDS}s"
}

# ─────────────────────────────────────────────
# AVATAR ROTATION — sequential with file tracking
# ─────────────────────────────────────────────

get_next_avatar() {
    local rotation_dir
    rotation_dir=$(dirname "$ROTATION_FILE")
    mkdir -p "$rotation_dir"

    local last_index=-1
    if [[ -f "$ROTATION_FILE" ]]; then
        last_index=$(cat "$ROTATION_FILE" 2>/dev/null || echo "-1")
        if ! [[ "$last_index" =~ ^-?[0-9]+$ ]]; then
            last_index=-1
        fi
    fi

    local total=${#AVATAR_LOOKS[@]}
    local next_index=$(( (last_index + 1) % total ))

    AVATAR_ID="${AVATAR_LOOKS[$next_index]}"

    echo "$next_index" > "$ROTATION_FILE"

    log "Avatar rotation: index $next_index of $total → ${AVATAR_ID:0:12}..."
}

# ─────────────────────────────────────────────
# FIND APPROVED SCRIPT
# ─────────────────────────────────────────────

find_script() {
    if [[ -n "$SPECIFIC_SCRIPT" ]]; then
        if [[ -f "$SPECIFIC_SCRIPT" ]]; then
            CURRENT_SCRIPT_FILE="$SPECIFIC_SCRIPT"
            log "Using specified script: $SPECIFIC_SCRIPT"
            return 0
        else
            log_error "Specified script not found: $SPECIFIC_SCRIPT"
            return 1
        fi
    fi

    # Find oldest approved script (FIFO) - accept both .md and .txt
    CURRENT_SCRIPT_FILE=$(ls -t "$SCRIPTS_APPROVED"/*.md "$SCRIPTS_APPROVED"/*.txt 2>/dev/null | tail -1) || true

    if [[ -z "$CURRENT_SCRIPT_FILE" ]]; then
        log "No approved scripts found in $SCRIPTS_APPROVED"
        log "Waiting for agent team (Wendy → Elizabeth → Lay → TJ) to produce approved scripts."
        return 1
    fi

    log "Found approved script: $(basename "$CURRENT_SCRIPT_FILE")"
}

# ─────────────────────────────────────────────
# EXTRACT SCRIPT TEXT (strip metadata headers)
# ─────────────────────────────────────────────

extract_script_text() {
    log "--- Extracting script text ---"

    CURRENT_SCRIPT_TEXT=$(python3 << PYEOF
import re

with open('${CURRENT_SCRIPT_FILE}') as f:
    content = f.read()

# Try to extract just the SCRIPT section if metadata format is used
script_match = re.search(r'SCRIPT\s*[-=]+\s*\n(.*?)(?:\n\s*[-=]+|$)', content, re.DOTALL)
if script_match:
    text = script_match.group(1).strip()
else:
    # Strip any YAML-style front matter
    text = re.sub(r'^---.*?---\s*', '', content, flags=re.DOTALL).strip()

# Remove section markers like [HOOK], [CONTEXT], etc. and colon-prefixed labels
text = re.sub(r'\[(?:HOOK|CONTEXT|IMPACT|CTA)[^\]]*\]\s*', '', text)
text = re.sub(r'^(Hook|Context|Impact|CTA|Notes|Note)[:\-]\s*', '', text, flags=re.IGNORECASE | re.MULTILINE)

# Clean up extra whitespace
text = re.sub(r'\n{3,}', '\n\n', text).strip()

print(text)
PYEOF
    )

    # Always append standard end-of-video CTA.
    STANDARD_CTA="If you like this kind of update and want more, hit like, subscribe, and turn on notifications so you don’t miss the next one. I’ll keep you posted with the latest. See you in the next video."
    if [[ "$CURRENT_SCRIPT_TEXT" != *"hit like, subscribe, and turn on notifications"* ]]; then
        CURRENT_SCRIPT_TEXT="${CURRENT_SCRIPT_TEXT}

${STANDARD_CTA}"
    fi

    if [[ -z "$CURRENT_SCRIPT_TEXT" ]]; then
        log_error "Could not extract script text from $(basename "$CURRENT_SCRIPT_FILE")"
        return 1
    fi

    local word_count
    word_count=$(echo "$CURRENT_SCRIPT_TEXT" | wc -w | tr -d ' ')

    # Hard guardrail: cap script to first 500 words to prevent overlong renders.
    if [[ "$word_count" -gt 500 ]]; then
        log "WARNING: Script is ${word_count} words; truncating to 500 words."
        CURRENT_SCRIPT_TEXT=$(python3 - "$CURRENT_SCRIPT_TEXT" << 'PYEOF'
import re, sys
text = sys.argv[1]
words = re.findall(r'\S+', text)
print(' '.join(words[:500]))
PYEOF
)
        word_count=500
    fi

    log "Script text: ${word_count} words"

    # Dynamic duration with narration buffer: derive from word count, then pad.
    # Base speaking speed assumes ~145 wpm, then +30% buffer for pauses/B-roll transitions.
    base_duration_sec=$(( (word_count * 60 + 144) / 145 ))
    buffer_sec=$(( (base_duration_sec * 30 + 99) / 100 ))
    CURRENT_DURATION_SEC=$(( base_duration_sec + buffer_sec ))

    # Safety floor for very short scripts (avoid ultra-short renders).
    if [[ "$CURRENT_DURATION_SEC" -lt 30 ]]; then
        CURRENT_DURATION_SEC=30
    fi

    log "Estimated duration: ${CURRENT_DURATION_SEC}s (base ${base_duration_sec}s + ${buffer_sec}s buffer)"

    if [[ "$word_count" -gt 1000 ]]; then
        log "WARNING: Script is ${word_count} words (>1000). Payload/quality risk increases at extreme lengths."
    fi
}

# ─────────────────────────────────────────────
# STEP 1: LOCK SCRIPT
# ─────────────────────────────────────────────

step_lock_script() {
    log "--- STEP 1: Lock Script ---"

    local locked="${CURRENT_SCRIPT_FILE}.processing"
    mv "$CURRENT_SCRIPT_FILE" "$locked"
    CURRENT_LOCKED_FILE="$locked"

    log "Locked: $(basename "$CURRENT_SCRIPT_FILE") → .processing"
}

# ─────────────────────────────────────────────
# STEP 2: SUBMIT TO HEYGEN
# ─────────────────────────────────────────────

step_submit_heygen() {
    log "--- STEP 2: Submit to HeyGen (Video Agent with B-roll) ---"
    log "Avatar: $AVATAR_ID | Voice: $VOICE_ID | ${WIDTH}x${HEIGHT} | Duration: ${CURRENT_DURATION_SEC}s"

    local output
    output=$(HEYGEN_API_KEY="$HEYGEN_API_KEY" python3 "$VIDEO_AGENT" \
        --script "$CURRENT_SCRIPT_TEXT" \
        --avatar-id "$AVATAR_ID" \
        --orientation portrait \
        --duration-sec "$CURRENT_DURATION_SEC" \
        2>>"$PIPELINE_LOG")

    if [[ $? -ne 0 ]]; then
        log_error "HeyGen submission failed"
        log "Raw output: $output"
        return 1
    fi

    CURRENT_VIDEO_ID=$(echo "$output" | grep -oE '[a-f0-9]{32}' | head -1)
    if [[ -z "$CURRENT_VIDEO_ID" ]]; then
        CURRENT_VIDEO_ID=$(echo "$output" | grep -oE '[a-f0-9-]{36}' | head -1)
    fi

    if [[ -z "$CURRENT_VIDEO_ID" ]]; then
        log_error "Could not extract video_id"
        log "Raw output: $output"
        return 1
    fi

    log "Submitted! video_id: $CURRENT_VIDEO_ID"
}

# ─────────────────────────────────────────────
# STEP 3: POLL UNTIL READY
# ─────────────────────────────────────────────

step_poll() {
    log "--- STEP 3: Poll for Completion ---"
    log "Checking every ${POLL_INTERVAL}s (timeout: ${POLL_TIMEOUT}s / ~$((POLL_TIMEOUT / 60))min)"

    local elapsed=0

    while [[ $elapsed -lt $POLL_TIMEOUT ]]; do

        local result
        result=$(HEYGEN_API_KEY="$HEYGEN_API_KEY" \
            POLL_VIDEO_ID="$CURRENT_VIDEO_ID" \
            POLL_SCRIPT="$POLL_VIDEO" \
            python3 << 'POLLEOF'
import os, sys, json, subprocess, re

video_id = os.environ["POLL_VIDEO_ID"]
poll_script = os.environ["POLL_SCRIPT"]
api_key = os.environ.get("HEYGEN_API_KEY", "")

env = {**os.environ, "HEYGEN_API_KEY": api_key}
proc = subprocess.run(
    ["python3", poll_script, "--video-id", video_id],
    capture_output=True, text=True, env=env
)
output = proc.stdout + proc.stderr

for line in output.split("\n"):
    line = line.strip()
    if line.startswith("{"):
        try:
            data = json.loads(line)
            vid_data = data.get("data", data)
            status = vid_data.get("status", "")
            url = vid_data.get("video_url", "")
            if status == "completed" and url:
                print(f"COMPLETED|{url}")
                sys.exit(0)
            elif status == "failed":
                print(f"FAILED|{vid_data.get('error', 'unknown')}")
                sys.exit(1)
            else:
                print(f"PENDING|{status}")
                sys.exit(2)
        except json.JSONDecodeError:
            pass

urls = re.findall(r'https?://[^\s"]+\.mp4[^\s"]*', output)
if urls:
    print(f"COMPLETED|{urls[0]}")
    sys.exit(0)

print("PENDING|unknown")
sys.exit(2)
POLLEOF
        ) 2>>"$PIPELINE_LOG"

        local exit_code=$?
        local status_type="${result%%|*}"
        local status_value="${result#*|}"

        if [[ $exit_code -eq 0 && "$status_type" == "COMPLETED" ]]; then
            CURRENT_DOWNLOAD_URL="$status_value"
            log "Video ready! URL obtained (${#CURRENT_DOWNLOAD_URL} chars)"
            return 0
        elif [[ $exit_code -eq 1 || "$status_type" == "FAILED" ]]; then
            log_error "HeyGen reported failure: $status_value"
            return 1
        fi

        elapsed=$((elapsed + POLL_INTERVAL))
        local mins_left=$(( (POLL_TIMEOUT - elapsed) / 60 ))
        log "Still rendering... (${elapsed}s elapsed, ~${mins_left}min remaining)"
        sleep "$POLL_INTERVAL"
    done

    log_error "Timed out after ${POLL_TIMEOUT}s"
    return 1
}

# ─────────────────────────────────────────────
# STEP 4: DOWNLOAD VIDEO (hardened)
# ─────────────────────────────────────────────

step_download() {
    log "--- STEP 4: Download Video ---"

    local timestamp
    timestamp=$(date +"%Y%m%d_%H%M%S")
    local filename="video_${timestamp}_${CURRENT_VIDEO_ID:0:8}.mp4"
    CURRENT_VIDEO_PATH="${VIDEO_DIR}/${filename}"

    local download_result
    download_result=$(DL_VIDEO_ID="$CURRENT_VIDEO_ID" \
        DL_OUTPUT_PATH="$CURRENT_VIDEO_PATH" \
        DL_URL="$CURRENT_DOWNLOAD_URL" \
        DL_POLL_SCRIPT="$POLL_VIDEO" \
        DL_MAX_RETRIES="$DOWNLOAD_RETRIES" \
        DL_MIN_FILE_SIZE="$MIN_FILE_SIZE" \
        HEYGEN_API_KEY="$HEYGEN_API_KEY" \
        python3 << 'DLEOF'
import os, sys, json, time, subprocess, re
import requests

video_id = os.environ["DL_VIDEO_ID"]
output_path = os.environ["DL_OUTPUT_PATH"]
initial_url = os.environ["DL_URL"]
poll_script = os.environ["DL_POLL_SCRIPT"]
api_key = os.environ.get("HEYGEN_API_KEY", "")
MAX_RETRIES = int(os.environ.get("DL_MAX_RETRIES", "3"))
MIN_FILE_SIZE = int(os.environ.get("DL_MIN_FILE_SIZE", "50000"))

def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", file=sys.stderr, flush=True)

def get_fresh_url():
    log("Fetching fresh download URL...")
    env = {**os.environ, "HEYGEN_API_KEY": api_key}
    proc = subprocess.run(
        ["python3", poll_script, "--video-id", video_id],
        capture_output=True, text=True, env=env
    )
    output = proc.stdout + proc.stderr
    for line in output.split("\n"):
        line = line.strip()
        if line.startswith("{"):
            try:
                data = json.loads(line)
                vid_data = data.get("data", data)
                url = vid_data.get("video_url", "")
                if url:
                    return url
            except json.JSONDecodeError:
                pass
    urls = re.findall(r'https?://[^\s"]+\.mp4[^\s"]*', output)
    return urls[0] if urls else None

def download_and_validate(url, path):
    try:
        log(f"Downloading ({len(url)} char URL)...")
        resp = requests.get(url, stream=True, timeout=240)
        resp.raise_for_status()

        ctype = resp.headers.get("Content-Type", "")
        if "xml" in ctype or "html" in ctype or "text/plain" in ctype:
            log(f"Bad content-type: {ctype}")
            return False, f"Content-Type is {ctype}, not video"

        with open(path, "wb") as f:
            for chunk in resp.iter_content(chunk_size=65536):
                if chunk:
                    f.write(chunk)

        file_size = os.path.getsize(path)

        if file_size < 1000:
            with open(path, "rb") as f:
                content = f.read()
            os.remove(path)
            log(f"Tiny file ({file_size}b): {content[:200]}")
            return False, f"File only {file_size} bytes"

        with open(path, "rb") as f:
            header = f.read(64)

        if b"<?xml" in header or b"<html" in header.lower() or b"<e>" in header:
            os.remove(path)
            log(f"File is XML/HTML error ({file_size}b)")
            return False, "Downloaded XML/HTML error, not MP4"

        if file_size < MIN_FILE_SIZE:
            log(f"Warning: small file ({file_size}b) but not XML — keeping it")

        size_mb = file_size / (1024 * 1024)
        log(f"Valid MP4: {size_mb:.1f}MB")
        return True, f"{size_mb:.1f}MB"

    except requests.exceptions.RequestException as e:
        if os.path.exists(path):
            os.remove(path)
        log(f"Request error: {e}")
        return False, str(e)

url = initial_url
last_error = ""

for attempt in range(1, MAX_RETRIES + 1):
    log(f"Attempt {attempt}/{MAX_RETRIES}")

    success, detail = download_and_validate(url, output_path)

    if success:
        print(f"OK|{detail}")
        sys.exit(0)

    last_error = detail
    log(f"Attempt {attempt} failed: {detail}")

    if attempt < MAX_RETRIES:
        log("Waiting 10s then getting fresh URL...")
        time.sleep(10)
        fresh = get_fresh_url()
        if fresh:
            url = fresh
            log("Fresh URL obtained")
        else:
            log("Could not get fresh URL — retrying original")

print(f"FAIL|{last_error}")
sys.exit(1)
DLEOF
    ) 2>&1 | tee -a "$PIPELINE_LOG"

    local dl_exit=${PIPESTATUS[0]}
    local dl_status="${download_result%%|*}"
    local dl_detail="${download_result#*|}"

    if [[ $dl_exit -ne 0 || "$dl_status" != "OK" ]]; then
        log_error "Download failed after $DOWNLOAD_RETRIES attempts: $dl_detail"
        log_error "Python stderr was also logged above (check for validation failures)"
        return 1
    fi

    local file_size
    file_size=$(du -h "$CURRENT_VIDEO_PATH" | cut -f1)
    log "Downloaded: ${filename} (${file_size}) — validated as MP4"
}

# ─────────────────────────────────────────────
# STEP 4.5: REMOVE HEYGEN OUTRO / WATERMARK END CARD
# ─────────────────────────────────────────────

step_trim_outro() {
    log "--- STEP 4.5: Trim Outro ---"

    if ! command -v ffmpeg >/dev/null 2>&1; then
        log_error "ffmpeg not found — cannot trim outro"
        return 1
    fi
    if ! command -v ffprobe >/dev/null 2>&1; then
        log_error "ffprobe not found — cannot inspect duration"
        return 1
    fi

    local duration
    duration=$(ffprobe -v error -show_entries format=duration -of default=nokey=1:noprint_wrappers=1 "$CURRENT_VIDEO_PATH" 2>/dev/null || true)

    if [[ -z "$duration" ]]; then
        log_error "Could not read video duration for trim step"
        return 1
    fi

    local trim_to
    trim_to=$(python3 - << PYEOF
import sys
try:
    d = float("${duration}")
    cut = float("${REMOVE_OUTRO_SECONDS}")
    t = d - cut
    if t < 1.0:
        t = d
    print(f"{t:.3f}")
except Exception:
    print("")
PYEOF
)

    if [[ -z "$trim_to" ]]; then
        log_error "Failed to calculate trim target"
        return 1
    fi

    # Nothing to do if target ~= original.
    if [[ "$(python3 - << PYEOF
import sys
print("yes" if abs(float("${duration}")-float("${trim_to}")) < 0.05 else "no")
PYEOF
)" == "yes" ]]; then
        log "Trim skipped (duration too short for configured cut)"
        return 0
    fi

    local trimmed_path="${CURRENT_VIDEO_PATH%.mp4}.trimmed.mp4"

    ffmpeg -y -hide_banner -loglevel error \
        -i "$CURRENT_VIDEO_PATH" \
        -t "$trim_to" \
        -c copy \
        "$trimmed_path" >>"$PIPELINE_LOG" 2>&1 || {
            log_error "ffmpeg trim failed"
            [[ -f "$trimmed_path" ]] && rm -f "$trimmed_path"
            return 1
        }

    if [[ ! -s "$trimmed_path" ]]; then
        log_error "Trimmed file missing or empty"
        [[ -f "$trimmed_path" ]] && rm -f "$trimmed_path"
        return 1
    fi

    mv "$trimmed_path" "$CURRENT_VIDEO_PATH"
    log "Trimmed final ${REMOVE_OUTRO_SECONDS}s to remove HeyGen end card"
}

# ─────────────────────────────────────────────
# STEP 5: WRITE SIDECAR METADATA
# ─────────────────────────────────────────────

step_write_sidecar() {
    log "--- STEP 5: Write Sidecar ---"

    local sidecar_path="${CURRENT_VIDEO_PATH%.mp4}.json"

    python3 << PYEOF
import json
from datetime import datetime

data = {
    "video_id": "$CURRENT_VIDEO_ID",
    "file": "$CURRENT_VIDEO_PATH",
    "video_file": "$CURRENT_VIDEO_PATH",
    "script_file": "$CURRENT_SCRIPT_FILE",
    "avatar_id": "$AVATAR_ID",
    "voice_id": "$VOICE_ID",
    "dimensions": "${WIDTH}x${HEIGHT}",
    "content_mode": "agent-produced",
    "generated_at": datetime.now().isoformat(),
    "posted": False,
    "posted_to": [],
}

with open("$sidecar_path", "w") as f:
    json.dump(data, f, indent=2)
PYEOF

    CURRENT_SIDECAR_PATH="$sidecar_path"
    log "Sidecar: $(basename "$sidecar_path")"
}

# ─────────────────────────────────────────────
# STEP 6: POST TO X (TWITTER)
# ─────────────────────────────────────────────

step_post_to_x() {
    if [[ "$SKIP_POST" == true ]]; then
        log "--- STEP 6: Post to X --- SKIPPED"
        return 0
    fi

    log "--- STEP 6: Post to X ---"

    if [[ ! -f "$POST_TO_X" ]]; then
        log "post_to_x.py not found — skipping post"
        return 0
    fi

    if [[ -f "$PIPELINE_CONFIG" ]]; then
        local has_creds
        has_creds=$(python3 -c "
import json
with open('$PIPELINE_CONFIG') as f:
    cfg = json.load(f)
tw = cfg.get('twitter', {})
if tw.get('consumer_key') and tw.get('access_token'):
    print('yes')
else:
    print('no')
" 2>/dev/null) || true

        if [[ "$has_creds" != "yes" ]]; then
            log "X credentials not configured in pipeline-config.json — skipping post"
            return 0
        fi
    else
        log "pipeline-config.json not found — skipping post"
        return 0
    fi

    local post_result
    post_result=$(python3 "$POST_TO_X" 2>>"$PIPELINE_LOG") || true

    if echo "$post_result" | grep -qiE 'success|posted|tweet_id'; then
        log "Posted to X successfully"

        python3 << PYEOF
import json
with open("$CURRENT_SIDECAR_PATH") as f:
    data = json.load(f)
data["posted"] = True
data["posted_to"].append("x")
with open("$CURRENT_SIDECAR_PATH", "w") as f:
    json.dump(data, f, indent=2)
PYEOF

        if command -v openclaw >/dev/null 2>&1; then
            openclaw agent --agent tj --message "X post success: $(basename "$CURRENT_VIDEO_PATH") (video_id: $CURRENT_VIDEO_ID). Result: $post_result. Notify Carlos with final link/outcome." --timeout 90 >/dev/null 2>&1 || true
        fi
    else
        log "X posting failed (non-fatal): $post_result"
        log "Video is saved — can post manually later"
        if command -v openclaw >/dev/null 2>&1; then
            openclaw agent --agent tj --message "X auto-post failed for $(basename "$CURRENT_VIDEO_PATH") (video_id: $CURRENT_VIDEO_ID). Notify Carlos and provide manual post path: $CURRENT_VIDEO_PATH" --timeout 90 >/dev/null 2>&1 || true
            openclaw agent --agent main --message "ALERT: X auto-post failed for $(basename "$CURRENT_VIDEO_PATH") (video_id: $CURRENT_VIDEO_ID). Manual post may be required." --timeout 90 >/dev/null 2>&1 || true
        fi
    fi
}

# ─────────────────────────────────────────────
# STEP 6B: POST TO YOUTUBE SHORTS
# ─────────────────────────────────────────────

step_post_to_youtube() {
    if [[ "$SKIP_POST" == true ]]; then
        log "--- STEP 6B: Post to YouTube --- SKIPPED"
        return 0
    fi

    log "--- STEP 6B: Post to YouTube Shorts ---"

    local UPLOAD_TO_YT="/Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/upload_to_youtube.py"

    if [[ ! -f "$UPLOAD_TO_YT" ]]; then
        log "upload_to_youtube.py not found — skipping YouTube"
        return 0
    fi

    if [[ ! -f "$CURRENT_VIDEO_PATH" ]]; then
        log "Video file not found — skipping YouTube"
        return 0
    fi

    # Check for YouTube OAuth credentials
    local YT_TOKEN="/Users/openclaw/.openclaw/creds/youtube-oauth/youtube_token.json"
    if [[ ! -f "$YT_TOKEN" ]]; then
        log "YouTube OAuth token not found at $YT_TOKEN — skipping YouTube"
        log "Run youtube_auth.py to set up YouTube credentials"
        return 0
    fi

    local yt_result
    yt_result=$(python3 "$UPLOAD_TO_YT" \
        --video "$CURRENT_VIDEO_PATH" \
        --sidecar "$CURRENT_SIDECAR_PATH" \
        --script-file "$CURRENT_SCRIPT_FILE" \
        2>>"$PIPELINE_LOG") || true

    if echo "$yt_result" | grep -q '"success": true'; then
        local yt_url
        yt_url=$(echo "$yt_result" | python3 -c "import sys,json; print(json.load(sys.stdin)['data']['url'])" 2>/dev/null) || true
        local yt_title
        yt_title=$(echo "$yt_result" | python3 -c "import sys,json; print(json.load(sys.stdin)['data']['title'])" 2>/dev/null) || true

        log "Posted to YouTube Shorts: $yt_url"
        log "YouTube title: $yt_title"
        notify "YouTube Short posted: $yt_url"

        # Notify TJ agent (same pattern as X posting)
        if command -v openclaw >/dev/null 2>&1; then
            openclaw agent --agent tj --message "YouTube Shorts post success: $(basename "$CURRENT_VIDEO_PATH") (video_id: $CURRENT_VIDEO_ID). YouTube URL: $yt_url. Title: $yt_title. Notify Carlos with link." --timeout 90 >/dev/null 2>&1 || true
        fi
    else
        log "YouTube posting failed (non-fatal): $yt_result"
        log "Video is saved — can upload manually later"

        # Notify TJ and main agent of failure
        if command -v openclaw >/dev/null 2>&1; then
            openclaw agent --agent tj --message "YouTube auto-post failed for $(basename "$CURRENT_VIDEO_PATH") (video_id: $CURRENT_VIDEO_ID). Notify Carlos and provide manual upload path: $CURRENT_VIDEO_PATH" --timeout 90 >/dev/null 2>&1 || true
            openclaw agent --agent main --message "ALERT: YouTube auto-post failed for $(basename "$CURRENT_VIDEO_PATH") (video_id: $CURRENT_VIDEO_ID). Manual upload may be required." --timeout 90 >/dev/null 2>&1 || true
        fi
    fi
}

# ─────────────────────────────────────────────
# STEP 7: ARCHIVE SCRIPT
# ─────────────────────────────────────────────

step_archive() {
    log "--- STEP 7: Archive Script ---"

    local base
    base=$(basename "$CURRENT_LOCKED_FILE" | sed 's/\.processing$//' | sed 's/\.md$//')
    local done_file="${SCRIPTS_PROCESSED}/${base}.done"

    mv "$CURRENT_LOCKED_FILE" "$done_file"
    log "Archived: $(basename "$CURRENT_LOCKED_FILE") → processed/$(basename "$done_file")"
}

# ─────────────────────────────────────────────
# FAILURE HANDLER — unlock script on crash
# ─────────────────────────────────────────────

cleanup_on_failure() {
    if [[ -n "${CURRENT_LOCKED_FILE:-}" && -f "${CURRENT_LOCKED_FILE:-}" ]]; then
        local original="${CURRENT_LOCKED_FILE%.processing}"
        mv "$CURRENT_LOCKED_FILE" "$original"
        log "Restored script after failure: $(basename "$original")"
    fi
    if command -v openclaw >/dev/null 2>&1; then
        openclaw agent --agent tj --message "Pipeline failure detected. Script: $(basename "${CURRENT_SCRIPT_FILE:-unknown}"). Video ID: ${CURRENT_VIDEO_ID:-n/a}. Check logs and notify Carlos immediately." --timeout 90 >/dev/null 2>&1 || true
        openclaw agent --agent main --message "ALERT: Zero Signal pipeline failure. Script: $(basename "${CURRENT_SCRIPT_FILE:-unknown}"). Video ID: ${CURRENT_VIDEO_ID:-n/a}." --timeout 90 >/dev/null 2>&1 || true
    fi
}

trap cleanup_on_failure ERR

# ─────────────────────────────────────────────
# PROCESS ONE SCRIPT (core pipeline)
# ─────────────────────────────────────────────

process_one_script() {
    local start_time
    start_time=$(date +%s)

    get_next_avatar

    log ""
    log "═══════════════════════════════════════════"
    log "  Z E R O   S I G N A L   v4.0"
    log "  $(date '+%Y-%m-%d %H:%M')"
    log "═══════════════════════════════════════════"
    log "Script:   $(basename "$CURRENT_SCRIPT_FILE")"
    log "Avatar:   $AVATAR_ID (rotation)"
    log "Voice:    $VOICE_ID"
    log "Size:     ${WIDTH}x${HEIGHT}"
    log ""

    extract_script_text     || { log_error "FAILED: extract script text";   return 1; }

    if [[ "$DRY_RUN" == true ]]; then
        log "DRY RUN — would submit to HeyGen:"
        log "  Script: $(echo "$CURRENT_SCRIPT_TEXT" | head -3)..."
        log "  Avatar: $AVATAR_ID"
        log "  Voice: $VOICE_ID"
        log "DRY RUN complete"
        return 0
    fi

    CURRENT_LOCKED_FILE=""
    CURRENT_VIDEO_ID=""
    CURRENT_DOWNLOAD_URL=""
    CURRENT_VIDEO_PATH=""
    CURRENT_SIDECAR_PATH=""

    step_lock_script        || { log_error "FAILED at Step 1 (lock)";          notify "Pipeline FAILED: lock"; return 1; }
    step_submit_heygen      || { log_error "FAILED at Step 2 (HeyGen submit)"; notify "Pipeline FAILED: HeyGen submit — avatar: $AVATAR_ID"; return 1; }
    step_poll               || { log_error "FAILED at Step 3 (poll)";          notify "Pipeline FAILED: poll timeout"; return 1; }
    step_download           || { log_error "FAILED at Step 4 (download)";      notify "Pipeline FAILED: download"; return 1; }
    step_trim_outro         || { log_error "FAILED at Step 4.5 (trim outro)";  notify "Pipeline FAILED: trim outro"; return 1; }
    step_write_sidecar      || { log_error "FAILED at Step 5 (sidecar)";       notify "Pipeline FAILED: sidecar"; return 1; }
    step_post_to_x          || { log "Step 6 (post to X) had issues — continuing"; }
    step_post_to_youtube    || { log "Step 6B (post to YouTube) had issues — continuing"; }
    step_archive            || { log "Step 7 (archive) had issues — continuing"; }

    local end_time
    end_time=$(date +%s)
    local duration=$(( end_time - start_time ))
    local mins=$(( duration / 60 ))
    local secs=$(( duration % 60 ))

    # Actual clip length (separate from pipeline processing time)
    local clip_duration="unknown"
    local clip_secs=""
    if command -v ffprobe >/dev/null 2>&1; then
        clip_secs=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$CURRENT_VIDEO_PATH" 2>/dev/null || true)
        if [[ -n "$clip_secs" ]]; then
            clip_duration=$(python3 - "$clip_secs" << 'PYEOF'
import sys
try:
    s = float(sys.argv[1])
    m = int(s // 60)
    sec = int(round(s % 60))
    print(f"{m}m {sec}s" if m else f"{sec}s")
except Exception:
    print("unknown")
PYEOF
)
        fi
    fi

    log ""
    log "═══════════════════════════════════════════"
    log "  Z E R O   S I G N A L   — COMPLETE"
    log "═══════════════════════════════════════════"
    log "  Script:          $(basename "${CURRENT_SCRIPT_FILE}")"
    log "  Video:           $(basename "${CURRENT_VIDEO_PATH}")"
    log "  Video ID:        ${CURRENT_VIDEO_ID}"
    log "  Avatar:          ${AVATAR_ID}"
    log "  Clip Length:     ${clip_duration}"
    log "  Processing Time: ${mins}m ${secs}s"
    log "═══════════════════════════════════════════"
    log ""

    notify "Zero Signal v4.0 — Pipeline Complete
Script: $(basename "${CURRENT_SCRIPT_FILE}")
Video: $(basename "${CURRENT_VIDEO_PATH}")
Avatar: ${AVATAR_ID:0:8}...
Clip Length: ${clip_duration}
Processing Time: ${mins}m ${secs}s"
}

# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

main() {
    load_config || exit 1

    for script_path in "$GENERATE_VIDEO" "$POLL_VIDEO"; do
        if [[ ! -f "$script_path" ]]; then
            log_error "Missing: $script_path"
            exit 1
        fi
    done
    if [[ ! -f "$POST_TO_X" ]]; then
        log "WARNING: post_to_x.py not found — posting will be skipped"
        SKIP_POST=true
    fi
    if ! command -v python3 &> /dev/null; then
        log_error "python3 not found"
        exit 1
    fi
    log "Preflight passed"

    if [[ "$PROCESS_ALL" == true ]]; then
        local count=0
        for script_file in "$SCRIPTS_APPROVED"/*.md "$SCRIPTS_APPROVED"/*.txt; do
            [[ -f "$script_file" ]] || continue
            CURRENT_SCRIPT_FILE="$script_file"
            log "Processing $((count + 1)): $(basename "$script_file")"
            process_one_script || log_error "Failed processing: $(basename "$script_file")"
            count=$((count + 1))
        done
        if [[ $count -eq 0 ]]; then
            log "No approved scripts found in $SCRIPTS_APPROVED"
        else
            log "Processed $count scripts"
        fi
    else
        find_script || exit 0
        process_one_script
    fi
}

main