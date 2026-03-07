# ZeroSignal Agent Pipeline v4.0

## Architecture

**Main Agent (rasco)** orchestrates all spawns:

1. **Wendy** → Research (top 3 AI trends JSON)
2. **Elizabeth** → Scripts (3 Reels from Wendy JSON)  
3. **Lay** → Marketing (improve hooks/CTAs)
4. **TJ** → Social (X copy/hashtags)
5. **Bash Pipeline** → HeyGen video generation (3 videos, 720x1280)
6. **TJ** → Post videos to X
7. **TJ** → Report run result to Carlos (success/failure + link/reason)

## Workflow

When user says "run ZeroSignal pipeline":

```
sessions_spawn agentId=wendy task="Research top 3 AI trends..."
→ Wait for Wendy JSON output

sessions_spawn agentId=elizabeth task="Write 3 scripts from Wendy JSON..."
→ Wait for Elizabeth scripts JSON

sessions_spawn agentId=lay task="Improve marketing on Elizabeth scripts..."
→ Wait for Lay improved scripts JSON

sessions_spawn agentId=tj task="Create X packaging from Lay scripts..."
→ Wait for TJ X posts JSON

For each of 3 topics:
  exec: bash run_pipeline.sh --script-file <from Lay> --skip-research
→ Generates video, downloads, archives

sessions_spawn agentId=tj task="Post 3 videos to X with packaging"
→ Complete
```

## Files

- **This doc**: Agent integration guide
- **run_pipeline.sh**: Bash (HeyGen/download/archive only when agents provide script)
- **Agent workspaces**: workspace-wendy, workspace-elizabeth, workspace-lay, workspace-tj

## Status

v4.0 deployed. Main agent coordinates. Agents do their jobs.
