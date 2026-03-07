"use client";

import { useEffect, useMemo, useState } from "react";

type Job = { id: string; name: string; enabled: boolean; agentId: string; schedule?: { expr: string; tz: string }; state?: any };
type Agent = { id: string; name: string; model: string; workspace: string };

type ToolForm = { name: string; inputSchema: string; action: string; outputSchema: string };

export default function Home() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [agents, setAgents] = useState<Agent[]>([]);
  const [logs, setLogs] = useState<string[]>([]);
  const [processes, setProcesses] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [form, setForm] = useState<ToolForm>({ name: "", inputSchema: "{}", action: "", outputSchema: "{}" });

  const load = async () => {
    const r = await fetch("/api/dashboard", { cache: "no-store" });
    const d = await r.json();
    if (d.ok) {
      setJobs(d.jobs || []);
      setAgents(d.agents || []);
      setLogs(d.logs || []);
      setProcesses(d.processes || []);
    }
  };

  useEffect(() => {
    load();
    const t = setInterval(load, 4000);
    return () => clearInterval(t);
  }, []);

  const running = useMemo(() => jobs.filter((j) => j.state?.lastRunStatus === "running" || (j.state?.nextRunAtMs && !j.state?.lastRunAtMs)).length, [jobs]);

  const runNow = async (id: string) => {
    setLoading(true);
    await fetch("/api/cron/run", { method: "POST", body: JSON.stringify({ id }) });
    await load();
    setLoading(false);
  };

  const toggle = async (id: string, enabled: boolean) => {
    setLoading(true);
    await fetch("/api/cron/edit", { method: "POST", body: JSON.stringify({ id, enabled: !enabled }) });
    await load();
    setLoading(false);
  };

  const updateCron = async (id: string, expr: string, tz: string) => {
    setLoading(true);
    await fetch("/api/cron/edit", { method: "POST", body: JSON.stringify({ id, cron: expr, tz }) });
    await load();
    setLoading(false);
  };

  const killRuns = async () => {
    setLoading(true);
    await fetch("/api/process/kill", { method: "POST" });
    await load();
    setLoading(false);
  };

  const saveTool = async () => {
    await fetch("/api/tools", { method: "POST", body: JSON.stringify(form) });
    setForm({ name: "", inputSchema: "{}", action: "", outputSchema: "{}" });
  };

  return (
    <div className="mc-root">
      <aside className="mc-sidebar">
        <div className="mc-logo">Mission Control</div>
        <button className="mc-nav active">Overview</button>
        <button className="mc-nav">Pipelines</button>
        <button className="mc-nav">Agents</button>
        <button className="mc-nav">Tools</button>
      </aside>

      <main className="mc-main">
        <header className="mc-header">
          <div>
            <h1>ZeroSignal Mission Control</h1>
            <p>Reliable operator console for agents, cron, tools, and live pipeline monitoring.</p>
          </div>
          <div className="mc-actions">
            <button className="ghost" onClick={load}>Refresh</button>
            <button className="danger" onClick={killRuns} disabled={loading}>Kill Running Pipelines</button>
          </div>
        </header>

        <section className="mc-stats">
          <div className="card"><label>Cron Jobs</label><strong>{jobs.length}</strong></div>
          <div className="card"><label>Agents</label><strong>{agents.length}</strong></div>
          <div className="card"><label>Processes</label><strong>{processes.length}</strong></div>
          <div className="card"><label>Running/Queued</label><strong>{running}</strong></div>
        </section>

        <section className="mc-grid">
          <div className="panel">
            <div className="panel-head"><h2>Cron Job Editor + Controls</h2><span>Run now / enable / disable / edit</span></div>
            <table>
              <thead><tr><th>Name</th><th>Schedule</th><th>Agent</th><th>Status</th><th>Actions</th></tr></thead>
              <tbody>
                {jobs.map((j) => (
                  <tr key={j.id}>
                    <td>{j.name}</td>
                    <td>
                      <input defaultValue={j.schedule?.expr || ""} onBlur={(e)=>updateCron(j.id, e.target.value, j.schedule?.tz || "America/New_York")} style={{width:"160px"}} />
                      <div style={{fontSize:11,color:'#666'}}>{j.schedule?.tz}</div>
                    </td>
                    <td>{j.agentId}</td>
                    <td><span className={`pill ${j.enabled ? "running" : "idle"}`}>{j.enabled ? "enabled" : "disabled"}</span></td>
                    <td style={{display:'flex',gap:6}}>
                      <button className="small" onClick={()=>runNow(j.id)} disabled={loading}>Run now</button>
                      <button className="small" onClick={()=>toggle(j.id,j.enabled)} disabled={loading}>{j.enabled?"Disable":"Enable"}</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="panel">
            <div className="panel-head"><h2>Agent Model Bindings</h2><span>live from openclaw.json</span></div>
            <ul className="tool-list">
              {agents.map((a, idx) => (
                <li key={`${a.id}-${a.workspace || "ws"}-${idx}`}><div><strong>{a.name}</strong><p>{a.id}</p></div><span className="pill healthy">{a.model}</span></li>
              ))}
            </ul>
          </div>

          <div className="panel" style={{gridColumn:"1 / span 2"}}>
            <div className="panel-head"><h2>Real-time Pipeline Logs</h2><span>auto-refresh 4s</span></div>
            <pre className="logbox">{logs.slice(-80).join("\n")}</pre>
          </div>

          <div className="panel" style={{gridColumn:"1 / span 2"}}>
            <div className="panel-head"><h2>Custom Tool Builder</h2><span>name + schemas + action</span></div>
            <div className="builder">
              <input placeholder="Tool name" value={form.name} onChange={(e)=>setForm({...form,name:e.target.value})} />
              <input placeholder="Action (e.g. POST /v1/foo)" value={form.action} onChange={(e)=>setForm({...form,action:e.target.value})} />
              <textarea placeholder="Input schema JSON" value={form.inputSchema} onChange={(e)=>setForm({...form,inputSchema:e.target.value})} />
              <textarea placeholder="Output schema JSON" value={form.outputSchema} onChange={(e)=>setForm({...form,outputSchema:e.target.value})} />
              <button className="primary" onClick={saveTool}>Save Tool</button>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}
