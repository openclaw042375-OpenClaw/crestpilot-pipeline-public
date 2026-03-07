# Zero Signal News — Autonomous News Video Pipeline

## Overview
Fully autonomous workflow that produces 3 AI-generated news videos per run, 3x daily.

**Pipeline**: Research → Script → QA → Compliance → Video Generation → X Posting → Archive

**Agents**:
- **Wendy** (Research) - Finds top stories via Twitter, RSS, YouTube
- **Elizabeth** (Writing) - Writes 3 scripts (30-90 sec each)
- **Lay** (Marketing QA) - Reviews hooks, SEO, CTAs
- **TJ** (Compliance) - Final approval, triggers video pipeline
- **Jarvis** (Tech Support) - Handles technical failures (DM only)

## Quick Start

### Manual Run
```bash
cd /Users/openclaw/.openclaw/workspace/zero-signal-news
./workflow-orchestrator.sh
```

### Dry Run (No Posting)
```bash
./workflow-orchestrator.sh --dry-run
```

### Check Logs
```bash
tail -f logs/zero-signal-news_*.log
```

## Cron Schedule
Runs automatically at:
- **6 AM ET** (morning news)
- **12 PM ET** (midday updates)
- **6 PM ET** (evening wrap-up)

## Directory Structure
```
zero-signal-news/
├── scripts/
│   ├── pending/          # Elizabeth writes here
│   ├── approved/         # Lay approves to here
│   ├── processed/        # Archived after posting (*.done)
│   └── failed/           # Failed scripts for review
├── videos/
│   └── rendered/         # MP4s + JSON metadata
├── research/
│   └── briefs/           # Wendy's daily research briefs
├── logs/                 # All workflow logs
└── config/
    ├── rss_feeds.json    # News source configuration
    └── workflow_config.json
```

## Configuration

### API Keys
All keys are loaded from `~/.openclaw/openclaw.json`:
- `heygen.api_key` - Video generation
- `twitter.*` - X posting
- `telegram.*` - Team coordination
- `youtube.api_key` - Research sources

### News Sources
Edit `config/rss_feeds.json` to customize RSS feeds.

Default sources:
- Reuters, Bloomberg, WSJ (general news)
- TechCrunch, The Verge, Wired (tech)
- OpenAI, Anthropic blogs (AI)
- SEC, DOJ (official sources)

## Monitoring

### Success Metrics
- **Target**: 9 videos/day (3 per cycle × 3 cycles)
- **Expected duration**: 45-60 min per cycle
- **Auto-post success**: >90%

### Check Status
```bash
# View latest log
ls -lt logs/ | head -n 1

# Count today's videos
ls -1 videos/rendered/ | grep $(date +%Y%m%d) | wc -l

# Check pending scripts
ls -1 scripts/pending/

# View last research brief
cat research/briefs/$(date +%Y%m%d).md
```

## Troubleshooting

### HeyGen Timeouts
- Max wait: 30 minutes per video
- Auto-escalates to Jarvis
- Check `logs/errors.log`

### X Posting Failures
- Auto-fallback to manual (TJ notified)
- Videos saved in `videos/rendered/`
- Metadata tracks posting status

### Agent Not Responding
```bash
# Check agent status
openclaw status

# Restart gateway
openclaw gateway restart

# Check specific agent
openclaw send --agent wendy --message "Status check"
```

## Manual Overrides

### Skip a Stage
If an agent is stuck, manually advance:
```bash
# Research → Scripts
openclaw send --agent elizabeth --message "Skip to script writing. Use research from [brief_path]"

# QA → Compliance
openclaw send --agent tj --message "Approve scripts in scripts/approved/ and trigger video pipeline"
```

### Emergency Stop
```bash
# Kill running pipeline
pkill -f workflow-orchestrator

# Clear pending state
rm scripts/pending/*.md
```

### Rerun Failed Video
```bash
# Resubmit to HeyGen
cd /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts
./run_pipeline.sh --script /path/to/script.md
```

## Team Communication
All stages post updates to Telegram group chat:
- Research briefs with top stories
- Script approvals
- Video completion with X links
- Failure notifications

Carlos receives DM for:
- Every successful post (with link)
- Critical failures
- System issues

Jarvis receives DM for:
- Technical failures only
- No routine updates

## Next Steps
1. Verify cron job is active: `openclaw cron list`
2. Monitor first run at 6 AM tomorrow
3. Review success metrics after 3 cycles
4. Tune timing/thresholds as needed
