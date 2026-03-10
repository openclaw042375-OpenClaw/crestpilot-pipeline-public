# Phase 2 Automation Plan

## Overview
Production-ready automation scaffolding for 12 imported skills across 6 workflow categories.

## Workflow Categories

### 1. Content Generation (`content`)
**Skills:** firecrawl, openai-image-gen, video-frames  
**Queue:** `automation/queues/content/`  
**Purpose:** AI-powered marketing content creation (UGC for TikTok/Instagram/Facebook)

### 2. Lead Generation (`leadgen`)
**Skills:** firecrawl, reddit-readonly, tavily-mcp, agentmail  
**Queue:** `automation/queues/leads/`  
**Purpose:** Website builds + lead gen for companies with poor web presence

### 3. Revenue Operations (`revenue`)
**Skills:** agentmail, gog (Gmail/Calendar), xurl  
**Queue:** `automation/queues/revenue/`  
**Purpose:** Client communication, invoicing, outreach automation

### 4. SEO Research (`seo`)
**Skills:** firecrawl, tavily-mcp, reddit-readonly  
**Queue:** `automation/queues/seo/`  
**Purpose:** Competitive research, trending topics, content optimization

### 5. Hospice Compliance (`compliance`)
**Skills:** gog (Sheets/Docs), agentmail, himalaya  
**Queue:** `automation/queues/hospice/`  
**Purpose:** Healthcare compliance tracking, documentation, email workflows

### 6. Campaign Execution (`campaigns`)
**Skills:** xurl, slack, message  
**Queue:** `automation/queues/campaigns/`  
**Purpose:** Social media posting, notifications, cross-platform coordination

---

## Cron Schedule Recommendations

### Production Schedule

```cron
# Content workflow - 4x daily during business hours (EST)
0 9,12,15,18 * * * cd /Users/openclaw/.openclaw/workspace && ./scripts/phase2_automation_runner.sh content >> automation/output/cron.log 2>&1

# Lead gen - 2x daily (morning research + afternoon outreach)
0 10,16 * * 1-5 cd /Users/openclaw/.openclaw/workspace && ./scripts/phase2_automation_runner.sh leadgen >> automation/output/cron.log 2>&1

# Revenue ops - Daily morning check
30 9 * * 1-5 cd /Users/openclaw/.openclaw/workspace && ./scripts/phase2_automation_runner.sh revenue >> automation/output/cron.log 2>&1

# SEO research - Weekly on Monday mornings
0 8 * * 1 cd /Users/openclaw/.openclaw/workspace && ./scripts/phase2_automation_runner.sh seo >> automation/output/cron.log 2>&1

# Hospice compliance - Daily at 11am EST (mid-morning review)
0 11 * * 1-5 cd /Users/openclaw/.openclaw/workspace && ./scripts/phase2_automation_runner.sh compliance >> automation/output/cron.log 2>&1

# Campaign execution - 3x daily for social posting windows
0 8,13,19 * * * cd /Users/openclaw/.openclaw/workspace && ./scripts/phase2_automation_runner.sh campaigns >> automation/output/cron.log 2>&1

# All workflows health check - Nightly at 11pm
0 23 * * * cd /Users/openclaw/.openclaw/workspace && ./scripts/phase2_automation_runner.sh all >> automation/output/cron.log 2>&1

# Reports
0 0 * * * cd /Users/openclaw/.openclaw/workspace && ./scripts/phase2_generate_reports.sh daily >> automation/output/cron.log 2>&1
0 1 * * 1 cd /Users/openclaw/.openclaw/workspace && ./scripts/phase2_generate_reports.sh weekly >> automation/output/cron.log 2>&1
0 2 1 * * cd /Users/openclaw/.openclaw/workspace && ./scripts/phase2_generate_reports.sh monthly >> automation/output/cron.log 2>&1
```

### Development/Testing Schedule

```cron
# Light testing - run workflows every 2 hours
0 */2 * * * cd /Users/openclaw/.openclaw/workspace && ./scripts/phase2_automation_runner.sh all >> automation/output/cron.log 2>&1

# Daily report only
0 8 * * * cd /Users/openclaw/.openclaw/workspace && ./scripts/phase2_generate_reports.sh daily >> automation/output/cron.log 2>&1
```

---

## Script Mapping

| Script | Purpose | Arguments | Output |
|--------|---------|-----------|--------|
| `scripts/phase2_automation_runner.sh` | Execute workflow checks | `{content\|leadgen\|revenue\|seo\|compliance\|all}` | `automation/output/run_<workflow>_<timestamp>.log` |
| `scripts/phase2_generate_reports.sh` | Generate status reports | `{daily\|weekly\|monthly}` (default: daily) | `docs/skill-import/reports/<type>-<date>.md` |

---

## State Management

### Directory Structure
```
automation/
├── queues/           # Input queues (add work items here)
│   ├── content/
│   ├── leads/
│   ├── campaigns/
│   ├── seo/
│   ├── hospice/
│   └── revenue/
├── state/            # Workflow state tracking (JSON)
│   └── last_run_<workflow>.json
└── output/           # Execution logs
    └── run_<workflow>_<timestamp>.log
```

### State Schema
```json
{
  "workflow": "content",
  "timestamp": "2026-03-08T23:18:00Z",
  "logfile": "/Users/openclaw/.openclaw/workspace/automation/output/run_content_20260308_231800.log",
  "status": "completed"
}
```

---

## Next Steps

1. **Manual testing:** Run each workflow individually to verify behavior
2. **Add sample queue items:** Populate queues with test data
3. **Install cron jobs:** Choose production or dev schedule above
4. **Monitor logs:** Check `automation/output/` for execution history
5. **Review reports:** Daily reports auto-generate status summaries

---

**Last Updated:** 2026-03-08  
**Owner:** rasco (autonomous agent)
