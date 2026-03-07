#!/usr/bin/env bash
# ═══════════════════════════════════════════════════════════════
# run_script_pipeline.sh — Zero Signal Script Pipeline
# Version: 1.0
# Created: 2026-03-01
# ═══════════════════════════════════════════════════════════════
#
# Pipeline 1 of 3: Research trending topics and generate UGC scripts.
# Scripts are saved to the scripts queue for the video pipeline to consume.
#
# Location: /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/run_script_pipeline.sh
#
# USAGE:
#   bash run_script_pipeline.sh                                    # full automated research run
#   bash run_script_pipeline.sh --sources reddit                   # Reddit only
#   bash run_script_pipeline.sh --sources reddit,x,youtube         # all sources
#   bash run_script_pipeline.sh --dry-run                          # preview topics, no scripts
#   bash run_script_pipeline.sh --manual-topic "text here"         # write one script directly
#   bash run_script_pipeline.sh --manual-script /path/to/file.txt  # queue a file as-is
#   bash run_script_pipeline.sh --manual-script file.txt --rewrite # rewrite to UGC format
#   bash run_script_pipeline.sh --limit 5                          # 5 topics per source
#   bash run_script_pipeline.sh --niche "AI automation"            # override niche
#   bash run_script_pipeline.sh --product ugc-services             # different product
#
# CRON (5:45 AM ET daily — before first video pipeline run at 8 AM):
#   45 5 * * * bash /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/run_script_pipeline.sh
#
# ENTRY POINTS:
#   1. Automated research: finds trending topics on Reddit/X/YouTube → generates scripts
#   2. Manual topic:       --manual-topic "why X matters" → one script directly
#   3. Manual script:      --manual-script file.txt → copy to queue as-is
#   4. Rewrite/split:      --manual-script file.txt --rewrite → reformat to UGC
#                          Long files (>300 words) auto-split into multiple shorts
#
# ═══════════════════════════════════════════════════════════════

set -euo pipefail

# ─────────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────────

OPENCLAW_ROOT="/Users/openclaw/.openclaw"
WORKSPACE="${OPENCLAW_ROOT}/workspace"
SCRIPTS_DIR="${WORKSPACE}/scripts"
PROCESSED_DIR="${SCRIPTS_DIR}/processed"
LOG_DIR="${WORKSPACE}/logs"
SKILLS_DIR="${WORKSPACE}/skills/heygen-video/scripts"
CONFIG_FILE="${WORKSPACE}/pipeline-config.json"

SCRIPT_LOG="${LOG_DIR}/script-pipeline.log"
RESEARCH_LOG_DIR="${LOG_DIR}/research"

# Python scripts
SCRIPT_WRITER="${SKILLS_DIR}/run_script_writer.py"
RESEARCH_TOPICS="${SKILLS_DIR}/research_topics.py"

# ─────────────────────────────────────────────
# DEFAULTS
# ─────────────────────────────────────────────

SOURCES="tavily"
NICHE=""
LIMIT=""
PRODUCT=""
DRY_RUN=false
MANUAL_TOPIC=""
MANUAL_SCRIPT=""
REWRITE=false

# ─────────────────────────────────────────────
# PARSE ARGS
# ─────────────────────────────────────────────

while [[ $# -gt 0 ]]; do
    case "$1" in
        --sources)       SOURCES="$2"; shift 2 ;;
        --niche)         NICHE="$2"; shift 2 ;;
        --limit)         LIMIT="$2"; shift 2 ;;
        --product)       PRODUCT="$2"; shift 2 ;;
        --dry-run)       DRY_RUN=true; shift ;;
        --manual-topic)  MANUAL_TOPIC="$2"; shift 2 ;;
        --manual-script) MANUAL_SCRIPT="$2"; shift 2 ;;
        --rewrite)       REWRITE=true; shift ;;
        --help|-h)
            head -50 "$0" | tail -40
            exit 0
            ;;
        *)
            echo "Unknown option: $1" >&2; exit 1
            ;;
    esac
done

# ─────────────────────────────────────────────
# SETUP DIRECTORIES
# ─────────────────────────────────────────────

mkdir -p "$SCRIPTS_DIR" "$PROCESSED_DIR" "$LOG_DIR" "$RESEARCH_LOG_DIR"

# ─────────────────────────────────────────────
# LOGGING
# ─────────────────────────────────────────────

log() {
    local msg="[$(date '+%Y-%m-%d %H:%M:%S')] $1"
    echo "$msg" | tee -a "$SCRIPT_LOG"
}

