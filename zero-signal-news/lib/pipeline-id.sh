#!/bin/bash
# Pipeline ID Generator for Zero Signal
# Format: YYYY-MM-DD-[source]-NNN

PIPELINE_STATE_FILE="${PIPELINE_STATE_FILE:-/Users/openclaw/.openclaw/workspace/zero-signal-news/.pipeline-state.json}"

generate_pipeline_id() {
    local source="${1:-cron}"  # cron | carlos | wendy | jarvis
    
    if [[ ! "$source" =~ ^(cron|carlos|wendy|jarvis)$ ]]; then
        echo "ERROR: Invalid source '$source'. Must be: cron|carlos|wendy|jarvis" >&2
        return 1
    fi
    
    local date=$(date +%Y-%m-%d)
    
    # Initialize state file if missing
    if [[ ! -f "$PIPELINE_STATE_FILE" ]]; then
        echo '{"lastDate":"","counters":{}}' > "$PIPELINE_STATE_FILE"
    fi
    
    # Read current state and increment counter
    local pipeline_id=$(python3 - "$date" "$source" "$PIPELINE_STATE_FILE" <<'PYEOF'
import json, sys
date, source, path = sys.argv[1], sys.argv[2], sys.argv[3]

with open(path) as f:
    state = json.load(f)

# Reset counters if new day
if state.get('lastDate') != date:
    state = {'lastDate': date, 'counters': {}}

# Increment counter for this source
counters = state.setdefault('counters', {})
seq = counters.get(source, 0) + 1
counters[source] = seq
state['counters'] = counters

with open(path, 'w') as f:
    json.dump(state, f, indent=2)

print(f"{date}-{source}-{seq:03d}")
PYEOF
)
    
    echo "$pipeline_id"
}

# If sourced, export function; if executed, generate ID
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    generate_pipeline_id "$@"
fi
