"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import type {
  Agent,
  CronJob,
  CronRunEntry,
  DashboardData,
  DashboardStats,
  GatewayStatus,
  TeamDefinition,
  ViewName,
} from "@/lib/types";
import Sidebar from "@/components/Sidebar";
import StatsCards from "@/components/StatsCards";
import TeamTopology from "@/components/TeamTopology";
import AgentCard from "@/components/AgentCard";
import AgentDetail from "@/components/AgentDetail";
import CronTable, { CronRunHistory } from "@/components/CronTable";
import LogViewer from "@/components/LogViewer";
import PipelineView from "@/components/PipelineView";
import ToolBuilder from "@/components/ToolBuilder";

const POLL_MS = 5000;

const emptyStats: DashboardStats = {
  totalAgents: 0,
  activeAgents: 0,
  onlineAgents: 0,
  cronJobs: 0,
  runningJobs: 0,
  failedJobs: 0,
  totalTokensToday: 0,
  pipelineRuns: 0,
};

const emptyGateway: GatewayStatus = { online: false, port: 18789, mode: "local" };

export default function Home() {
  // ── State ──
  const [view, setView] = useState<ViewName>("overview");
  const [agents, setAgents] = useState<Agent[]>([]);
  const [teams, setTeams] = useState<TeamDefinition[]>([]);
  const [jobs, setJobs] = useState<CronJob[]>([]);
  const [logs, setLogs] = useState<string[]>([]);
  const [processes, setProcesses] = useState<string[]>([]);
  const [stats, setStats] = useState<DashboardStats>(emptyStats);
  const [gateway, setGateway] = useState<GatewayStatus>(emptyGateway);
  const [cronRuns, setCronRuns] = useState<CronRunEntry[]>([]);
  const [selectedAgent, setSelectedAgent] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [apiError, setApiError] = useState<string | null>(null);
  const [lastRefresh, setLastRefresh] = useState<string>("");

  // ── Data fetching ──
  const load = useCallback(async () => {
    try {
      const r = await fetch("/api/dashboard", { cache: "no-store" });
      if (!r.ok) throw new Error(`API returned ${r.status}`);
      const d: DashboardData = await r.json();
      if (d.ok) {
        setAgents(d.agents || []);
        setTeams(d.teams || []);
        setJobs(d.jobs || []);
        setLogs(d.logs || []);
        setProcesses(d.processes || []);
        setStats(d.stats || emptyStats);
        setGateway(d.gateway || emptyGateway);
        setLastRefresh(d.time || new Date().toISOString());
        setApiError(null);
      } else {
        setApiError(d.error || "Dashboard returned ok=false");
      }
    } catch (e: unknown) {
      setApiError(e instanceof Error ? e.message : "Failed to reach API");
    }
  }, []);

  const loadCronHistory = useCallback(async () => {
    try {
      const r = await fetch("/api/cron/history?limit=50", { cache: "no-store" });
      const d = await r.json();
      if (d.ok) setCronRuns(d.runs || []);
    } catch {
      /* non-critical */
    }
  }, []);

  useEffect(() => {
    load();
    loadCronHistory();
    const t = setInterval(() => {
      load();
      loadCronHistory();
    }, POLL_MS);
    return () => clearInterval(t);
  }, [load, loadCronHistory]);

  // ── Cron actions ──
  const runNow = async (id: string) => {
    setLoading(true);
    await fetch("/api/cron/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id }),
    });
    await load();
    setLoading(false);
  };

  const toggle = async (id: string, enabled: boolean) => {
    setLoading(true);
    await fetch("/api/cron/edit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id, enabled: !enabled }),
    });
    await load();
    setLoading(false);
  };

  const updateCron = async (id: string, expr: string, tz: string) => {
    setLoading(true);
    await fetch("/api/cron/edit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id, cron: expr, tz }),
    });
    await load();
    setLoading(false);
  };

  const killRuns = async () => {
    setLoading(true);
    await fetch("/api/process/kill", { method: "POST" });
    await load();
    setLoading(false);
  };

  // ── Derived data ──
  const agentsByTeam = useMemo(() => {
    const map = new Map<string, Agent[]>();
    for (const a of agents) {
      const key = a.team || "unassigned";
      if (!map.has(key)) map.set(key, []);
      map.get(key)!.push(a);
    }
    return map;
  }, [agents]);

  // ── Agent drill-down ──
  const handleAgentClick = (agentId: string) => {
    setSelectedAgent(agentId);
  };

  // ── Render ──
  return (
    <div className="mc-root">
      <Sidebar
        active={view}
        onNavigate={setView}
        agentCount={stats.totalAgents}
        activeCount={stats.onlineAgents}
        gatewayOnline={gateway.online}
      />

      <main className="mc-main">
        {/* Header */}
        <header className="mc-header">
          <div>
            <h1>
              {view === "overview" && "Mission Control"}
              {view === "agents" && "Agent Management"}
              {view === "pipelines" && "Pipelines & Cron"}
              {view === "tools" && "Tool Configuration"}
            </h1>
            <p className="mc-header-sub">
              {lastRefresh && (
                <span>
                  Last refresh:{" "}
                  {new Date(lastRefresh).toLocaleTimeString("en-US", {
                    hour: "2-digit",
                    minute: "2-digit",
                    second: "2-digit",
                  })}
                </span>
              )}
            </p>
          </div>
          <div className="mc-actions">
            <button className="ghost" onClick={load}>
              Refresh
            </button>
            {(view === "overview" || view === "pipelines") && (
              <button className="danger" onClick={killRuns} disabled={loading}>
                Kill Pipelines
              </button>
            )}
          </div>
        </header>

        {/* Error Banner */}
        {apiError && (
          <div className="mc-error-banner">
            <span>API Error: {apiError}</span>
            <button onClick={load}>Retry</button>
          </div>
        )}

        {/* ═══════ OVERVIEW ═══════ */}
        {view === "overview" && (
          <>
            <StatsCards stats={stats} gateway={gateway} />

            <section className="mc-grid">
              {/* Team Topology — spans full width */}
              <div style={{ gridColumn: "1 / -1" }}>
                <TeamTopology
                  teams={teams}
                  agents={agents}
                  onAgentClick={handleAgentClick}
                />
              </div>

              {/* Agent status overview */}
              <div className="panel">
                <div className="panel-head">
                  <h2>Agent Status</h2>
                  <span>{agents.length} registered</span>
                </div>
                <ul className="agent-status-list">
                  {agents.map((a) => (
                    <li
                      key={a.id}
                      className={`agent-status-row ${a.status}`}
                      onClick={() => handleAgentClick(a.id)}
                    >
                      <div className={`agent-status-dot ${a.status}`} />
                      <div className="agent-status-info">
                        <strong>
                          {a.name.split("—")[0].split("(")[0].trim()}
                        </strong>
                        <span className="agent-status-role">{a.role}</span>
                      </div>
                      <span className={`pill ${a.status}`}>
                        {a.status}
                      </span>
                    </li>
                  ))}
                </ul>
              </div>

              {/* Log viewer */}
              <div className="panel">
                <div className="panel-head">
                  <h2>Cron Jobs</h2>
                  <span>{jobs.length} configured</span>
                </div>
                <div className="cron-mini-list">
                  {jobs.map((j) => (
                    <div key={j.id} className="cron-mini-row">
                      <span className={`cron-mini-dot ${j.enabled ? (j.state?.lastStatus === "error" ? "error" : "ok") : "disabled"}`} />
                      <span className="cron-mini-name">{j.name}</span>
                      <span className="cron-mini-schedule">{j.schedule?.expr}</span>
                      <span className={`pill ${j.enabled ? "running" : "idle"}`}>
                        {j.enabled ? "on" : "off"}
                      </span>
                    </div>
                  ))}
                </div>
              </div>

              <LogViewer logs={logs} />
            </section>
          </>
        )}

        {/* ═══════ AGENTS ═══════ */}
        {view === "agents" && (
          <section className="agents-view">
            {Array.from(agentsByTeam.entries()).map(([teamId, teamAgents]) => (
              <div key={teamId} className="agents-team-section">
                <h3 className="agents-team-title">
                  {teams.find((t) => t.id === teamId)?.name || "Unassigned Agents"}
                </h3>
                <div className="agents-grid">
                  {teamAgents.map((a) => (
                    <AgentCard
                      key={a.id}
                      agent={a}
                      onClick={handleAgentClick}
                    />
                  ))}
                </div>
              </div>
            ))}
          </section>
        )}

        {/* ═══════ PIPELINES ═══════ */}
        {view === "pipelines" && (
          <section className="pipelines-view">
            <PipelineView />
            <CronTable
              jobs={jobs}
              loading={loading}
              onRunNow={runNow}
              onToggle={toggle}
              onEditSchedule={updateCron}
            />
            <CronRunHistory runs={cronRuns} />
            <LogViewer logs={logs} />
          </section>
        )}

        {/* ═══════ TOOLS ═══════ */}
        {view === "tools" && (
          <section className="tools-view">
            <ToolBuilder />
          </section>
        )}
      </main>

      {/* Agent Detail Overlay */}
      {selectedAgent && (
        <AgentDetail
          agentId={selectedAgent}
          onClose={() => setSelectedAgent(null)}
        />
      )}
    </div>
  );
}
