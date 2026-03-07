#!/bin/bash
# Tavily MCP Search Wrapper
# Exposes tavily-search via mcp-remote bridge

set -eo pipefail

TAVILY_API_KEY="${TAVILY_API_KEY:-$(cat ~/.openclaw/creds/tavily/api_key.txt 2>/dev/null || echo '')}"
if [[ -z "$TAVILY_API_KEY" ]]; then
    TAVILY_API_KEY=$(python3 - <<'PY'
import json
try:
    obj=json.load(open('/Users/openclaw/.openclaw/openclaw.json'))
    print(obj.get('env',{}).get('TAVILY_API_KEY',''))
except: pass
PY
)
fi

if [[ -z "$TAVILY_API_KEY" ]]; then
    echo '{"ok":false,"error":"TAVILY_API_KEY not found"}' >&2
    exit 1
fi

MCP_URL="https://mcp.tavily.com/mcp/?tavilyApiKey=${TAVILY_API_KEY}"

QUERY="$1"
MAX_RESULTS="${2:-5}"
SEARCH_DEPTH="${3:-basic}"  # basic | advanced
INCLUDE_IMAGES="${4:-false}"
INCLUDE_ANSWER="${5:-true}"

if [[ -z "$QUERY" ]]; then
    echo '{"ok":false,"error":"query required"}' >&2
    exit 1
fi

# Build request for tavily-search via MCP
REQUEST=$(cat <<EOF
{
  "method": "tools/call",
  "params": {
    "name": "tavily-search",
    "arguments": {
      "query": "$QUERY",
      "max_results": $MAX_RESULTS,
      "search_depth": "$SEARCH_DEPTH",
      "include_images": $INCLUDE_IMAGES,
      "include_answer": $INCLUDE_ANSWER
    }
  }
}
EOF
)

# Call MCP via mcp-remote
RESPONSE=$(echo "$REQUEST" | npx -y mcp-remote "$MCP_URL" 2>/dev/null || echo '{"ok":false,"error":"mcp-remote failed"}')

echo "$RESPONSE"
