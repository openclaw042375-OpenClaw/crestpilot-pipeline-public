# Mission Control — OpenClaw

Real-time dashboard for monitoring OpenClaw agents, cron jobs, the video pipeline, and the gateway. Built with Next.js 16, React 19, TypeScript, and Tailwind CSS 4.

---

## Prerequisites

| Requirement | Version | Notes |
|---|---|---|
| **Node.js** | **20+** | Required by Next.js 16. Check with `node -v` |
| **npm** | 10+ | Ships with Node 20. Check with `npm -v` |
| **OpenClaw CLI** | latest | Must be installed and on `$PATH`. Verify with `which openclaw` |
| **OpenClaw Gateway** | — | Should be running on port `18789` (default). Dashboard will report status either way |

### Installing Node.js 20+

```bash
# macOS (Homebrew)
brew install node@20

# Ubuntu / Debian
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs

# Or use nvm (any OS)
nvm install 20
nvm use 20
```

---

## Quick Start

```bash
# 1. Clone the repo (if you haven't already)
git clone <repo-url>
cd zerosignalnews/mission-control

# 2. Install dependencies
npm install

# 3. Start the dev server
npm run dev
```

Open **http://localhost:3000** in your browser.

---

## Environment Variables

Create a `.env.local` file in the `mission-control/` directory (it's gitignored by default):

```env
# Required — absolute path to the OpenClaw data directory
# This is where agents/, cron/, openclaw.json, etc. live
OPENCLAW_ROOT=/Users/openclaw/.openclaw

# Required — absolute path to the OpenClaw workspace
# This is where pipeline-outputs/, pipeline-state.json, cron/, etc. live
OPENCLAW_WORKSPACE=/Users/openclaw/.openclaw/workspace
```

### How to find these paths

```bash
# OPENCLAW_ROOT — the parent directory of your agents/ folder
# Typically: ~/.openclaw  or wherever `openclaw` stores its config
ls ~/.openclaw/agents/   # if this works, OPENCLAW_ROOT=~/.openclaw

# OPENCLAW_WORKSPACE — where your project workspace lives
# Should contain: openclaw.json, cron/, pipeline-outputs/, etc.
ls ~/.openclaw/workspace/openclaw.json
```

> **If you don't set these**, the app falls back to `/Users/openclaw/.openclaw` and `/Users/openclaw/.openclaw/workspace`. Update them to match **your machine's actual paths**.

---

## Available Scripts

| Command | Description |
|---|---|
| `npm run dev` | Start development server with hot reload (port 3000) |
| `npm run build` | Build for production |
| `npm start` | Start production server (run `build` first) |
| `npm run lint` | Run ESLint |

### Production Deployment

```bash
npm run build
npm start
# → Runs on http://localhost:3000

# Or specify a different port:
PORT=8080 npm start
```

---

## Project Structure

```
mission-control/
├── src/
│   ├── app/
│   │   ├── page.tsx              # Main dashboard (4 views: overview, agents, pipelines, tools)
│   │   ├── layout.tsx            # Root layout with dark theme
│   │   ├── globals.css           # Full dark-theme design system
│   │   └── api/
│   │       ├── dashboard/route.ts   # GET — main dashboard data (all agents, cron, pipeline, gateway)
│   │       ├── agents/route.ts      # GET — agent list with real-time status
│   │       ├── agents/[id]/route.ts # GET — agent drill-down (sessions, runs, auth)
│   │       ├── cron/run/route.ts    # POST — trigger a cron job by ID
│   │       ├── cron/edit/route.ts   # PATCH — update cron expression or timezone
│   │       ├── cron/history/route.ts# GET — cron run history from JSONL logs
│   │       ├── pipeline/route.ts    # GET — pipeline state and outputs
│   │       ├── gateway/route.ts     # GET — gateway health check
│   │       └── process/kill/route.ts# POST — kill a process by PID
│   ├── components/
│   │   ├── Sidebar.tsx           # Navigation + gateway status indicator
│   │   ├── StatusBadge.tsx       # Agent status pill (online/active/idle/offline/error)
│   │   ├── StatsCards.tsx        # 5-card overview (agents, crons, pipeline, gateway, tokens)
│   │   ├── TeamTopology.tsx      # Visual team flow graph with connectivity arrows
│   │   ├── AgentCard.tsx         # Clickable agent card with status, role, last active
│   │   ├── AgentDetail.tsx       # Slide-in panel: sessions, cron runs, auth profiles
│   │   ├── CronTable.tsx         # Cron job table + run history viewer
│   │   ├── LogViewer.tsx         # Live log tail
│   │   ├── PipelineView.tsx      # Pipeline state + outputs + research topics
│   │   └── ToolBuilder.tsx       # Tool creation form
│   └── lib/
│       ├── types.ts              # All TypeScript types
│       ├── config.ts             # Centralized paths, teams, roles (reads env vars)
│       └── openclaw.ts           # Data access layer (filesystem + CLI)
├── package.json
├── tsconfig.json
├── next.config.ts
├── postcss.config.mjs
├── eslint.config.mjs
└── .gitignore
```

---

## How It Works

### Agent Status Detection

The dashboard determines agent status from **real filesystem data**, not static config:

| Status | Condition |
|---|---|
| **active** | Agent has a running cron job, OR `auth-profiles.json` lastUsed < 5 minutes ago |
| **online** | `auth-profiles.json` lastUsed < 30 minutes ago |
| **idle** | lastUsed < 24 hours ago |
| **offline** | lastUsed > 24 hours ago, or no activity data |
| **error** | Auth profile shows high error count (> 5 errors) |

Data sources per agent:
- `{OPENCLAW_ROOT}/agents/{agentId}/sessions.json` — session timestamps
- `{OPENCLAW_ROOT}/agents/{agentId}/auth-profiles.json` — last API usage + error counts
- `{WORKSPACE_ROOT}/cron/jobs.json` — cron job assignments with running state

### Team Topology

Three teams are defined in `src/lib/config.ts`:

1. **Zero Signal Content Team** — Wendy → Elizabeth → Lay → TJ (Jarvis on-call)
2. **Video Pipeline** — Lead Scout → Default → Video Marketer
3. **Operations** — Main, Sales Tracker, Hospice Marketer

The topology view shows directional data flow between agents with clickable nodes for drill-down.

### Dashboard Polling

The UI polls `/api/dashboard` every 5 seconds to refresh all data. No WebSocket required — simple HTTP polling keeps the deployment straightforward.

### API Routes

All API routes that interact with the OpenClaw CLI use `execFile` (not `exec`) with input validation to prevent command injection. Cron job IDs are validated as UUIDs, cron expressions are validated against a strict regex, and PIDs are validated as integers.

---

## Gateway Configuration

The dashboard checks the OpenClaw gateway at `http://127.0.0.1:18789`. If your gateway runs on a different host or port, update these constants in `src/lib/config.ts`:

```typescript
export const GATEWAY_PORT = 18789;
export const GATEWAY_HOST = "127.0.0.1";
```

The gateway token is **not** stored in the dashboard — the health check hits the unauthenticated status endpoint.

---

## Troubleshooting

### "No agents found"
- Verify `OPENCLAW_ROOT` points to the correct directory
- Check that `{OPENCLAW_ROOT}/agents/` contains agent subdirectories
- Check that `{OPENCLAW_WORKSPACE}/openclaw.json` exists and has an `agents` array

### "Gateway offline"
- Ensure the OpenClaw gateway is running: `openclaw gateway status`
- Verify it's listening on port 18789: `curl http://127.0.0.1:18789`
- If using a non-default port, update `config.ts`

### "openclaw: command not found" in API responses
- The OpenClaw CLI must be installed and available on `$PATH` for the user running the Next.js server
- Test with: `which openclaw && openclaw --version`

### Build errors about Node version
- Next.js 16 requires Node.js 20+
- Check with `node -v` and upgrade if needed

### Cron history not loading
- Run history is read from `{WORKSPACE_ROOT}/cron/runs/*.jsonl`
- Each cron job should have a corresponding `.jsonl` file named by job ID
- If the directory is empty, no history will be shown

---

## Security Notes

- All CLI calls use `execFile` with argument arrays — no shell interpolation
- Cron job IDs are validated as UUID v4 before being passed to CLI
- PID values are validated as integers before use
- The `.env.local` file is gitignored — never commit secrets
- The gateway token is not stored in or used by the dashboard

---

## Known Issues

- Next.js 16.1.6 has a known medium-severity CVE. Update to the latest patch when available:
  ```bash
  npm update next
  ```
- The dashboard assumes all agents and workspace files are on the **same machine** running the Next.js server. It reads directly from the filesystem.
