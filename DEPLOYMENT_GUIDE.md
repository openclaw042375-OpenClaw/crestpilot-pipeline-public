# Multi-Agent System Deployment Guide

**Date:** 2026-02-28  
**System:** 4 Autonomous Agents (Zero Signal + Next Year Hospice)  
**Status:** Ready for deployment

---

## System Overview

### **Agents & Responsibilities**

| Agent | Company | Model | Role | Telegram Topic |
|-------|---------|-------|------|----------------|
| **lead-scout** | Zero Signal | Grok | Find website prospects, build demos | Lead Scout Updates |
| **video-marketer** | Zero Signal | Local Llama | Run video pipeline (3x daily) | Video Marketing |
| **sales-tracker** | Zero Signal | Grok | Monitor Stripe, instant alerts | Sales Alerts |
| **hospice-marketer** | Next Year Hospice | Grok | B2B lead gen for facilities | Hospice Marketing |

### **Cost Breakdown (Monthly Estimate)**

| Agent | Daily API Calls | Model Cost | Monthly Estimate |
|-------|----------------|------------|------------------|
| lead-scout | ~30 (Grok) + 10 Sonnet spawns | $0.20/$0.50 Grok, $3/$15 Sonnet | ~$20-40 |
| video-marketer | 0 (local) | $0 | $0 |
| sales-tracker | ~100-500 (webhook driven) | $0.20/$0.50 | ~$5-10 |
| hospice-marketer | ~30 (Grok) + 20 Sonnet spawns | $0.20/$0.50 Grok, $3/$15 Sonnet | ~$30-50 |
| **TOTAL** | | | **~$55-100/month** |

Compare to manual: 4 virtual employees at $500/mo each = $2,000/mo savings.

---

## Installation Steps

### **Step 1: Backup Current System**

```bash
cd /Users/openclaw/.openclaw
mkdir -p _backup_$(date +%Y%m%d)
cp openclaw.json _backup_$(date +%Y%m%d)/
cp -r workspace _backup_$(date +%Y%m%d)/
```

### **Step 2: Deploy Updated openclaw.json**

```bash
# Replace openclaw.json with new multi-agent config
cp /path/to/outputs/openclaw.json /Users/openclaw/.openclaw/openclaw.json

# Restart gateway to load new config
openclaw gateway restart
```

### **Step 3: Create Agent Workspaces**

```bash
cd /Users/openclaw/.openclaw

# Create workspace directories
mkdir -p workspace-lead-scout/{leads,demos,scripts}
mkdir -p workspace-video-marketer  # Already exists from pipeline
mkdir -p workspace-sales-tracker/{sales,failed_notifications,scripts}
mkdir -p workspace-hospice-marketer/{leads,scripts}

# Deploy SOUL.md files
cp /path/to/outputs/workspace-lead-scout/SOUL.md workspace-lead-scout/
cp /path/to/outputs/workspace-video-marketer/SOUL.md workspace-video-marketer/
cp /path/to/outputs/workspace-sales-tracker/SOUL.md workspace-sales-tracker/
cp /path/to/outputs/workspace-hospice-marketer/SOUL.md workspace-hospice-marketer/

# Copy shared files (TOOLS.md, MEMORY.md, etc.) to each workspace
for workspace in workspace-lead-scout workspace-video-marketer workspace-sales-tracker workspace-hospice-marketer; do
  cp /path/to/outputs/TOOLS.md $workspace/
  cp /path/to/outputs/SCHEMA.md $workspace/
  cp /path/to/outputs/OPERATING_GUIDE.md $workspace/
  cp /path/to/outputs/AGENTS.md $workspace/
  cp /path/to/outputs/IDENTITY.md $workspace/
  touch $workspace/MEMORY.md  # Create empty, agents will populate
  touch $workspace/PROJECTS.md
done
```

### **Step 4: Set Up Telegram Topics**

In your Telegram group, create 4 topics (or let auto-create do it):

1. **Lead Scout Updates** (lead-scout posts here)
2. **Video Marketing** (video-marketer posts here)
3. **Sales Alerts** (sales-tracker posts here)
4. **Hospice Marketing** (hospice-marketer posts here)

