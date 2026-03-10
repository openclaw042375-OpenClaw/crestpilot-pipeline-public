#!/usr/bin/env bash
# Phase 2 Report Generator
# Compiles markdown status reports from queue/state snapshots

set -euo pipefail

WORKSPACE="/Users/openclaw/.openclaw/workspace"
STATE_DIR="$WORKSPACE/automation/state"
QUEUE_DIR="$WORKSPACE/automation/queues"
REPORT_DIR="$WORKSPACE/docs/skill-import/reports"
OUTPUT_DIR="$WORKSPACE/automation/output"

TIMESTAMP=$(date +"%Y-%m-%d")
REPORT_TYPE="${1:-daily}"

echo "Generating $REPORT_TYPE report for $TIMESTAMP..."

# Report header
generate_header() {
    local type=$1
    local date=$2
    local type_cap=$(echo "$type" | awk '{print toupper(substr($0,1,1)) tolower(substr($0,2))}')
    
    cat <<EOF
# Phase 2 Automation Report - $type_cap
**Generated:** $(date)
**Period:** $date

---

EOF
}

# Queue snapshot
generate_queue_snapshot() {
    cat <<EOF
## Queue Status

EOF
    
    for queue in content leads campaigns seo hospice revenue; do
        local queue_path="$QUEUE_DIR/$queue"
        local count=0
        
        if [[ -d "$queue_path" ]]; then
            count=$(find "$queue_path" -type f 2>/dev/null | wc -l | tr -d ' ')
        fi
        
        echo "- **$queue**: $count items"
    done
    
    echo ""
}

# Recent runs
generate_recent_runs() {
    cat <<EOF
## Recent Workflow Runs

EOF
    
    if [[ -d "$STATE_DIR" ]]; then
        local runs=$(find "$STATE_DIR" -name "last_run_*.json" -type f 2>/dev/null | sort -r | head -n 10)
        
        if [[ -n "$runs" ]]; then
            echo "| Workflow | Last Run | Status |"
            echo "|----------|----------|--------|"
            
            while IFS= read -r statefile; do
                if [[ -f "$statefile" ]]; then
                    local workflow=$(jq -r '.workflow // "unknown"' "$statefile" 2>/dev/null || echo "unknown")
                    local timestamp=$(jq -r '.timestamp // "unknown"' "$statefile" 2>/dev/null || echo "unknown")
                    local status=$(jq -r '.status // "unknown"' "$statefile" 2>/dev/null || echo "unknown")
                    echo "| $workflow | $timestamp | $status |"
                fi
            done <<< "$runs"
        else
            echo "No runs recorded yet."
        fi
    else
        echo "No state directory found."
    fi
    
    echo ""
}

# Output log summary
generate_log_summary() {
    cat <<EOF
## Output Summary

EOF
    
    if [[ -d "$OUTPUT_DIR" ]]; then
        local today_logs=$(find "$OUTPUT_DIR" -name "run_*.log" -type f -mtime -1 2>/dev/null | wc -l | tr -d ' ')
        local week_logs=$(find "$OUTPUT_DIR" -name "run_*.log" -type f -mtime -7 2>/dev/null | wc -l | tr -d ' ')
        local total_logs=$(find "$OUTPUT_DIR" -name "run_*.log" -type f 2>/dev/null | wc -l | tr -d ' ')
        
        echo "- **Last 24h:** $today_logs runs"
        echo "- **Last 7d:** $week_logs runs"
        echo "- **Total:** $total_logs runs"
    else
        echo "No output directory found."
    fi
    
    echo ""
}

# Recommendations
generate_recommendations() {
    cat <<EOF
## Next Actions

EOF
    
    local has_items=false
    
    for queue in content leads campaigns seo hospice revenue; do
        local queue_path="$QUEUE_DIR/$queue"
        local count=0
        
        if [[ -d "$queue_path" ]]; then
            count=$(find "$queue_path" -type f 2>/dev/null | wc -l | tr -d ' ')
        fi
        
        if [[ $count -gt 0 ]]; then
            echo "- Process $count items in **$queue** queue"
            has_items=true
        fi
    done
    
    if [[ "$has_items" = false ]]; then
        echo "- All queues clear ✓"
    fi
    
    echo ""
}

# Generate report based on type
case "$REPORT_TYPE" in
    daily)
        REPORT_FILE="$REPORT_DIR/daily-$TIMESTAMP.md"
        ;;
    weekly)
        REPORT_FILE="$REPORT_DIR/weekly-$TIMESTAMP.md"
        ;;
    monthly)
        REPORT_FILE="$REPORT_DIR/monthly-$TIMESTAMP.md"
        ;;
    *)
        echo "ERROR: Invalid report type '$REPORT_TYPE'. Must be: daily, weekly, monthly" >&2
        exit 1
        ;;
esac

# Compile report
{
    generate_header "$REPORT_TYPE" "$TIMESTAMP"
    generate_queue_snapshot
    generate_recent_runs
    generate_log_summary
    generate_recommendations
} > "$REPORT_FILE"

echo "Report generated: $REPORT_FILE"
cat "$REPORT_FILE"
