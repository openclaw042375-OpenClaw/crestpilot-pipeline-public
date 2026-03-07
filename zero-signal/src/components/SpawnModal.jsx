import { useState } from 'react';
import { X, Send } from 'lucide-react';
import ModelDropdown from './shared/ModelDropdown';
import { useModels } from '../hooks/useModels';
import { useGateway } from '../context/GatewayContext';

export default function SpawnModal({ open, onClose }) {
  const [task, setTask] = useState('');
  const [label, setLabel] = useState('');
  const [model, setModel] = useState('');
  const [mode, setMode] = useState('run');
  const [timeout, setTimeout] = useState(900);
  const models = useModels();
  const { gateway } = useGateway();

  const spawn = async () => {
    if (!gateway) return;
    try {
      const result = await gateway.call('sessions.spawn', {
        task,
        label,
        model,
        mode,
        runTimeoutSeconds: timeout,
      });
      console.log('Spawned:', result);
      onClose();
    } catch (e) {
      console.error('Spawn failed', e);
    }
  };

  if (!open) return null;

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-zs-card border border-zs-border rounded-lg max-w-md w-full max-h-[90vh] overflow-y-auto">
        <div className="p-6 border-b border-zs-border flex items-center justify-between">
          <h2 className="font-heading text-xl text-zs-text">Spawn Sub-Agent</h2>
          <button onClick={onClose} className="p-1 hover:bg-zs-sidebar rounded">
            <X className="w-5 h-5" />
          </button>
        </div>
        <div className="p-6 space-y-4">
          <textarea
            value={task}
            onChange={e => setTask(e.target.value)}
            placeholder="Agent task/prompt..."
            className="w-full h-32 p-3 bg-zs-sidebar border border-zs-border rounded-lg text-sm resize-none"
          />
          <input
            value={label}
            onChange={e => setLabel(e.target.value)}
            placeholder="Label (e.g. Phase 2 Coder)"
            className="w-full p-3 bg-zs-sidebar border border-zs-border rounded-lg"
          />
          <ModelDropdown value={model} onChange={setModel} />
          <div className="grid grid-cols-2 gap-4">
            <select value={mode} onChange={e => setMode(e.target.value)} className="p-3 bg-zs-sidebar border border-zs-border rounded-lg">
              <option value="run">One-Shot</option>
              <option value="session">Persistent</option>
            </select>
            <input
              type="number"
              value={timeout}
              onChange={e => setTimeout(Number(e.target.value))}
              placeholder="Timeout (s)"
              className="p-3 bg-zs-sidebar border border-zs-border rounded-lg"
            />
          </div>
          <button onClick={spawn} disabled={!task || !model} className="w-full bg-zs-green text-black p-3 rounded-lg font-medium flex items-center justify-center gap-2 disabled:opacity-50">
            <Send className="w-4 h-4" />
            Spawn Agent
          </button>
        </div>
      </div>
    </div>
  );
}
