"use client";

import type { Agent } from "@/lib/types";
import StatusBadge from "./StatusBadge";

interface AgentCardProps {
  agent: Agent;
  onClick: (id: string) => void;
}

export default function AgentCard({ agent, onClick }: AgentCardProps) {
  const shortName = agent.name.split("—")[0].split("(")[0].trim();
  const shortModel = agent.model.split("/").pop() || agent.model;

  return (
    <div
      className={`agent-card ${agent.status}`}
      onClick={() => onClick(agent.id)}
    >
      <div className="agent-card-top">
        <div className="agent-card-avatar">
          {shortName.charAt(0).toUpperCase()}
        </div>
        <div className="agent-card-identity">
          <h3>{shortName}</h3>
          {agent.role && <span className="agent-card-role">{agent.role}</span>}
        </div>
        <StatusBadge status={agent.status} size="md" />
      </div>

      <div className="agent-card-details">
        <div className="agent-card-detail">
          <label>Model</label>
          <span>{shortModel}</span>
        </div>
        {agent.channel && (
          <div className="agent-card-detail">
            <label>Channel</label>
            <span>@{agent.channel}</span>
          </div>
        )}
        {agent.team && (
          <div className="agent-card-detail">
            <label>Team</label>
            <span>{agent.team}</span>
          </div>
        )}
        {agent.sessionCount != null && agent.sessionCount > 0 && (
          <div className="agent-card-detail">
            <label>Sessions</label>
            <span>{agent.sessionCount}</span>
          </div>
        )}
        {agent.lastActive && (
          <div className="agent-card-detail">
            <label>Last Active</label>
            <span>{formatRelative(agent.lastActive)}</span>
          </div>
        )}
        {agent.errorCount != null && agent.errorCount > 0 && (
          <div className="agent-card-detail warn">
            <label>Errors</label>
            <span>{agent.errorCount}</span>
          </div>
        )}
      </div>

      {agent.currentTask && (
        <div className="agent-card-task">
          <span className="task-indicator" /> {agent.currentTask}
        </div>
      )}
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
