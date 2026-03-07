#!/bin/bash
# Tavily MCP Extract Wrapper
# Exposes tavily-extract via mcp-remote bridge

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

URLS="$1"

if [[ -z "$URLS" ]]; then
    echo '{"ok":false,"error":"urls required (comma-separated)"}' >&2
    exit 1
fi

# Build request for tavily-extract via MCP
REQUEST=$(cat <<EOF
{
  "method": "tools/call",
  "params": {
    "name": "tavily-extract",
    "arguments": {
      "urls": ["$URLS"]
    }
  }
}
EOF
)

# Call MCP via mcp-remote
RESPONSE=$(echo "$REQUEST" | npx -y mcp-remote "$MCP_URL" 2>/dev/null || echo '{"ok":false,"error":"mcp-remote failed"}')

echo "$RESPONSE"
