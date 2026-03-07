"use client";

export default function LogViewer({ logs }: { logs: string[] }) {
  return (
    <div className="panel" style={{ gridColumn: "1 / -1" }}>
      <div className="panel-head">
        <h2>Pipeline Logs</h2>
        <span>Live tail — auto-refresh</span>
      </div>
      <pre className="logbox">
        {logs.length === 0
          ? "No log output available"
          : logs.slice(-100).join("\n")}
      </pre>
    </div>
  );
}
