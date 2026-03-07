"use client";

import { useState } from "react";

interface ToolForm {
  name: string;
  inputSchema: string;
  action: string;
  outputSchema: string;
}

export default function ToolBuilder() {
  const [form, setForm] = useState<ToolForm>({
    name: "",
    inputSchema: "{}",
    action: "",
    outputSchema: "{}",
  });
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  const saveTool = async () => {
    if (!form.name.trim()) {
      setMessage("Tool name is required");
      return;
    }
    setSaving(true);
    setMessage(null);
    try {
      const res = await fetch("/api/tools", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form),
      });
      const data = await res.json();
      if (data.ok) {
        setMessage(`Tool "${form.name}" saved successfully`);
        setForm({ name: "", inputSchema: "{}", action: "", outputSchema: "{}" });
      } else {
        setMessage(`Error: ${data.error || "Unknown"}`);
      }
    } catch (e: unknown) {
      setMessage(`Error: ${e instanceof Error ? e.message : "Unknown"}`);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="panel" style={{ gridColumn: "1 / -1" }}>
      <div className="panel-head">
        <h2>Custom Tool Builder</h2>
        <span>Define tools for your agents</span>
      </div>
      <div className="builder">
        <input
          placeholder="Tool name"
          value={form.name}
          onChange={(e) => setForm({ ...form, name: e.target.value })}
        />
        <input
          placeholder="Action (e.g. POST /v1/foo)"
          value={form.action}
          onChange={(e) => setForm({ ...form, action: e.target.value })}
        />
        <textarea
          placeholder="Input schema JSON"
          value={form.inputSchema}
          onChange={(e) => setForm({ ...form, inputSchema: e.target.value })}
        />
        <textarea
          placeholder="Output schema JSON"
          value={form.outputSchema}
          onChange={(e) => setForm({ ...form, outputSchema: e.target.value })}
        />
        <div className="builder-actions">
          <button className="primary" onClick={saveTool} disabled={saving}>
            {saving ? "Saving..." : "Save Tool"}
          </button>
          {message && (
            <span className={`builder-msg ${message.startsWith("Error") ? "err" : "ok"}`}>
              {message}
            </span>
          )}
        </div>
      </div>
    </div>
  );
}
