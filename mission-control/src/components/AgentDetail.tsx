"use client";

import { useEffect, useState } from "react";
import type { AgentDetail as AgentDetailType } from "@/lib/types";
import StatusBadge from "./StatusBadge";

interface AgentDetailProps {
  agentId: string;
  onClose: () => void;
}

export default function AgentDetail({ agentId, onClose }: AgentDetailProps) {
  const [agent, setAgent] = useState<AgentDetailType | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [tab, setTab] = useState<"sessions" | "runs" | "auth">("sessions");

  useEffect(() => {
    let cancelled = false;
    const fetchAgent = async () => {
      try {
        const r = await fetch(`/api/agents/${agentId}`, { cache: "no-store" });
        const d = await r.json();
        if (cancelled) return;
        if (d.ok) setAgent(d.agent);
        else setError(d.error || "Failed to load agent");
      } catch (e: unknown) {
        if (!cancelled) setError(e instanceof Error ? e.message : "Unknown error");
      } finally {
        if (!cancelled) setLoading(false);
      }
    };
    setLoading(true);
    setError(null);
    setAgent(null);
    fetchAgent();
    return () => { cancelled = true; };
  }, [agentId]);

  if (loading) {
    return (
      <div className="agent-detail-overlay" onClick={onClose}>
        <div className="agent-detail-panel" onClick={(e) => e.stopPropagation()}>
          <div className="agent-detail-loading">Loading agent details...</div>
        </div>
      </div>
    );
  }

  if (error || !agent) {
    return (
      <div className="agent-detail-overlay" onClick={onClose}>
        <div className="agent-detail-panel" onClick={(e) => e.stopPropagation()}>
          <div className="agent-detail-error">
            <h3>Error</h3>
            <p>{error || "Agent not found"}</p>
            <button onClick={onClose}>Close</button>
          </div>
        </div>
      </div>
    );
  }

  const shortName = agent.name.split("—")[0].split("(")[0].trim();
  const shortModel = agent.model.split("/").pop() || agent.model;

  return (
    <div className="agent-detail-overlay" onClick={onClose}>
      <div className="agent-detail-panel" onClick={(e) => e.stopPropagation()}>
        {/* Header */}
        <div className="agent-detail-header">
          <div className="agent-detail-avatar">
            {shortName.charAt(0).toUpperCase()}
          </div>
          <div className="agent-detail-identity">
            <h2>{shortName}</h2>
            {agent.role && <span className="agent-detail-role">{agent.role}</span>}
            <div className="agent-detail-meta">
              <StatusBadge status={agent.status} size="md" />
              <span className="agent-detail-model">{shortModel}</span>
              {agent.channel && <span className="agent-detail-channel">@{agent.channel}</span>}
            </div>
          </div>
          <button className="agent-detail-close" onClick={onClose}>✕</button>
        </div>

        {/* Quick Stats */}
        <div className="agent-detail-stats">
          <div className="detail-stat">
            <label>Sessions</label>
            <strong>{agent.sessionCount || agent.sessions.length}</strong>
          </div>
          <div className="detail-stat">
            <label>Last Active</label>
            <strong>{agent.lastActive ? formatRelative(agent.lastActive) : "—"}</strong>
          </div>
          <div className="detail-stat">
            <label>Errors</label>
            <strong className={agent.errorCount ? "warn" : ""}>{agent.errorCount || 0}</strong>
          </div>
          <div className="detail-stat">
            <label>Cron Runs</label>
            <strong>{agent.recentRuns.length}</strong>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="agent-detail-tabs">
          <button className={tab === "sessions" ? "active" : ""} onClick={() => setTab("sessions")}>
            Sessions ({agent.sessions.length})
          </button>
          <button className={tab === "runs" ? "active" : ""} onClick={() => setTab("runs")}>
            Cron Runs ({agent.recentRuns.length})
          </button>
          <button className={tab === "auth" ? "active" : ""} onClick={() => setTab("auth")}>
            Auth Profiles ({agent.authProfiles.length})
          </button>
        </div>

        {/* Tab Content */}
        <div className="agent-detail-content">
          {tab === "sessions" && (
            <div className="detail-sessions">
              {agent.sessions.length === 0 && (
                <div className="detail-empty">No sessions recorded</div>
              )}
              {agent.sessions.map((s) => (
                <div key={s.id} className="detail-session-row">
                  <div className="session-info">
                    <span className="session-id" title={s.id}>
                      {s.id.substring(0, 8)}...
                    </span>
                    {s.origin && <span className="session-origin">{s.origin}</span>}
                  </div>
                  <div className="session-meta">
                    {s.model && <span className="session-model">{s.model.split("/").pop()}</span>}
                    {s.startedAt && (
                      <span className="session-time">{formatRelative(s.startedAt)}</span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}

          {tab === "runs" && (
            <div className="detail-runs">
              {agent.recentRuns.length === 0 && (
                <div className="detail-empty">No cron runs for this agent</div>
              )}
              {agent.recentRuns.map((r, i) => (
                <div key={`${r.ts}-${i}`} className="detail-run-row">
                  <div className="run-status">
                    <span className={`run-dot ${r.status === "ok" ? "ok" : "err"}`} />
                    <span>{r.action}</span>
                  </div>
                  <div className="run-info">
                    {r.model && <span className="run-model">{r.model.split("/").pop()}</span>}
                    {r.durationMs && (
                      <span className="run-duration">{(r.durationMs / 1000).toFixed(1)}s</span>
                    )}
                    {r.usage && (
                      <span className="run-tokens">{r.usage.total?.toLocaleString()} tok</span>
                    )}
                  </div>
                  <div className="run-time">{formatTimestamp(r.ts)}</div>
                  {r.summary && <div className="run-summary">{r.summary}</div>}
                  {r.error && <div className="run-error">{r.error}</div>}
                </div>
              ))}
            </div>
          )}

          {tab === "auth" && (
            <div className="detail-auth">
              {agent.authProfiles.length === 0 && (
                <div className="detail-empty">No auth profiles found</div>
              )}
              {agent.authProfiles.map((p) => (
                <div key={p.provider} className="detail-auth-row">
                  <div className="auth-provider">{p.provider}</div>
                  <div className="auth-meta">
                    {p.lastUsed && (
                      <span>Last used: {formatRelative(p.lastUsed)}</span>
                    )}
                    {p.errorCount != null && p.errorCount > 0 && (
                      <span className="auth-errors">{p.errorCount} errors</span>
                    )}
                    {p.lastFailureAt && (
                      <span className="auth-failure">
                        Last failure: {formatRelative(p.lastFailureAt)}
                      </span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function formatRelative(iso: string): string {
  const diff = Date.now() - new Date(iso).getTime();
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins}m ago`;
  const hours = Math.floor(mins / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  return `${days}d ago`;
}

function formatTimestamp(ts: number): string {
  return new Date(ts).toLocaleString("en-US", {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}
