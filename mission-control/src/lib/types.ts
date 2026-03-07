// ── Core Types for Mission Control ──

export type AgentStatus = "online" | "idle" | "active" | "offline" | "error";

export interface Agent {
  id: string;
  name: string;
  model: string;
  workspace: string;
  status: AgentStatus;
  team?: string;
  role?: string;
  lastActive?: string;       // ISO timestamp
  currentTask?: string;
  errorCount?: number;
  lastError?: string;
  sessionCount?: number;
  tokenUsage?: TokenUsage;
  channel?: string;          // telegram account binding
}

export interface TokenUsage {
  input: number;
  output: number;
  total: number;
}

export interface TeamDefinition {
  id: string;
  name: string;
  members: string[];         // agent IDs in pipeline order
  oncall?: string[];         // agent IDs for on-call support
  flow: TeamFlow[];
}

export interface TeamFlow {
  from: string;
  to: string;
  label?: string;
}

export interface CronJob {
  id: string;
  name: string;
  description?: string;
  enabled: boolean;
  agentId: string;
  schedule?: { kind: string; expr: string; tz: string };
  sessionTarget?: string;
  wakeMode?: string;
  payload?: { kind: string; message: string };
  state?: CronJobState;
}

export interface CronJobState {
  nextRunAtMs?: number;
  lastRunAtMs?: number;
  lastRunStatus?: string;
  lastStatus?: string;
  lastDurationMs?: number;
  lastError?: string;
  lastDeliveryStatus?: string;
  consecutiveErrors?: number;
}

export interface CronRunEntry {
  ts: number;
  jobId: string;
  action: string;
  status?: string;
  summary?: string;
  model?: string;
  provider?: string;
  usage?: TokenUsage;
  durationMs?: number;
  error?: string;
  sessionId?: string;
}

export interface PipelineState {
  version: number;
  avatar_look_index: number;
  last_updated: string;
  last_script_pipeline_run: string;
  last_research_date: string;
  topics_researched_today: string[];
  total_videos_generated: number;
}

export interface GatewayStatus {
  online: boolean;
  port: number;
  mode: string;
  uptime?: string;
  error?: string;
}

export interface DashboardData {
  ok: boolean;
  time: string;
  agents: Agent[];
  teams: TeamDefinition[];
  jobs: CronJob[];
  processes: string[];
  logs: string[];
  gateway: GatewayStatus;
  pipeline: PipelineState | null;
  stats: DashboardStats;
  error?: string;
}

export interface DashboardStats {
  totalAgents: number;
  activeAgents: number;
  onlineAgents: number;
  cronJobs: number;
  runningJobs: number;
  failedJobs: number;
  totalTokensToday: number;
  pipelineRuns: number;
}

export interface AgentDetail extends Agent {
  sessions: SessionSummary[];
  recentRuns: CronRunEntry[];
  authProfiles: AuthProfile[];
}

export interface SessionSummary {
  id: string;
  origin?: string;
  startedAt?: string;
  lastMessageAt?: string;
  messageCount?: number;
  model?: string;
}

export interface AuthProfile {
  provider: string;
  lastUsed?: string;
  errorCount?: number;
  lastFailureAt?: string;
}

export interface PipelineOutput {
  timestamp: string;
  directory: string;
  files: string[];
}

export type ViewName = "overview" | "agents" | "pipelines" | "tools";
