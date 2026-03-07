# OpenClaw System Files - Mac Migration Guide

**Date:** 2026-02-28  
**Status:** Ready for deployment  
**Platform:** macOS (migrated from Windows)

---

## What Changed

### 1. Model Routing Simplified
**OLD:** Grok (orchestrator) → Sonnet (coder) → Kimi (reviewer)  
**NEW:** Grok (orchestrator/planner) → Sonnet (coder/writer)

**Why:** Kimi reviewer added complexity without value. Sonnet writes quality code first time. Cost savings: 2 API calls instead of 4.

### 2. Public Posting Autonomy
**REMOVED** from "Ask First" section in SOUL.md

**Why:** Your video pipeline (script → HeyGen → X) is an established automated workflow. Ad-hoc posting still requires approval.

### 3. Platform Migration
**Windows paths** → **Mac paths**
- `C:\Users\crodr\` → `/Users/openclaw/`
- All environment references updated

### 4. Video Pipeline Integrated
**3-cron system documented** in TOOLS.md and MEMORY.md:
- Runs 3x daily (8 AM, 1 PM, 6 PM ET)
- Script generation → HeyGen → download → X post → archive
- Fully autonomous, operational since 2026-02-27

### 5. Nightly Memory Consolidation
**2 AM cron job** added for automated memory maintenance:
- Snapshots → parse daily logs → dedupe → quality checks → index rebuild → report
- See MAINTENANCE.md for full spec
- Consolidation script ready at `consolidate.sh`

---

## Files Included

### Core System Files (9 files)
1. **SOUL.md** - Agent identity and autonomy rules
2. **USER.md** - Carlos's profile and working style
3. **TOOLS.md** - Environment setup, model routing, video pipeline
4. **MEMORY.md** - Long-term curated memory (preferences, environment, decisions)
5. **PROJECTS.md** - Active project state
6. **SCHEMA.md** - Fact format and memory structure
7. **AGENTS.md** - Workspace instructions
8. **IDENTITY.md** - Agent personality
9. **OPERATING_GUIDE.md** - How the 3-layer memory system works

### Maintenance Files (2 files)
10. **MAINTENANCE.md** - Nightly consolidation specification
11. **consolidate.sh** - 2 AM cron job implementation (bash script)

---

## Installation Steps

### Step 1: Backup Current Files
```bash
cd /Users/openclaw/.openclaw/workspace
mkdir -p _backup_pre-migration
cp *.md _backup_pre-migration/
```

### Step 2: Deploy Updated Files
```bash
# Copy all .md files from outputs directory
cp /path/to/outputs/*.md /Users/openclaw/.openclaw/workspace/

# Create maintenance directory and copy script
mkdir -p /Users/openclaw/.openclaw/workspace/maintenance
cp /path/to/outputs/consolidate.sh /Users/openclaw/.openclaw/workspace/maintenance/
chmod +x /Users/openclaw/.openclaw/workspace/maintenance/consolidate.sh
```

### Step 3: Create Memory Directory Structure
```bash
cd /Users/openclaw/.openclaw/workspace
mkdir -p memory/_backups memory/_reports memory/_index
```

### Step 4: Set Up 2 AM Consolidation Cron
```bash
openclaw cron create \
  --name "Memory Consolidation" \
  --cron "0 2 * * *" \
  --timezone "America/New_York" \
  --command "bash /home/node/.openclaw/workspace/maintenance/consolidate.sh"
```

Verify it was created:
```bash
openclaw cron list
```

### Step 5: Verify Setup
```bash
# Check files are in place
ls -la /Users/openclaw/.openclaw/workspace/*.md

# Check memory structure
ls -la /Users/openclaw/.openclaw/workspace/memory/

# Check cron jobs (should show 4 total: 3 video pipeline + 1 memory consolidation)
openclaw cron list
```

---

## Model Routing Reference

| Model | Role | When to Use | Cost |
|-------|------|-------------|------|
| **Grok 4.1** | Orchestrator/Planner | Planning, task breakdown, simple questions, brainstorming | $0.20/$0.50 per M tokens |
| **Sonnet 4.5** | Coder/Writer | All code, technical docs, complex analysis, user-facing output | $3/$15 per M tokens |
| **Llama 3.2 (local)** | Heartbeat | Periodic checks, zero-cost operations | Free |

**Decision tree:**
- User-facing or deployed? → **Sonnet**
- Internal planning or throwaway? → **Grok**
- Heartbeat check? → **Local Llama**

---

## What's Preserved

✅ All your current memory facts (MEMORY.md)  
✅ Current project status (PROJECTS.md)  
✅ Agent personality and identity  
✅ Video pipeline configuration (3-cron system)  
✅ Heartbeat using local Llama (free)  
✅ All custom workflows and preferences

---

## What's New

✅ Simplified 2-model routing (Grok + Sonnet)  
✅ Public posting allowed via automated pipelines  
✅ Mac-native paths throughout  
✅ 2 AM memory consolidation cron job  
✅ Video pipeline fully documented in system files

---

## Next Steps After Installation

1. **Test the consolidation script manually:**
   ```bash
   bash /Users/openclaw/.openclaw/workspace/maintenance/consolidate.sh
   ```
   Check output in `memory/_reports/` and `memory/_backups/`

2. **Verify video pipeline still works:**
   ```bash
   openclaw cron list
   # Find video pipeline job UUID
   openclaw cron run <UUID>
   ```

3. **Monitor first automatic consolidation** (tonight at 2 AM):
   ```bash
   # Next morning, check the report
   cat /Users/openclaw/.openclaw/workspace/memory/_reports/2026-03-01.md
   ```

4. **Update openclaw.json if needed** to reflect Grok + Sonnet routing:
   ```json
   {
     "models": {
       "primary": "openrouter/x-ai/grok-4.1-fast",
       "fallback": "openrouter/anthropic/claude-sonnet-4.5"
     }
   }
   ```

---

## Troubleshooting

**Issue:** Consolidation script fails  
**Fix:** Check permissions: `chmod +x /Users/openclaw/.openclaw/workspace/maintenance/consolidate.sh`

**Issue:** Cron job doesn't run  
**Fix:** Verify timezone setting and check cron logs: `openclaw cron runs <UUID>`

**Issue:** Video pipeline breaks  
**Fix:** Video pipeline is independent of these changes. Refer to `ZERO_SIGNAL_PIPELINE_HANDOFF_v2.md`

---

## Questions?

All documentation is self-contained in the system files. Key references:
- How memory works → `OPERATING_GUIDE.md`
- What to do each session → `AGENTS.md`
- Environment setup → `TOOLS.md`
- Consolidation process → `MAINTENANCE.md`
