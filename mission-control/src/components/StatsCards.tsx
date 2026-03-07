"use client";

import type { DashboardStats, GatewayStatus } from "@/lib/types";

export default function StatsCards({
  stats,
  gateway,
}: {
  stats: DashboardStats;
  gateway: GatewayStatus;
}) {
  const cards = [
    {
      label: "Agents Online",
      value: `${stats.onlineAgents}/${stats.totalAgents}`,
      accent: stats.onlineAgents > 0 ? "#10b981" : "#6b7280",
      sub: `${stats.activeAgents} active now`,
    },
    {
      label: "Cron Jobs",
      value: stats.cronJobs,
      accent: "#5e6ad2",
      sub: stats.failedJobs > 0 ? `${stats.failedJobs} failed` : "All healthy",
      warn: stats.failedJobs > 0,
    },
    {
      label: "Pipeline Runs",
      value: stats.pipelineRuns,
      accent: "#0ea5e9",
      sub: `${stats.runningJobs} running`,
    },
    {
      label: "Gateway",
      value: gateway.online ? "Online" : "Down",
      accent: gateway.online ? "#10b981" : "#ef4444",
      sub: `Port ${gateway.port}`,
    },
    {
      label: "Tokens Today",
      value: stats.totalTokensToday > 1000
        ? `${(stats.totalTokensToday / 1000).toFixed(1)}k`
        : stats.totalTokensToday,
      accent: "#8b5cf6",
      sub: "Across all runs",
    },
  ];

  return (
    <section className="mc-stats">
      {cards.map((c) => (
        <div key={c.label} className="stat-card">
          <div className="stat-accent" style={{ background: c.accent }} />
          <div className="stat-body">
            <label>{c.label}</label>
            <strong>{c.value}</strong>
            <span className={`stat-sub ${c.warn ? "warn" : ""}`}>{c.sub}</span>
          </div>
        </div>
      ))}
    </section>
  );
}
