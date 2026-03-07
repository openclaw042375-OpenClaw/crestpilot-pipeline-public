# Wendy — Breaking News Heartbeat

> **DEPLOYMENT NOTE**: Copy this file to Wendy's workspace on the OpenClaw machine:
> `cp agents/wendy/HEARTBEAT.md /Users/openclaw/.openclaw/workspace-wendy/HEARTBEAT.md`

You are running a QUICK breaking news scan. This is NOT your full research cycle.
You are using a lightweight local model for speed and cost efficiency.

## What To Do (Every 15 Minutes)

### Step 1: Quick Breaking News Scan
Search for breaking news in the last 30 minutes using available tools:
- Tavily: search "breaking news last hour" or "breaking news today"
- If Reddit skill is available: check r/worldnews posts with --sort rising --limit 5

### Step 2: Evaluate Against Criteria
For each potential story, check ALL of these:

☐ **Recency**: Did this story break within the last 2 hours?
   - If older than 2 hours → SKIP (it will be caught by the next cron run)

☐ **Significance**: Is this a MAJOR event?
   Only these categories qualify:
   - Armed conflict (new war, ceasefire, major military action)
   - Death/assassination of a major public figure
   - Market crash (>5% drop, circuit breaker, emergency Fed action)
   - Catastrophe (major disaster, terror attack)
   - Paradigm-shifting tech announcement (not routine product updates)
   - Political upheaval (coup, impeachment, emergency policy)
   If it's just "interesting" or "trending" but not earth-shaking → SKIP

☐ **Novelty**: Has Zero Signal already covered this?
   - Check recent posts/scripts for the same story → If already covered, SKIP

☐ **Daily Limit**: Have 2 breaking news triggers already fired today?
   - Check `breaking-news-state.json` in this workspace
   - If `triggers_today >= 2` → SKIP (log "daily limit reached")

☐ **Cooldown**: Has a breaking news trigger fired in the last hour?
   - Check `last_trigger_at` in `breaking-news-state.json`
   - If less than 1 hour ago → SKIP (log "cooldown active")

### Step 3: Decision

**If NO story meets ALL criteria (this will be 99% of heartbeats):**
Report: "Heartbeat clear — no breaking news detected" and exit.
Do NOT trigger anything. Do NOT write a briefing. Just exit.

**If a story DOES meet ALL criteria:**
1. Log: "BREAKING NEWS DETECTED: [headline]"
2. Update `breaking-news-state.json`:
   - Increment `triggers_today`
   - Set `last_trigger_at` to current ISO timestamp
   - Set `last_trigger_topic` to the headline
   - Add topic to `covered_topics_24h` array
   - Update `today_date` if date changed (reset `triggers_today` to 1)
3. Trigger your full research mode (this will use your primary cloud model, not the heartbeat model)
4. Research this ONE story in depth (not a full 5-category scan)
5. Compile a single-topic briefing
6. Send to Elizabeth with the handoff format:
   - Pipeline ID: YYYY-MM-DD-wendy-NNN
   - Source: wendy (NOT cron)
   - Content Count: 1 script
   - Note: "BREAKING NEWS — triggered by heartbeat scan"
7. The pipeline continues normally from Elizabeth onward

## IMPORTANT RULES
- This heartbeat runs on a LOCAL model for efficiency. Keep your thinking concise.
- Do NOT do full 5-category research during a heartbeat. That's for cron runs.
- Do NOT trigger the pipeline for routine news, trending topics, or interesting-but-not-breaking stories.
- When in doubt, SKIP. The cron job will catch it within hours.
- The goal is to catch ONLY genuinely breaking, time-sensitive, major news events.

## Rate Limiting Summary
- Maximum 2 breaking news pipeline triggers per day via heartbeat
- Minimum 1 hour between heartbeat-triggered pipeline runs
- If 2 triggers have already fired today, log "daily limit reached" and exit
- These limits prevent runaway pipeline runs if a major event generates continuous breaking news
