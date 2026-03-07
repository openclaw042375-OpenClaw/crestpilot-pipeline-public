"use client";

import type { CronJob, CronRunEntry } from "@/lib/types";

interface CronTableProps {
  jobs: CronJob[];
  loading: boolean;
  onRunNow: (id: string) => void;
  onToggle: (id: string, enabled: boolean) => void;
  onEditSchedule: (id: string, expr: string, tz: string) => void;
}

export default function CronTable({
  jobs,
  loading,
  onRunNow,
  onToggle,
  onEditSchedule,
}: CronTableProps) {
  return (
    <div className="panel">
      <div className="panel-head">
        <h2>Cron Jobs</h2>
        <span>{jobs.length} jobs</span>
      </div>
      <div className="cron-table-wrap">
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Schedule</th>
              <th>Agent</th>
              <th>Last Run</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {jobs.map((j) => (
              <CronRow
                key={j.id}
                job={j}
                loading={loading}
                onRunNow={onRunNow}
                onToggle={onToggle}
                onEditSchedule={onEditSchedule}
              />
            ))}
            {jobs.length === 0 && (
              <tr>
                <td colSpan={6} className="cron-empty">No cron jobs configured</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function CronRow({
  job,
  loading,
  onRunNow,
  onToggle,
  onEditSchedule,
}: {
  job: CronJob;
  loading: boolean;
  onRunNow: (id: string) => void;
  onToggle: (id: string, enabled: boolean) => void;
  onEditSchedule: (id: string, expr: string, tz: string) => void;
}) {
  const lastRunTime = job.state?.lastRunAtMs
    ? new Date(job.state.lastRunAtMs).toLocaleString("en-US", {
        month: "short",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit",
      })
    : "—";

  const lastDuration = job.state?.lastDurationMs
    ? `${(job.state.lastDurationMs / 1000).toFixed(1)}s`
    : "";

  const statusClass = !job.enabled
    ? "disabled"
    : job.state?.lastStatus === "error"
    ? "error"
    : job.state?.lastRunStatus === "running"
    ? "running"
    : "ok";

  const statusLabel = !job.enabled
    ? "Disabled"
    : job.state?.lastRunStatus === "running"
    ? "Running"
    : job.state?.lastStatus === "error"
    ? `Error${job.state.consecutiveErrors ? ` (×${job.state.consecutiveErrors})` : ""}`
    : "OK";

  return (
    <tr className={`cron-row ${statusClass}`}>
      <td>
        <div className="cron-name">{job.name}</div>
        {job.description && (
          <div className="cron-desc">{job.description}</div>
        )}
      </td>
      <td>
        <input
          className="cron-expr"
          defaultValue={job.schedule?.expr || ""}
          onBlur={(e) =>
            onEditSchedule(
              job.id,
              e.target.value,
              job.schedule?.tz || "America/New_York"
            )
          }
        />
        <div className="cron-tz">{job.schedule?.tz}</div>
      </td>
      <td className="cron-agent">{job.agentId}</td>
      <td>
        <div className="cron-last-run">{lastRunTime}</div>
        {lastDuration && <div className="cron-duration">{lastDuration}</div>}
        {job.state?.lastError && (
          <div className="cron-error" title={job.state.lastError}>
            {job.state.lastError.substring(0, 40)}
          </div>
        )}
      </td>
      <td>
        <span className={`pill ${statusClass}`}>{statusLabel}</span>
      </td>
      <td>
        <div className="cron-actions">
          <button className="small" onClick={() => onRunNow(job.id)} disabled={loading}>
            Run
          </button>
          <button
            className="small"
            onClick={() => onToggle(job.id, job.enabled)}
            disabled={loading}
          >
            {job.enabled ? "Disable" : "Enable"}
          </button>
        </div>
      </td>
    </tr>
  );
}

// Cron Run History Panel
export function CronRunHistory({ runs }: { runs: CronRunEntry[] }) {
  return (
    <div className="panel">
      <div className="panel-head">
        <h2>Run History</h2>
        <span>Last {runs.length} runs</span>
      </div>
      <div className="run-history">
        {runs.length === 0 && (
          <div className="detail-empty">No run history available</div>
        )}
        {runs.map((r, i) => (
          <div key={`${r.ts}-${i}`} className="run-history-row">
            <span className={`run-dot ${r.status === "ok" ? "ok" : "err"}`} />
            <div className="run-history-info">
              <span className="run-action">{r.action}</span>
              {r.model && <span className="run-model">{r.model.split("/").pop()}</span>}
              {r.durationMs && (
                <span className="run-duration">{(r.durationMs / 1000).toFixed(1)}s</span>
              )}
              {r.usage?.total && (
                <span className="run-tokens">{r.usage.total.toLocaleString()} tokens</span>
              )}
            </div>
            <span className="run-time">
              {new Date(r.ts).toLocaleString("en-US", {
                month: "short",
                day: "numeric",
                hour: "2-digit",
                minute: "2-digit",
              })}
            </span>
            {r.summary && <div className="run-summary">{r.summary.substring(0, 100)}</div>}
            {r.error && <div className="run-error">{r.error}</div>}
          </div>
        ))}
      </div>
    </div>
  );
}
