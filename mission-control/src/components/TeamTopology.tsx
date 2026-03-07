"use client";

import type { Agent, TeamDefinition } from "@/lib/types";
import StatusBadge from "./StatusBadge";

interface TeamTopologyProps {
  teams: TeamDefinition[];
  agents: Agent[];
  onAgentClick: (agentId: string) => void;
}

export default function TeamTopology({
  teams,
  agents,
  onAgentClick,
}: TeamTopologyProps) {
  const agentMap = new Map(agents.map((a) => [a.id, a]));

  return (
    <div className="panel topology-panel">
      <div className="panel-head">
        <h2>Team Topology</h2>
        <span>Live agent connectivity</span>
      </div>
      <div className="topology-container">
        {teams.map((team) => (
          <TeamCard
            key={team.id}
            team={team}
            agentMap={agentMap}
            onAgentClick={onAgentClick}
          />
        ))}
      </div>
    </div>
  );
}

function TeamCard({
  team,
  agentMap,
  onAgentClick,
}: {
  team: TeamDefinition;
  agentMap: Map<string, Agent>;
  onAgentClick: (id: string) => void;
}) {
  const allMembers = [...team.members, ...(team.oncall || [])];
  const onlineCount = allMembers.filter((id) => {
    const a = agentMap.get(id);
    return a && (a.status === "active" || a.status === "online");
  }).length;

  return (
    <div className="team-card">
      <div className="team-header">
        <div className="team-title">
          <h3>{team.name}</h3>
          <span className="team-count">
            {onlineCount}/{allMembers.length} online
          </span>
        </div>
      </div>

      {/* Pipeline flow visualization */}
      <div className="team-flow">
        {team.members.map((memberId, idx) => {
          const agent = agentMap.get(memberId);
          if (!agent) return null;

          // Find flow arrow going TO the next member
          const hasArrowNext = team.flow.some(
            (f) => f.from === memberId && team.members[idx + 1] && f.to === team.members[idx + 1]
          );
          const flowLabel = team.flow.find(
            (f) => f.from === memberId && team.members[idx + 1] && f.to === team.members[idx + 1]
          )?.label;

          // Check for reverse flow (e.g. Lay -> Elizabeth)
          const hasReverse = team.flow.some(
            (f) => f.from === memberId && idx > 0 && f.to === team.members[idx - 1]
          );
          const reverseLabel = team.flow.find(
            (f) => f.from === memberId && idx > 0 && f.to === team.members[idx - 1]
          )?.label;

          return (
            <div key={memberId} className="flow-node-group">
              <div
                className={`flow-node ${agent.status}`}
                onClick={() => onAgentClick(agent.id)}
                title={`${agent.name}\n${agent.role || ""}\nModel: ${agent.model}`}
              >
                <div className="flow-node-avatar">
                  {agent.name.charAt(0).toUpperCase()}
                </div>
                <div className="flow-node-info">
                  <span className="flow-node-name">
                    {agent.name.split("—")[0].split("(")[0].trim()}
                  </span>
                  <span className="flow-node-role">{agent.role}</span>
                </div>
                <StatusBadge status={agent.status} size="sm" />
                {agent.currentTask && (
                  <div className="flow-node-task">{agent.currentTask}</div>
                )}
              </div>

              {/* Reverse flow indicator (e.g. Lay -> Elizabeth revision) */}
              {hasReverse && (
                <div className="flow-reverse-arrow" title={reverseLabel}>
                  <span className="flow-arrow-label reverse">{reverseLabel}</span>
                  <span className="flow-arrow-line reverse">↩</span>
                </div>
              )}

              {/* Forward flow arrow */}
              {hasArrowNext && idx < team.members.length - 1 && (
                <div className="flow-arrow">
                  <span className="flow-arrow-line">→</span>
                  <span className="flow-arrow-label">{flowLabel}</span>
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* On-call agents shown separately */}
      {team.oncall && team.oncall.length > 0 && (
        <div className="team-oncall">
          <span className="oncall-label">On-Call</span>
          {team.oncall.map((id) => {
            const agent = agentMap.get(id);
            if (!agent) return null;
            return (
              <div
                key={id}
                className={`flow-node oncall ${agent.status}`}
                onClick={() => onAgentClick(agent.id)}
              >
                <div className="flow-node-avatar oncall-avatar">
                  {agent.name.charAt(0).toUpperCase()}
                </div>
                <div className="flow-node-info">
                  <span className="flow-node-name">
                    {agent.name.split("—")[0].split("(")[0].trim()}
                  </span>
                  <span className="flow-node-role">{agent.role}</span>
                </div>
                <StatusBadge status={agent.status} size="sm" />
              </div>
            );
          })}
          {/* Show escalation arrows from team members to on-call */}
          <div className="oncall-arrows">
            {team.flow
              .filter((f) => team.oncall?.includes(f.to))
              .map((f) => (
                <span key={`${f.from}-${f.to}`} className="oncall-arrow-label">
                  {agentMap.get(f.from)?.name.split("—")[0].split("(")[0].trim()} → {f.label}
                </span>
              ))}
          </div>
        </div>
      )}
    </div>
  );
}
