# goat-OS Slack Bridge

Bridges Slack messages to OpenClaw agents without native Slack channel plugin support.

## What it does
- `@bot` mention in Slack -> runs `openclaw agent --agent <mapped-agent>`
- Posts reply back into same Slack thread
- Optional per-channel agent routing via `AGENT_MAP`

## Setup
1. Create Slack app with Socket Mode enabled
2. Add bot scopes: `app_mentions:read`, `channels:history`, `chat:write`, `groups:history`, `im:history`, `mpim:history`
3. Install app to workspace
4. Copy `.env.example` to `.env` and fill tokens

## Run
```bash
cd /Users/openclaw/.openclaw/workspace/projects/goat-os/bridges/slack-bridge
npm install
npm start
```

## Agent routing
Set optional channel map in `.env`:
```env
AGENT_MAP={"C0123456789":"wendy","C9876543210":"tj"}
```
Unmapped channels go to `DEFAULT_AGENT`.

## Notes
- Thread-only reply mode for non-mention messages (safer).
- No mock data.
- Uses your local OpenClaw CLI/session context.
