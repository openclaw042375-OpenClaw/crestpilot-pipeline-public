"use client";

import type { ViewName } from "@/lib/types";

interface SidebarProps {
  active: ViewName;
  onNavigate: (view: ViewName) => void;
  agentCount: number;
  activeCount: number;
  gatewayOnline: boolean;
}

const NAV_ITEMS: { id: ViewName; label: string; icon: string }[] = [
  { id: "overview", label: "Overview", icon: "◎" },
  { id: "agents", label: "Agents", icon: "◉" },
  { id: "pipelines", label: "Pipelines", icon: "▸" },
  { id: "tools", label: "Tools", icon: "⚙" },
];

export default function Sidebar({
  active,
  onNavigate,
  agentCount,
  activeCount,
  gatewayOnline,
}: SidebarProps) {
  return (
    <aside className="mc-sidebar">
      <div className="mc-logo">
        <span className="mc-logo-icon">⬡</span>
        <div>
          <div className="mc-logo-title">Mission Control</div>
          <div className="mc-logo-sub">OpenClaw</div>
        </div>
      </div>

      <div className="mc-gateway-badge">
        <span
          className={`mc-gateway-dot ${gatewayOnline ? "online" : "offline"}`}
        />
        <span>Gateway {gatewayOnline ? "Online" : "Offline"}</span>
      </div>

      <nav className="mc-sidebar-nav">
        {NAV_ITEMS.map((item) => (
          <button
            key={item.id}
            className={`mc-nav ${active === item.id ? "active" : ""}`}
            onClick={() => onNavigate(item.id)}
          >
            <span className="mc-nav-icon">{item.icon}</span>
            <span>{item.label}</span>
            {item.id === "agents" && (
              <span className="mc-nav-badge">
                {activeCount}/{agentCount}
              </span>
            )}
          </button>
        ))}
      </nav>

      <div className="mc-sidebar-footer">
        <div className="mc-sidebar-time" id="sidebar-clock" />
      </div>
    </aside>
  );
}
