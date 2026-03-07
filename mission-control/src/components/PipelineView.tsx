"use client";

import type { PipelineState, PipelineOutput } from "@/lib/types";
import { useEffect, useState } from "react";

export default function PipelineView() {
  const [state, setState] = useState<PipelineState | null>(null);
  const [outputs, setOutputs] = useState<PipelineOutput[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch("/api/pipeline", { cache: "no-store" })
      .then((r) => r.json())
      .then((d) => {
        if (d.ok) {
          setState(d.state);
          setOutputs(d.outputs || []);
        }
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="detail-empty">Loading pipeline data...</div>;

  return (
    <div className="pipeline-view">
      {/* Pipeline State */}
      <div className="panel">
        <div className="panel-head">
          <h2>Pipeline State</h2>
          <span>Current configuration</span>
        </div>
        {state ? (
          <div className="pipeline-state-grid">
            <div className="pipeline-stat">
              <label>Last Updated</label>
              <strong>{state.last_updated || "—"}</strong>
            </div>
            <div className="pipeline-stat">
              <label>Last Script Run</label>
              <strong>{state.last_script_pipeline_run || "—"}</strong>
            </div>
            <div className="pipeline-stat">
              <label>Last Research Date</label>
              <strong>{state.last_research_date || "—"}</strong>
            </div>
            <div className="pipeline-stat">
              <label>Videos Generated</label>
              <strong>{state.total_videos_generated}</strong>
            </div>
            <div className="pipeline-stat">
              <label>Topics Today</label>
              <strong>{state.topics_researched_today?.length || 0}</strong>
            </div>
            {state.topics_researched_today && state.topics_researched_today.length > 0 && (
              <div className="pipeline-topics" style={{ gridColumn: "1 / -1" }}>
                <label>Research Topics</label>
                <div className="topic-tags">
                  {state.topics_researched_today.map((t, i) => (
                    <span key={i} className="topic-tag">{t}</span>
                  ))}
                </div>
              </div>
            )}
          </div>
        ) : (
          <div className="detail-empty">No pipeline state data available</div>
        )}
      </div>

      {/* Pipeline Outputs */}
      <div className="panel">
        <div className="panel-head">
          <h2>Recent Outputs</h2>
          <span>{outputs.length} output batches</span>
        </div>
        <div className="pipeline-outputs">
          {outputs.length === 0 && (
            <div className="detail-empty">No pipeline outputs found</div>
          )}
          {outputs.map((o) => (
            <div key={o.timestamp} className="pipeline-output-row">
              <div className="output-timestamp">{o.timestamp}</div>
              <div className="output-files">
                {o.files.map((f) => (
                  <span key={f} className="output-file">{f}</span>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
