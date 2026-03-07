# DEPLOY v5.0 — TJ Sub-Agent Posting + Wendy Breaking News Heartbeat

**Commit:** `929821e`
**Date:** March 7, 2026
**Prepared by:** Carlos + Claude (Architect)

---

## PREREQUISITE

You must be on the OpenClaw machine (`/Users/openclaw/.openclaw/`). Run this from the workspace directory.

---

## STEP 1: Pull the Latest Code

```bash
cd /Users/openclaw/.openclaw/workspace
git pull
```

Verify you see commit `929821e` with message "v5.0: TJ sub-agent posting architecture + Wendy breaking news heartbeat".

If git pull fails or shows conflicts, run:
```bash
git stash
git pull
git stash pop
```

---

## STEP 2: Back Up Current State

Before making any changes, create a backup:

```bash
cp -r /Users/openclaw/.openclaw /Users/openclaw/.openclaw_backup_$(date +%Y%m%d_%H%M)
```

This gives you a clean rollback point.

---

## STEP 3: Deploy run_pipeline.sh (Already in Place)

The updated `run_pipeline.sh` is at `skills/heygen-video/scripts/run_pipeline.sh` in the workspace. Since the pipeline reads it from the workspace path, **no copy is needed** — git pull already put it in the right place.

**What changed:**
- `step_post_to_x()` function — **REMOVED**
- `step_post_to_youtube()` function — **REMOVED**
- `step_signal_tj()` function — **ADDED** (signals TJ agent with full video context after generation)
- `POST_TO_X` variable — **REMOVED** (no longer needed)
- Version bumped from v4.0 to v5.0
- Pipeline now stops after signaling TJ — does not attempt to post to any platform

**Verify:**
```bash
grep -c "step_post_to_x\|step_post_to_youtube" /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/run_pipeline.sh
# Expected output: 0

grep -c "step_signal_tj" /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/run_pipeline.sh
# Expected output: 3 (function definition + call + skip-post check)
```

---

## STEP 4: Deploy openclaw.json (Already in Place)

The updated `openclaw.json` is in the workspace root. Since OpenClaw reads from `/Users/openclaw/.openclaw/openclaw.json`, you need to copy it:

```bash
cp /Users/openclaw/.openclaw/workspace/openclaw.json /Users/openclaw/.openclaw/openclaw.json
```

**What changed:**
- Wendy's agent entry now includes a `heartbeat` block:
  ```json
  "heartbeat": {
    "every": "15m",
    "model": "ollama/llama3.2:3b",
    "includeReasoning": false,
    "target": "last"
  }
  ```
- Everything else in openclaw.json is unchanged

**Verify:**
```bash
python3 -c "
import json
with open('/Users/openclaw/.openclaw/openclaw.json') as f:
    cfg = json.load(f)
for agent in cfg['agents']['list']:
    if agent['id'] == 'wendy':
        hb = agent.get('heartbeat', {})
        print(f'Wendy heartbeat: every={hb.get(\"every\")}, model={hb.get(\"model\")}')
        break
"
# Expected: Wendy heartbeat: every=15m, model=ollama/llama3.2:3b
```

---

## STEP 5: Deploy TJ's Social Media Posting Instructions

Copy TJ's new posting prompt to his workspace:

```bash
cp /Users/openclaw/.openclaw/workspace/agents/tj/SOCIAL_MEDIA_POSTING.md /Users/openclaw/.openclaw/workspace-tj/SOCIAL_MEDIA_POSTING.md
```

**Then add it to TJ's system context.** If TJ has an `AGENTS.md` or `SYSTEM.md` in his workspace, append:

```bash
# Check what's in TJ's workspace
ls -la /Users/openclaw/.openclaw/workspace-tj/

# If AGENTS.md exists, append the reference:
echo '
## Required Reading
Read `SOCIAL_MEDIA_POSTING.md` in this workspace before handling any "VIDEO READY FOR POSTING" messages. This is your primary responsibility document for social media posting.' >> /Users/openclaw/.openclaw/workspace-tj/AGENTS.md
```

If TJ has NO `AGENTS.md`, create one:

```bash
cat > /Users/openclaw/.openclaw/workspace-tj/AGENTS.md << 'TJEOF'
# TJ — Social Media Manager

## Required Reading
Read `SOCIAL_MEDIA_POSTING.md` in this workspace before handling any "VIDEO READY FOR POSTING" messages. This is your primary responsibility document for social media posting.
TJEOF
```

