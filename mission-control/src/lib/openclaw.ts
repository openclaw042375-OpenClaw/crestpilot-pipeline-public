// ── OpenClaw data access utilities ──
// Reads from filesystem and CLI to get real agent/system state

import { promisify } from "util";
import { exec as _exec } from "child_process";
import fs from "fs/promises";
import path from "path";
import {
  OPENCLAW_CONFIG,
  AGENTS_DIR,
  CRON_RUNS_DIR,
  PIPELINE_STATE_FILE,
  PIPELINE_OUTPUTS_DIR,
  GATEWAY_URL,
  TEAMS,
  AGENT_ROLES,
} from "./config";
import type {
  Agent,
  AgentStatus,
  AgentDetail,
  AuthProfile,
  CronJob,
  CronRunEntry,
  GatewayStatus,
  PipelineState,
  PipelineOutput,
  SessionSummary,
  TeamDefinition,
  TokenUsage,
} from "./types";

const exec = promisify(_exec);
const EXEC_TIMEOUT = 10000;

// ── Safe exec wrapper ──
async function safeExec(cmd: string, args: string[] = []): Promise<string> {
  try {
    // Build command with escaped args
    const escaped = args.map((a) => `'${a.replace(/'/g, "'\\''")}'`).join(" ");
    const full = escaped ? `${cmd} ${escaped}` : cmd;
    const { stdout } = await exec(full, { timeout: EXEC_TIMEOUT });
    return stdout.trim();
  } catch {
    return "";
  }
}

// ── Read JSON file safely ──
async function readJson<T>(filePath: string, fallback: T): Promise<T> {
  try {
    const raw = await fs.readFile(filePath, "utf8");
    return JSON.parse(raw);
  } catch {
    return fallback;
  }
}

// ── Check if a file/dir exists ──
async function exists(p: string): Promise<boolean> {
  try {
    await fs.access(p);
    return true;
  } catch {
    return false;
  }
}

// ── Get agent last activity from session files ──
async function getAgentLastActivity(
  agentId: string
): Promise<{ lastActive: string | undefined; sessionCount: number }> {
  const sessionsFile = path.join(AGENTS_DIR, agentId, "sessions", "sessions.json");
  try {
    const raw = await fs.readFile(sessionsFile, "utf8");
    // sessions.json can be large, parse carefully
    const sessions = JSON.parse(raw);
    const list = Array.isArray(sessions) ? sessions : sessions?.sessions || [];
    let latest = 0;
    for (const s of list) {
      const ts = s.updatedAt || s.createdAt || s.startedAt || 0;
      const msTs = typeof ts === "number" ? ts : new Date(ts).getTime();
      if (msTs > latest) latest = msTs;
    }
    return {
      lastActive: latest > 0 ? new Date(latest).toISOString() : undefined,
      sessionCount: list.length,
    };
  } catch {
    return { lastActive: undefined, sessionCount: 0 };
  }
}

// ── Get auth profile status for an agent ──
async function getAgentAuthProfiles(agentId: string): Promise<AuthProfile[]> {
  const profilesFile = path.join(AGENTS_DIR, agentId, "agent", "auth-profiles.json");
  try {
    const raw = await fs.readFile(profilesFile, "utf8");
    const data = JSON.parse(raw);
    const profiles: AuthProfile[] = [];
    for (const [provider, info] of Object.entries(data)) {
      const p = info as Record<string, unknown>;
      profiles.push({
        provider,
        lastUsed: p.lastUsed as string | undefined,
        errorCount: (p.errorCount as number) || 0,
        lastFailureAt: p.lastFailureAt as string | undefined,
      });
    }
    return profiles;
  } catch {
    return [];
  }
}

// ── Determine agent status from available signals ──
function determineAgentStatus(
  lastActive: string | undefined,
  authProfiles: AuthProfile[],
  cronJobs: CronJob[],
  agentId: string
): AgentStatus {
  const now = Date.now();
  const fiveMinAgo = now - 5 * 60 * 1000;
  const thirtyMinAgo = now - 30 * 60 * 1000;
  const oneDayAgo = now - 24 * 60 * 60 * 1000;

  // Check if any cron job for this agent is currently running
  const hasRunningJob = cronJobs.some(
    (j) =>
      j.agentId === agentId &&
      j.state?.lastRunStatus === "running"
  );
  if (hasRunningJob) return "active";

  // Check auth profile lastUsed timestamps
  let mostRecentAuth = 0;
  let hasErrors = false;
  for (const p of authProfiles) {
    if (p.lastUsed) {
      const ts = new Date(p.lastUsed).getTime();
      if (ts > mostRecentAuth) mostRecentAuth = ts;
    }
    if (p.errorCount && p.errorCount > 3) hasErrors = true;
  }

  // Check session last activity
  const lastActiveTs = lastActive ? new Date(lastActive).getTime() : 0;
  const mostRecent = Math.max(mostRecentAuth, lastActiveTs);

  if (hasErrors && mostRecent < thirtyMinAgo) return "error";
  if (mostRecent > fiveMinAgo) return "active";
  if (mostRecent > thirtyMinAgo) return "online";
  if (mostRecent > oneDayAgo) return "idle";
  return "offline";
}

