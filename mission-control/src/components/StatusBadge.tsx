"use client";

import type { AgentStatus } from "@/lib/types";

const STATUS_CONFIG: Record<
  AgentStatus,
  { color: string; bg: string; label: string; pulse: boolean }
> = {
  active: { color: "#10b981", bg: "#ecfdf5", label: "Active", pulse: true },
  online: { color: "#3b82f6", bg: "#eff6ff", label: "Online", pulse: false },
  idle: { color: "#f59e0b", bg: "#fffbeb", label: "Idle", pulse: false },
  offline: { color: "#6b7280", bg: "#f3f4f6", label: "Offline", pulse: false },
  error: { color: "#ef4444", bg: "#fef2f2", label: "Error", pulse: true },
};

export default function StatusBadge({
  status,
  size = "sm",
}: {
  status: AgentStatus;
  size?: "sm" | "md" | "lg";
}) {
  const cfg = STATUS_CONFIG[status] || STATUS_CONFIG.offline;
  const dotSize = size === "lg" ? 10 : size === "md" ? 8 : 6;
  const fontSize = size === "lg" ? 13 : size === "md" ? 12 : 11;

  return (
    <span
      className="status-badge"
      style={{
        background: cfg.bg,
        color: cfg.color,
        fontSize,
        padding: size === "lg" ? "5px 12px" : "3px 10px",
      }}
    >
      <span
        className={`status-dot ${cfg.pulse ? "pulse" : ""}`}
        style={{
          background: cfg.color,
          width: dotSize,
          height: dotSize,
        }}
      />
      {cfg.label}
    </span>
  );
}
