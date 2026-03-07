# Avatar Rolodex Implementation
**Date:** 2026-02-28  
**Status:** ✅ COMPLETE

## Changes Made

### File: `run_pipeline.sh`

**Location:** `/Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/run_pipeline.sh`

#### Change 1: Avatar Rolodex Array (Line ~85)
```bash
# Old (single hardcoded avatar):
AVATAR_ID="fade5ca456604426ad66bcc97d24ddf9"
VOICE_ID="dacd522bc52c4a689f1a83011040fe1a"
WIDTH=720
HEIGHT=1280

# New (rolodex with random selection):
# Avatar rolodex — randomly selected each run
AVATAR_ROLODEX=(
  "fe5ded95330048b5afc03bd1a1dde0b4"
  "d4fd7b2ca23b4fe5bd1304e1c85a90b9"
  "7834701738b7470d88e6aa9eff948a61"
  "8e5f0fc0b714404bb3e61a8ef5bcb846"
  "fade5ca456604426ad66bcc97d24ddf9"
)

# Select random avatar
AVATAR_ID="${AVATAR_ROLODEX[$RANDOM % ${#AVATAR_ROLODEX[@]}]}"

# Fixed voice and dimensions
VOICE_ID="dacd522bc52c4a689f1a83011040fe1a"
WIDTH=720
HEIGHT=1280
```

#### Change 2: Early Avatar Logging (main function, ~line 740)
```bash
log "Product: $PRODUCT"
log "Selected avatar: $AVATAR_ID"  # ← NEW
log ""
```

#### Change 3: Explicit Avatar Log in Step 3 (step_submit_heygen, ~line 325)
```bash
log "--- STEP 3: Submit to HeyGen ---"
log "Selected avatar: $AVATAR_ID"  # ← NEW
log "Avatar: $AVATAR_ID | Voice: $VOICE_ID | ${WIDTH}x${HEIGHT}"
```

### File: `generate_video.py`
**No changes needed** — Already accepts `--avatar-id` as CLI argument.

## How It Works

1. **On each pipeline run**, `run_pipeline.sh` randomly selects one avatar from the rolodex using bash's `$RANDOM`
2. Selected avatar ID is stored in `$AVATAR_ID` variable
3. Logged twice:
   - At pipeline start (visible in dry-run and full runs)
   - At HeyGen submission (Step 3)
4. Passed to `generate_video.py` via `--avatar-id "$AVATAR_ID"`
5. Stored in sidecar JSON metadata at `video_library/*.json` under `"avatar_id"` field

## Testing Results

### Dry-Run Test (10 iterations)
```
Selected avatar: d4fd7b2ca23b4fe5bd1304e1c85a90b9
Selected avatar: 7834701738b7470d88e6aa9eff948a61
Selected avatar: fade5ca456604426ad66bcc97d24ddf9
Selected avatar: fe5ded95330048b5afc03bd1a1dde0b4
Selected avatar: d4fd7b2ca23b4fe5bd1304e1c85a90b9
Selected avatar: 7834701738b7470d88e6aa9eff948a61
Selected avatar: 8e5f0fc0b714404bb3e61a8ef5bcb846  ← All 5 avatars appear
Selected avatar: fe5ded95330048b5afc03bd1a1dde0b4
Selected avatar: d4fd7b2ca23b4fe5bd1304e1c85a90b9
Selected avatar: 7834701738b7470d88e6aa9eff948a61
```

✅ **All 5 avatars appeared across 10 runs**  
✅ **Random distribution confirmed**  
✅ **Logging works in dry-run mode**

## Avatar IDs in Rolodex

1. `fe5ded95330048b5afc03bd1a1dde0b4`
2. `d4fd7b2ca23b4fe5bd1304e1c85a90b9`
3. `7834701738b7470d88e6aa9eff948a61`
4. `8e5f0fc0b714404bb3e61a8ef5bcb846`
5. `fade5ca456604426ad66bcc97d24ddf9` *(previously hardcoded)*

**Voice ID (fixed):** `dacd522bc52c4a689f1a83011040fe1a`

## Cron Integration

✅ **No cron changes needed** — cron jobs already call `run_pipeline.sh`, which now uses the rolodex.

Next scheduled runs (3x daily):
- 8:00 AM ET
- 1:00 PM ET
- 6:00 PM ET

Each run will automatically select a random avatar.

## File Locations

- **Pipeline script:** `/Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/run_pipeline.sh`
- **Video generator:** `/Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/generate_video.py`
- **Output videos:** `/Users/openclaw/.openclaw/workspace/video_library/`
- **Logs:** `/Users/openclaw/.openclaw/workspace/logs/pipeline.log`

## Next Steps

1. ✅ Avatar rolodex implemented
2. ✅ Logging confirmed in dry-run
3. ⏳ Wait for next cron run to verify full pipeline (video generation + HeyGen submission)
4. ⏳ Check sidecar JSON after first real run to confirm avatar logged

---

**Implementation:** Complete  
**Testing:** Dry-run validated  
**Production readiness:** ✅ Ready for next cron run
