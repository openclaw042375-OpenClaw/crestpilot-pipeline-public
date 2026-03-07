import { useSessions } from '../hooks/useSessions';
import { useGateway } from '../context/GatewayContext';
import ModelDropdown from '../components/shared/ModelDropdown';
import StatusBadge from '../components/shared/StatusBadge';
import SpawnModal from '../components/SpawnModal';
import { Plus } from 'lucide-react';
import { useState } from 'react';

export default function Agents() {
  const sessions = useSessions();
  const { demoMode } = useGateway();
  const [showSpawn, setShowSpawn] = useState(false);

  return (
    <div className="font-mono space-y-6 p-8">
      <div className="flex items-center justify-between">
        <h1 className="font-heading text-3xl text-zs-cyan flex items-center gap-2">Agents & Sessions</h1>
        <button onClick={() => setShowSpawn(true)} className="bg-zs-cyan text-black px-6 py-3 rounded-lg font-medium flex items-center gap-2 hover:bg-zs-cyan/80">
          <Plus className="w-5 h-5" />
          Spawn Sub-Agent
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
        {sessions.map(session => (
          <div key={session.key} className="bg-zs-card border border-zs-border rounded-lg p-6 hover:shadow-lg transition-all">
            <div className="font-medium text-zs-text text-lg mb-2">{session.label || session.key}</div>
            <div className="text-zs-textMuted text-sm mb-4">{session.model || 'unknown'}</div>
            <StatusBadge status={session.status || 'idle'} />
            <div className="mt-4 space-y-2 text-xs">
              <div>Tokens: {session.tokens || 0}</div>
              <ModelDropdown value={session.model} className="mt-2" />
            </div>
          </div>
        ))}
        {demoMode && <div className="col-span-full text-zs-textMuted text-center py-12 border-2 border-dashed border-zs-border rounded-lg">Demo: Enable Live in Settings for real sessions</div>}
      </div>

      <SpawnModal open={showSpawn} onClose={() => setShowSpawn(false)} />
    </div>
  );
}