// ── Load all agents with real status ──
export async function loadAgents(cronJobs: CronJob[] = []): Promise<Agent[]> {
  const ocfg = await readJson<Record<string, unknown>>(OPENCLAW_CONFIG, {});
  const agentsConfig = ocfg.agents as Record<string, unknown> | undefined;
  const list = (agentsConfig?.list as Record<string, unknown>[]) || [];
  const bindings = (ocfg.bindings as Record<string, unknown>[]) || [];

  // Build channel lookup from bindings
  const channelMap: Record<string, string> = {};
  for (const b of bindings) {
    const match = b.match as Record<string, string> | undefined;
    if (b.agentId && match?.accountId) {
      channelMap[b.agentId as string] = match.accountId;
    }
  }

  const agents: Agent[] = [];

  for (const entry of list) {
    const id = entry.id as string;
    if (!id) continue;
    // Skip gateway agents
    if (id.startsWith("mc-gateway")) continue;

    const name = (entry.name as string) || id;
    const modelRaw = entry.model;
    const model =
      typeof modelRaw === "string"
        ? modelRaw
        : typeof modelRaw === "object" && modelRaw !== null
        ? (modelRaw as Record<string, string>).primary || "default"
        : "default";

    // Determine team membership
    let team: string | undefined;
    for (const t of TEAMS) {
      if (t.members.includes(id) || t.oncall?.includes(id)) {
        team = t.id;
        break;
      }
    }

    // Get real activity data
    const { lastActive, sessionCount } = await getAgentLastActivity(id);
    const authProfiles = await getAgentAuthProfiles(id);
    const status = determineAgentStatus(lastActive, authProfiles, cronJobs, id);

    agents.push({
      id,
      name,
      model,
      workspace: (entry.workspace as string) || "",
      status,
      team,
      role: AGENT_ROLES[id],
      lastActive,
      sessionCount,
      channel: channelMap[id],
      errorCount: authProfiles.reduce((sum, p) => sum + (p.errorCount || 0), 0),
    });
  }

  return agents;
}

// ── Load cron jobs ──
export async function loadCronJobs(): Promise<CronJob[]> {
  try {
    const stdout = await safeExec("openclaw", ["cron", "list", "--json"]);
    if (stdout) {
      const parsed = JSON.parse(stdout);
      return parsed.jobs || [];
    }
  } catch {
    // fallback: read from file
  }

  // Fallback: read jobs.json directly
  const jobsFile = path.join(
    process.env.OPENCLAW_WORKSPACE || "/Users/openclaw/.openclaw/workspace",
    "cron",
    "jobs.json"
  );
  const data = await readJson<{ jobs: CronJob[] }>(jobsFile, { jobs: [] });
  return data.jobs || [];
}

// ── Load cron run history ──
export async function loadCronRunHistory(
  jobId?: string,
  limit = 50
): Promise<CronRunEntry[]> {
  const entries: CronRunEntry[] = [];

  try {
    if (!(await exists(CRON_RUNS_DIR))) return entries;
    const files = await fs.readdir(CRON_RUNS_DIR);

    for (const file of files) {
      if (!file.endsWith(".jsonl")) continue;
      try {
        const content = await fs.readFile(path.join(CRON_RUNS_DIR, file), "utf8");
        for (const line of content.split("\n")) {
          if (!line.trim()) continue;
          try {
            const entry = JSON.parse(line) as CronRunEntry;
            if (jobId && entry.jobId !== jobId) continue;
            entries.push(entry);
          } catch {
            /* skip malformed lines */
          }
        }
      } catch {
        /* skip unreadable files */
      }
    }
  } catch {
    /* runs dir doesn't exist */
  }

  // Sort by timestamp descending, limit
  entries.sort((a, b) => (b.ts || 0) - (a.ts || 0));
  return entries.slice(0, limit);
}

// ── Load pipeline state ──
export async function loadPipelineState(): Promise<PipelineState | null> {
  return readJson<PipelineState | null>(PIPELINE_STATE_FILE, null);
}

