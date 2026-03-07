# HeyGen Test Run — Digital Twin + Cloned Voice

This is the production test using your real avatar ID, real voice ID, and the correct script.
Uses `generate_video.py` directly — bypasses `video_agent.py` entirely.

---

## Step 1 — Set API Key

```bash
export HEYGEN_API_KEY=YOUR_HEYGEN_API_KEY_HERE
```

---

## Step 2 — Generate the Video

```bash
cd /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts && \
HEYGEN_API_KEY=$HEYGEN_API_KEY \
python3 generate_video.py \
  --avatar-id 5741f9010906413984ffe6d44e7c1987 \
  --voice-id 1a9bfb4ec9bc43d59ab64a4e66fe467c \
  --width 720 \
  --height 1280 \
  --speed 1.0 \
  --script "Stop wasting tonight fighting OpenClaw install failures. If you are stuck in Docker restart loops, Node version errors, or a dashboard that will not load, this is the fastest way to end it. I built the OpenClaw Deployment Guide v2.0 to get you from broken setup to stable working OpenClaw without guesswork. It covers clean installs on Windows, macOS, Docker, Linux, and VPS, and shows you exactly how to configure tokens, ports, persistence, and your workspace so your agent stays organized and keeps context. If you want OpenClaw running stable, persistent, and secure, grab your copy right now. Click here and get it for 19 dollars. One-time purchase, no subscription. You will also get real troubleshooting fixes for the issues that stop most installs, plus a practical way to route work across models so you control costs and keep your system running smoothly. Do not lose another night to setup chaos. Click here, buy it now for 19 dollars, and get OpenClaw deployed the right way today."
```

The output will be JSON. Grab the `video_id` from `data.video_id`.

---

## Step 3 — Poll and Auto-Download

Replace `[VIDEO_ID]` with the ID from Step 2:

```bash
cd /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts && \
HEYGEN_API_KEY=$HEYGEN_API_KEY \
python3 poll_video.py \
  --video-id [VIDEO_ID] \
  --interval 120 \
  --timeout 2100 \
  --download \
  --output /Users/openclaw/.openclaw/workspace/video_library/test_digital_twin.mp4
```

This polls every 2 minutes and auto-downloads when complete.

---

## What to Verify

- Video appears in HeyGen dashboard at app.heygen.com (confirms real API call)
- File downloads to `workspace/video_library/test_digital_twin.mp4`
- Portrait orientation — 720x1280 (vertical for TikTok/Reels)
- Your digital twin face and your cloned voice — not a random HeyGen avatar

---

## Notes

- Script is ~145 words / ~45 seconds at normal pace — within the 30–45 second UGC target
- Rendering typically takes 10–25 minutes for this length
- File size should be 20–80MB for a 45-second 720x1280 video
- If generate_video.py returns an error, check that HEYGEN_API_KEY is set and the avatar/voice IDs are still active