**Verify:**
```bash
test -f /Users/openclaw/.openclaw/workspace-tj/SOCIAL_MEDIA_POSTING.md && echo "OK: TJ posting doc deployed" || echo "FAIL: TJ posting doc missing"
```

---

## STEP 6: Deploy Wendy's Breaking News Heartbeat

Copy Wendy's heartbeat instructions and state file to her workspace:

```bash
cp /Users/openclaw/.openclaw/workspace/agents/wendy/HEARTBEAT.md /Users/openclaw/.openclaw/workspace-wendy/HEARTBEAT.md
cp /Users/openclaw/.openclaw/workspace/agents/wendy/breaking-news-state.json /Users/openclaw/.openclaw/workspace-wendy/breaking-news-state.json
```

**Verify:**
```bash
test -f /Users/openclaw/.openclaw/workspace-wendy/HEARTBEAT.md && echo "OK: Wendy heartbeat doc deployed" || echo "FAIL: Wendy heartbeat doc missing"
test -f /Users/openclaw/.openclaw/workspace-wendy/breaking-news-state.json && echo "OK: Breaking news state file deployed" || echo "FAIL: Breaking news state file missing"
cat /Users/openclaw/.openclaw/workspace-wendy/breaking-news-state.json
# Expected: {"triggers_today": 0, "last_trigger_at": null, ...}
```

---

## STEP 7: Verify Ollama Is Running (Required for Wendy's Heartbeat)

Wendy's heartbeat uses `ollama/llama3.2:3b` (local model). Verify Ollama is serving:

```bash
curl -s http://localhost:11434/api/tags | python3 -c "
import sys, json
data = json.load(sys.stdin)
models = [m['name'] for m in data.get('models', [])]
if 'llama3.2:3b' in models:
    print('OK: llama3.2:3b is available')
else:
    print(f'WARNING: llama3.2:3b not found. Available: {models}')
    print('Run: ollama pull llama3.2:3b')
"
```

If Ollama is not running:
```bash
ollama serve &
ollama pull llama3.2:3b
```

If Ollama is not installed, the heartbeat will fail silently. This is non-blocking — cron jobs still work.

---

## STEP 8: Restart the Gateway

```bash
openclaw gateway restart
```

Wait 10-15 seconds, then verify:
```bash
openclaw gateway status
```

All agents should show as connected. Wendy should show heartbeat active (every 15m).

---

## STEP 9: Smoke Test — Pipeline Without Posting

Run the pipeline with `--skip-post` to verify video generation still works without the old posting steps:

```bash
bash /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/run_pipeline.sh --skip-post
```

This should:
- Pick up an approved script (if one exists)
- Generate video via HeyGen
- Download and trim
- Write sidecar JSON
- Skip TJ signal (because --skip-post)
- Archive script

If no approved scripts exist, this will exit cleanly with "No approved scripts found".

---

## STEP 10: Smoke Test — TJ Signal (Full Run)

If you have an approved script ready, run the pipeline without `--skip-post`:

```bash
bash /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/run_pipeline.sh
```

Watch the pipeline log:
```bash
tail -f /Users/openclaw/.openclaw/workspace/logs/pipeline.log
```

You should see:
```
--- STEP 6: Signal TJ — Video Ready ---
TJ signaled — video handed off for posting
```

Then check TJ's response — he should:
1. Read the script content
2. Craft YouTube title, description, tags
3. Craft X tweet text
4. Spawn sub-agents for each platform
5. Confirm in group chat with links
6. DM Carlos with links

---

## STEP 11: Verify Wendy's Heartbeat

Wait 15 minutes after gateway restart, then check:

```bash
# Check Wendy's recent activity
openclaw agent --agent wendy --message "What was your last heartbeat result?" --timeout 60

# Or check logs
grep -i "heartbeat\|breaking" /Users/openclaw/.openclaw/workspace-wendy/*.log 2>/dev/null || echo "No heartbeat logs yet — wait for next cycle"
```

Expected: "Heartbeat clear — no breaking news detected" (99% of the time).

---

## VERIFICATION CHECKLIST

Run through this after deployment:

```bash
echo "=== DEPLOYMENT VERIFICATION ==="

# 1. Pipeline has no old posting functions
count=$(grep -c "step_post_to_x\|step_post_to_youtube" /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/run_pipeline.sh 2>/dev/null)
[[ "$count" == "0" ]] && echo "✅ Old posting functions removed" || echo "❌ Old posting functions still present ($count matches)"

# 2. Pipeline has new TJ signal function
grep -q "step_signal_tj" /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/run_pipeline.sh && echo "✅ step_signal_tj() present" || echo "❌ step_signal_tj() missing"

# 3. TJ posting doc deployed
test -f /Users/openclaw/.openclaw/workspace-tj/SOCIAL_MEDIA_POSTING.md && echo "✅ TJ SOCIAL_MEDIA_POSTING.md deployed" || echo "❌ TJ SOCIAL_MEDIA_POSTING.md missing"

# 4. Wendy heartbeat doc deployed
test -f /Users/openclaw/.openclaw/workspace-wendy/HEARTBEAT.md && echo "✅ Wendy HEARTBEAT.md deployed" || echo "❌ Wendy HEARTBEAT.md missing"

# 5. Wendy breaking news state file
test -f /Users/openclaw/.openclaw/workspace-wendy/breaking-news-state.json && echo "✅ breaking-news-state.json deployed" || echo "❌ breaking-news-state.json missing"

# 6. Wendy heartbeat in openclaw.json
python3 -c "
import json
with open('/Users/openclaw/.openclaw/openclaw.json') as f:
    cfg = json.load(f)
for a in cfg['agents']['list']:
    if a['id'] == 'wendy' and 'heartbeat' in a:
        print('✅ Wendy heartbeat configured in openclaw.json')
        break
else:
    print('❌ Wendy heartbeat NOT found in openclaw.json')
"

# 7. Ollama available
curl -s http://localhost:11434/api/tags >/dev/null 2>&1 && echo "✅ Ollama is running" || echo "⚠️  Ollama not running (heartbeat will fail, cron unaffected)"

# 8. Subagents config exists
python3 -c "
import json
with open('/Users/openclaw/.openclaw/openclaw.json') as f:
    cfg = json.load(f)
sa = cfg.get('agents',{}).get('defaults',{}).get('subagents',{})
if sa.get('maxConcurrent'):
    print(f'✅ Subagents configured: maxConcurrent={sa[\"maxConcurrent\"]}')
else:
    print('❌ Subagents not configured in agents.defaults')
"

echo "=== DONE ==="
```

---

## ROLLBACK

If anything goes wrong, restore the backup:

```bash
# Find your backup
ls -d /Users/openclaw/.openclaw_backup_* | sort | tail -1

# Restore (replace YYYYMMDD_HHMM with actual)
cp -r /Users/openclaw/.openclaw_backup_YYYYMMDD_HHMM/* /Users/openclaw/.openclaw/

# Restart
openclaw gateway restart
```

This reverts everything to the pre-deployment state (v4.0 pipeline with built-in posting).

---

## WHAT CHANGED — SUMMARY

| Component | Before (v4.0) | After (v5.0) |
|-----------|---------------|--------------|
| YouTube posting | Pipeline shell script (`step_post_to_youtube()`) | TJ agent spawns youtube-poster sub-agent |
| X posting | Pipeline shell script (`step_post_to_x()`) | TJ agent spawns x-poster sub-agent |
| Video titles | Filename string manipulation (garbage) | TJ reads script, crafts engaging titles |
| Descriptions | None / minimal | TJ writes full descriptions with CTAs + hashtags |
| Tags/hashtags | None | TJ adds SEO-optimized tags per platform |
| Breaking news | Only during cron windows (3x daily) | Wendy scans every 15 min via local Llama |
| Breaking news cost | N/A | Zero (local model, no cloud tokens) |
| Pipeline scope | Video generation + social posting | Video generation ONLY |

## PROTECTED — DID NOT CHANGE

- HeyGen payload structure
- Video duration logic / word count limits
- A-role / B-role generation
- Avatar rotation (sequential)
- CTA appending in scripts (Elizabeth/Lay)
- Video post-processing (2.2s outro trim)
- Sidecar JSON generation (pipeline Step 5)
- Coverage mix rules
- Telegram notifications
- Agent identity files
- YouTube OAuth credentials
- upload_to_youtube.py and post_to_x.py scripts (TJ's sub-agents call these as-is)