log_error() {
    local msg="[$(date '+%Y-%m-%d %H:%M:%S')] ERROR: $1"
    echo "$msg" | tee -a "$SCRIPT_LOG" >&2
}

# ─────────────────────────────────────────────
# LOAD API KEYS FROM openclaw.json
# (Identical to run_pipeline.sh — keeps both self-contained)
# ─────────────────────────────────────────────

load_keys() {
    local config="${OPENCLAW_ROOT}/openclaw.json"

    if [[ ! -f "$config" ]]; then
        log_error "openclaw.json not found at $config"
        return 1
    fi

    # Load OPENROUTER_API_KEY
    if [[ -z "${OPENROUTER_API_KEY:-}" ]]; then
        OPENROUTER_API_KEY=$(/usr/bin/python3 -c "
import json
with open('${config}') as f:
    cfg = json.load(f)

# Check 1: env block (preferred)
key = cfg.get('env', {}).get('OPENROUTER_API_KEY', '')

# Check 2: auth.profiles
if not key:
    profiles = cfg.get('auth', {}).get('profiles', {})
    for name, profile in profiles.items():
        if profile.get('provider') == 'openrouter' and profile.get('apiKey'):
            key = profile['apiKey']
            break

# Check 3: agent auth-profiles files
if not key:
    import glob
    for f in glob.glob('${OPENCLAW_ROOT}/agents/*/agent/auth-profiles.json'):
        try:
            with open(f) as af:
                data = json.load(af)
            for p in (data if isinstance(data, list) else data.get('profiles', [])):
                k = p.get('key', '') if isinstance(p, dict) else ''
                if k.startswith('sk-or-v1'):
                    key = k
                    break
        except: pass
        if key: break

print(key)
" 2>/dev/null) || true
        export OPENROUTER_API_KEY
    fi

    if [[ -z "$OPENROUTER_API_KEY" ]]; then
        log_error "OPENROUTER_API_KEY not found"
        return 1
    fi
    log "OPENROUTER_API_KEY loaded"
}

# ─────────────────────────────────────────────
# PREFLIGHT
# ─────────────────────────────────────────────

preflight() {
    local errors=0

    if [[ ! -f "$SCRIPT_WRITER" ]]; then
        log_error "Script writer not found: $SCRIPT_WRITER"
        errors=$((errors + 1))
    fi

    if [[ ! -f "$RESEARCH_TOPICS" ]]; then
        log_error "Research engine not found: $RESEARCH_TOPICS"
        errors=$((errors + 1))
    fi

    if [[ ! -f "$CONFIG_FILE" ]]; then
        log_error "Config not found: $CONFIG_FILE"
        errors=$((errors + 1))
    fi

    if [[ $errors -gt 0 ]]; then
        log_error "Preflight failed ($errors error(s))"
        return 1
    fi

    log "Preflight OK"
    return 0
}

# ─────────────────────────────────────────────
# COUNT SCRIPTS IN QUEUE
# ─────────────────────────────────────────────

count_queue() {
    ls "${SCRIPTS_DIR}"/script_*.txt 2>/dev/null | wc -l | tr -d ' '
}

# ─────────────────────────────────────────────
# MODE: MANUAL SCRIPT (copy or rewrite)
# ─────────────────────────────────────────────

mode_manual_script() {
    log "--- MODE: Manual Script ---"
    log "Input file: $MANUAL_SCRIPT"

    if [[ ! -f "$MANUAL_SCRIPT" ]]; then
        log_error "File not found: $MANUAL_SCRIPT"
        exit 1
    fi

    local word_count
    word_count=$(wc -w < "$MANUAL_SCRIPT" | tr -d ' ')
    log "Word count: $word_count"

    if [[ "$REWRITE" == "true" ]]; then
        log "Rewrite mode: reformatting to UGC style via script writer"

        if $DRY_RUN; then
            log "[DRY RUN] Would call: python3 $SCRIPT_WRITER --brief $MANUAL_SCRIPT"
            log "[DRY RUN] Word count: $word_count — would split if >300 words"
            exit 0
        fi

        load_keys || exit 1

        if [[ "$word_count" -gt 300 ]]; then
            log "Long content ($word_count words) — using split-transcript mode"
            local rewrite_args=("--split-transcript" "$MANUAL_SCRIPT")

            /usr/bin/python3 "$RESEARCH_TOPICS" "${rewrite_args[@]}"
            local exit_code=$?

            if [[ $exit_code -eq 0 ]]; then
                local after_count
                after_count=$(count_queue)
                log "Scripts in queue after split: $after_count"
            else
                log_error "Transcript split failed (exit $exit_code)"
                exit $exit_code
            fi
        else
            # Short enough for a single rewrite
            local script_args=("--mode" "research" "--brief" "$MANUAL_SCRIPT")

            /usr/bin/python3 "$SCRIPT_WRITER" "${script_args[@]}" 2>>"$SCRIPT_LOG"
            log "Script rewritten and queued"
        fi
    else
        # Queue the file as-is (copy with timestamp-based name)
        local ts
        ts=$(date '+%Y%m%d_%H%M%S')
        local dest="${SCRIPTS_DIR}/script_manual_${ts}.txt"

        if $DRY_RUN; then
            log "[DRY RUN] Would copy $MANUAL_SCRIPT → $dest"
            exit 0
        fi

        cp "$MANUAL_SCRIPT" "$dest"
        log "Script queued: $dest"
    fi
}

# ─────────────────────────────────────────────
# MODE: MANUAL TOPIC
# ─────────────────────────────────────────────

mode_manual_topic() {
    log "--- MODE: Manual Topic ---"
    log "Topic: $MANUAL_TOPIC"

    if $DRY_RUN; then
        log "[DRY RUN] Would call: python3 $SCRIPT_WRITER --topic '$MANUAL_TOPIC'"
        exit 0
    fi

    load_keys || exit 1

    local script_args=("--mode" "research" "--topic" "$MANUAL_TOPIC")

    /usr/bin/python3 "$SCRIPT_WRITER" "${script_args[@]}" 2>>"$SCRIPT_LOG"
    local exit_code=$?

    if [[ $exit_code -eq 0 ]]; then
        log "Script generated and queued for topic: $MANUAL_TOPIC"
    else
        log_error "Script writer failed (exit $exit_code)"
        exit $exit_code
    fi
}

# ─────────────────────────────────────────────
# MODE: AUTOMATED RESEARCH (default)
# ─────────────────────────────────────────────

mode_research() {
    log "--- MODE: Automated Research ---"
    log "Sources: $SOURCES | Dry-run: $DRY_RUN"

    if ! $DRY_RUN; then
        load_keys || exit 1
    fi

    # Build research_topics.py args
    local research_args=("--sources" "$SOURCES")

    if [[ -n "$NICHE" ]]; then
        research_args+=("--niche" "$NICHE")
    fi

    if [[ -n "$LIMIT" ]]; then
        research_args+=("--limit" "$LIMIT")
    fi

    if [[ -n "$PRODUCT" ]]; then
        research_args+=("--product" "$PRODUCT")
    fi

    if $DRY_RUN; then
        research_args+=("--dry-run")
    fi

    log "Calling research engine: python3 research_topics.py ${research_args[*]}"

    local result
    result=$(/usr/bin/python3 "$RESEARCH_TOPICS" "${research_args[@]}" 2>>"$SCRIPT_LOG")
    local exit_code=$?

    # Parse JSON result line from stdout (last line)
    local last_line
    last_line=$(echo "$result" | tail -1)

    if echo "$last_line" | /usr/bin/python3 -c "import json,sys; json.load(sys.stdin)" 2>/dev/null; then
        local scripts_count
        scripts_count=$(echo "$last_line" | /usr/bin/python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('scripts_generated',0))")
        local topics_count
        topics_count=$(echo "$last_line" | /usr/bin/python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('topics_found',0))")
        log "Research complete: $topics_count topics found, $scripts_count scripts generated"
    fi

    if [[ $exit_code -ne 0 ]]; then
        log_error "Research engine exited with code $exit_code"
        # Non-fatal: queue might already have scripts from previous run
    fi

    local queue_count
    queue_count=$(count_queue)
    log "Scripts in queue: $queue_count"
}

# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

main() {
    log "========================================"
    log "Script Pipeline START"
    log "========================================"

    preflight || exit 1

    # Route to correct mode
    if [[ -n "$MANUAL_SCRIPT" ]]; then
        mode_manual_script
    elif [[ -n "$MANUAL_TOPIC" ]]; then
        mode_manual_topic
    else
        mode_research
    fi

    local queue_count
    queue_count=$(count_queue)

    log "========================================"
    log "Script Pipeline DONE — Queue size: $queue_count scripts"
    log "========================================"
}

main
