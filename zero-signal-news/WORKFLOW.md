# Zero Signal News Workflow — OpenClaw System Prompt

## Workflow Name
**`zero-signal-news`**

## Overview
This is a **single sequential workflow** that produces AI-generated news videos and posts them to X (Twitter). When you call `openclaw run zero-signal-news`, it executes all stages in order with autonomous handoffs between team members and automation scripts.

---

## Execution Flow

```
Wendy (Research)
 ↓ tags Elizabeth
Elizabeth (Write 3 Scripts)
 ↓ tags Lay
Lay (Marketing QA - max 1 revision)
 ↓ tags TJ
TJ (Compliance Check)
 ↓ passes to automation
[VIDEO PIPELINE SCRIPT]
 → HeyGen Submit
 → Poll for Completion
 → Download Video
 → Post to X
 → Notify Carlos
 ↓
[ARCHIVE & CLEANUP]
```

**Total runtime**: ~45-60 minutes per execution
**Cron schedule**: 3x daily at 6 AM, 12 PM, 6 PM EST/EDT

---

## Stage 2 Script Constraints (Applied)
- Target: **45–60 seconds**
- Target words: **100–150**
- Hard max: **160 words**
- Vertical: **1080x1920**

## HeyGen Payload Constraints (Applied)
- Keep total payload below HeyGen 10,000-char request limit
- Maintain strict A-roll/B-roll alternation
- Preserve music + ducking instructions
- Trim/compress prompt automatically when needed

## Avatar Rotation (Applied)
Rotation sequence:
1. `2fbf6cb5918b4948b60efff54825d45a`
2. `37a2a014cdfc4e59b9ff05f51f6a8a3e`
3. `9935dab6ee4943bf8f23a6a08a3844ee`
4. `a12eda9aa6444d9eaef2dbb378b8135d`
5. `c47c01c77a19472ea241e0c50ea1b4b2`
6. `10a871bdce7c4e969c150f1be2a916fb`
7. `23b542c8ddd64ad79add9e2fcdd76238`

Tracking file: `/videos/.avatar_rotation_index`

## Config Sources
- OpenClaw config: `~/.openclaw/openclaw.json`
- Workflow config: `/Users/openclaw/.openclaw/workspace/zero-signal-news/config/workflow_config.json`
- RSS config: `/Users/openclaw/.openclaw/workspace/zero-signal-news/config/rss_feeds.json`
- YouTube env: `/Users/openclaw/.openclaw/workspace/zero-signal-news/config/youtube.env`

---

## Notes
This file is now aligned with the updated Zero Signal workflow requirements, including the HeyGen payload limitation fix and avatar rotation behavior.