OpenClaw should auto-create these when agents first post (if `topics.autoCreate: true` in config).

### **Step 5: Configure Stripe Webhook (sales-tracker)**

1. Go to Stripe Dashboard → Developers → Webhooks
2. Click "Add endpoint"
3. URL: `https://YOUR-DOMAIN/webhooks/stripe` (you'll need to set up a public endpoint)
4. Select events:
   - `payment_intent.succeeded`
   - `charge.succeeded`
   - `charge.refunded`
   - `charge.dispute.created`
5. Copy the **Webhook signing secret** (starts with `whsec_`)
6. Add to openclaw.json:
   ```bash
   # Edit openclaw.json
   "env": {
     "STRIPE_WEBHOOK_SECRET": "whsec_YOUR_SECRET_HERE"
   }
   ```

**Note:** You'll need to expose a webhook endpoint. Options:
- **ngrok** (quick testing): `ngrok http 18790`
- **Cloudflare Tunnel** (production)
- **Your own server** with reverse proxy

### **Step 6: Create Cron Jobs**

```bash
# Lead Scout - Daily at 9 AM ET
openclaw cron create \
  --agent lead-scout \
  --name "Daily Lead Prospecting" \
  --cron "0 9 * * *" \
  --timezone "America/New_York" \
  --command "node /Users/openclaw/.openclaw/workspace-lead-scout/scripts/find-leads.js"

# Video Marketer - 3x daily (already set up from pipeline)
# Existing crons at 8 AM, 1 PM, 6 PM ET should continue working

# Sales Tracker - Backup check every 30 minutes
openclaw cron create \
  --agent sales-tracker \
  --name "Stripe Backup Check" \
  --cron "*/30 * * * *" \
  --timezone "America/New_York" \
  --command "node /Users/openclaw/.openclaw/workspace-sales-tracker/scripts/check-stripe-backup.js"

# Hospice Marketer - Weekly on Monday 10 AM ET
openclaw cron create \
  --agent hospice-marketer \
  --name "Weekly Hospice Outreach" \
  --cron "0 10 * * 1" \
  --timezone "America/New_York" \
  --command "node /Users/openclaw/.openclaw/workspace-hospice-marketer/scripts/generate-leads.js"

# Memory Consolidation - 2 AM ET daily (main agent)
openclaw cron create \
  --agent main \
  --name "Memory Consolidation" \
  --cron "0 2 * * *" \
  --timezone "America/New_York" \
  --command "bash /Users/openclaw/.openclaw/workspace/maintenance/consolidate.sh"
```

### **Step 7: Verify Setup**

```bash
# List all agents (should show 5: main + 4 specialists)
openclaw agents list

# List all cron jobs (should show 7-8 total)
openclaw cron list

# Check gateway status
openclaw gateway status

# Test Telegram connectivity
openclaw test telegram
```

---

## What to Build Next

The SOUL files define what each agent does, but the **automation scripts** need to be written:

### **Immediate (Carlos or OpenClaw can build):**

1. **lead-scout automation:**
   - `workspace-lead-scout/scripts/find-leads.js`
   - Web scraper for businesses
   - Demo site builder (calls Sonnet subagent)
   - Email drafter
   - CRM saver

2. **sales-tracker automation:**
   - `workspace-sales-tracker/scripts/stripe-webhook-listener.js`
   - Express.js server listening on port 18790
   - Verifies webhook signatures
   - Parses events and posts to Telegram
   
   - `workspace-sales-tracker/scripts/check-stripe-backup.js`
   - Cron backup: fetches recent charges via Stripe API
   - Compares against sales/ directory
   - Alerts on missed webhooks

3. **hospice-marketer automation:**
   - `workspace-hospice-marketer/scripts/generate-leads.js`
   - Scrapes state license databases
   - Finds facility decision-makers
   - Calls Sonnet subagent for email drafting
   - Saves to CRM

### **Video-marketer:**
Already operational! No new scripts needed — existing pipeline continues.

---

## Testing Each Agent

### **Test lead-scout manually:**
```bash
# Trigger cron job now
openclaw cron run <LEAD_SCOUT_CRON_UUID>

# Or run script directly
cd /Users/openclaw/.openclaw/workspace-lead-scout
node scripts/find-leads.js

# Check output
ls -la leads/
cat leads/2026-02-28-*.json

# Check Telegram topic "Lead Scout Updates"
```

### **Test video-marketer:**
Already tested — run existing pipeline:
```bash
bash /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/run_pipeline.sh
```

### **Test sales-tracker:**
```bash
# Start webhook listener
node /Users/openclaw/.openclaw/workspace-sales-tracker/scripts/stripe-webhook-listener.js

# In another terminal, send test webhook via Stripe CLI:
stripe trigger payment_intent.succeeded

# Check Telegram topic "Sales Alerts"
```

### **Test hospice-marketer manually:**
```bash
openclaw cron run <HOSPICE_MARKETER_CRON_UUID>

# Or run script directly
cd /Users/openclaw/.openclaw/workspace-hospice-marketer
node scripts/generate-leads.js

# Check output
ls -la leads/2026-W*/
cat leads/2026-W09/*.json

# Check Telegram topic "Hospice Marketing"
```

---

## Monitoring & Maintenance

### **Daily Checks (Automated via Heartbeat or Cron)**

```bash
# Check all agents are running
openclaw agents status

# Check recent cron runs
openclaw cron runs --last 24h

# Check for failed runs
openclaw cron runs --failed

# View Telegram topics for agent updates
```

### **Weekly Review**

- Lead Scout: Review leads/ directory, approve/reject prospects
- Video Marketer: Check video engagement on X, adjust script themes
- Sales Tracker: Verify all sales were captured (compare Stripe dashboard vs. alerts)
- Hospice Marketer: Review facility leads, send approved emails

### **Monthly Cleanup**

```bash
# Archive old leads (keep last 60 days)
find /Users/openclaw/.openclaw/workspace-lead-scout/leads -type f -mtime +60 -exec mv {} archive/ \;

# Archive old videos (keep last 30 days)
find /Users/openclaw/.openclaw/workspace/video_library -name "*.mp4" -mtime +30 -exec mv {} archive/ \;

# Archive old sales records (keep last 90 days for accounting)
find /Users/openclaw/.openclaw/workspace-sales-tracker/sales -type f -mtime +90 -exec mv {} archive/ \;
```

---

## Cost Optimization Tips

1. **Use local Llama for simple tasks** (video-marketer already does this)
2. **Batch API calls** (don't call Sonnet for every single lead — batch 10 at once)
3. **Cache results** (don't re-scrape the same business twice)
4. **Monitor usage** via OpenRouter dashboard monthly

---

## Troubleshooting

**Agent not posting to Telegram:**
- Check `openclaw.json` → `agents.list[].telegram.topic` matches exact topic name
- Verify Telegram bot has access to group and can create topics
- Test: `openclaw test telegram`

**Cron job not running:**
- List jobs: `openclaw cron list`
- Check run history: `openclaw cron runs <UUID>`
- View logs: `openclaw cron logs <UUID>`

**Webhook not receiving Stripe events:**
- Verify endpoint is publicly accessible (test with curl)
- Check webhook signing secret matches
- View Stripe Dashboard → Webhooks → Recent deliveries

**Subagents using wrong model:**
- Check `agents.list[].subagents.model.primary` in openclaw.json
- Ensure no `fallbacks` array (prevents accidental switching)

---

## Next Steps

1. ✅ Deploy openclaw.json (done above)
2. ✅ Create agent workspaces (done above)
3. ✅ Set up Telegram topics (done above)
4. ⏳ Build automation scripts (lead-scout, sales-tracker, hospice-marketer)
5. ⏳ Set up Stripe webhook endpoint
6. ⏳ Test each agent individually
7. ⏳ Monitor for 1 week, adjust as needed

**Want me to build the automation scripts next?** I can generate:
- `find-leads.js` (lead-scout)
- `stripe-webhook-listener.js` + `check-stripe-backup.js` (sales-tracker)
- `generate-leads.js` (hospice-marketer)

Let me know which to prioritize!
