# Phase 2 Runbook - Operator Guide

## Quick Reference

### Run a Workflow
```bash
cd /Users/openclaw/.openclaw/workspace
./scripts/phase2_automation_runner.sh <workflow>
```

**Valid workflows:** `content`, `leadgen`, `revenue`, `seo`, `compliance`, `all`

### Generate a Report
```bash
cd /Users/openclaw/.openclaw/workspace
./scripts/phase2_generate_reports.sh [daily|weekly|monthly]
```

### Check Queue Status
```bash
# Count items in specific queue
find automation/queues/content -type f | wc -l

# List all queue counts
for q in content leads campaigns seo hospice revenue; do
  echo "$q: $(find automation/queues/$q -type f 2>/dev/null | wc -l)"
done
```

### View Recent Logs
```bash
# Latest run log
ls -t automation/output/run_*.log | head -1 | xargs tail -f

# All logs from last 24h
find automation/output -name "run_*.log" -mtime -1 -exec tail -n 20 {} \;
```

---

## Workflow Details

### Content Generation
**Purpose:** AI content creation for social media  
**Queue:** `automation/queues/content/`  
**Skills:** firecrawl, openai-image-gen, video-frames  
**Typical items:** Image prompts, video scripts, research URLs

**Example queue item:**
```bash
echo "prompt: futuristic city skyline at sunset, cyberpunk aesthetic" > automation/queues/content/img_$(date +%s).txt
```

### Lead Generation
**Purpose:** Website client prospecting  
**Queue:** `automation/queues/leads/`  
**Skills:** firecrawl, reddit-readonly, tavily-mcp, agentmail  
**Typical items:** Business categories, search queries, contact forms

**Example queue item:**
```bash
echo "category: plumbing companies in Atlanta with no website" > automation/queues/leads/search_$(date +%s).txt
```

### Revenue Operations
**Purpose:** Client communication and billing  
**Queue:** `automation/queues/revenue/`  
**Skills:** agentmail, gog, xurl  
**Typical items:** Invoice drafts, follow-up emails, payment reminders

### SEO Research
**Purpose:** Competitive analysis and trending topics  
**Queue:** `automation/queues/seo/`  
**Skills:** firecrawl, tavily-mcp, reddit-readonly  
**Typical items:** Competitor URLs, keyword lists, subreddit targets

### Hospice Compliance
**Purpose:** Healthcare documentation and tracking  
**Queue:** `automation/queues/hospice/`  
**Skills:** gog (Sheets/Docs), agentmail, himalaya  
**Typical items:** Compliance checklists, report templates, audit requests

### Campaign Execution
**Purpose:** Multi-platform social posting  
**Queue:** `automation/queues/campaigns/`  
**Skills:** xurl, slack, message  
**Typical items:** Scheduled tweets, notification batches, cross-posts

---

## Common Operations

### Add Work to Queue
```bash
# Content generation request
cat > automation/queues/content/task_$(date +%s).json <<EOF
{
  "type": "image",
  "prompt": "professional headshot, business casual, office background",
  "style": "photorealistic"
}
EOF

# Lead gen search
echo "niche: local HVAC companies without Google Business" > automation/queues/leads/hvac_search.txt
```

### Clear a Queue
```bash
# Archive instead of delete
mkdir -p automation/queues/archive/$(date +%Y%m%d)
mv automation/queues/content/* automation/queues/archive/$(date +%Y%m%d)/
```

### Force Run All Workflows
```bash
./scripts/phase2_automation_runner.sh all
```

### Emergency Stop
```bash
# Kill any running automation processes
pkill -f phase2_automation_runner

# Check cron status
crontab -l | grep phase2
```

---

## Troubleshooting

### Issue: Script exits with "Invalid workflow"
**Cause:** Typo in workflow argument  
**Fix:** Use exact names: `content`, `leadgen`, `revenue`, `seo`, `compliance`, `all`

```bash
# Wrong
./scripts/phase2_automation_runner.sh contents  # ❌

# Correct
./scripts/phase2_automation_runner.sh content   # ✅
```

### Issue: No logs generated
**Cause:** Permissions or missing output directory  
**Fix:**
```bash
# Check directory exists
ls -ld automation/output

# Create if missing
mkdir -p automation/output

# Fix permissions
chmod +w automation/output
```

### Issue: Script not executable
**Fix:**
```bash
chmod +x scripts/phase2_automation_runner.sh
chmod +x scripts/phase2_generate_reports.sh
```

### Issue: State files corrupted
**Cause:** Interrupted run or disk full  
**Fix:**
```bash
# Backup old state
mv automation/state automation/state.backup_$(date +%s)
mkdir -p automation/state

# Re-run workflows to regenerate
./scripts/phase2_automation_runner.sh all
```

### Issue: Queue processing stuck
**Symptom:** Same queue count after multiple runs  
**Debug:**
```bash
# Check last run status
cat automation/state/last_run_content.json

# Examine queue files
ls -lah automation/queues/content/

# Check logs for errors
tail -100 automation/output/run_content_*.log | grep -i error
```

### Issue: Reports not generating
**Fix:**
```bash
# Ensure jq is installed (for JSON parsing)
which jq || brew install jq  # macOS
which jq || sudo apt install jq  # Linux

# Manually generate
./scripts/phase2_generate_reports.sh daily
```

---

## Monitoring & Alerts

### Daily Health Check
```bash
# Run this each morning
./scripts/phase2_generate_reports.sh daily | grep "Next Actions"
```

### Queue Backup
```bash
# Weekly queue snapshot
tar -czf automation/backups/queues_$(date +%Y%m%d).tar.gz automation/queues/
```

### Log Rotation
```bash
# Delete logs older than 30 days
find automation/output -name "run_*.log" -mtime +30 -delete
```

---

## Cron Installation

### Install Production Schedule
```bash
# Edit crontab
crontab -e

# Copy schedule from PHASE2_AUTOMATION_PLAN.md
# Save and exit

# Verify installation
crontab -l | grep phase2
```

### Test Cron Job Manually
```bash
# Run as cron would (without tty)
cd /Users/openclaw/.openclaw/workspace && ./scripts/phase2_automation_runner.sh content >> automation/output/cron.log 2>&1

# Check output
tail automation/output/cron.log
```

---

## Performance Tuning

### High-Volume Queues
If a queue consistently has >100 items:
1. Increase cron frequency for that workflow
2. Consider batching queue processing (future enhancement)
3. Archive or expire old items

### Resource Limits
Current design is **deterministic checks only** - no external API calls. Safe for frequent runs.

---

## Security Notes

- Scripts do **NOT** send external messages
- Queue files can contain sensitive data - restrict permissions
- Logs may contain business info - rotate/archive regularly
- State files are JSON - safe to version control if sanitized

---

## Support Escalation

1. Check logs: `automation/output/run_*.log`
2. Verify queue structure: `ls -R automation/queues/`
3. Review state: `cat automation/state/last_run_<workflow>.json`
4. Generate fresh report: `./scripts/phase2_generate_reports.sh daily`
5. If issue persists, escalate to Carlos with logs attached

---

**Last Updated:** 2026-03-08  
**Maintainer:** rasco (autonomous agent)  
**Version:** 2.0 (Phase 2 Implementation)
