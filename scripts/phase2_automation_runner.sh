#!/usr/bin/env bash
# Phase 2 Automation Runner
# Deterministic workflow checker - counts queues, summarizes actions, no external sends

set -euo pipefail

WORKSPACE="/Users/openclaw/.openclaw/workspace"
OUTPUT_DIR="$WORKSPACE/automation/output"
STATE_DIR="$WORKSPACE/automation/state"
QUEUE_DIR="$WORKSPACE/automation/queues"

WORKFLOW="${1:-}"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
LOGFILE="$OUTPUT_DIR/run_${WORKFLOW}_${TIMESTAMP}.log"

# Validate workflow argument
VALID_WORKFLOWS="content leadgen revenue seo compliance all"
if [[ ! " $VALID_WORKFLOWS " =~ " $WORKFLOW " ]]; then
    echo "ERROR: Invalid workflow '$WORKFLOW'. Must be one of: $VALID_WORKFLOWS" >&2
    exit 1
fi

# Start logging
exec > >(tee -a "$LOGFILE") 2>&1

echo "========================================="
echo "Phase 2 Automation Runner"
echo "Workflow: $WORKFLOW"
echo "Started: $(date)"
echo "========================================="
echo ""

# Workflow processor function
process_workflow() {
    local name=$1
    local queue_dir=$2
    local skills=$3
    
    echo "--- Workflow: $name ---"
    echo "Queue: $queue_dir"
    echo "Related Skills: $skills"
    
    # Count queue files
    if [[ -d "$queue_dir" ]]; then
        local count=$(find "$queue_dir" -type f 2>/dev/null | wc -l | tr -d ' ')
        echo "Queue Files: $count"
        
        if [[ $count -gt 0 ]]; then
            echo "Next Actions:"
            find "$queue_dir" -type f -print0 | head -z -n 3 | while IFS= read -r -d '' file; do
                echo "  - Process: $(basename "$file")"
            done
            [[ $count -gt 3 ]] && echo "  - ... and $((count - 3)) more"
        else
            echo "Next Actions: None (queue empty)"
        fi
    else
        echo "Queue Files: 0 (directory not found)"
        echo "Next Actions: None"
    fi
    
    echo ""
}

# Execute workflows
case "$WORKFLOW" in
    content)
        process_workflow "Content Generation" \
            "$QUEUE_DIR/content" \
            "firecrawl, openai-image-gen, video-frames"
        ;;
    
    leadgen)
        process_workflow "Lead Generation" \
            "$QUEUE_DIR/leads" \
            "firecrawl, reddit-readonly, tavily-mcp, agentmail"
        ;;
    
    revenue)
        process_workflow "Revenue Operations" \
            "$QUEUE_DIR/revenue" \
            "agentmail, gog (Gmail/Calendar), xurl"
        ;;
    
    seo)
        process_workflow "SEO Research" \
            "$QUEUE_DIR/seo" \
            "firecrawl, tavily-mcp, reddit-readonly"
        ;;
    
    compliance)
        process_workflow "Hospice Compliance" \
            "$QUEUE_DIR/hospice" \
            "gog (Sheets/Docs), agentmail, himalaya"
        ;;
    
    all)
        echo "=== Running All Workflows ==="
        echo ""
        process_workflow "Content Generation" "$QUEUE_DIR/content" "firecrawl, openai-image-gen, video-frames"
        process_workflow "Lead Generation" "$QUEUE_DIR/leads" "firecrawl, reddit-readonly, tavily-mcp, agentmail"
        process_workflow "Revenue Operations" "$QUEUE_DIR/revenue" "agentmail, gog, xurl"
        process_workflow "SEO Research" "$QUEUE_DIR/seo" "firecrawl, tavily-mcp, reddit-readonly"
        process_workflow "Hospice Compliance" "$QUEUE_DIR/hospice" "gog, agentmail, himalaya"
        process_workflow "Campaign Execution" "$QUEUE_DIR/campaigns" "xurl, slack, message"
        ;;
esac

# Update state tracking
STATE_FILE="$STATE_DIR/last_run_${WORKFLOW}.json"
cat > "$STATE_FILE" <<EOF
{
  "workflow": "$WORKFLOW",
  "timestamp": "$(date -u +"%Y-%m-%dT%H:%M:%SZ")",
  "logfile": "$LOGFILE",
  "status": "completed"
}
EOF

echo "========================================="
echo "Completed: $(date)"
echo "Log: $LOGFILE"
echo "========================================="