// ── Load pipeline outputs ──
export async function loadPipelineOutputs(limit = 10): Promise<PipelineOutput[]> {
  const outputs: PipelineOutput[] = [];
  try {
    if (!(await exists(PIPELINE_OUTPUTS_DIR))) return outputs;
    const dirs = await fs.readdir(PIPELINE_OUTPUTS_DIR);
    const sorted = dirs.sort().reverse().slice(0, limit);

    for (const dir of sorted) {
      const fullPath = path.join(PIPELINE_OUTPUTS_DIR, dir);
      const stat = await fs.stat(fullPath);
      if (!stat.isDirectory()) continue;
      const files = await fs.readdir(fullPath);
      outputs.push({
        timestamp: dir,
        directory: fullPath,
        files,
      });
    }
  } catch {
    /* pipeline-outputs dir doesn't exist */
  }
  return outputs;
}

// ── Check gateway status ──
export async function checkGateway(): Promise<GatewayStatus> {
  try {
    const response = await fetch(`${GATEWAY_URL}/health`, {
      signal: AbortSignal.timeout(3000),
    });
    if (response.ok) {
      return { online: true, port: 18789, mode: "local" };
    }
  } catch {
    // Try CLI fallback
    try {
      const stdout = await safeExec("openclaw", ["gateway", "status"]);
      if (stdout && (stdout.includes("running") || stdout.includes("online"))) {
        return { online: true, port: 18789, mode: "local" };
      }
    } catch {
      /* gateway not reachable */
    }
  }
  return { online: false, port: 18789, mode: "local", error: "Gateway unreachable" };
}

// ── Get recent logs ──
export async function loadLogs(lines = 120): Promise<string[]> {
  try {
    const logPath = path.join(
      process.env.OPENCLAW_WORKSPACE || "/Users/openclaw/.openclaw/workspace",
      "logs",
      "pipeline.log"
    );
    const stdout = await safeExec("tail", [`-n`, `${lines}`, logPath]);
    return stdout ? stdout.split("\n") : [];
  } catch {
    return [];
  }
}

// ── Get running processes ──
export async function loadProcesses(): Promise<string[]> {
  const stdout = await safeExec(
    "ps aux | grep -E 'openclaw|run_pipeline|next dev' | grep -v grep || true"
  );
  return stdout ? stdout.split("\n").filter(Boolean) : [];
}

// ── Get agent detail including sessions ──
export async function loadAgentDetail(
  agentId: string,
  cronJobs: CronJob[] = []
): Promise<AgentDetail | null> {
  const agents = await loadAgents(cronJobs);
  const agent = agents.find((a) => a.id === agentId);
  if (!agent) return null;

  const authProfiles = await getAgentAuthProfiles(agentId);
  const sessions = await loadAgentSessions(agentId);
  const recentRuns = await loadCronRunHistory(undefined, 100);
  // Filter runs to those from cron jobs assigned to this agent
  const agentJobIds = cronJobs
    .filter((j) => j.agentId === agentId)
    .map((j) => j.id);
  const agentRuns = recentRuns.filter((r) => agentJobIds.includes(r.jobId));

  return {
    ...agent,
    authProfiles,
    sessions,
    recentRuns: agentRuns.slice(0, 20),
  };
}

// ── Load agent sessions ──
async function loadAgentSessions(agentId: string): Promise<SessionSummary[]> {
  const sessionsFile = path.join(AGENTS_DIR, agentId, "sessions", "sessions.json");
  try {
    const raw = await fs.readFile(sessionsFile, "utf8");
    const data = JSON.parse(raw);
    const list = Array.isArray(data) ? data : data?.sessions || [];

    return list
      .slice(-20)
      .reverse()
      .map((s: Record<string, unknown>) => ({
        id: (s.id as string) || (s.sessionId as string) || "unknown",
        origin: s.origin as string | undefined,
        startedAt: (s.createdAt as string) || (s.startedAt as string),
        lastMessageAt: (s.updatedAt as string) || (s.lastMessageAt as string),
        messageCount: (s.messageCount as number) || 0,
        model: s.model as string | undefined,
      }));
  } catch {
    return [];
  }
}

// ── Get teams with live agent status ──
export function buildTeams(agents: Agent[]): TeamDefinition[] {
  return TEAMS.map((t) => ({
    ...t,
    members: t.members.filter((m) => agents.some((a) => a.id === m)),
    oncall: (t.oncall || []).filter((m) => agents.some((a) => a.id === m)),
  }));
}

// ── Aggregate token usage from cron runs ──
export function aggregateTokenUsage(runs: CronRunEntry[]): TokenUsage {
  const today = new Date().toISOString().split("T")[0];
  let input = 0,
    output = 0,
    total = 0;

  for (const r of runs) {
    if (!r.usage) continue;
    const runDate = new Date(r.ts).toISOString().split("T")[0];
    if (runDate !== today) continue;
    input += r.usage.input || 0;
    output += r.usage.output || 0;
    total += r.usage.total || 0;
  }

  return { input, output, total };
}
