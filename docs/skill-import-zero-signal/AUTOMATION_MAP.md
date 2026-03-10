# Zero Signal News - Automation & Skill Mapping

**Date:** 2026-03-08  
**Purpose:** Map imported skills to Zero Signal News workflow stages

## Zero Signal News Workflow Stages

```
┌──────────────┐
│  RESEARCH    │ → Discover topics, track trends, competitive analysis
└──────┬───────┘
       ↓
┌──────────────┐
│  PLANNING    │ → Editorial calendar, content strategy, topic clustering
└──────┬───────┘
       ↓
┌──────────────┐
│  PRODUCTION  │ → Write articles, optimize copy, brand consistency
└──────┬───────┘
       ↓
┌──────────────┐
│ OPTIMIZATION │ → SEO audit, keyword targeting, content refinement
└──────┬───────┘
       ↓
┌──────────────┐
│ DISTRIBUTION │ → Publish, social posting, newsletter delivery
└──────┬───────┘
       ↓
┌──────────────┐
│  ENGAGEMENT  │ → Reader retention, metrics, growth optimization
└──────────────┘
```

## Skill-to-Stage Mapping

### 🔍 RESEARCH Stage
**Skills:** 3 skills
- `competitive-teardown` - Analyze other tech news sources, identify gaps
- `seo-audit` - Research keyword opportunities, trending searches
- `ai-seo` - Discover emerging AI/tech keywords, content gaps

**Automation Opportunities:**
- Weekly competitive scan (automated reports)
- Daily keyword trend monitoring
- Topic opportunity alerts

---

### 📋 PLANNING Stage
**Skills:** 1 skill
- `content-strategy` - Build editorial calendar, plan topic clusters, align with audience

**Automation Opportunities:**
- Monthly editorial calendar generation
- Topic cluster mapping for tech verticals (AI, crypto, dev tools)
- Content gap analysis from research inputs

---

### ✍️ PRODUCTION Stage
**Skills:** 2 skills
- `content-production` - Full article creation pipeline, brand voice, workflow
- `copywriting` - Headlines, hooks, CTAs, persuasive newsletter copy

**Automation Opportunities:**
- Article template scaffolding
- Brand voice validation (automated checks)
- Headline A/B variant generation

---

### 🎯 OPTIMIZATION Stage
**Skills:** 2 skills
- `seo-audit` - On-page SEO review, meta tags, technical optimization
- `ai-seo` - Advanced keyword integration, AI search optimization

**Automation Opportunities:**
- Pre-publish SEO checklist validation
- Automated meta description generation
- Internal linking suggestions

---

### 📡 DISTRIBUTION Stage
**Skills:** 2 skills
- `social-content` - Create platform-specific posts (X, LinkedIn, etc.)
- `social-media-manager` - Schedule, publish, manage accounts

**Automation Opportunities:**
- Auto-generate social snippets from articles
- Scheduled multi-platform posting
- Cross-post to newsletter subscribers

---

### 📊 ENGAGEMENT Stage
**Skills:** 2 skills
- `customer-success-manager` - Reader retention, engagement strategies
- `revenue-operations` - Growth metrics, funnel optimization, subscriber tracking

**Automation Opportunities:**
- Weekly engagement reports
- Churn risk detection
- Growth experiment tracking

---

### 🛠️ OPERATIONAL (Cross-Cutting)
**Skills:** 2 skills
- `runbook-generator` - Document editorial processes, publishing checklists
- `changelog-generator` - Generate "What's New" digests, tech update summaries

**Automation Opportunities:**
- Automated workflow documentation updates
- Tech news digest compilation (daily/weekly)
- Process improvement tracking

---

## High-Priority Automation Workflows

### 1. **Daily Research Brief** (Morning Automation)
**Triggers:** 8:00 AM EST daily  
**Skills Used:** competitive-teardown, ai-seo, seo-audit  
**Output:** Slack/email digest with trending topics, keyword opportunities, competitive moves

### 2. **Article Production Pipeline** (On-Demand)
**Trigger:** Manual or scheduled (e.g., Mon/Wed/Fri)  
**Skills Used:** content-strategy → content-production → copywriting → seo-audit  
**Output:** Draft article in staging, SEO-optimized, ready for review

### 3. **Multi-Channel Distribution** (Post-Publish)
**Trigger:** Article published webhook  
**Skills Used:** social-content → social-media-manager  
**Output:** Auto-generated social posts scheduled across platforms

### 4. **Weekly Growth Report** (Sunday Nights)
**Trigger:** 8:00 PM EST Sundays  
**Skills Used:** customer-success-manager, revenue-operations  
**Output:** PDF/Markdown report with subscriber growth, engagement metrics, churn analysis

---

## Integration Points with Existing Zero Signal Infrastructure

### Current Pipeline Files
Located in: `/Users/openclaw/.openclaw/workspace/zero-signal-news/`

- `.pipeline-state.json` - Track automation state
- `workflow-orchestrator.sh` - Main pipeline script
- `config/` - Configuration for each stage
- `logs/` - Execution logs

### Skill Integration Strategy
1. Each skill gets a wrapper script in `zero-signal-news/lib/skills/`
2. Skills called via OpenClaw exec or direct invocation
3. State tracked in `.pipeline-state.json` for each workflow
4. Logs centralized in `logs/YYYY-MM-DD-{skill-name}.log`

### Example Invocation
```bash
# Research stage
./lib/skills/competitive-teardown.sh --format json > logs/2026-03-09-competitive.json
./lib/skills/ai-seo.sh --keywords "AI agents, LLMs" > logs/2026-03-09-keywords.json

# Planning stage
./lib/skills/content-strategy.sh --input logs/2026-03-09-*.json --output config/editorial-calendar.md

# Production stage
./lib/skills/content-production.sh --topic "AI Agent Workflows" --output drafts/article-001.md
```

---

## Skill Role Matrix (for AGENTS.md)

| Role | Primary Skills | Workflow Stage |
|------|---------------|----------------|
| **Research Agent** | competitive-teardown, ai-seo, seo-audit | Research |
| **Editorial Agent** | content-strategy, content-production, copywriting | Planning → Production |
| **Distribution Agent** | social-content, social-media-manager | Distribution |
| **Operations Agent** | runbook-generator, changelog-generator, customer-success-manager, revenue-operations | Engagement + Ops |

**Note:** Single agent can wear multiple hats, but separation enables parallel execution.

---

## Next Actions
1. ✅ Create import script for 12 selected skills
2. ⬜ Build wrapper scripts in `zero-signal-news/lib/skills/`
3. ⬜ Update `workflow-orchestrator.sh` to call skill wrappers
4. ⬜ Configure `.pipeline-state.json` schema for skill tracking
5. ⬜ Test end-to-end: Research → Planning → Production → Distribution
