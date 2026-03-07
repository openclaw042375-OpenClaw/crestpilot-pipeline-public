---
name: tavily-mcp
description: >-
  Access Tavily's advanced search and extraction tools via MCP (Model Context Protocol).
  Use for real-time web search with citations, intelligent content extraction from URLs,
  and domain-specific research. Ideal for research agents like Wendy who need trending topics,
  breaking news, and verified sources beyond basic RSS feeds.
---

# Tavily MCP Skill

Exec-based wrapper for Tavily MCP server via `mcp-remote` bridge.

## What This Provides

Two core capabilities from Tavily:

### 1. **tavily-search** — Real-Time Web Search
- Returns recent, relevant results with citations
- Configurable search depth (basic | advanced)
- Domain filtering and freshness controls
- Includes AI-generated answer summary (optional)

### 2. **tavily-extract** — Intelligent Content Extraction
- Extracts clean, structured content from URLs
- Handles paywalls and dynamic content better than basic scraping
- Returns markdown-formatted article text

## Usage

### Search

```bash
python3 {baseDir}/scripts/tavily-search-direct.py "query text" [max_results] [search_depth] [include_images] [include_answer]

# Examples
python3 {baseDir}/scripts/tavily-search-direct.py "breaking AI regulation news March 2026" 5 basic false true
python3 {baseDir}/scripts/tavily-search-direct.py "geopolitics Middle East conflict" 10 advanced false true
python3 {baseDir}/scripts/tavily-search-direct.py "trending AI startups funding" 10 advanced
```

**Parameters:**
1. `query` (required) — search query
2. `max_results` (default: 5) — number of results
3. `search_depth` (default: basic) — basic | advanced
4. `include_images` (default: false) — include image URLs
5. `include_answer` (default: true) — include AI summary

**Output:** JSON with `ok`, `results[]`, `answer` (if requested), `citations`

### Extract

```bash
bash {baseDir}/scripts/tavily-extract.sh "url1,url2,url3"

# Examples
bash {baseDir}/scripts/tavily-extract.sh "https://example.com/article"
bash {baseDir}/scripts/tavily-extract.sh "https://techcrunch.com/article1,https://wired.com/article2"
```

**Parameters:**
1. `urls` (required) — comma-separated list of URLs

**Output:** JSON with `ok`, `results[]` containing extracted content per URL

## Authentication

Uses Tavily API key from (in order of precedence):
1. `TAVILY_API_KEY` environment variable
2. `~/.openclaw/creds/tavily/api_key.txt`
3. `openclaw.json` env section

No additional setup needed — your existing Tavily key is auto-discovered.

## Use Cases for Research Agents

### Wendy's Daily Research
```bash
# Trending topics discovery
bash tavily-search.sh "trending AI news March 6 2026" 10 advanced

# Breaking news monitoring
bash tavily-search.sh "breaking news geopolitics" 5 basic

# Domain-specific research
bash tavily-search.sh "site:sec.gov AI regulation filings" 5 basic
```

### Content Extraction for Scripting
```bash
# Extract full article for Elizabeth
URL="https://techcrunch.com/2026/03/06/..."
bash tavily-extract.sh "$URL"
```

## Advantages Over Basic web_search

| Feature | web_search (Perplexity) | tavily-mcp |
|---------|------------------------|------------|
| Real-time search | ✅ | ✅ |
| Citations | ✅ | ✅ |
| AI summary | ✅ | ✅ |
| Search depth control | ❌ | ✅ (basic/advanced) |
| Domain filtering | ❌ | ✅ (site: syntax) |
| Content extraction | ❌ | ✅ (tavily-extract) |
| Image search | ❌ | ✅ (optional) |
| Multiple URL extraction | ❌ | ✅ |

## Error Handling

Failures return JSON with:
```json
{
  "ok": false,
  "error": "descriptive message"
}
```

Common errors:
- `TAVILY_API_KEY not found` — API key missing/invalid
- `mcp-remote failed` — npx or network issue
- `query required` — missing required parameter

## Dependencies

- `npx` (Node.js package runner) — ✅ installed
- `mcp-remote` package — auto-installed via `npx -y`
- Tavily API key — ✅ configured

## Integration with Zero Signal Workflow

Recommended for **Wendy (Research stage)**:

Add to Wendy's research process:
1. Use `tavily-search` for trending topic discovery
2. Use `tavily-extract` to pull full article content from promising URLs
3. Cross-reference with RSS feeds for sourcing diversity
4. Prioritize Tavily results for breaking/trending stories

## Troubleshooting

### "command not found: mcp-remote"
Run once to install:
```bash
npx -y mcp-remote --version
```

### Network timeouts
Increase timeout in script if needed:
```bash
export MCP_TIMEOUT_MS=30000
```

### Rate limiting
Tavily free tier: 1000 searches/month  
If you hit limits, consider upgrading or throttling requests.

## Testing

Quick validation:
```bash
cd ~/.openclaw/workspace/skills/tavily-mcp
bash scripts/tavily-search.sh "OpenClaw test query" 3 basic false true
```

Expected output: JSON with `ok: true` and search results array.
